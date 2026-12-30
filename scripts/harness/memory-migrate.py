#!/usr/bin/env python3
"""Owner tool: move the shared stores from the legacy layout to the current layout.

  plan        read-only inventory of the sources and a target collision check
  candidate   build candidates under the contract's temporary root, <request-id>/migration/ (SQLite
              backup from identity-checked read-only sources; JSONL frozen at
              its last complete record)
  verify      compare candidate and source per meaning; any unexpected
              difference fails and the candidate is never installed
  install     maintenance -> fenced, stores into the new paths, identity
              published with the new generation in `fenced`
  verify-only fenced -> verify_only; bounded tokens; checks with isolated keys
  activate    store/identity agreement, tokens revoked, state active, then the
              migration's own candidate copies are removed
  status      content-free state of this migration

The old stores are read, never written, with one exception that the layout forces:
`memory.sqlite3` has the same path in both layouts, so its candidate replaces
it, after the old file is kept under `backups/` until activation. Refusals are
content-free codes and leave the refused source untouched.
"""

from typing import Any
import argparse
import contextlib
import json
import os
import re
import secrets
import shutil
import sqlite3
import sys
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts" / "lib"))
import store_purpose as purpose
import workspace_layout as layout
import workspace_state as state
from migration_support import (
    BACKUP_MISMATCH,
    CANDIDATE_CHANGED,
    NOT_ABORTABLE,
    NOT_READY,
    NOT_VERIFIED,
    SOURCE_CHANGED,
    SPOOL_NOT_DRAINED,
    PRE_PUBLICATION,
    ANALYSIS_BACKUP,
    TARGET_COLLISION,
    MigrationError,
    backup_entry,
    copies,
    finish_links as _finish_links,
    _manifest,
    _save,
    leftovers,
    purge_superseded,
    _exercise,
    _frozen,
    _need,
    _pending_spool,
    _real_dir,
    _real_file,
    _refused,
    _sha,
    _sync,
    _sync_dir,
    _token,
    populate_surface,
    snapshot,
    surface_mismatches,
    unmapped,
)

CONTRACT = json.loads((REPO / ".agents/config/shared-memory-contract.json").read_text())
VERSION = CONTRACT["contract_version"]
REQUEST = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}\Z")
TOKEN_SECONDS = 300
ADDED_META = {"workspace_id", "generation", "contract_version", "storage_revision", "migration_id", "purpose", "root"}  # fmt: skip
# name, contract, source layout attributes, target database name
STORES = (
    ("memory", purpose.MEMORY, "memory_dir", "memory_db"),
    ("sessions", purpose.CAPTURE, "sessions_dir", "sessions_db"),
    ("analysis", purpose.ANALYSIS, "analysis_dir", "analysis_db"),
)


def _read_store(root: Path, directory: Path, name: str, contract):
    """(file digest, snapshot, schema) of a confirmed source, read-only."""
    purpose.identify(directory, name, contract, str(root))
    with contextlib.closing(
        purpose.open_read(directory, name, contract, str(root), timeout=5)
    ) as db:
        return _sha((directory / name).read_bytes()), snapshot(db)


def plan(root: Path, request: str | None = None) -> dict:
    old, new = layout.legacy_layout(root), layout.new_layout(root)
    report = {
        "root": "W",
        "sources": {},
        "targets": {},
        "refusals": [],
        "unmapped": {},
        "run_events": None,
    }
    entry: dict[str, Any]
    for name, contract, dir_attr, db_attr in STORES:
        entry = report["sources"][name] = {"purpose": contract.purpose}
        directory, file = getattr(old, dir_attr), getattr(old, db_attr)
        try:
            if _real_dir(directory) is None or not _real_file(directory / file):
                entry["present"] = False
                continue
            digest, snap = _read_store(root, directory, file, contract)
            backup = backup_entry(directory) if name == "analysis" else None
        except (
            MigrationError,
            purpose.EntryError,
            state.StateError,
            OSError,
            sqlite3.Error,
        ) as error:
            entry["present"] = True
            entry["refused"] = getattr(error, "code", "SOURCE_UNREADABLE")
            report["refusals"].append({"store": name, "code": entry["refused"]})
            continue
        entry |= {"present": True, "sha256": digest, "schema": snap["meta"].get(contract.schema_key), "tables": snap["tables"]} | ({"backup": backup} if backup else {})  # fmt: skip
    for store in CONTRACT["stores"]:
        report["unmapped"][store["purpose"]] = unmapped(store)
    try:
        report["run_events"] = _frozen(old.run_events)
    except MigrationError as error:
        report["refusals"].append({"store": "run_events", "code": error.code})
    try:
        report["pending_spool"] = (
            _pending_spool(old) if _real_dir(old.spool_dir) else []
        )
    except MigrationError as error:
        report["pending_spool"] = []
        report["refusals"].append({"store": "spool", "code": error.code})
    marker = _marker_of(root)
    for name, contract, _, db_attr in STORES:
        target, file = new.memory_dir, getattr(new, db_attr)
        owner = _target_owner(root, target, file, contract, request, marker)
        report["targets"][name] = owner
        if owner == "foreign":
            report["refusals"].append({"store": name, "code": TARGET_COLLISION})
    if state.read_identity(root) is not None and not (marker and marker["request_id"] == request):  # fmt: skip
        report["refusals"].append({"store": "identity", "code": TARGET_COLLISION})
    return report


