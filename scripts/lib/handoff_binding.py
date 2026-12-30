"""Identity, generation and authority binding for a handoff packet.

A packet carries an explicit handoff token: the digest of the fields that must
not change when a same-request handoff moves to another linked worktree. The
token is a binding digest, not a credential, and not consent. A blocked workspace state refuses
creation and acceptance, and a verify_only token is never carried or forwarded.
"""

from typing import Any
import hashlib
import json
import subprocess
from pathlib import Path

import question_ledger
import workspace_binding as wb
import workspace_state as state

FORBIDDEN_KEYS = frozenset({"verify_token", "verify_only_token"})
FIELDS = frozenset(
    {"token", "task_id", "request_ref", "request_revision", "request_digest",
     "workspace_id", "generation", "owned_paths", "lease", "question_ledger", "authority_ceiling"}
)  # fmt: skip
# Differ legitimately between two linked checkouts of one request.
CHECKOUT_KEYS = ("worktree", "branch", "brief")
STALE = (
    "handoff is stale or differs from the current brief, Task, Git, path or fact state"
)


class HandoffRefused(ValueError):
    """A content-free refusal code."""


def refuse_token(value: object) -> None:
    """Refuse (never forward) any verify_only token found in an input record."""
    if isinstance(value, dict):
        if FORBIDDEN_KEYS & set(value):
            raise HandoffRefused(state.VERIFY_TOKEN_INVALID)
        value = list(value.values())
    if isinstance(value, list):
        for item in value:
            refuse_token(item)


def gate(root: Path) -> dict:
    """The current identity, or a refusal unless active (legacy passes)."""
    try:
        bound = wb.read(wb.root_of(root))
        wb.require(wb.root_of(root), bound)
    except wb.BindingRefused as error:
        raise HandoffRefused(error.code) from None
    return bound


def _digest(parts: dict) -> str:
    return hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()


def section(root: Path, snapshot: dict, request: dict) -> dict:
    bound = gate(root)
    assignment = snapshot["assignment"]
    owned = sorted(assignment["write_paths"])
    ceiling = {key: assignment["approval"].get(key)
               for key in ("reference", "action", "scope")}  # fmt: skip
    fields = {
        "task_id": snapshot["task_id"],
        "request_ref": request["request_ref"],
        "request_revision": request["request_revision"],
        "request_digest": request["request_digest"],
        "workspace_id": bound["workspace_id"],
        "generation": bound["generation"],
        "owned_paths": owned,
        "lease": _digest({"task": snapshot["task_id"], "owned": owned}),
        "question_ledger": {"task_id": snapshot["task_id"]},
        "authority_ceiling": ceiling,
    }
    token = _digest(fields)  # stable fields only; the ledger counters move
    try:
        usage = question_ledger.usage(root)
    except question_ledger.LedgerError, OSError:
        usage = {"bound": False}
    counters = {k: usage[k] for k in ("bound", "used", "limit") if k in usage}
    fields["question_ledger"] = {**fields["question_ledger"], **counters}
    return {"token": token, **fields}


def _stable(record: dict) -> dict:
    """Drop the question-ledger counters, which change while the packet waits."""
    held = dict(record["handoff"])
    held["question_ledger"] = {"task_id": held["question_ledger"]["task_id"]}
    return {**record, "handoff": held}


def _registered(root: Path, worktree: object) -> bool:
    """The packet's worktree is a registered worktree of this repository."""
    if not isinstance(worktree, str):
        return False
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "worktree", "list", "--porcelain"],
            capture_output=True, text=True, check=True, timeout=10,
        ).stdout  # fmt: skip
    except OSError, subprocess.SubprocessError:
        return False
    listed = {Path(line[9:]).resolve() for line in out.splitlines()
              if line.startswith("worktree ")}  # fmt: skip
    return Path(worktree).resolve() in listed


def reconcile(packet: Any, current: dict) -> dict | None:
    """Accept a packet for `current`; return the recorded checkout switch, if any."""
    held = packet.get("handoff") if isinstance(packet, dict) else None
    if not isinstance(held, dict) or set(held) != FIELDS:
        raise HandoffRefused("HANDOFF_FIELDS_MISSING")
    ledger = held["question_ledger"]
    if not isinstance(ledger, dict) or not isinstance(ledger.get("task_id"), str):
        raise HandoffRefused("HANDOFF_FIELDS_MISSING")
    if held["workspace_id"] != current["handoff"]["workspace_id"]:
        raise HandoffRefused(state.STATE_DISALLOWED)
    if held["generation"] != current["handoff"]["generation"]:
        raise HandoffRefused(state.STALE_GENERATION)
    packet, current = _stable(packet), _stable(current)
    if packet.get("worktree") == current["worktree"] or not _registered(
        Path(current["worktree"]), packet.get("worktree")
    ):
        if packet != current:
            raise HandoffRefused(STALE)
        return None

    # Another linked checkout of the same repository and request: the checkout
    # fields are refreshed; every other field must still match.
    def keep(record: dict) -> dict:
        return {k: v for k, v in record.items() if k not in CHECKOUT_KEYS}

    if keep(packet) != keep(current):
        raise HandoffRefused(STALE)
    return {"from": {k: packet.get(k) for k in ("worktree", "branch")},
            "to": {k: current[k] for k in ("worktree", "branch")}}  # fmt: skip


if __name__ == "__main__":
    print("handoff_binding: import helper; no command")
