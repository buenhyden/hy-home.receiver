#!/usr/bin/env python3
"""Deliver private current-request identity and the common briefing route."""

from typing import Any
import argparse
import contextlib
import json
import os
import re
from pathlib import Path
import secrets
import stat
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from providers import PROVIDERS
from request_brief import (
    _current_request,
    LATEST_REQUEST,
    native_request,
    session_binding,
)
from workspace_layout import RUNTIME_REL, workspace_root
import workspace_binding
import workspace_platform as platform

SOURCE_TREES = ()
MAX_INPUT = 1 << 20
PRIVATE = RUNTIME_REL / "native-brief"
CURRENT = "current-request.json"  # one per provider, worktree and session
NOTICE_TAGS = ("agent-message", "task-notification", "cross-session-message")
# What follows the tag name: quoted attributes without angle brackets, then `>`.
NOTICE_OPENING = re.compile(r'(?:\s+[\w:-]+="[^"<>]*")*\s*>')
PROCEDURE = ".agents/prompts/request-intake.md"


def _json_record(data: bytes) -> Any:
    def unique(pairs: list[tuple[str, object]]) -> dict:
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError("duplicate JSON fields")
        return result

    return json.loads(data.decode("utf-8"), object_pairs_hook=unique)


def _private_file(directory, name: str, flags: int) -> int:
    descriptor = platform.open_at(
        directory, name, flags | platform.CLOEXEC | platform.NONBLOCK, 0o600
    )
    info = os.fstat(descriptor)
    if (
        not stat.S_ISREG(info.st_mode)
        or not platform.private(info)
        or info.st_nlink != 1
    ):
        os.close(descriptor)
        raise ValueError("request state must be a private owned regular file")
    return descriptor


def _state_directory(root: Path, binding: str):
    directory = platform.open_dir(str(root))
    try:
        for index, name in enumerate((*PRIVATE.parts, binding)):
            with contextlib.suppress(FileExistsError):
                platform.mkdir_at(directory, name, 0o700)
            child = platform.open_dir(name, directory)
            platform.close(directory)
            directory = child
            private = index >= len(PRIVATE.parts) - 1
            info = platform.fstat_dir(directory)
            if (
                not private
                and not platform.private(info, 0o022)
                and platform.owned(info)
            ):
                # An earlier release created the memory root group-writable;
                # tighten our own folder rather than refuse every request.
                platform.restrict(directory, stat.S_IMODE(info.st_mode) & ~0o022)
                info = platform.fstat_dir(directory)
            if not platform.private(info, 0o077 if private else 0o022):
                raise ValueError("request state directory is not private and owned")
        return directory
    except BaseException:
        platform.close(directory)
        raise


def _replace_request(directory, request: dict, name: str) -> None:
    temporary = f".request-{secrets.token_hex(16)}.tmp"
    descriptor = _private_file(
        directory, temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL
    )
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write((json.dumps(request, sort_keys=True) + "\n").encode())
            stream.flush()
            os.fsync(stream.fileno())
        platform.replace_at(directory, temporary, name)
        platform.sync_dir(directory)
    finally:
        with contextlib.suppress(FileNotFoundError):
            platform.unlink_at(directory, temporary)


def _store_request(
    root: Path, request: dict, binding: str = "", name: str = CURRENT
) -> Path:
    binding = binding or request["request_ref"].split(":")[2]
    directory = _state_directory(root, binding)
    try:
        lock = _private_file(directory, "request.lock", os.O_RDWR | os.O_CREAT)
        try:
            platform.lock(lock, blocking=False)
            existing = None
            try:
                descriptor = _private_file(directory, name, os.O_RDONLY)
            except FileNotFoundError:
                pass
            else:
                with os.fdopen(descriptor, "rb") as stream:
                    data = stream.read(4097)
                if len(data) > 4096:
                    raise ValueError("current request state exceeds its bound")
                existing = _json_record(data)
                _current_request(
                    {**existing, "state": "active"}
                    if isinstance(existing, dict)
                    and existing.get("state") == "withdrawn"
                    else existing
                )
            if (
                existing is not None
                and existing["request_ref"] == request["request_ref"]
            ):
                if existing != request:
                    raise ValueError(
                        "native request identity conflicts with current state"
                    )
            else:
                # shortcut: opaque keys cannot reject late replay, upgrade when native ordering is authenticated.
                _replace_request(directory, request, name)
        finally:
            os.close(lock)
    finally:
        platform.close(directory)
    return PRIVATE / binding / name


def _context(text: str) -> dict:
    return {
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "additionalContext": text,
        }
    }


