#!/usr/bin/env python3
"""Workspace session capture: a bounded hook spool, a collector and status.

Commands:
  hook --provider P   read one provider hook payload on stdin, append one
                      redacted line to the spool and return; it never writes
                      stdout and always exits 0, reporting failure on stderr
  collect             move the spool aside, store each event once, record
                      broken lines, and recheck transcript files by stat only
  status              per-session completeness: complete, partial, unavailable
  show                one session's stored events and their capture references
  withdraw            delete one session's stored text and refuse it afterwards

The archive keeps redacted visible prompts, final assistant messages and failed
tool errors from the provider hook input for 30 days (metadata 90). It never
reads a transcript's content and is not memory, Task evidence or approval.
"""

import argparse
import contextlib
import errno
import hashlib
import json
import os
import re
import sqlite3
import stat
import subprocess
import sys
import time
from typing import Any
from datetime import UTC, datetime, timedelta
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import antigravity_capture as agy
import migration_copies as copies
import payload_cwd
import store_purpose as purpose
import workspace_layout as layout
import workspace_platform as platform
import workspace_state as state
from capture_events import (
    DETAIL_FIELDS,
    TEXT_FIELDS,
    ADD_SURFACE_COLUMNS,
    TOOL_FAILURE,
    _transcript_state,
    cap_utf8,
    codex_tool_failure,
    content_cutoff,
    digest,
    expired_detail,
    insert_event,
    read_record,
    redact,
)

# The legacy names; `workspace_layout` selects the layout in use.
CAPTURE_DIR = layout.LEGACY_CAPTURE_DIR
SPOOL, LOCK, COLLECT_LOCK = "spool.jsonl", "spool.lock", "collect.lock"
NO_STORE = ("uninitialized", "identity_missing")  # nothing is stored or made
LOCK_WAIT = 2.0
DB_NAME = layout.LEGACY_SESSIONS_DB
SCHEMA = 1
MAX_INPUT = 1 << 20
MAX_TEXT_BYTES = 16 << 10  # retention policy 1.1.0: UTF-8 bytes per event
CONTENT_DAYS, METADATA_DAYS = 30, 90
BODY_QUOTA, SPOOL_LIMIT, MARKER_LIMIT = 256 << 20, 64 << 20, 1 << 20
PROVIDERS = ("claude", "codex", "antigravity")
PROMPT, ANSWERS = "UserPromptSubmit", ("Stop", "StopFailure")