def _marker_of(root: Path) -> dict | None:
    path = root / layout.MEMORY_DIR / "locks" / "migration.json"
    try:
        marker = json.loads(path.read_text())
        identity = state.read_identity(root)
    except OSError, ValueError, state.StateError:
        return None
    # Once active the migration is over: a marker left by a crash blocks nobody.
    return None if identity and identity["state"] == "active" else marker


def _target_owner(root, directory: Path, file: str, contract, request, marker) -> str:
    """absent | source (memory's own path) | own (this migration's marker) | foreign."""
    if not os.path.lexists(directory / file):
        return "absent"
    try:
        _real_file(directory / file)
        with contextlib.closing(
            purpose.open_read(directory, file, contract, str(root), timeout=5)
        ) as db:
            meta = dict(db.execute("SELECT key, value FROM meta"))
    except MigrationError, purpose.EntryError, OSError, sqlite3.Error:
        return "foreign"
    if request and meta.get("migration_id") == request and marker and marker["request_id"] == request:  # fmt: skip
        return "own"
    return (
        "source"
        if file == layout.MEMORY_DB and "migration_id" not in meta
        else "foreign"
    )


def _root_of(request: str, root: Path) -> Path:
    if not REQUEST.fullmatch(request):
        raise MigrationError("REQUEST_ID_INVALID")
    return root / CONTRACT["temporary_root"] / request / "migration"


def candidate(root: Path, request: str) -> dict:
    report = plan(root, None)
    if report["refusals"]:
        raise MigrationError(
            report["refusals"][0]["code"], report["refusals"][0]["store"]
        )
    directory = _root_of(request, root)
    if others := [r for r in copies.outstanding(root) if r != request]:
        raise MigrationError("CANDIDATE_PENDING", ", ".join(others))
    if (directory / "manifest.json").exists() and _manifest(directory)["phase"] not in ("candidate", "verified"):  # fmt: skip
        raise MigrationError(NOT_READY, "migration is past its candidate")
    shutil.rmtree(directory, ignore_errors=True)  # only this request's own copies
    directory.mkdir(parents=True, mode=0o700)
    old, memory_meta = layout.legacy_layout(root), {}
    manifest = {
        "request_id": request,
        "contract_version": VERSION,
        "old_generation": 0,
        "new_generation": 1,
        "started_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "phase": "candidate",
        "sources": {},
        "unmapped": report["unmapped"],
    }
    built = {}
    for name, contract, dir_attr, db_attr in STORES:
        source = report["sources"][name]
        if not source["present"]:
            continue
        src_dir, file = getattr(old, dir_attr), getattr(old, db_attr)
        with contextlib.closing(
            purpose.open_read(src_dir, file, contract, str(root), timeout=5)
        ) as src:
            target = directory / getattr(layout.new_layout(root), db_attr)
            with contextlib.closing(sqlite3.connect(target)) as dst:
                src.backup(dst)
        built[name] = (contract, target)
        manifest["sources"][name] = {"sha256": source["sha256"], "tables": source["tables"], "file": target.name} | ({"backup_sha256": source["backup"]["sha256"]} if source.get("backup") else {})  # fmt: skip
    memory = built.get("memory")
    if memory:
        with contextlib.closing(sqlite3.connect(memory[1])) as db:
            memory_meta = dict(db.execute("SELECT key, value FROM meta"))
    manifest["workspace_id"] = memory_meta.get("workspace_id") or str(uuid.uuid4())
    for name, (contract, target) in built.items():
        _bind(target, contract, root, manifest, request)
        manifest["sources"][name]["candidate_sha256"] = _sha(target.read_bytes())
    frozen = report["run_events"]
    if frozen:
        out = directory / "run-events.jsonl"
        out.write_bytes(old.run_events.read_bytes()[: frozen["bytes"]])
        manifest["run_events"] = frozen
    _save(directory, manifest)
    return {"request_id": request, "candidates": sorted(built), "run_events": frozen, "unmapped": manifest["unmapped"]}  # fmt: skip


