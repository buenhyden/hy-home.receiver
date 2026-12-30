"""Pure helpers of the layout migrator: codes, digests, snapshots, safe file checks.

Nothing here writes a store; `scripts/harness/memory-migrate.py` is the owner tool.
"""

import hashlib
import json
import os
import secrets
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

try:
    from .capture_events import SURFACE_COLUMNS, surface_values
    from . import workspace_layout as layout
    from . import workspace_platform as platform
    from . import workspace_state as state
    from . import migration_copies as copies
except ImportError:  # loaded by path: the adapters sit beside this file
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from capture_events import SURFACE_COLUMNS, surface_values
    import workspace_layout as layout
    import workspace_platform as platform
    import workspace_state as state
    import migration_copies as copies

ANALYSIS_BACKUP = "analysis.schema1.backup.sqlite3"
PRE_PUBLICATION = ("SOURCE_CHANGED", "SPOOL_NOT_DRAINED", "CANDIDATE_CHANGED", "BACKUP_MISMATCH", "TARGET_COLLISION")  # fmt: skip
TARGET_COLLISION, SOURCE_CHANGED, SPOOL_NOT_DRAINED = (
    "TARGET_COLLISION",
    "SOURCE_CHANGED",
    "SPOOL_NOT_DRAINED",
)
PATH_ALIAS, NOT_VERIFIED, NOT_READY = "PATH_ALIAS", "NOT_VERIFIED", "NOT_READY"
CANDIDATE_CHANGED, BACKUP_MISMATCH, NOT_ABORTABLE = "CANDIDATE_CHANGED", "BACKUP_MISMATCH", "NOT_ABORTABLE"  # fmt: skip


class MigrationError(Exception):
    def __init__(self, code: str, detail: str = "") -> None:
        super().__init__(f"{code}: {detail}" if detail else code)
        self.code = code


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _digest(rows) -> str:
    return _sha("\n".join(sorted(repr(tuple(r)) for r in rows)).encode())


def _real_dir(path: Path) -> bool | None:
    """True a real directory, None absent; an alias raises."""
    try:
        path.lstat()
    except FileNotFoundError:
        return None
    if not os.path.isdir(path) or path.is_symlink():
        raise MigrationError(PATH_ALIAS, path.name)
    return True


def _real_file(path: Path) -> bool:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    if path.is_symlink() or not path.is_file() or info.st_nlink != 1 or not platform.owned(info):  # fmt: skip
        raise MigrationError(PATH_ALIAS, path.name)
    return True


def backup_entry(directory: Path) -> dict | None:
    """The older analysis backup, identity-checked like a source (digest, no content)."""
    path = directory / ANALYSIS_BACKUP
    return {"sha256": _sha(path.read_bytes())} if _real_file(path) else None


def leftovers(root: Path, *directories: Path) -> list[str]:
    """Every entry still in the legacy directories: reported, never removed blindly."""
    return sorted({str(p.relative_to(root)) for d in set(directories) if d.is_dir() for p in d.iterdir()})  # fmt: skip


def purge_superseded(root: Path, request: str) -> list[str]:
    """Remove every other request's outstanding copies; the ids removed."""
    others = [r for r in copies.outstanding(root) if r != request]
    for other in others:
        copies.discard(root, other)
    return others


def finish_links(new: layout.Layout) -> None:
    """A crash between link and unlink leaves the target at two links: finish it."""
    for file in (new.memory_db, new.sessions_db, new.analysis_db):
        try:
            info = (new.memory_dir / file).lstat()
        except FileNotFoundError:
            continue
        if info.st_nlink != 2 or file == layout.MEMORY_DB:
            continue
        for stray in new.memory_dir.glob(f".{file}.migrate-*"):
            held = stray.lstat()
            if (held.st_dev, held.st_ino) == (info.st_dev, info.st_ino):
                stray.unlink()


def _manifest(directory: Path) -> dict:
    try:
        return json.loads((directory / "manifest.json").read_text())
    except OSError, ValueError:
        raise MigrationError(NOT_READY, "no candidate") from None


