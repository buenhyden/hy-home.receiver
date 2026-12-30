#!/usr/bin/env python3
"""One question budget per Task, shared by every session that works on it.

A worktree is bound to a Task, so its parent and child agents, resumes and
provider switches all count against the same ledger, keyed by workspace,
generation and Task; a handoff to another worktree binds it to the same Task.
A question asked before a Task exists, from a worktree bound to none, counts
against the user request it belongs to, with the same limit. Binding with that
request, or asking under it in a bound worktree, moves its questions to the Task;
from then on the request uses the Task's budget from every unbound worktree.
Each question item has an ID and a state. `reserved`, `emitted`, `answered`
and `unknown` occupy the budget; only `confirmed_not_emitted`, recorded with
evidence that it never reached the user, gives a slot back. A crash after a
reservation leaves the item counted. A retry with the same ID is not counted
twice. Every change happens under one lock with an atomic replace, so
concurrent questions are counted exactly. Any failure to read or write the
ledger refuses the question rather than letting it through.
"""

import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
import time

try:
    from . import workspace_platform as platform
    from . import workspace_binding as binding_state
    from . import workspace_layout as layout
    from .workspace_layout import RUNTIME_REL
except ImportError:  # loaded by path: the adapter sits beside this file
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import workspace_binding as binding_state
    import workspace_layout as layout
    import workspace_platform as platform
    from workspace_layout import RUNTIME_REL

STORE = RUNTIME_REL / "tasks"
POLICY = Path(".agents/config/interaction-policy.json")
OCCUPYING = ("reserved", "emitted", "answered", "unknown")
STATES = (*OCCUPYING, "confirmed_not_emitted")
TASK_ID = re.compile(r"SPEC-\d{4}-TSK-\d{4}\Z")
MAX_BYTES = 1 << 20


class LedgerError(RuntimeError):
    """The ledger cannot answer; the caller refuses the question."""


def _git(cwd: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(cwd), *args], capture_output=True, text=True, timeout=5
    )
    if result.returncode:
        raise LedgerError(f"git {args[0]} failed in {cwd}")
    return result.stdout.strip()


def roots(cwd: Path) -> tuple[Path, Path]:
    """The worktree root and the main root that holds the shared store."""
    worktree = Path(_git(cwd, "rev-parse", "--show-toplevel")).resolve()
    try:
        return worktree, layout.workspace_root(cwd).resolve()
    except layout.LayoutError as error:
        raise LedgerError(error.code) from None


def _unborn(root: Path) -> bool:
    """True only for a repository whose HEAD names a branch with no commit."""
    head = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--verify", "--quiet", "HEAD"],
        capture_output=True, timeout=5,
    )  # fmt: skip
    return head.returncode == 1 and bool(_git(root, "symbolic-ref", "HEAD"))


def policy(worktree: Path) -> dict | None:
    """The committed policy governing this checkout; an uncommitted edit to
    the limit cannot raise its own budget.

    A checkout whose HEAD lacks the policy (an older revision) is governed by
    the main checkout's committed policy, so a branch cannot switch admission
    off by deleting the file. None only when neither has it: a repository
    that predates admission. A present but invalid policy still refuses.
    """
    text = None
    for root in dict.fromkeys((worktree, roots(worktree)[1])):
        if _unborn(root):  # no commit yet: nothing is committed, policy included
            continue
        # ls-tree prints nothing for an absent path but fails on a git error,
        # which must refuse rather than read as "no policy".
        if _git(root, "ls-tree", "--name-only", "HEAD", "--", POLICY.as_posix()):
            text = _git(root, "show", f"HEAD:{POLICY.as_posix()}")
            break
    if text is None:
        return None
    data = json.loads(text)
    limit = data.get("max_questions_per_task")
    if data.get("schema_version") != "2.0.0" or data.get("scope") != "task":
        raise LedgerError("interaction policy is not the task-scoped 2.0.0 contract")
    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 0:
        raise LedgerError("interaction policy has no valid question limit")
    return data


def _limit(worktree: Path) -> int:
    data = policy(worktree)
    if data is None:
        raise LedgerError("this checkout has no committed interaction policy")
    return data["max_questions_per_task"]