def _bind(path: Path, contract, root: Path, manifest: dict, request: str) -> None:
    """Bind a candidate's meta to the new generation; pending outbox to it too."""
    with contextlib.closing(sqlite3.connect(path, isolation_level=None)) as db:
        db.execute("BEGIN IMMEDIATE")
        contract.stamp(db, str(root))
        schema = db.execute(
            "SELECT value FROM meta WHERE key=?", (contract.schema_key,)
        ).fetchone()
        rows = [
            ("workspace_id", manifest["workspace_id"]),
            ("generation", str(manifest["new_generation"])),
            ("contract_version", manifest["contract_version"]),
            ("storage_revision", schema[0] if schema else "0"),
            ("migration_id", request),
        ]
        if contract is purpose.MEMORY:  # the store's own workspace_id stays
            rows = [r for r in rows if r[0] != "workspace_id"]
        db.executemany("INSERT OR REPLACE INTO meta VALUES(?, ?)", rows)
        if contract is purpose.CAPTURE:
            populate_surface(db)
        if contract is purpose.ANALYSIS:
            for cid, body in db.execute("SELECT candidate_id, request_json FROM promotion_outbox WHERE state='pending' AND request_json IS NOT NULL").fetchall():  # fmt: skip
                request_body = json.loads(body)
                request_body["generation"] = manifest["new_generation"]
                db.execute("UPDATE promotion_outbox SET request_json=? WHERE candidate_id=?", (json.dumps(request_body), cid))  # fmt: skip
        db.execute("COMMIT")
        if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise MigrationError("CANDIDATE_CORRUPT", path.name)


def verify(root: Path, request: str) -> dict:
    directory = _root_of(request, root)
    manifest = _manifest(directory)
    old = layout.legacy_layout(root)
    problems = []
    for name, contract, dir_attr, db_attr in STORES:
        entry = manifest["sources"].get(name)
        if entry is None:
            continue
        digest, source = _read_store(
            root, getattr(old, dir_attr), getattr(old, db_attr), contract
        )
        if digest != entry["sha256"]:
            problems.append({"store": name, "difference": SOURCE_CHANGED})
            continue
        path = directory / entry["file"]
        if _sha(path.read_bytes()) != entry["candidate_sha256"]:
            problems.append({"store": name, "difference": "CANDIDATE_MODIFIED"})
        with contextlib.closing(
            sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        ) as db:
            cand = snapshot(db)
            if name == "sessions" and surface_mismatches(db) != 0:
                problems.append({"store": name, "table": "event", "difference": "surface columns"})  # fmt: skip
        if cand["tables"] != source["tables"]:
            for table in sorted(set(cand["tables"]) | set(source["tables"])):
                if cand["tables"].get(table) != source["tables"].get(table):
                    problems.append(
                        {
                            "store": name,
                            "table": table,
                            "difference": "rows/keys/digest",
                        }
                    )
        for key in sorted(set(cand["meta"]) | set(source["meta"])):
            if (
                cand["meta"].get(key) != source["meta"].get(key)
                and key not in ADDED_META
            ):
                problems.append(
                    {"store": name, "meta": key, "difference": "unexpected"}
                )
        if cand["meta"].get("generation") != str(manifest["new_generation"]) or cand["meta"].get("workspace_id") != manifest["workspace_id"]:  # fmt: skip
            problems.append({"store": name, "difference": "binding"})
        if cand["meta"].get("purpose") != contract.purpose:
            problems.append({"store": name, "difference": "purpose"})
    frozen = manifest.get("run_events")
    if (
        frozen
        and _sha((directory / "run-events.jsonl").read_bytes()) != frozen["sha256"]
    ):
        problems.append({"store": "run_events", "difference": "digest"})
    if problems:
        raise MigrationError("VERIFY_FAILED", json.dumps(problems))
    manifest["phase"] = "verified"
    _save(directory, manifest)
    return {"verified": True, "stores": sorted(manifest["sources"])}