def _save(directory: Path, manifest: dict) -> None:
    temp = directory / f".manifest-{secrets.token_hex(4)}"
    temp.write_text(json.dumps(manifest, indent=2, sort_keys=True))
    os.replace(temp, directory / "manifest.json")


def _normal(table: str, row: tuple, columns: list[str]) -> tuple:
    """A pending outbox request is rebound to the new generation: compare without it."""
    if table == "promotion_outbox":
        values = dict(zip(columns, row, strict=True))
        if values.get("state") == "pending" and values.get("request_json"):
            request = json.loads(values["request_json"])
            request.pop("generation", None)
            values["request_json"] = json.dumps(request, sort_keys=True)
        return tuple(values[c] for c in columns)
    return row


def snapshot(db: sqlite3.Connection) -> dict:
    """Per table: row count, key-set digest, normalized-content digest (no content)."""
    tables = [
        n
        for (n,) in db.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite\\_%' ESCAPE '\\' ORDER BY name"
        )
        if n != "meta"
    ]
    out = {}
    for table in tables:
        info = db.execute(f'PRAGMA table_info("{table}")').fetchall()  # nosec B608
        columns = [c[1] for c in info if c[1] not in SURFACE_COLUMNS]  # compared apart
        keys = [c[1] for c in sorted(info, key=lambda c: c[5]) if c[5]] or ["rowid"]
        rows = [
            _normal(table, r, columns)
            for r in db.execute(f'SELECT {",".join(columns)} FROM "{table}"')  # nosec B608
        ]
        key_rows = db.execute(f'SELECT {",".join(keys)} FROM "{table}"').fetchall()  # nosec B608
        out[table] = {
            "rows": len(rows),
            "keys": _digest(key_rows),
            "digest": _digest(rows),
        }
    return {"tables": out, "meta": dict(db.execute("SELECT key, value FROM meta"))}


def populate_surface(db: sqlite3.Connection) -> int:
    """Add the three provenance columns to a candidate's event table and fill them
    from each event's own detail; NULL where it does not say (never invented)."""
    for column in SURFACE_COLUMNS:
        db.execute(f"ALTER TABLE event ADD COLUMN {column} TEXT")  # nosec B608 - fixed names
    filled = 0
    for event_id, provider, detail in db.execute("SELECT event_id, provider, detail FROM event").fetchall():  # fmt: skip
        values = surface_values(provider, detail)
        if any(values):
            db.execute("UPDATE event SET provider_surface=?, provider_version=?, model_name=? WHERE event_id=?", (*values, event_id))  # fmt: skip
            filled += 1
    return filled


def surface_mismatches(db: sqlite3.Connection) -> int:
    """Events whose three columns differ from what their own detail says."""
    names = [c[1] for c in db.execute("PRAGMA table_info(event)")]
    if names[-3:] != list(SURFACE_COLUMNS):
        return -1
    rows = db.execute("SELECT provider, detail, provider_surface, provider_version, model_name FROM event")  # fmt: skip
    return sum(surface_values(r[0], r[1]) != tuple(r[2:]) for r in rows)


def unmapped(store: dict) -> dict:
    """Core fields the contract names that have no physical column (never invented)."""
    result = {}
    for table, fields in store["logical_tables"].items():
        mapped = set(store["mapping"].get(table, {}).get("fields", {}))
        result[table] = [f for f in fields if f not in mapped]
    return result


def _frozen(path: Path) -> dict | None:
    """A JSONL file frozen at its last complete record."""
    if not _real_file(path):
        return None
    data = path.read_bytes()
    cut = data.rfind(b"\n") + 1
    return {
        "bytes": cut,
        "partial_tail_bytes": len(data) - cut,
        "lines": data[:cut].count(b"\n"),
        "sha256": _sha(data[:cut]),
    }


