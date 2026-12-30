"""Normalize provider hook payloads for session capture: fields, redaction, caps.

`scripts/harness/session-capture.py` owns the spool and the store; this module
holds only the pure, provider-facing reading of a hook payload.
"""

import hashlib
import json
import os
import re
from datetime import UTC, datetime, timedelta

from diagnostic_secrets import redact_credential_assignments

TEXT_FIELDS = {
    "UserPromptSubmit": "prompt",
    "Stop": "last_assistant_message",
    "StopFailure": "last_assistant_message",
    "SubagentStop": "last_assistant_message",
    "PostToolUseFailure": "error",  # failed tool calls only; no tool input
}
DETAIL_FIELDS = ("reason", "trigger", "source", "tool_name")
TOOL_FAILURE = "PostToolUseFailure"
# Codex has no failure event: its PostToolUse response carries the exit code.
# Only a leading header counts; output text that mentions an exit code does not.
EXIT_CODE = re.compile(r"[ \t]*(?:Exit code:?|Process exited with code)[ \t]*(-?\d+)\b")
# Bare credentials the assignment matcher cannot see in free text.
BARE_SECRETS = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)"
    r"|\b(?:gh[opusr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,})"
    r"|\bsk-[A-Za-z0-9_-]{20,}|\bAKIA[0-9A-Z]{16}\b|\bxox[abpr]-[A-Za-z0-9-]{10,}"
    r"|(?i:\bbearer\s+)[A-Za-z0-9._~+/=-]{20,}",
    re.DOTALL,
)


def digest(value: object) -> str:
    data = json.dumps(value, ensure_ascii=False, sort_keys=True).encode()
    return hashlib.sha256(data).hexdigest()


def redact(text: str) -> tuple[str, int]:
    out, count = BARE_SECRETS.subn("[REDACTED]", text)
    assigned = redact_credential_assignments(out)
    return assigned, count + assigned.count("[REDACTED]") - out.count("[REDACTED]")


def cap_utf8(text: str, limit: int) -> tuple[str, bool]:
    """Cut text to at most `limit` UTF-8 bytes without splitting a character."""
    data = text.encode("utf-8")
    if len(data) <= limit:
        return text, False
    return data[:limit].decode("utf-8", "ignore"), True


def codex_tool_failure(payload: dict) -> tuple[str | None, bool]:
    """A Codex PostToolUse's (failure text, classified); success is (None, True).

    An unclassified response returns its content-free marker instead of a text.
    """
    response = payload.get("tool_response")
    if isinstance(response, dict):
        code = next(
            (
                response[k]
                for k in ("exit_code", "exitCode")
                if type(response.get(k)) is int
            ),
            None,
        )
        if code is not None:
            text = next(
                (
                    response[k]
                    for k in ("stderr", "output", "aggregated_output")
                    if isinstance(response.get(k), str) and response[k]
                ),
                None,
            )
            return (None if code == 0 else text or f"exit code {code}"), True
    elif isinstance(response, str):
        found = EXIT_CODE.match(response)
        if found:
            return (response if int(found.group(1)) else None), True
    # Unclassified: the marker names the response's shape, never its content.
    return f"unclassified:{response_shape(response)}", False


def response_shape(response: object) -> str:
    """Name an unclassified response's shape without any of its content.

    Codex 0.172 in code mode sends a command's raw output with no exit status,
    which no rule can classify; the shape records that without storing output.
    """
    if isinstance(response, dict):
        return "dict:" + ",".join(sorted(str(key) for key in response))
    if isinstance(response, list):
        return "list:" + ",".join(sorted({type(item).__name__ for item in response}))
    if isinstance(response, str):
        return f"str:{len(response.splitlines())}"
    return type(response).__name__


def _transcript_state(path: str | None, cursor: str | None) -> tuple[str, str | None]:
    """Compare a transcript's identity and size with the last cursor, by stat only."""
    if not path:
        return "none", None
    try:
        info = os.stat(path)
    except OSError:
        return "missing", cursor
    current = f"{info.st_dev}:{info.st_ino}:{info.st_size}"
    if cursor is None:
        return "present", current
    dev, ino, size = cursor.split(":")
    if f"{info.st_dev}:{info.st_ino}" != f"{dev}:{ino}":
        return "replaced", current
    if info.st_size < int(size):
        return "shrunk", current
    return ("grew" if info.st_size > int(size) else "unchanged"), current


def content_cutoff(days: int) -> str:
    """The observed_at before which a captured body is past its lifetime."""
    return (datetime.now(UTC) - timedelta(days=days)).isoformat()


def expired_detail(detail: str | None) -> str:
    """The marker `expire()` writes, for a body read after its lifetime."""
    return json.dumps(
        {"content_state": "content_expired", "detail": detail}, separators=(",", ":")
    )


# The new layout's event table carries three nullable provenance columns. They
# are read from the event's own `detail` JSON, never inferred, and a provider
# whose rows are ambiguous (an old `gemini` record) keeps them NULL.
SURFACE_COLUMNS = ("provider_surface", "provider_version", "model_name")
SURFACE_PROVIDERS = ("claude", "codex", "antigravity")
ADD_SURFACE_COLUMNS = "".join(f"ALTER TABLE event ADD COLUMN {c} TEXT;" for c in SURFACE_COLUMNS)  # fmt: skip


def surface_values(provider: str | None, detail: str | None) -> tuple:
    """(provider_surface, provider_version, model_name): observed values or None."""
    if provider not in SURFACE_PROVIDERS or not isinstance(detail, str):
        return (None, None, None)
    try:
        meta = json.loads(detail)
    except ValueError:
        return (None, None, None)
    if not isinstance(meta, dict):
        return (None, None, None)
    return tuple(
        meta[c] if isinstance(meta.get(c), str) and meta[c] else None
        for c in SURFACE_COLUMNS
    )


def insert_event(db, row: tuple) -> object:
    """Store one event once (the 13 legacy columns, in table order).

    A store of the new layout also gets its three provenance columns."""
    names = [c[1] for c in db.execute("PRAGMA table_info(event)")]
    if names[-3:] != list(SURFACE_COLUMNS):
        return db.execute(f"INSERT OR IGNORE INTO event VALUES({','.join('?' * 13)})", row)  # nosec B608 - fixed count  # fmt: skip
    marks = ",".join("?" * (13 + len(SURFACE_COLUMNS)))
    return db.execute(
        f"INSERT OR IGNORE INTO event VALUES({marks})",  # nosec B608 - fixed count
        (*row, *surface_values(row[1], row[9])),
    )


def read_record(raw: bytes, schema: int, providers: tuple) -> dict:
    """A spool line as a record, or ValueError/TypeError/KeyError when unreadable."""
    record = json.loads(raw.decode("utf-8"))
    if record["provider"] not in providers or record.get("v") != schema:
        raise ValueError("unknown record version or provider")
    for key in ("session_id", "event_id", "event", "observed_at"):
        if not isinstance(record[key], str) or not record[key]:
            raise TypeError(f"record lacks {key}")
    for key in ("turn", "agent_id", "text", "detail", "transcript_path"):
        if not isinstance(record.get(key), (str, type(None))):
            raise TypeError(f"record {key} is not text")
    if type(record.get("redactions", 0)) is not int:
        raise TypeError("record redactions is not an integer")
    return record