def _publish(root: Path, workspace_id: str, generation: int, new_state: str) -> None:
    """The owner writes identity.json atomically; the transition must be legal."""
    old = state.read_identity(root)
    if old is not None:
        state.transition(old["state"], new_state)
    memory = root / layout.MEMORY_DIR
    memory.mkdir(mode=0o700, exist_ok=True)
    body = {
        "workspace_id": workspace_id,
        "generation": generation,
        "contract_version": VERSION,
        "state": new_state,
        "started_at": (old or {}).get("started_at") or datetime.now(UTC).isoformat(timespec="seconds"),
    }  # fmt: skip
    temp = memory / f".identity-{secrets.token_hex(4)}"
    fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as handle:
        handle.write(json.dumps(body))
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temp, memory / "identity.json")


def _ensure_backup(
    new: layout.Layout, root: Path, manifest: dict, request: str
) -> None:
    """Keep the live memory store as `backups/memory.pre-<request>` (private, verified)."""
    final = new.memory_dir / "backups" / f"memory.pre-{request}.sqlite3"
    tables = manifest["sources"]["memory"]["tables"]
    if os.path.lexists(final):  # reused only when it is this migration's source
        try:
            with contextlib.closing(
                sqlite3.connect(f"file:{final}?mode=ro", uri=True)
            ) as db:
                same = snapshot(db)["tables"] == tables
        except sqlite3.Error:
            same = False
        if not same or final.stat().st_mode & 0o077:
            raise MigrationError(BACKUP_MISMATCH, final.name)
        return
    final.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    temp = final.parent / f".{final.name}.{secrets.token_hex(4)}"
    os.close(os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600))
    try:
        with contextlib.closing(purpose.open_read(new.memory_dir, layout.MEMORY_DB, purpose.MEMORY, str(root), timeout=5)) as src:  # fmt: skip
            with contextlib.closing(sqlite3.connect(temp)) as dst:
                src.backup(dst)
        with contextlib.closing(sqlite3.connect(temp)) as db:
            if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok" or snapshot(db)["tables"] != tables:  # fmt: skip
                raise MigrationError(
                    BACKUP_MISMATCH, "backup does not equal its source"
                )
        _sync(temp)
        os.replace(temp, final)
        _sync_dir(final.parent)
    finally:
        temp.unlink(missing_ok=True)


def _place(
    new: layout.Layout,
    root: Path,
    name: str,
    contract,
    file: str,
    source: Path,
    request: str,
) -> str:
    """Install one candidate durably; only memory's own path is replaced."""
    target = new.memory_dir / file
    temp = new.memory_dir / f".{file}.migrate-{secrets.token_hex(4)}"
    shutil.copyfile(source, temp)
    try:
        os.chmod(temp, 0o600)
        _sync(temp)
        if name == "memory":
            os.replace(temp, target)
        else:
            os.link(temp, target)
        _sync_dir(new.memory_dir)
    except FileExistsError:
        raise MigrationError(TARGET_COLLISION, name) from None
    finally:
        with contextlib.suppress(FileNotFoundError):
            temp.unlink()
    return "installed"


def install(root: Path, request: str) -> dict:
    """A refusal before publication returns the workspace to its pre-candidate state."""
    try:
        return _install(root, request)
    except MigrationError as error:
        if error.code in PRE_PUBLICATION and state.read_identity(root) is None and _marker_of(root) is None:  # fmt: skip
            copies.discard(root, request)
        raise