def generation(main: Path) -> str:
    """The workspace generation from identity.json, `legacy` before one exists.

    Read at the moment of use, never from HEAD: a new generation starts a new
    ledger and an old or missing one is never re-packaged as new work."""
    try:
        claim = binding_state.read(main)
    except binding_state.BindingRefused as error:
        raise LedgerError(error.code) from None
    return "legacy" if claim["generation"] is None else str(claim["generation"])


def _gate(main: Path, admitted: str) -> None:
    """Right before a write: refuse unless the workspace is writable and still
    in the generation this call was admitted under. Reads never call this."""
    try:
        binding_state.writable(main)
    except binding_state.BindingRefused as error:
        raise LedgerError(error.code) from None
    if generation(main) != admitted:
        raise LedgerError(layout.state.STALE_GENERATION)


def _digest(*parts: str) -> str:
    return hashlib.sha256("\0".join(parts).encode("utf-8")).hexdigest()


def _store(main: Path, create: bool = True):
    directory = platform.open_root(str(main))
    try:
        for name in STORE.parts:
            if create:
                try:
                    platform.mkdir_at(directory, name, 0o700)
                except FileExistsError:
                    pass
            child = platform.open_dir(name, directory)
            platform.close(directory)
            directory = child
        if not platform.private(platform.fstat_dir(directory), 0o077):
            raise LedgerError("the task ledger directory is not private and owned")
        return directory
    except BaseException:
        platform.close(directory)
        raise


