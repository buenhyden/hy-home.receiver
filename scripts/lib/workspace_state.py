"""Workspace state gate for the shared stores.

`.workspace-memory/identity.json` carries workspace_id, generation and one of
five lowercase states. When it is absent, the current
layout continues (legacy, allowed, reported as such). When present, a normal
writer needs state `active` and a matching workspace_id and generation.
Maintenance drain and fenced recovery are for a named owner path, and a
`verify_only` write needs a token bound to generation, purpose, allowlist and
expiry. A declaration here is a file's claim, not proof of consent.
"""

import contextlib
import contextvars
import json
import os
import sqlite3
import time
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

STATES = ("uninitialized", "maintenance", "fenced", "verify_only", "active")
TRANSITIONS = frozenset(
    {
        ("uninitialized", "maintenance"),
        ("maintenance", "fenced"),
        ("fenced", "verify_only"),
        ("verify_only", "active"),
        ("active", "maintenance"),
        ("verify_only", "fenced"),
        ("fenced", "maintenance"),
    }
)
IDENTITY = Path(".workspace-memory") / "identity.json"
LEGACY_STORES = (
    Path(".workspace-memory") / "memory.sqlite3",
    Path(".workspace-capture") / "capture.sqlite3",
    Path(".workspace-capture") / "analysis.sqlite3",
)
# Other files a legacy workspace may hold before any store exists.
LEGACY_SPOOL = (
    ".workspace-capture",
    "spool.jsonl",
    "spool-*.jsonl",
    "run-events.jsonl",
)
MIGRATED_STORES = ("memory.sqlite3", "sessions.sqlite3", "analysis.sqlite3")
MAX_BYTES = 64 * 1024
STATE_DISALLOWED = "STATE_DISALLOWED"
WRITE_FENCED = "WRITE_FENCED"
VERIFY_TOKEN_INVALID = "VERIFY_TOKEN_INVALID"
STALE_GENERATION = "STALE_GENERATION"
IDENTITY_MISSING = "IDENTITY_MISSING"

_ADMISSION: contextvars.ContextVar[dict | None] = contextvars.ContextVar(
    "workspace_state_admission", default=None
)


class StateError(Exception):
    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def legacy_present(root: Path) -> bool:
    """A legacy store, spool batch or run-events log exists (store or not)."""
    root = Path(root)
    if any(os.path.lexists(root / name) for name in LEGACY_STORES):
        return True
    base = root / LEGACY_SPOOL[0]
    try:
        return any(next(base.glob(p), None) for p in LEGACY_SPOOL[1:])
    except OSError:
        return False


def identity_lost(root: Path) -> bool:
    """No identity, yet a store of the new layout carries a migration's meta.

    That is a deleted identity.json, not a legacy workspace: nothing may fall back."""
    root = Path(root)
    for name in MIGRATED_STORES:
        path = root / ".workspace-memory" / name
        if not os.path.lexists(path):
            continue
        # Read the header before SQLite touches the file: a WAL-mode or
        # non-SQLite file is never opened here, so no sidecar is created.
        try:
            with open(path, "rb") as handle:
                head = handle.read(100)
        except OSError:
            continue
        if len(head) < 100 or not head.startswith(b"SQLite format 3\x00"):
            continue
        if head[18] == 2 or head[19] == 2:
            return True  # unidentified WAL store where identity should exist
        try:
            with contextlib.closing(
                sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=1)
            ) as db:
                if db.execute(
                    "SELECT 1 FROM meta WHERE key IN ('generation','migration_id')"
                ).fetchone():
                    return True
        except sqlite3.Error:
            continue
    return False


def transition(old: str, new: str) -> str:
    if (old, new) not in TRANSITIONS:
        raise StateError(STATE_DISALLOWED)
    return new