def _install(root: Path, request: str) -> dict:
    directory = _root_of(request, root)
    manifest = _manifest(directory)
    if manifest["phase"] not in ("verified", "installing", "installed"):
        raise MigrationError(NOT_VERIFIED, manifest["phase"])
    old, new = layout.legacy_layout(root), layout.new_layout(root)
    marker, identity = _marker_of(root), state.read_identity(root)
    if (marker and marker["request_id"] != request) or (identity and not marker):
        raise MigrationError(TARGET_COLLISION, "another migration owns the target")
    if identity and (identity["workspace_id"] != manifest["workspace_id"] or identity["state"] not in ("maintenance", "fenced")):  # fmt: skip
        raise MigrationError(TARGET_COLLISION, "identity belongs elsewhere")
    if marker:
        _finish_links(new)
    wanted = [(n, c, d, a) for n, c, d, a in STORES if n in manifest["sources"]]
    frozen = manifest.get("run_events")
    own = {}
    for (
        name,
        contract,
        _,
        db_attr,
    ) in wanted:  # every target is judged before any is written
        own[name] = _target_owner(root, new.memory_dir, getattr(new, db_attr), contract, request, marker or {"request_id": request})  # fmt: skip
        if own[name] == "foreign":
            raise MigrationError(TARGET_COLLISION, name)
    run_events_own = os.path.lexists(new.run_events) and bool(frozen) and _sha(new.run_events.read_bytes()) == frozen["sha256"]  # fmt: skip
    if os.path.lexists(new.run_events) and not run_events_own:
        raise MigrationError(TARGET_COLLISION, "runtime/run-events.jsonl")
    if not identity or identity["state"] == "maintenance":

        def checks() -> None:
            """Every check that can refuse; repeated after `maintenance` is published."""
            if _pending_spool(old):
                raise MigrationError(SPOOL_NOT_DRAINED, "drain with session-capture collect before install, or abort once maintenance is published")  # fmt: skip
            for name, contract, dir_attr, db_attr in wanted:
                entry = manifest["sources"][name]
                if own[name] != "own":
                    digest, _ = _read_store(root, getattr(old, dir_attr), getattr(old, db_attr), contract)  # fmt: skip
                    if digest != entry["sha256"]:
                        raise MigrationError(SOURCE_CHANGED, name)
                    if _sha((directory / entry["file"]).read_bytes()) != entry["candidate_sha256"]:  # fmt: skip
                        raise MigrationError(CANDIDATE_CHANGED, name)
            if frozen and not run_events_own and _sha((directory / "run-events.jsonl").read_bytes()) != frozen["sha256"]:  # fmt: skip
                raise MigrationError(CANDIDATE_CHANGED, "run_events")
            if "memory" in own and own["memory"] != "own":
                _ensure_backup(new, root, manifest, request)

        checks()
        for sub in ("", *layout.SUBDIRS):
            path = new.memory_dir / sub
            _real_dir(path) if path.exists() else path.mkdir(parents=True, mode=0o700)
        if "memory" in own and own["memory"] != "own":
            _ensure_backup(new, root, manifest, request)
        manifest["phase"] = "installing"
        _save(directory, manifest)
        marker_file = new.memory_dir / "locks" / "migration.json"
        marker_file.write_text(json.dumps({"request_id": request, "new_generation": manifest["new_generation"]}))  # fmt: skip
        if identity is None:
            _publish(root, manifest["workspace_id"], manifest["old_generation"], "maintenance")  # fmt: skip
        checks()  # a write in the window before publication is refused here, abortable
        for name, contract, _, db_attr in wanted:
            if own[name] != "own":
                _place(new, root, name, contract, getattr(new, db_attr), directory / manifest["sources"][name]["file"], request)  # fmt: skip
        if frozen and not run_events_own:
            shutil.copyfile(directory / "run-events.jsonl", new.run_events)
            _sync(new.run_events)
        _agree(root, manifest, wanted, new)
        _publish(root, manifest["workspace_id"], manifest["new_generation"], "fenced")
    manifest["phase"] = "installed"
    _save(directory, manifest)
    return {"state": state.read_identity(root)["state"], "generation": manifest["new_generation"], "stores": [n for n, *_ in wanted]}  # fmt: skip  # ty: ignore[not-subscriptable]