def _pending_spool(old: layout.Layout) -> list[str]:
    names = [
        "spool.jsonl",
        *(p.name for p in sorted(old.spool_dir.glob("spool-*.jsonl"))),
    ]
    return [n for n in names if (old.spool_dir / n).is_file() and (old.spool_dir / n).stat().st_size]  # fmt: skip


def _sync_dir(path: Path) -> None:
    """Flush a directory entry change through the platform adapter (not os.open)."""
    handle = platform.open_dir(str(path))
    try:
        platform.sync_dir(handle)
    finally:
        platform.close(handle)


def _sync(path: Path) -> None:
    """fsync a file so a rename or link that follows is durable."""
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _token(generation: int, purpose_name: str, expires: float, **binding) -> dict:
    return {
        "generation": generation,
        "purpose": purpose_name,
        "allowlist": ["verify-write"],
        "expires_at": expires,
        "fingerprint": _sha(secrets.token_bytes(16))[
            :12
        ],  # the raw token is never stored
        **binding,  # workspace_id, candidate_digest, owner
    }


def _need(condition: bool, what: str) -> None:
    if not condition:
        raise MigrationError("VERIFY_CHECK_FAILED", what)


def _refused(call, *codes) -> bool:
    try:
        call()
    except state.StateError as error:
        return error.code in codes
    return False


def _exercise(db: sqlite3.Connection, name: str, run: str, generation: int) -> None:
    """Write, read, review and remove keys that only this verification run owns."""
    now = datetime.now(UTC).isoformat()
    db.execute("BEGIN IMMEDIATE")
    if name == "memory":
        db.execute("INSERT INTO memory VALUES(?, 'short-term', NULL, 1)", (run,))
        db.execute("INSERT INTO revision VALUES(?, 1, '{}', 2, ?)", (run, run))
        _need(
            db.execute(
                "SELECT revision FROM memory WHERE memory_id=?", (run,)
            ).fetchone()
            == (1,),
            "memory read",
        )
        db.execute("DELETE FROM revision WHERE memory_id=?", (run,))
        db.execute("DELETE FROM memory WHERE memory_id=?", (run,))
    elif name == "sessions":
        db.execute(
            "INSERT INTO session(provider, session_id, first_seen) VALUES('claude', ?, ?)",
            (run, now),
        )
        db.execute("INSERT INTO event(event_id, provider, session_id, kind, turn, agent_id, text, redactions, truncated, detail, observed_at, batch, line_offset) VALUES(?, 'claude', ?, 'UserPromptSubmit', NULL, NULL, NULL, 0, 0, NULL, ?, ?, 0)", (run, run, now, run))  # fmt: skip
        _need(
            db.execute(
                "SELECT count(*) FROM event WHERE session_id=?", (run,)
            ).fetchone()
            == (1,),
            "event read",
        )
        db.execute("DELETE FROM event WHERE session_id=?", (run,))
        db.execute("DELETE FROM session WHERE session_id=?", (run,))
    else:
        db.execute("INSERT INTO candidate VALUES(?, 'verify', -1, 'p', '[]', 1, 'c', 'x', 'r', 'a', 1, 'pending', NULL, NULL, ?, ?, 1)", (run, now, now))  # fmt: skip
        db.execute("INSERT INTO promotion_outbox VALUES(?, 1, ?, ?, ?, 'pending', NULL, NULL, ?, ?)", (run, run, json.dumps({"generation": generation}), run, now, now))  # fmt: skip
        db.execute("UPDATE candidate SET decision='rejected', decided_at=?, revision=2 WHERE candidate_id=?", (now, run))  # fmt: skip
        _need(db.execute("SELECT decision FROM candidate WHERE candidate_id=?", (run,)).fetchone() == ("rejected",), "review read")  # fmt: skip
        db.execute("DELETE FROM promotion_outbox WHERE candidate_id=?", (run,))
        db.execute("DELETE FROM candidate WHERE candidate_id=?", (run,))
    db.execute("COMMIT")


if __name__ == "__main__":
    print("migration_support: import helper; no command")