def read_identity(root: Path) -> dict | None:
    """The published identity, or None while it is absent (legacy layout)."""
    try:
        fd = os.open(root / IDENTITY, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    except FileNotFoundError, NotADirectoryError:
        return None
    except OSError:
        raise StateError(STATE_DISALLOWED) from None
    try:
        with os.fdopen(fd, "rb") as handle:
            data = json.loads(handle.read(MAX_BYTES + 1)[:MAX_BYTES])
    except OSError, ValueError:
        raise StateError(STATE_DISALLOWED) from None
    if (
        not isinstance(data, dict)
        or data.get("state") not in STATES
        or not isinstance(data.get("workspace_id"), str)
        or type(data.get("generation")) is not int
    ):
        raise StateError(STATE_DISALLOWED)
    return data


@contextlib.contextmanager
def admission(*, owner: str | None = None, token: dict | None = None, operation=None):
    """Name an owner path (drain, recovery) or carry a verify_only token."""
    handle = _ADMISSION.set({"owner": owner, "token": token, "operation": operation})
    try:
        yield
    finally:
        _ADMISSION.reset(handle)


def _token_valid(token, identity: dict, purpose, operation, now: float) -> bool:
    return (
        isinstance(token, dict)
        and token.get("generation") == identity["generation"]
        and token.get("workspace_id") == identity["workspace_id"]
        and isinstance(token.get("candidate_digest"), str)
        and bool(token["candidate_digest"])
        and isinstance(token.get("owner"), str)
        and bool(token["owner"].strip())
        and token.get("purpose") == purpose
        and isinstance(token.get("allowlist"), list)
        and operation in token["allowlist"]
        and isinstance(token.get("expires_at"), (int, float))
        and token["expires_at"] > now
    )


def write_gate(
    root: Path,
    *,
    workspace_id: str | None = None,
    generation: int | None = None,
    purpose: str | None = None,
    now: float | None = None,
    was_legacy: bool = False,
    store_generation: object = None,
) -> dict:
    """Allow or refuse a write; `generation` is the one the writer was admitted under.

    `was_legacy` marks a writer admitted before any identity existed: once one
    is published it is stale. A store bound to another generation is refused.
    """
    identity = read_identity(root)
    if identity is None:
        if identity_lost(root):
            raise StateError(IDENTITY_MISSING)
        if not legacy_present(root):  # nothing yet, nothing initialized it
            raise StateError(STATE_DISALLOWED)
        return {"mode": "legacy", "generation": None}
    if was_legacy or (
        store_generation is not None
        and str(store_generation) != str(identity["generation"])
    ):
        raise StateError(STALE_GENERATION)
    admitted = _ADMISSION.get() or {}
    if (workspace_id is not None and identity["workspace_id"] != workspace_id) or (
        generation is not None and identity["generation"] != generation
    ):
        raise StateError(STATE_DISALLOWED)
    state = identity["state"]
    owner = bool(admitted.get("owner"))
    if state == "verify_only":
        if admitted.get("token") is None:
            raise StateError(STATE_DISALLOWED)
        if not _token_valid(
            admitted["token"],
            identity,
            purpose,
            admitted.get("operation"),
            time.time() if now is None else now,
        ):
            raise StateError(VERIFY_TOKEN_INVALID)
    elif state == "fenced":
        if not owner:
            raise StateError(WRITE_FENCED)
    elif state in ("maintenance", "uninitialized"):
        if not owner:
            raise StateError(STATE_DISALLOWED)
    return {
        "mode": state,
        "generation": identity["generation"],
        "workspace_id": identity["workspace_id"],
    }


def stamp(record: dict, root: Path) -> dict:
    """Tag a spool or event record with the generation it is produced under.

    No identity published (legacy) or an unreadable one leaves it untagged; a
    collector that finds an identity then treats the untagged line as legacy.
    """
    with contextlib.suppress(StateError):
        identity = read_identity(root)
        if identity is not None:
            record["generation"] = identity["generation"]
    return record


def describe(root: Path) -> str:
    """`legacy` while stores predate identity, `uninitialized` while there is
    neither, else the declared state."""
    identity = read_identity(root)
    if identity is None:
        if identity_lost(root):
            return "identity_missing"
        return "legacy" if legacy_present(root) else "uninitialized"
    return identity["state"]


if __name__ == "__main__":
    print("workspace_state: import helper; no command")