def abort(root: Path, request: str) -> dict:
    """Return to the exact pre-migration state; never after `active`."""
    directory = _root_of(request, root)
    marker, identity = _marker_of(root), state.read_identity(root)
    if identity and identity["state"] == "active":
        raise MigrationError(NOT_ABORTABLE, "the migration is active")
    if (marker and marker["request_id"] != request) or (identity and not marker):
        raise MigrationError(TARGET_COLLISION, "not this migration's state")
    new, restored = layout.new_layout(root), []
    if marker:
        _finish_links(new)  # a crash-left second link is this migration's own
    if identity:
        manifest = _manifest(directory)
        frozen = manifest.get("run_events")
        for name, contract, _, db_attr in STORES:
            file = getattr(new, db_attr)
            if name not in manifest["sources"] or _target_owner(root, new.memory_dir, file, contract, request, marker) != "own":  # fmt: skip
                continue
            target = new.memory_dir / file
            if name == "memory":  # the verified backup becomes the live store again
                backup = new.memory_dir / "backups" / f"memory.pre-{request}.sqlite3"
                with contextlib.closing(sqlite3.connect(f"file:{backup}?mode=ro", uri=True)) as db:  # fmt: skip
                    if snapshot(db)["tables"] != manifest["sources"]["memory"]["tables"]:  # fmt: skip
                        raise MigrationError(BACKUP_MISMATCH, "cannot restore")
                temp = new.memory_dir / f".{file}.abort-{secrets.token_hex(4)}"
                shutil.copyfile(backup, temp)
                os.chmod(temp, 0o600)
                _sync(temp)
                os.replace(temp, target)
            else:
                target.unlink()
            restored.append(name)
        if frozen and new.run_events.exists() and _sha(new.run_events.read_bytes()) == frozen["sha256"]:  # fmt: skip
            new.run_events.unlink()
        (new.memory_dir / "identity.json").unlink()
        _sync_dir(new.memory_dir)
    (new.memory_dir / "backups" / f"memory.pre-{request}.sqlite3").unlink(
        missing_ok=True
    )
    (new.memory_dir / "locks" / "migration.json").unlink(missing_ok=True)
    for sub in (
        "spool/capture",
        "spool",
        "runtime",
        "backups",
        "logs",
        "locks",
        "tmp",
    ):  # only the ones this migration made, only when empty
        with contextlib.suppress(OSError):
            (new.memory_dir / sub).rmdir()
    shutil.rmtree(directory, ignore_errors=True)
    with contextlib.suppress(OSError):
        directory.parent.rmdir()
    return {"aborted": True, "restored": restored}


def init(root: Path, check: bool = False) -> dict:
    """A fresh project: identity.json only (state active, generation 1), no store.

    An existing active identity with no store is a no-op success; any store, any
    legacy file or any other identity refuses. `check` decides without writing."""
    old, new = layout.legacy_layout(root), layout.new_layout(root)
    for path in (old.memory_dir / old.memory_db, old.sessions_dir / old.sessions_db, old.analysis_dir / old.analysis_db, new.memory_dir / new.sessions_db, new.memory_dir / new.analysis_db):  # fmt: skip
        if os.path.lexists(path):
            raise MigrationError(TARGET_COLLISION, path.name)
    if state.legacy_present(root):  # spool batches and run-events are legacy too
        raise MigrationError(TARGET_COLLISION, "legacy files")
    identity = state.read_identity(root)
    if identity is not None:
        if identity["state"] != "active":
            raise MigrationError(TARGET_COLLISION, "identity is not active")
        return {"state": "active", "generation": identity["generation"], "workspace_id": identity["workspace_id"], "created": False}  # fmt: skip
    if state.identity_lost(root):
        raise MigrationError(state.IDENTITY_MISSING, "a migrated store has no identity")
    if check:
        return {"state": "active", "generation": 1, "created": False, "check": True}
    workspace_id = str(uuid.uuid4())
    _publish(root, workspace_id, 1, "active")
    return {"state": "active", "generation": 1, "workspace_id": workspace_id, "created": True}  # fmt: skip


def _agree(root: Path, manifest: dict, wanted, new: layout.Layout) -> None:
    """Every installed store carries the identity's workspace and the new generation."""
    for name, contract, _, db_attr in wanted:
        with contextlib.closing(purpose.open_read(new.memory_dir, getattr(new, db_attr), contract, str(root), timeout=5)) as db:  # fmt: skip
            meta = dict(db.execute("SELECT key, value FROM meta"))
        if meta.get("generation") != str(manifest["new_generation"]) or meta.get("workspace_id") != manifest["workspace_id"] or meta.get("purpose") != contract.purpose:  # fmt: skip
            raise MigrationError("STORE_IDENTITY_MISMATCH", name)