def _read(directory, name: str) -> dict | None:
    try:
        descriptor = platform.open_at(directory, name, os.O_RDONLY | platform.NONBLOCK)
    except FileNotFoundError:
        return None
    with os.fdopen(descriptor, "rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise LedgerError(f"{name} exceeds its bound")
    return json.loads(data.decode("utf-8"))


def _write(directory, name: str, record: dict) -> None:
    temporary = f".{name}.{secrets.token_hex(8)}.tmp"
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    descriptor = platform.open_at(directory, temporary, flags, 0o600)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write((json.dumps(record, sort_keys=True) + "\n").encode())
            stream.flush()
            os.fsync(stream.fileno())
        platform.replace_at(directory, temporary, name)
        platform.sync_dir(directory)
    except BaseException:
        try:
            platform.unlink_at(directory, temporary)
        except FileNotFoundError:
            pass
        raise


class _Locked:
    """Hold the store lock and the open store directory."""

    def __init__(self, main: Path) -> None:
        self.main = main

    def __enter__(self):
        self.directory = _store(self.main)
        flags = os.O_RDWR | os.O_CREAT
        self.lock = platform.open_at(self.directory, "ledger.lock", flags, 0o600)
        # Bounded: a hook that outlives its timeout would let the call through.
        deadline = time.monotonic() + 3
        while True:
            try:
                platform.lock(self.lock, blocking=False)
                return self.directory
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    os.close(self.lock)
                    platform.close(self.directory)
                    raise LedgerError("the task ledger is busy") from None
                time.sleep(0.02)

    def __exit__(self, *_exc) -> None:
        os.close(self.lock)
        platform.close(self.directory)


def _request_name(main: Path, request: str) -> str:
    return f"request-{_digest(str(main), request)}.json"


def _request_record(directory, main: Path, request: str) -> dict | None:
    record = _read(directory, _request_name(main, request))
    if record is not None and record.get("request_ref") != request:
        raise LedgerError("request record does not match its key")
    if record is not None and not isinstance(record.get("questions"), dict):
        raise LedgerError("request record has no questions")
    return record


def _task_ledger(directory, main: Path, task_id: str, admitted: str) -> dict:
    ledger = _read(directory, _ledger_name(main, task_id, admitted))
    if ledger is None:
        return _new_ledger(main, task_id, admitted)
    if ledger.get("task_id") != task_id or not isinstance(
        ledger.get("questions"), dict
    ):
        raise LedgerError("ledger does not match its Task")
    return ledger


def _new_ledger(main: Path, task_id: str, admitted: str) -> dict:
    return {
        "task_id": task_id,
        "generation": admitted,
        "workspace": str(main),
        "questions": {},
    }


def _adopt(directory, main: Path, admitted: str, task_id: str, request: str) -> None:
    """Give the request, with every question it asked, to the Task; once.

    The Task ledger is written first and each moved item names its origin, so a
    move cut short between the two writes finishes without counting twice and
    keeps an answer recorded in between.
    """
    record = _request_record(directory, main, request) or {"questions": {}}
    owner = record.get("task_id")
    if owner is not None:
        return  # it already belongs to a Task, this one or an earlier one
    if record["questions"]:
        name = _ledger_name(main, task_id, admitted)
        target = _task_ledger(directory, main, task_id, admitted)
        questions = target["questions"]
        moved = {q["origin"]: q for q in questions.values() if "origin" in q}
        for base, question in record["questions"].items():
            origin = _digest(request, base)
            if origin in moved:
                if moved[origin]["state"] == "reserved":
                    moved[origin]["state"] = question["state"]
                continue
            stem = base.partition("#")[0]
            occurrence, key = 0, stem
            while key in questions:
                occurrence += 1
                key = f"{stem}#{occurrence}"
            questions[key] = {**question, "origin": origin}
        _gate(main, admitted)
        _write(directory, name, target)
    _gate(main, admitted)
    pointer = {"request_ref": request, "task_id": task_id, "questions": {}}
    _write(directory, _request_name(main, request), pointer)


def bind(cwd: Path, task_id: str, *requests: str) -> dict:
    """Bind this worktree to a Task; every session here shares its budget.

    `requests` are the references of earlier requests whose questions, asked
    before this Task existed, now belong to it. Everything is read and checked
    before the first write, and the binding is written last."""
    if not TASK_ID.fullmatch(task_id):
        raise LedgerError(f"not a Task ID: {task_id}")
    worktree, main = roots(cwd)
    if not _task_exists(worktree, task_id):
        raise LedgerError(f"no Task {task_id} exists in this checkout")
    record = {"task_id": task_id, "worktree": str(worktree)}
    name = f"binding-{_digest(str(worktree))}.json"
    admitted = generation(main)
    with _Locked(main) as directory:
        current = _read(directory, name)
        # Rebinding would start a fresh budget, so a bound worktree keeps its Task.
        if current is not None and current.get("task_id") != task_id:
            raise LedgerError(
                f"this worktree is bound to {current.get('task_id')}; "
                "a worktree works on one Task"
            )
        _task_ledger(directory, main, task_id, admitted)
        for request in requests:
            asked = _request_record(directory, main, request)
            if asked is None:
                raise LedgerError("no question is recorded for that request")
            if asked.get("task_id") not in (None, task_id):
                raise LedgerError(f"that request belongs to {asked['task_id']}")
        for request in requests:
            _adopt(directory, main, admitted, task_id, request)
        _gate(main, admitted)
        _write(directory, name, record)
    return {**record, "generation": admitted, "workspace": str(main)}


def _task_exists(worktree: Path, task_id: str) -> bool:
    """The Task must exist in committed content, not only in the working tree."""
    result = subprocess.run(
        ["git", "-C", str(worktree), "grep", "-l", "-F",
         f'artifact_id: "{task_id}"', "HEAD", "--", "docs/03.specs/*/01.tasks/*.md"],
        capture_output=True, text=True, timeout=10,
    )  # fmt: skip
    return result.returncode == 0 and bool(result.stdout.strip())


def binding(cwd: Path) -> dict | None:
    worktree, main = roots(cwd)
    try:
        directory = _store(main, create=False)
    except FileNotFoundError:
        return None  # nothing was ever bound here
    try:
        record = _read(directory, f"binding-{_digest(str(worktree))}.json")
    finally:
        platform.close(directory)
    if record is not None and record.get("worktree") != str(worktree):
        raise LedgerError("worktree binding does not match its key")
    return record


def _ledger_name(main: Path, task_id: str, admitted: str) -> str:
    # The Task's budget spans generations; the write gate still re-reads one.
    return f"ledger-{_digest(str(main), task_id)}.json"


def _owner(
    directory, main: Path, admitted: str, bound: dict | None, request: str | None
) -> tuple[str, str, dict]:
    """(label, file name, empty record) of the budget a question counts against."""
    task_id = bound["task_id"] if bound else None
    if task_id is None:
        if request is None:
            raise LedgerError(
                "this worktree is bound to no Task and no current request is "
                "recorded for this session; bind it with `python3 "
                "scripts/harness/workspace-admission.py bind --task <Task ID>`"
            )
        record = _request_record(directory, main, request)
        task_id = record.get("task_id") if record else None
        if task_id is None:
            empty = {"request_ref": request, "task_id": None, "questions": {}}
            return "This request", _request_name(main, request), empty
    empty = _new_ledger(main, task_id, admitted)
    return f"Task {task_id}", _ledger_name(main, task_id, admitted), empty


def reserve(
    cwd: Path, question_ids: list[str], provider: str, request: str | None = None
) -> dict:
    """Reserve every item at once, or none; raise LedgerError to refuse."""
    if not question_ids or len(set(question_ids)) != len(question_ids):
        raise LedgerError("question items need distinct IDs")
    worktree, main = roots(cwd)
    bound = binding(cwd)
    limit = _limit(worktree)
    admitted = generation(main)
    with _Locked(main) as directory:
        if bound is not None and request is not None:
            _adopt(directory, main, admitted, bound["task_id"], request)
        label, name, empty = _owner(directory, main, admitted, bound, request)
        ledger = _read(directory, name) or empty
        if ledger.get("task_id") != empty["task_id"]:
            raise LedgerError("ledger does not match its Task")
        questions = ledger["questions"]
        new = []
        for base in question_ids:
            # Only an item still reserved is a retry; one already asked, or
            # released, takes a new slot when asked again.
            occurrence, key = 0, base
            while key in questions and questions[key]["state"] != "reserved":
                occurrence += 1
                key = f"{base}#{occurrence}"
            if key not in questions:
                new.append(key)
        used = sum(1 for q in questions.values() if q["state"] in OCCUPYING)
        if used + len(new) > limit:
            raise LedgerError(
                f"{label} has used {used} of {limit} questions; "
                f"{len(new)} more would exceed its budget. Continue the independent "
                "work and hold only what depends on the answer."
            )
        for question_id in new:
            questions[question_id] = {"state": "reserved", "provider": provider}
        _gate(main, admitted)
        _write(directory, name, ledger)
    return {"task_id": empty["task_id"], "used": used + len(new), "limit": limit}


def mark(
    cwd: Path, question_ids: list[str], state: str, request: str | None = None
) -> None:
    """Move reserved items to `state`; an unknown ID is an error."""
    if state not in STATES:
        raise LedgerError(f"unknown question state: {state}")
    _worktree, main = roots(cwd)
    bound = binding(cwd)
    admitted = generation(main)
    with _Locked(main) as directory:
        label, name, _empty = _owner(directory, main, admitted, bound, request)
        ledger = _read(directory, name)
        if ledger is None:
            raise LedgerError(f"{label} has no ledger")
        questions = ledger["questions"]
        for base in question_ids:
            # The latest occurrence still reserved is the one just asked.
            asked = [
                key
                for key in questions
                if (key == base or key.startswith(base + "#"))
                and questions[key]["state"] == "reserved"
            ]
            if not asked:
                raise LedgerError(f"question {base} has no reserved occurrence")
            questions[max(asked, key=lambda k: int(k.partition("#")[2] or 0))][
                "state"
            ] = state
        _gate(main, admitted)
        _write(directory, name, ledger)


def usage(cwd: Path) -> dict:
    worktree, main = roots(cwd)
    bound = binding(cwd)
    if bound is None:
        return {"bound": False}
    directory = _store(main, create=False)
    try:
        ledger = _read(
            directory, _ledger_name(main, bound["task_id"], generation(main))
        ) or {"questions": {}}
    finally:
        platform.close(directory)
    states = [q["state"] for q in ledger["questions"].values()]
    return {
        "bound": True,
        "task_id": bound["task_id"],
        "used": sum(1 for s in states if s in OCCUPYING),
        "limit": _limit(worktree),
        "states": {s: states.count(s) for s in STATES if s in states},
    }


def question_id(item: object) -> str:
    """A stable ID for one question item, from its whole normalized content."""
    text = item if isinstance(item, str) else json.dumps(item, sort_keys=True)
    return _digest(" ".join(text.split()).casefold())[:32]