class CaptureError(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


def now() -> str:
    return datetime.now(UTC).isoformat(timespec="microseconds")


def git_common_dir(cwd: Path) -> Path:
    try:
        return layout.workspace_root(cwd) / ".git"
    except layout.LayoutError as error:
        raise CaptureError("CAPTURE_UNAVAILABLE", str(error)) from None


def source_snapshot(cwd: Path, event_id: str) -> dict | None:
    """Return immutable provenance for a redacted event, never its body."""
    if not isinstance(event_id, str) or not re.fullmatch(r"[0-9a-f]{64}", event_id):
        return None
    try:
        directory = layout.layout(git_common_dir(cwd).parent).sessions_dir
        with contextlib.closing(connect(directory, readonly=True, missing=False)) as db:
            row = db.execute(
                "SELECT e.event_id, e.provider, e.session_id, e.kind, e.turn,"
                " e.agent_id, e.text, e.redactions, e.truncated, e.detail,"
                " e.observed_at, s.withdrawn_at FROM event e JOIN session s"
                " USING(provider, session_id) WHERE e.event_id=?",
                (event_id,),
            ).fetchone()
    except OSError, sqlite3.Error, CaptureError:
        return None
    if not row or row[-1]:
        return None
    detail = row[9]
    try:
        marker = json.loads(detail)
    except TypeError, ValueError:
        marker = None
    expired = (
        isinstance(marker, dict) and marker.get("content_state") == "content_expired"
    ) or (row[6] is not None and row[10] < content_cutoff(CONTENT_DAYS))
    if row[6] is None and not expired:
        return None
    version = digest(row[:-1])
    snapshot = {
        "kind": "capture-event",
        "event_id": row[0],
        "provider": row[1],
        "session_id": row[2],
        "observed_at": row[10],
        "version": version,
        "hash_algorithm": "sha256",
        "sha256": version,
    }
    if expired:
        snapshot["source_status"] = "content_expired"
    return snapshot


def capture_dir(common: Path, *, create: bool = False) -> Path:
    path = layout.layout(common.parent).sessions_dir
    if create and state.describe(common.parent) in NO_STORE:
        raise state.StateError(state.STATE_DISALLOWED)  # nothing is created
    if create and not os.path.lexists(path):
        with contextlib.suppress(FileExistsError):
            path.mkdir(mode=0o700)
    try:
        info = path.lstat()
    except FileNotFoundError:
        raise CaptureError("CAPTURE_UNAVAILABLE", "no capture directory") from None
    if not stat.S_ISDIR(info.st_mode):
        raise CaptureError("CAPTURE_UNAVAILABLE", "capture path is not a directory")
    if create and info.st_mode & 0o077:  # a report never changes the directory
        os.chmod(path, 0o700)
    return path


def _open_file(directory: Path, name: str, flags: int) -> int:
    handle = platform.open_dir(str(directory))
    try:
        fd = platform.open_at(handle, name, flags | platform.CLOEXEC, 0o600)
    finally:
        platform.close(handle)
    if not stat.S_ISREG(os.fstat(fd).st_mode):
        os.close(fd)
        raise CaptureError("CAPTURE_UNAVAILABLE", f"{name} is not a regular file")
    return fd


@contextlib.contextmanager
def exclusive(directory: Path, name: str, wait: float = LOCK_WAIT):
    """Hold an exclusive lock file, or fail with CAPTURE_BUSY after `wait` seconds."""
    fd = _open_file(directory, name, os.O_RDWR | os.O_CREAT)
    try:
        deadline = time.monotonic() + wait
        while True:
            try:
                platform.lock(fd, blocking=False)
                break
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    raise CaptureError("CAPTURE_BUSY", f"{name} is held") from None
                time.sleep(0.02)
        yield
    finally:
        os.close(fd)


def _text_or_none(value: object) -> str | None:
    return value if isinstance(value, str) and value else None


def event_record(provider: str, payload: dict, workspace: str) -> dict | None:
    """The spool record of a hook input, or None when nothing is captured."""
    if provider == "codex" and payload.get("hook_event_name") == "PostToolUse":
        failure, classified = codex_tool_failure(payload)
        if classified and failure is None:
            return None  # a successful call: its output is never stored
        if classified:
            payload = {**payload, "hook_event_name": TOOL_FAILURE, "error": failure}
        else:
            payload = {**payload, "tool_name": failure}  # the unclassified shape
    kind = payload.get("hook_event_name")
    session = payload.get("session_id")
    if not isinstance(kind, str) or not isinstance(session, str) or not session:
        raise CaptureError("CAPTURE_INPUT", "hook input lacks an event or session")
    raw = payload.get(TEXT_FIELDS.get(kind, ""))
    text, redactions, truncated = None, 0, False
    if isinstance(raw, str):
        # Redact the whole text first so a cut cannot split a secret's pattern.
        text, redactions = redact(raw)
        text, truncated = cap_utf8(text, MAX_TEXT_BYTES)
    turn = payload.get("turn_id") or payload.get("prompt_id")
    transcript = payload.get("transcript_path") or None
    record = {
        "v": SCHEMA,
        "provider": provider,
        "workspace": workspace,
        "session_id": session,
        "event": kind,
        "turn": turn if isinstance(turn, str) else None,
        "agent_id": _text_or_none(payload.get("agent_id")),
        "agent_type": _text_or_none(payload.get("agent_type")),
        "text": text,
        "redactions": redactions,
        "truncated": truncated,
        "transcript_path": transcript if isinstance(transcript, str) else None,
        "agent_transcript_path": _text_or_none(payload.get("agent_transcript_path")),
        "detail": next(
            (redact(str(payload[k]))[0][:64] for k in DETAIL_FIELDS if payload.get(k)),
            None,
        ),
        "observed_at": now(),
    }
    # A redelivery keeps its turn or tool call id; otherwise transcript size
    # separates identical turns, and a textless marker is keyed by its detail.
    separator = _text_or_none(payload.get("tool_use_id")) or record["turn"]
    if separator is None:
        try:
            separator = f"size:{os.stat(record['transcript_path']).st_size}"  # ty: ignore[invalid-argument-type]
        except OSError, TypeError:
            separator = None if text is None else record["observed_at"]
    record["event_id"] = digest(
        [
            provider,
            workspace,
            session,
            kind,
            separator,
            record["agent_id"],
            text,
            record["detail"],
        ]
    )
    return record


def append_line(directory: Path, line: bytes, *, marker: bool = False) -> None:
    directory = layout.spool_dir(directory, create=True)
    with exclusive(directory, LOCK):
        fd = _open_file(directory, SPOOL, os.O_RDWR | os.O_APPEND | os.O_CREAT)
        try:
            size = os.fstat(fd).st_size
            # A writer killed mid-line leaves a stub; end it so this line stays whole.
            if size and platform.pread(fd, 1, size - 1) != b"\n":
                line = b"\n" + line
            limit = SPOOL_LIMIT + (MARKER_LIMIT if marker else 0)
            if size + len(line) > limit:
                raise CaptureError("CAPTURE_SPOOL_FULL", "spool is full")
            view = memoryview(line)
            while view:
                view = view[os.write(fd, view) :]
            os.fsync(fd)
        finally:
            os.close(fd)


def degraded_marker(provider: str, common: Path, detail: str) -> None:
    """Leave a textless marker so status reports an event capture lost."""
    if state.describe(common.parent) in NO_STORE:
        return
    payload = {"hook_event_name": "CaptureDegraded", "session_id": "unknown"}
    record = event_record(provider, payload, str(common))
    record["detail"] = detail.lower()[:64]  # ty: ignore[invalid-assignment]
    state.stamp(record, common.parent)  # ty: ignore[invalid-argument-type]
    # Each lost event is separate, so its marker is unique.
    record["event_id"] = digest([record["event_id"], record["observed_at"]])  # ty: ignore[invalid-assignment, not-subscriptable]
    line = (json.dumps(record) + "\n").encode()
    append_line(capture_dir(common, create=True), line, marker=True)


def hook(provider: str, data: bytes, cwd: Path) -> None:
    cwd = cwd if provider == "antigravity" else payload_cwd.resolve(data, cwd)
    common = git_common_dir(cwd)
    if state.describe(common.parent) in NO_STORE:
        return  # a hook must not fail a session, and stores nothing here
    directory = capture_dir(common, create=True)
    workspace = str(common)
    if len(data) > MAX_INPUT:
        degraded_marker(provider, common, "oversize_input")
        return
    payload = json.loads(data.decode("utf-8"))
    if not isinstance(payload, dict):
        raise CaptureError("CAPTURE_INPUT", "hook input is not an object")
    if provider == "antigravity":
        record = agy.event_record(payload, common, git_common_dir, now())
    else:
        record = event_record(provider, payload, workspace)
    if record is None:
        return
    state.stamp(record, common.parent)
    line = (json.dumps(record, ensure_ascii=False) + "\n").encode()
    try:
        append_line(directory, line)
    except CaptureError as error:
        if error.code != "CAPTURE_SPOOL_FULL":
            raise
        marker = dict(record, event="CaptureDegraded", text=None, detail="spool_full")
        marker["event_id"] = digest([record["event_id"], "spool_full"])
        append_line(directory, (json.dumps(marker) + "\n").encode(), marker=True)
        raise
    if record["event"] == "SessionStart":
        # Reconcile earlier sessions outside the hook's time budget.
        subprocess.Popen(  # fixed interpreter and script path
            [sys.executable, str(Path(__file__).resolve()), "collect", "--quiet"],
            cwd=str(cwd),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            **platform.group_options(),
        )


TABLES = """
CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS event(
  event_id TEXT PRIMARY KEY, provider TEXT NOT NULL, session_id TEXT NOT NULL,
  kind TEXT NOT NULL, turn TEXT, agent_id TEXT, text TEXT, redactions INTEGER,
  truncated INTEGER, detail TEXT, observed_at TEXT NOT NULL,
  batch TEXT NOT NULL, line_offset INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS event_session ON event(provider, session_id);
CREATE TABLE IF NOT EXISTS session(
  provider TEXT NOT NULL, session_id TEXT NOT NULL, first_seen TEXT, last_seen TEXT,
  transcript_path TEXT, transcript_cursor TEXT, transcript_state TEXT,
  ended INTEGER NOT NULL DEFAULT 0, withdrawn_at TEXT,
  PRIMARY KEY(provider, session_id));
CREATE TABLE IF NOT EXISTS fragment(
  batch TEXT NOT NULL, line_offset INTEGER NOT NULL, length INTEGER NOT NULL,
  reason TEXT NOT NULL, observed_at TEXT NOT NULL, PRIMARY KEY(batch, line_offset));
CREATE TABLE IF NOT EXISTS batch(
  name TEXT PRIMARY KEY, bytes INTEGER NOT NULL, sha256 TEXT NOT NULL,
  stored INTEGER NOT NULL, duplicates INTEGER NOT NULL, refused INTEGER NOT NULL,
  collected_at TEXT NOT NULL);
"""


def connect(
    directory: Path, readonly: bool = False, missing: bool = True
) -> sqlite3.Connection:
    """Identify an existing store read-only before any write; a reader
    never creates one, and `missing` lets a report see an empty in-memory store."""
    # One transaction in a private file: the store appears complete or not at all.
    extra = ADD_SURFACE_COLUMNS if layout.is_new(directory) else ""
    seed = f"BEGIN IMMEDIATE;{TABLES}{extra}INSERT INTO meta VALUES('schema','{SCHEMA}');COMMIT;"
    options: dict[str, Any] = (
        {"timeout": 5} if readonly else {"timeout": 5, "isolation_level": None}
    )
    if not readonly:
        options["populate"] = lambda db: db.executescript(seed)
    try:
        enter = purpose.open_read if readonly else purpose.open_write
        db = enter(
            directory,
            layout.sessions_name(directory),
            purpose.CAPTURE,
            str(directory.parent),
            **options,
        )
        if not readonly:
            db.execute("PRAGMA secure_delete=ON")  # expired text is overwritten
        return db
    except (purpose.EntryError, state.StateError) as error:
        if readonly and missing and error.code == purpose.MISSING:
            empty = sqlite3.connect(":memory:")
            empty.executescript(TABLES)
            return empty
        code = purpose.refusal_code(error, "CAPTURE")
        raise CaptureError(code, f"capture store refused: {error.code}") from error
    except OSError as error:
        raise CaptureError("CAPTURE_UNAVAILABLE", "capture store is unsafe") from error


def _store_line(db, batch: str, offset: int, raw: bytes, workspace: str) -> str:
    try:
        record = read_record(raw, SCHEMA, PROVIDERS)
        provider, session = record["provider"], record["session_id"]
    except ValueError, KeyError, TypeError, RecursionError, UnicodeDecodeError:
        _fragment(db, batch, offset, len(raw), "unreadable_line")
        return "fragment"
    if record.get("workspace") != workspace:
        _fragment(db, batch, offset, len(raw), "other_workspace")
        return "refused"
    current = getattr(db, "generation", None)
    if current is not None and record.get("generation") != current:  # untagged: legacy
        _fragment(db, batch, offset, len(raw), "other_generation")
        return "refused"  # a late old-generation event is never rewritten
    row = db.execute(
        "SELECT withdrawn_at FROM session WHERE provider=? AND session_id=?",
        (provider, session),
    ).fetchone()
    if row and row[0]:
        return "refused"
    try:
        cursor = insert_event(
            db,
            (
                record["event_id"],
                provider,
                session,
                record["event"],
                record.get("turn"),
                record.get("agent_id"),
                record.get("text"),
                record.get("redactions", 0),
                int(bool(record.get("truncated"))),
                record.get("detail"),
                record["observed_at"],
                batch,
                offset,
            ),
        )
    except sqlite3.Error, OverflowError, UnicodeEncodeError:
        _fragment(db, batch, offset, len(raw), "unreadable_line")
        return "fragment"
    if not cursor.rowcount:
        return "duplicate"
    db.execute(
        "INSERT INTO session(provider, session_id, first_seen, last_seen,"
        " transcript_path, ended) VALUES(?,?,?,?,?,?) ON CONFLICT DO UPDATE SET"
        " first_seen=min(first_seen, excluded.first_seen),"
        " last_seen=max(last_seen, excluded.last_seen),"
        " transcript_path=coalesce(excluded.transcript_path, transcript_path),"
        " ended=max(ended, excluded.ended)",
        (
            provider,
            session,
            record["observed_at"],
            record["observed_at"],
            record.get("transcript_path"),
            int(record["event"] == "SessionEnd"),
        ),
    )
    return "stored"


def _fragment(db, batch: str, offset: int, length: int, reason: str) -> None:
    db.execute(
        "INSERT OR IGNORE INTO fragment VALUES(?,?,?,?,?)",
        (batch, offset, length, reason, now()),
    )


def collect_recovering(cwd: Path) -> dict:
    """Collect; on an abandoned journal recover the store's own path once and say so."""
    try:
        return collect(cwd)
    except CaptureError as error:
        if error.code != "CAPTURE_RECOVERY_REQUIRED":
            raise
    directory = capture_dir(git_common_dir(cwd))
    try:
        with exclusive(directory, COLLECT_LOCK, wait=0):
            code, report = purpose.auto_recover(directory, layout.sessions_name(directory), purpose.CAPTURE, "CAPTURE")  # fmt: skip
    except CaptureError as error:
        if error.code != "CAPTURE_BUSY":
            raise
        return {"busy": True}
    print(json.dumps({"recovery": report}), file=sys.stderr)  # content-free
    if code:
        raise CaptureError(report["error"], "store recovery refused")
    return collect(cwd)


def collect(cwd: Path) -> dict:
    common = git_common_dir(cwd)
    directory = capture_dir(common, create=True)
    try:
        with exclusive(directory, COLLECT_LOCK, wait=0):
            return _collect(directory, str(common))
    except CaptureError as error:
        if error.code != "CAPTURE_BUSY":
            raise
        return {"busy": True}


def _read_batch(directory: Path, name: str) -> bytes | None:
    """Read a batch without following a link; None means it is not a safe file."""
    try:
        fd = _open_file(directory, name, os.O_RDONLY)
    except CaptureError:
        return None
    except OSError as error:
        if error.errno == errno.ELOOP:
            return None
        raise  # A transient failure keeps the batch for the next collection.
    with os.fdopen(fd, "rb") as handle:
        return handle.read()


def _collect(directory: Path, workspace: str) -> dict:
    db = connect(directory)
    directory = layout.spool_dir(directory, create=True)
    with exclusive(directory, LOCK):
        spool = directory / SPOOL
        if spool.exists() and spool.stat().st_size:
            os.rename(spool, directory / f"spool-{time.time_ns():020d}.jsonl")
    totals = {"stored": 0, "duplicate": 0, "refused": 0, "fragment": 0, "batches": 0}
    # Batches left by an interrupted run are replayed first; ids make it idempotent.
    for path in sorted(directory.glob("spool-*.jsonl")):
        data = _read_batch(directory, path.name)
        counts = dict.fromkeys(("stored", "duplicate", "refused", "fragment"), 0)
        db.execute("BEGIN IMMEDIATE")
        if data is None:
            # A symlink or non-file batch is never followed; it is set aside.
            _fragment(db, path.name, 0, 0, "unsafe_batch")
            db.execute("COMMIT")
            os.rename(path, path.with_name(f"unsafe-{path.name}"))
            totals["fragment"] += 1
            continue
        offset = 0
        for raw in data.split(b"\n"):
            end = offset + len(raw)
            if raw and end == len(data):
                # No newline after the last line: a writer stopped mid-line.
                _fragment(db, path.name, offset, len(raw), "partial_line")
                counts["fragment"] += 1
            elif raw:
                counts[_store_line(db, path.name, offset, raw, workspace)] += 1
            offset = end + 1
        db.execute(
            "INSERT OR REPLACE INTO batch VALUES(?,?,?,?,?,?,?)",
            (
                path.name,
                len(data),
                hashlib.sha256(data).hexdigest(),
                counts["stored"],
                counts["duplicate"],
                counts["refused"],
                now(),
            ),
        )
        db.execute("COMMIT")
        path.unlink()
        totals["batches"] += 1
        for key, value in counts.items():
            totals[key] += value  # ty: ignore[unsupported-operator]
    sessions = db.execute(
        "SELECT provider, session_id, transcript_path, transcript_cursor FROM session"
    ).fetchall()
    db.execute("BEGIN IMMEDIATE")
    for provider, session, path, cursor in sessions:
        state, current = _transcript_state(path, cursor)
        db.execute(
            "UPDATE session SET transcript_state=?, transcript_cursor=?"
            " WHERE provider=? AND session_id=?",
            (state, current, provider, session),
        )
    db.execute("COMMIT")
    totals.update(expire(db, datetime.now(UTC)), discarded_copies=copies.reclaim(Path(workspace).parent))  # fmt: skip
    db.close()
    return totals


def expire(db: sqlite3.Connection, moment: datetime) -> dict:
    """Retention from first observation; an expired body keeps a marker."""
    content_cut, metadata_cut = (
        (moment - timedelta(days=d)).isoformat() for d in (CONTENT_DAYS, METADATA_DAYS)
    )
    marker = "json_object('content_state', 'content_expired', 'detail', detail)"
    db.execute("BEGIN IMMEDIATE")
    try:
        bodies = db.execute(
            f"UPDATE event SET text=NULL, detail={marker}"  # noqa: S608
            " WHERE text IS NOT NULL AND observed_at < ?",
            (content_cut,),
        ).rowcount
        total = db.execute(
            "SELECT COALESCE(SUM(length(CAST(text AS BLOB))), 0) FROM event"
        ).fetchone()[0]
        if total > BODY_QUOTA:
            for event_id, size in db.execute(  # capacity: oldest bodies first
                "SELECT event_id, length(CAST(text AS BLOB)) FROM event"
                " WHERE text IS NOT NULL ORDER BY observed_at, event_id"
            ).fetchall():
                if total <= BODY_QUOTA:
                    break
                db.execute(
                    f"UPDATE event SET text=NULL, detail={marker} WHERE event_id=?",  # noqa: S608
                    (event_id,),
                )
                total -= size
                bodies += 1
        sql = "DELETE FROM event WHERE observed_at < ?"
        events = db.execute(sql, (metadata_cut,)).rowcount
        for sql in ("fragment WHERE observed_at", "batch WHERE collected_at"):
            db.execute(f"DELETE FROM {sql} < ?", (metadata_cut,))  # noqa: S608
        db.execute(
            "DELETE FROM session WHERE withdrawn_at IS NULL AND last_seen < ?"
            " AND NOT EXISTS (SELECT 1 FROM event e WHERE e.provider=session.provider"
            " AND e.session_id=session.session_id)",
            (metadata_cut,),
        )
        db.execute("COMMIT")
    except BaseException:
        db.execute("ROLLBACK")
        raise
    return {"expired_bodies": bodies, "expired_events": events}


def session_status(db, provider: str, session: str) -> dict:
    row = db.execute(
        "SELECT transcript_state, ended, withdrawn_at, last_seen FROM session"
        " WHERE provider=? AND session_id=?",
        (provider, session),
    ).fetchone()
    events = db.execute(
        "SELECT kind, turn, text IS NOT NULL OR detail LIKE"
        ' \'{"content_state":"content_expired"%\', detail FROM event'
        " WHERE provider=? AND session_id=? ORDER BY observed_at, event_id",
        (provider, session),
    ).fetchall()
    gaps: list[str] = []
    open_turns: list[str | None] = []
    for kind, turn, has_text, detail in events:
        if kind == "CaptureDegraded":
            gaps.append(f"capture_degraded:{detail}")
        elif kind == "PostToolUse" and str(detail).startswith("unclassified"):
            gaps.append("tool_unclassified")  # a Codex response shape it cannot read
        elif kind == PROMPT:
            if turn is None and open_turns:
                gaps.append("turn_without_stop")
                open_turns.clear()
            open_turns.append(turn)
        elif kind in ANSWERS:
            key = turn if turn in open_turns else (open_turns[0] if open_turns else "")
            if key == "" or (turn is not None and turn not in open_turns):
                gaps.append("stop_without_prompt")
            else:
                open_turns.remove(key)
                if not has_text and "assistant_message" not in str(detail):
                    gaps.append("stop_without_answer")
    # Only the last prompt may still run; any other open turn lost its stop.
    last_prompt = next((e[1] for e in reversed(events) if e[0] == PROMPT), None)
    pending = bool(open_turns) and open_turns[-1] == last_prompt
    gaps.extend("turn_without_stop" for _ in open_turns[: -1 if pending else None])
    if pending and row and row[1]:
        gaps.append("turn_without_stop")
        pending = False
    texts = sum(1 for e in events if e[2])
    if row and row[2]:
        # The user removed this text; what is missing is no capture gap.
        gaps, pending = [], False
        completeness = "withdrawn"
    elif not texts:
        completeness = "unavailable"
    else:
        # A turn still running is not complete yet, though it is no gap.
        completeness = "partial" if gaps or pending else "complete"
    return {
        "provider": provider,
        "session_id": session,
        "completeness": completeness,
        "in_progress": pending,
        "gaps": gaps,
        "events": len(events),
        "ended": bool(row and row[1]),
        "transcript": row[0] if row else None,
        "last_seen": row[3] if row else None,
    }


def status(cwd: Path) -> dict:
    directory = capture_dir(git_common_dir(cwd))
    db = connect(directory, readonly=True)
    sessions = [
        session_status(db, provider, session)
        for provider, session in db.execute(
            "SELECT provider, session_id FROM session ORDER BY last_seen"
        ).fetchall()
    ]
    fragments = db.execute(
        "SELECT reason, count(*) FROM fragment GROUP BY reason"
    ).fetchall()
    spool_at = layout.spool_dir(directory)
    pending = sorted(p.name for p in spool_at.glob("spool-*.jsonl"))
    spool = spool_at / SPOOL
    db.close()
    return {
        "sessions": sessions,
        "fragments": dict(fragments),
        "uncollected_bytes": spool.stat().st_size if spool.exists() else 0,
        "pending_batches": pending,
        # A session end hook is advisory: completeness comes from paired turns.
        "capture_degraded": bool(fragments) or any(s["gaps"] for s in sessions),
    }


def show(cwd: Path, provider: str, session: str) -> dict:
    db = connect(capture_dir(git_common_dir(cwd)), readonly=True)
    rows = db.execute(
        "SELECT event_id, kind, turn, agent_id, text, redactions, truncated, detail,"
        " observed_at FROM event WHERE provider=? AND session_id=?"
        " ORDER BY observed_at, event_id",
        (provider, session),
    ).fetchall()
    result = session_status(db, provider, session)
    db.close()
    keys = ("event_id", "event", "turn", "agent_id", "text", "redactions", "truncated", "detail", "observed_at")  # fmt: skip
    cut = content_cutoff(CONTENT_DAYS)  # a body past its lifetime is gone first
    rows = [(*r[:4], None, *r[5:7], expired_detail(r[7]), r[8]) if r[4] and r[8] < cut else r for r in rows]  # fmt: skip
    result["records"] = [
        dict(zip(keys, row), reference=f"capture:{row[0]}") for row in rows
    ]
    return result


def withdraw(cwd: Path, provider: str, session: str, apply: bool) -> dict:
    if collect(cwd).get("busy"):
        raise CaptureError("CAPTURE_BUSY", "a collection is running; retry")
    dropped = apply and copies.require(git_common_dir(cwd).parent, CaptureError)
    db = connect(capture_dir(git_common_dir(cwd)), readonly=not apply)
    count = db.execute(
        "SELECT count(*) FROM event WHERE provider=? AND session_id=? AND text IS NOT NULL",
        (provider, session),
    ).fetchone()[0]
    if apply:
        db.execute("BEGIN IMMEDIATE")
        db.execute(
            "UPDATE event SET text=NULL WHERE provider=? AND session_id=?",
            (provider, session),
        )
        db.execute(
            "INSERT INTO session(provider, session_id, withdrawn_at) VALUES(?,?,?)"
            " ON CONFLICT DO UPDATE SET withdrawn_at=excluded.withdrawn_at",
            (provider, session, now()),
        )
        db.execute("COMMIT")
        db.execute("VACUUM")
    db.close()
    return {"provider": provider, "session_id": session, "texts": count, "applied": apply, "discarded_copies": dropped or []}  # fmt: skip


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    hook_parser = sub.add_parser("hook")
    hook_parser.add_argument("--provider", choices=PROVIDERS, required=True)
    sub.add_parser("collect").add_argument("--quiet", action="store_true")
    sub.add_parser("status")
    sub.add_parser("recover")
    for name in ("show", "withdraw"):
        command = sub.add_parser(name)
        command.add_argument("--provider", choices=PROVIDERS, required=True)
        command.add_argument("--session", required=True)
    sub.choices["withdraw"].add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    cwd = Path.cwd()
    if args.command == "hook":
        try:
            hook(args.provider, sys.stdin.buffer.read(MAX_INPUT + 1), cwd)
        except Exception as error:  # noqa: BLE001 - a hook must never fail its session
            code = getattr(error, "code", "CAPTURE_FAILED")
            print(f"session capture degraded: {code}: {error}", file=sys.stderr)
            if code != "CAPTURE_SPOOL_FULL":  # spool_full already left its marker
                with contextlib.suppress(Exception):
                    degraded_marker(args.provider, git_common_dir(cwd), code)
        if args.provider == "antigravity":
            print("{}")  # a valid empty result allows; a crash would fail open
        return 0
    code = 0
    try:
        if args.command == "collect":
            result = collect_recovering(cwd)
            if args.quiet:
                return 0
        elif args.command == "recover":
            directory = capture_dir(git_common_dir(cwd))
            code, result = purpose.cli_recover(directory, layout.sessions_name(directory), purpose.CAPTURE, "CAPTURE")  # fmt: skip
        elif args.command == "status":
            result = status(cwd)
        elif args.command == "show":
            result = show(cwd, args.provider, args.session)
        else:
            result = withdraw(cwd, args.provider, args.session, args.apply)
    except (CaptureError, sqlite3.Error, OSError, purpose.EntryError, state.StateError) as error:  # fmt: skip
        code = purpose.code_of(error, "CAPTURE", "CAPTURE_UNAVAILABLE")
        print(json.dumps({"error": code, "message": str(error)}), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