def _checks(root: Path, manifest: dict) -> dict:
    new = layout.new_layout(root)
    run, report = f"verify-{secrets.token_hex(4)}", {}
    generation = manifest["new_generation"]
    for name, contract, _, db_attr in STORES:
        if name not in manifest["sources"]:
            report[name] = "absent"
            continue
        file = getattr(new, db_attr)
        with contextlib.closing(
            purpose.open_read(new.memory_dir, file, contract, str(root), timeout=5)
        ) as db:
            before = snapshot(db)
        bound = {
            "workspace_id": manifest["workspace_id"],
            "candidate_digest": manifest["sources"][name]["candidate_sha256"],
            "owner": f"memory-migrate:{manifest['request_id']}",
        }
        token = _token(generation, contract.purpose, time.time() + TOKEN_SECONDS, **bound)  # fmt: skip
        opener = lambda: purpose.open_write(new.memory_dir, file, contract, str(root))  # noqa: B023, E731
        _need(_refused(opener, state.STATE_DISALLOWED), "normal writer admitted")
        wrong = _token(generation + 1, contract.purpose, time.time() + TOKEN_SECONDS, **bound)  # fmt: skip
        expired = _token(generation, contract.purpose, time.time() - 1, **bound)
        unbound = _token(generation, contract.purpose, time.time() + TOKEN_SECONDS)
        for bad in (wrong, expired, unbound):
            with state.admission(token=bad, operation="verify-write"):
                _need(
                    _refused(opener, state.VERIFY_TOKEN_INVALID), "bad token accepted"
                )
        with state.admission(token=token, operation="verify-write"):
            db = opener()
            try:
                _exercise(db, name, run, generation)
            finally:
                db.close()
        with contextlib.closing(
            purpose.open_read(new.memory_dir, file, contract, str(root), timeout=5)
        ) as db:
            if snapshot(db)["tables"] != before["tables"]:
                raise MigrationError("VERIFY_RESIDUE", name)
        report[name] = "checked"
    return {"run": run, "stores": report, "refused": ["normal writer", "wrong generation token", "expired token", "unbound token"]}  # fmt: skip


def verify_only(root: Path, request: str) -> dict:
    manifest = _manifest(_root_of(request, root))
    identity, marker = state.read_identity(root), _marker_of(root)
    if not identity or not marker or marker["request_id"] != request or identity["generation"] != manifest["new_generation"]:  # fmt: skip
        raise MigrationError(NOT_READY, "install first")
    if identity["state"] == "fenced":
        _publish(root, identity["workspace_id"], identity["generation"], "verify_only")
    elif identity["state"] != "verify_only":
        raise MigrationError(NOT_READY, identity["state"])
    try:
        result = _checks(root, manifest)
    except BaseException:
        _publish(root, identity["workspace_id"], identity["generation"], "fenced")
        raise
    manifest["phase"] = "verify_only_ok"
    _save(_root_of(request, root), manifest)
    return result


def _cleanup(root: Path, manifest: dict, directory: Path, request: str) -> dict:
    """After active: remove this migration's own copies, each digest-checked, no wildcard.

    The live `.workspace-memory/memory.sqlite3` is never in the list."""
    old, new = layout.legacy_layout(root), layout.new_layout(root)
    log = new.memory_dir / "logs" / f"migration-{request}.json"
    try:
        record = json.loads(log.read_text())
    except OSError, ValueError:
        record = {"removed": [], "kept": []}
    (new.memory_dir / "locks" / "migration.json").unlink(missing_ok=True)
    legacy = []
    for name, contract, dir_attr, db_attr in STORES:  # noqa: B007
        if name != "memory" and name in manifest["sources"]:
            legacy.append((getattr(old, dir_attr) / getattr(old, db_attr), manifest["sources"][name]["sha256"], None))  # fmt: skip
        if manifest["sources"].get(name, {}).get("backup_sha256"):
            legacy.append((old.analysis_dir / ANALYSIS_BACKUP, manifest["sources"][name]["backup_sha256"], None))  # fmt: skip
    frozen = manifest.get("run_events")
    if frozen:
        legacy.append((old.run_events, frozen["sha256"], frozen))
    for path, digest, frozen_run in legacy:
        relative = str(path.relative_to(root))
        try:
            if not _real_file(path):
                continue  # already removed by an earlier run
            data = path.read_bytes()
            if frozen_run:  # only the frozen part and the partial tail it saw
                same = len(data) == frozen_run["bytes"] + frozen_run["partial_tail_bytes"] and _sha(data[: frozen_run["bytes"]]) == digest  # fmt: skip
            else:
                same = _sha(data) == digest
        except MigrationError:
            same = False
        if same:
            path.unlink()
            record["removed"].append(relative)
        else:
            record["kept"].append(relative)
    record["kept"] = leftovers(
        root, old.sessions_dir, old.analysis_dir
    )  # reported, never removed
    for legacy_dir in {old.sessions_dir, old.analysis_dir}:
        with contextlib.suppress(OSError):
            legacy_dir.rmdir()  # only when nothing else is in it
    record["purged"] = purge_superseded(root, request)
    (new.memory_dir / "backups" / f"memory.pre-{request}.sqlite3").unlink(
        missing_ok=True
    )
    log.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    log.write_text(json.dumps(record, indent=2))
    shutil.rmtree(directory, ignore_errors=True)  # the migration's own candidate copies
    with contextlib.suppress(OSError):
        directory.parent.rmdir()
    return record


