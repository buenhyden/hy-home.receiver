"""Map an observed Antigravity hook input (agy 1.5.27) into a session-capture record.

Only hook events are read. The transcript JSONL schema is unobserved, so no
transcript decoder exists; `transcriptPath` is kept for the stat-only recheck.
Provenance with no column rides in the event `detail` JSON (no schema change).
Events use the common vocabulary: a PreInvocation that carries the user's prompt
is stored as `UserPromptSubmit` (its native name rides in `detail`), and Stop
stays Stop, so analysis pairs turns like any provider. The final assistant text
is unobserved. An event with no native id is keyed by its payload and the
transcript size; two identical payloads with the same size are indistinguishable
and stored once, as a redelivery.
"""

import json
import os
from collections.abc import Callable
from pathlib import Path

from capture_events import cap_utf8, digest, redact

PROVIDER = "antigravity"
MAX_TEXT_BYTES = 16 << 10  # equals session-capture.py; a test pins it
UNOBSERVED = ["provider_surface", "provider_version", "parent_session"]
POST_TOOL = ["exit_code"]
STOP = ["assistant_message"]  # the final message is not in the hook input
PROMPT = "UserPromptSubmit"


def _str(value: object, limit: int = 256) -> str | None:
    return redact(value)[0][:limit] if isinstance(value, str) and value else None


def in_workspace(payload: dict, common: Path, git_common_dir: Callable) -> bool:
    """The canonical Git root of `cwd` decides; `workspacePaths` order is ignored."""
    cwd = payload.get("cwd")
    if not isinstance(cwd, str) or not cwd:
        return False
    try:
        return Path(git_common_dir(Path(cwd))).resolve() == common.resolve()
    except Exception:  # noqa: BLE001 - not a worktree or a failed Git call
        return False


def _native(payload: dict, kind: str, prompt: str | None) -> list:
    """Native identity first; never the event kind alone."""
    session = payload["conversationId"]
    call = payload.get("toolCall")
    call_id = call.get("id") if isinstance(call, dict) else None
    number, step = payload.get("invocationNum"), payload.get("stepIdx")
    if isinstance(call_id, str) and call_id:
        return [session, "toolCall", call_id]
    if kind == "PreInvocation" and type(number) is int:
        # A rewind can reuse a step count with new text, so the text digest joins it.
        steps = payload.get("initialNumSteps")
        return [session, "invocation", number, steps, digest(prompt)]
    steps, shown = payload.get("initialNumSteps"), digest(prompt)
    if (
        type(number) is int
    ):  # a rewind reuses a number: the text and steps tell it apart
        return [session, "invocation", number, steps, step, shown]
    if type(step) is int:
        return [session, "step", step, steps, shown]
    try:
        size = os.stat(payload.get("transcriptPath")).st_size  # ty: ignore[invalid-argument-type]
    except OSError, TypeError, ValueError:
        size = None
    return [session, "payload", digest(payload), size]


def event_record(
    payload: dict, common: Path, git_common_dir: Callable, observed_at: str
) -> dict | None:
    """The spool record, or None when the event is foreign (nothing is stored)."""
    workspace = str(common)
    kind, session = payload.get("hookEventName"), payload.get("conversationId")
    if not isinstance(kind, str) or not isinstance(session, str) or not session:
        raise ValueError("hook input lacks an event or conversation")
    if not in_workspace(payload, common, git_common_dir):
        return None
    prompt = payload.get("lastUserInput")
    prompt = prompt if isinstance(prompt, str) else None
    text, redactions, truncated = None, 0, False
    if kind == "PreInvocation" and prompt and payload.get("invocationNum") == 0:
        text, redactions = redact(prompt)  # whole text first, then the cut
        text, truncated = cap_utf8(text, MAX_TEXT_BYTES)
    call = payload.get("toolCall")
    meta = {
        "model_name": _str(payload.get("modelName")),
        "tool": _str(call.get("name"), 64) if isinstance(call, dict) else None,
        "root_session": _str(payload.get("rootConversationId")),
        "provider_surface": None,
        "provider_version": None,
        "parent_session": None,
        "unobserved": UNOBSERVED
        + (POST_TOOL if kind == "PostToolUse" else STOP if kind == "Stop" else []),
    }
    if text is not None:
        meta["native_event"] = kind
    if kind == "PostToolUse":
        meta["exit_code"] = "UNKNOWN"
    transcript = payload.get("transcriptPath")
    return {
        "v": 1,
        "provider": PROVIDER,
        "workspace": workspace,
        "session_id": session,
        "event": PROMPT if text is not None else kind,
        "turn": None,
        "agent_id": None,
        "agent_type": None,
        "text": text,
        "redactions": redactions,
        "truncated": truncated,
        "transcript_path": transcript if isinstance(transcript, str) else None,
        "agent_transcript_path": None,
        "detail": json.dumps(meta, separators=(",", ":")),
        "observed_at": observed_at,
        "event_id": digest([PROVIDER, workspace, kind, _native(payload, kind, prompt)]),
    }
