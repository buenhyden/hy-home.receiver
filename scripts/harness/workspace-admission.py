#!/usr/bin/env python3
"""Admit tool calls against the Task question budget and the current request.

`hook --provider <p>` reads one native PreToolUse or PostToolUse event:
- A question tool reserves every question item in it, as one unit, in the
  Task ledger (`question_ledger`). In a worktree bound to no Task they count
  against the session's current request, with the same limit. No Task and no
  request, an exceeded budget or an unreadable ledger refuses the call with
  the reason.
- A write tool needs a valid current request for its session, recorded by
  the intake hook; without one the write is refused.
- After a question tool runs, its items are marked answered.
Antigravity lets a crashed or timed-out hook through, so every path here
prints a decision and never raises. `bind --task <ID>` binds this worktree to
a Task, and `--request <request_ref>` moves the questions that request asked
before the Task existed; `usage` reports the Task's questions.

Usage: workspace-admission.py hook --provider <claude|codex|antigravity>
       workspace-admission.py bind --task SPEC-0000-TSK-0000 [--request REF ...]
       workspace-admission.py usage
"""

from typing import Any
import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
payload_cwd: Any
providers: Any
ledger: Any
try:  # a missing module must still print a refusal, never a traceback
    import payload_cwd
    import providers
    import question_ledger as ledger
    from request_brief import LATEST_REQUEST, _current_request, session_binding
    from workspace_layout import RUNTIME_REL
except Exception as error:  # noqa: BLE001
    payload_cwd = providers = ledger = None
    IMPORT_ERROR = error
else:
    IMPORT_ERROR = None


class _Unavailable(Exception):
    """Stands in when the ledger module failed to import."""


LedgerError = getattr(ledger, "LedgerError", _Unavailable)

MAX_INPUT = 1 << 20
REQUESTS = RUNTIME_REL / "native-brief"


def _event(provider: str, payload: dict) -> tuple[str, str, object, str]:
    """(event, tool name, tool arguments, session) in one common shape."""
    if provider == "antigravity":
        call = payload.get("toolCall") or {}
        return (
            str(payload.get("hookEventName", "")),
            str(call.get("name", "")),
            call.get("args"),
            str(payload.get("conversationId", "")),
        )
    return (
        str(payload.get("hook_event_name", "")),
        str(payload.get("tool_name", "")),
        payload.get("tool_input"),
        str(payload.get("session_id", "")),
    )


def _questions(arguments: object) -> list[object]:
    """Each question item; a call carrying several counts each one.

    Keys match in any case (Antigravity uses `questions`, `question`). A
    question tool whose shape is not recognized is refused, never counted
    as one item.
    """
    if not isinstance(arguments, dict):
        raise LedgerError("the question tool's arguments have an unknown shape")
    fields = {str(k).casefold(): v for k, v in arguments.items()}
    if len(fields) != len(arguments):  # two keys differing only in case
        raise LedgerError("the question tool's arguments are ambiguous")
    items = fields.get("questions")
    if isinstance(items, list) and items and all(isinstance(i, dict) for i in items):
        return items
    if isinstance(fields.get("question"), str):
        return [{"question": fields["question"]}]
    raise LedgerError("the question tool's arguments have an unknown shape")


def _latest_request(provider: str, session: str, cwd: Path) -> str | None:
    """The request of the user's latest message in this session, or None.

    Intake keeps it apart from the record of each worktree, so an older request
    left in another worktree is never taken for it. The worktree record must
    still hold the same request: a withdrawal is marked there."""
    if not session:
        return None
    main = ledger.roots(cwd)[1]
    store = main / REQUESTS
    latest = store / session_binding(provider, session) / LATEST_REQUEST
    try:
        ref = _current_request(json.loads(latest.read_text(encoding="utf-8")))[
            "request_ref"
        ]
        folder = store / ref.split(":")[2]
        text = (folder / "current-request.json").read_text(encoding="utf-8")
        return ref if _current_request(json.loads(text))["request_ref"] == ref else None
    except OSError, ValueError, IndexError:
        return None