def activate(root: Path, request: str) -> dict:
    directory = _root_of(request, root)
    manifest = _manifest(directory)
    identity, new = state.read_identity(root), layout.new_layout(root)
    resume = bool(identity) and identity["state"] == "active" and manifest["phase"] == "activating"  # fmt: skip
    if not resume and (manifest["phase"] != "verify_only_ok" or not identity or identity["state"] != "verify_only"):  # fmt: skip
        raise MigrationError(NOT_READY, "verify-only has not passed")
    wanted = [(n, c, d, a) for n, c, d, a in STORES if n in manifest["sources"]]
    _agree(root, manifest, wanted, new)
    if not resume:
        manifest["phase"] = "activating"  # a crash from here is finished by a re-run
        _save(directory, manifest)
        _publish(root, identity["workspace_id"], identity["generation"], "active")
    record = _cleanup(root, manifest, directory, request)
    return {"state": "active", "generation": identity["generation"], **{k: record[k] for k in ("removed", "kept", "purged")}}  # fmt: skip


def status(root: Path, request: str | None) -> dict:
    identity, marker = state.read_identity(root), _marker_of(root)
    phase = None
    if request:
        with contextlib.suppress(MigrationError):
            phase = _manifest(_root_of(request, root))["phase"]
    return {
        "layout": "legacy" if identity is None else "new",
        "state": None if identity is None else identity["state"],
        "generation": None if identity is None else identity["generation"],
        "migration": marker and marker["request_id"],
        "phase": phase,
        "copies": copies.outstanding(root),
        "unrecognized": copies.unrecognized(root),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("plan").add_argument("--request")
    start = sub.add_parser("init")
    start.add_argument("--root", help="the workspace to start; defaults to the cwd's")
    start.add_argument(
        "--check", action="store_true", help="decide only; write nothing"
    )
    for name in ("candidate", "verify", "install", "verify-only", "activate", "abort"):
        sub.add_parser(name).add_argument("--request", required=True)
    sub.add_parser("status").add_argument("--request")
    args = parser.parse_args(argv)
    try:
        root = layout.workspace_root(Path(getattr(args, "root", None) or Path.cwd()))
        commands = {
            "plan": plan,
            "candidate": candidate,
            "verify": verify,
            "install": install,
            "verify-only": verify_only,
            "activate": activate,
            "status": status,
            "abort": abort,
            "init": lambda root, _request: init(root, args.check),
        }
        result = commands[args.command](root, getattr(args, "request", None))  # ty: ignore[invalid-argument-type]
    except (
        MigrationError,
        layout.LayoutError,
        purpose.EntryError,
        state.StateError,
    ) as error:
        print(json.dumps({"error": error.code, "message": str(error)}), file=sys.stderr)
        return 2
    except (OSError, sqlite3.Error) as error:
        print(json.dumps({"error": "MIGRATION_UNAVAILABLE", "message": type(error).__name__}), file=sys.stderr)  # fmt: skip
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 1 if args.command == "plan" and result["refusals"] else 0


if __name__ == "__main__":
    sys.exit(main())