def _antigravity_hook(data: bytes, cwd: Path) -> dict:
    """Only a first-call PreInvocation starts a request; all else, and any bad input, is {}."""
    try:
        payload = _json_record(data) if len(data) <= MAX_INPUT else None
        if (
            not isinstance(payload, dict)
            or payload.get("hookEventName") != "PreInvocation"
            or payload.get("invocationNum") != 0
        ):
            return {}
        response = hook("antigravity", data, cwd, _inner=True)
    except (
        OSError,
        ValueError,
        TypeError,
        UnicodeError,
        RecursionError,
        subprocess.SubprocessError,
    ):
        return {}
    text = response["hookSpecificOutput"]["additionalContext"]
    return {"injectSteps": [{"systemMessage": {"systemMessage": text}}]}


def _is_background_notice(payload: object) -> bool:
    """Claude also submits agent reports as prompts; words beside one are the user's.

    One forward scan: any doubt (an unclosed, repeated or malformed opening, a
    longer tag name, text between notices) makes the prompt a user request.
    """
    if (
        not isinstance(payload, dict)
        or payload.get("hook_event_name") != "UserPromptSubmit"
    ):
        return False
    prompt = payload.get("prompt")
    if not isinstance(prompt, str) or not (prompt := prompt.strip()):
        return False
    position = 0
    while position < len(prompt):
        tag = next((t for t in NOTICE_TAGS if prompt.startswith(f"<{t}", position)), "")
        after = position + len(tag) + 1
        closing = f"</{tag}>"
        end = prompt.find(closing, after) if tag else -1
        if (
            end < 0
            or not NOTICE_OPENING.match(prompt, after, end)
            or prompt.find(f"<{tag}", after, end) >= 0
        ):
            return False
        position = end + len(closing)
        while position < len(prompt) and prompt[position].isspace():
            position += 1
    return True


def hook(provider: str, data: bytes, cwd: Path, _inner: bool = False) -> dict:
    if provider == "antigravity" and not _inner:
        return _antigravity_hook(data, cwd)
    if len(data) > MAX_INPUT:
        raise ValueError("native request input exceeds its bound")
    payload = _json_record(data)
    if provider == "claude" and _is_background_notice(payload):
        return {}  # the user's request stays the recorded one
    result = subprocess.run(
        ["git", "-C", str(cwd), "rev-parse", "--show-toplevel"],
        env={
            **{
                key: value
                for key, value in os.environ.items()
                if not key.startswith("GIT_")
            },
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
        },
        capture_output=True,
        text=True,
        check=True,
        timeout=5,
    )
    root = Path(result.stdout.strip()).resolve(strict=True)
    if not cwd.resolve().is_relative_to(root):
        raise ValueError("hook working directory differs from its Git root")
    if isinstance(payload, dict) and "cwd" in payload:
        reported = payload["cwd"]
        if (
            not isinstance(reported, str)
            or not reported.strip()
            or len(reported) > 4096
        ):
            raise ValueError("native working directory is invalid")
        reported_path = Path(reported)
        if not reported_path.is_absolute():
            reported_path = cwd / reported_path
        if not reported_path.resolve().is_relative_to(root):
            raise ValueError("native working directory escapes its Git root")
    request = native_request(payload, provider=provider, workspace_id=str(root))
    canonical = workspace_root(root)  # one runtime per workspace
    try:  # re-read right before the write; refuse without content
        workspace_binding.writable(canonical)
    except workspace_binding.BindingRefused as error:
        raise ValueError(error.code) from None
    # The session's latest request first: if only this write succeeds, the two
    # records disagree and a question outside a Task is refused.
    session = payload["conversationId" if provider == "antigravity" else "session_id"]
    _store_request(
        canonical, request, session_binding(provider, session), LATEST_REQUEST
    )
    shared = canonical / _store_request(canonical, request)
    path = Path(os.path.relpath(shared, root))  # usable from this worktree's cwd
    message = (
        "assistant text message"
        if provider == "codex"
        else "user-visible message (use SendUserMessage in CLI --brief mode; otherwise assistant text)"
    )
    return _context(
        f"Current native request intake is discovered: {path.as_posix()}; "
        f"request_ref: {request['request_ref']}; request_digest: {request['request_digest']}. "
        "Before the first write or edit tool, show the user the understood goal, scope, "
        "preserved and changed behavior, assumptions, questions, selected checks and "
        f"this request_ref in a separate {message}. {PROCEDURE} states the procedure. "
        "This context grants no approval."
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("hook")
    command.add_argument("--provider", choices=PROVIDERS, required=True)
    args = parser.parse_args(argv)
    try:
        response = hook(args.provider, sys.stdin.buffer.read(MAX_INPUT + 1), Path.cwd())
    except (
        OSError,
        ValueError,
        UnicodeError,
        RecursionError,
        subprocess.SubprocessError,
    ):
        print(
            "native request brief unavailable; use explicit current intake",
            file=sys.stderr,
        )
        response = _context(
            f"Native request intake is unavailable. Follow explicit current-request intake in "
            f"{PROCEDURE}; obtain the actual current request independently and do not reuse an "
            "old request record. Read-only discovery through the read tools remains available. Show the user your "
            "understanding before an affected mutation; this fallback grants no approval."
        )
    print(json.dumps(response, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