def _has_request(provider: str, session: str, cwd: Path) -> bool:
    """A valid current request for this session under the worktree or main root."""
    if not session:
        return False
    worktree, main = ledger.roots(cwd)
    for root in dict.fromkeys((worktree, main)):
        parts = json.dumps([provider, str(root), session], ensure_ascii=False)
        binding = hashlib.sha256(parts.encode()).hexdigest()
        for base in dict.fromkeys((main, root)):  # the shared runtime first
            path = base / REQUESTS / binding / "current-request.json"
            try:
                _current_request(json.loads(path.read_text(encoding="utf-8")))
                return True
            except OSError, ValueError:
                continue
    return False


def decide(provider: str, payload: dict, cwd: Path) -> tuple[str, str]:
    """('allow' | 'deny', reason) for one PreToolUse event."""
    _event_name, tool, arguments, session = _event(provider, payload)
    policy = ledger.policy(ledger.roots(cwd)[0])
    if policy is None:  # this checkout predates admission
        return "allow", ""
    if tool in policy["question_tools"].get(provider, []):
        ids = [ledger.question_id(text) for text in _questions(arguments)]
        request = _latest_request(provider, session, cwd)
        result = ledger.reserve(cwd, list(dict.fromkeys(ids)), provider, request)
        return "allow", f"question budget {result['used']}/{result['limit']}"
    if tool in policy["write_tools"].get(provider, []):
        if not _has_request(provider, session, cwd):
            return "deny", (
                "no current request is recorded for this session; the intake hook "
                "records it when the user's request arrives, before the first write; if it was "
                "recorded in another linked worktree, continue there or ask the user to send "
                "a message from this one"
            )
    return "allow", ""


def after(provider: str, payload: dict, cwd: Path) -> None:
    """Mark asked items: answered when the tool reports answers, else emitted."""
    _event_name, tool, arguments, session = _event(provider, payload)
    policy = ledger.policy(ledger.roots(cwd)[0])
    if policy is not None and tool in policy["question_tools"].get(provider, []):
        ids = [ledger.question_id(text) for text in _questions(arguments)]
        response = payload.get("tool_response")
        answered = isinstance(response, dict) and bool(response.get("answers"))
        state = "answered" if answered else "emitted"
        request = _latest_request(provider, session, cwd)
        ledger.mark(cwd, list(dict.fromkeys(ids)), state, request)


def _render(provider: str, decision: str, reason: str) -> dict:
    if provider == "antigravity":
        result = {"decision": decision}
        return {**result, "reason": reason} if reason else result
    if decision == "allow":
        return {}
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }


def hook(provider: str, data: bytes, cwd: Path) -> dict:
    """Never raises: a refusal is printed, because a crash would let it through."""
    try:
        if IMPORT_ERROR is not None:
            raise IMPORT_ERROR
        providers.require(provider)
        if len(data) > MAX_INPUT:
            raise ValueError("hook input exceeds its bound")
        payload = json.loads(data.decode("utf-8"))
        if not isinstance(payload, dict):
            raise ValueError("hook input is not an object")
        if provider != "antigravity":  # its root is the Git root, not the payload
            cwd = payload_cwd.resolve(payload, cwd)
        if _event(provider, payload)[0] == "PostToolUse":
            try:
                after(provider, payload, cwd)
            except Exception as error:  # noqa: BLE001 - the item stays reserved
                print(f"workspace admission: could not mark: {error}", file=sys.stderr)
            return {}
        decision, reason = decide(provider, payload, cwd)
    except LedgerError as error:  # a policy refusal, not a failure
        decision, reason = "deny", str(error)
    except Exception as error:  # noqa: BLE001 - every failure refuses
        decision, reason = "deny", f"workspace admission could not decide: {error}"
    return _render(provider, decision, reason)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("hook")
    command.add_argument("--provider", required=True)
    binding = commands.add_parser("bind")
    binding.add_argument("--task", required=True)
    binding.add_argument(
        "--request",
        action="append",
        default=[],
        help="request_ref whose questions move here; repeat for each request",
    )
    commands.add_parser("usage")
    args = parser.parse_args(argv)
    cwd = Path.cwd()
    if args.command == "hook":
        print(json.dumps(hook(args.provider, sys.stdin.buffer.read(), cwd)))
        return 0
    try:
        if IMPORT_ERROR is not None:
            raise IMPORT_ERROR
        result = (
            ledger.bind(cwd, args.task, *args.request)
            if args.command == "bind"
            else ledger.usage(cwd)
        )
    except Exception as error:  # noqa: BLE001 - report, never a traceback
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
