"""Bind a run or handoff to the workspace identity and generation it started under.

`read` returns the current claim; `require` re-reads it (never cached) and
refuses with a content-free code unless the workspace is `active` (a legacy
workspace has no identity and passes as before; an uninitialized one, with no
identity and no legacy store, is refused as `write_gate` does) and still equals
`bound`.
A verify_only token is never accepted here: an ordinary child has none.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import workspace_layout as layout
import workspace_state as state

CODES = (state.STATE_DISALLOWED, state.WRITE_FENCED, state.STALE_GENERATION,
         state.VERIFY_TOKEN_INVALID)  # fmt: skip


class BindingRefused(RuntimeError):
    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def read(root: Path) -> dict:
    """{"mode", "workspace_id", "generation"}; mode is a state or legacy."""
    try:
        identity = state.read_identity(Path(root))
    except state.StateError as error:
        raise BindingRefused(error.code) from None
    if identity is None:
        if state.identity_lost(Path(root)):
            raise BindingRefused(state.IDENTITY_MISSING)
        mode = "legacy" if state.legacy_present(Path(root)) else "uninitialized"
        return {"mode": mode, "workspace_id": None, "generation": None}
    return {"mode": identity["state"], "workspace_id": identity["workspace_id"],
            "generation": identity["generation"]}  # fmt: skip


def root_of(cwd: Path) -> Path:
    try:
        return layout.workspace_root(cwd)
    except layout.LayoutError:
        raise BindingRefused(state.STATE_DISALLOWED) from None


def require(root: Path, bound: dict) -> dict:
    now = read(root)
    mode = now["mode"]
    if mode == "uninitialized":
        raise BindingRefused(state.STATE_DISALLOWED)
    if mode == "legacy":
        if bound["mode"] != "legacy":
            raise BindingRefused(state.STATE_DISALLOWED)  # identity vanished
        return now
    if bound["mode"] == "legacy":
        raise BindingRefused(state.STALE_GENERATION)  # identity published since
    if mode == "fenced":
        raise BindingRefused(state.WRITE_FENCED)
    if mode == "verify_only":
        raise BindingRefused(state.VERIFY_TOKEN_INVALID)
    if mode != "active":
        raise BindingRefused(state.STATE_DISALLOWED)
    if now["workspace_id"] != bound["workspace_id"]:
        raise BindingRefused(state.STATE_DISALLOWED)
    if now["generation"] != bound["generation"]:
        raise BindingRefused(state.STALE_GENERATION)
    return now


def writable(root: Path) -> dict:
    """Re-read the claim right before a runtime write (never cached).

    Legacy and uninitialized workspaces pass: runtime state does not depend on
    identity.json and a first intake must work before `memory-migrate init`.
    Once an identity is published only `active` passes, so a fenced,
    maintenance or verify_only workspace refuses with a content-free code."""
    now = read(root)
    if now["mode"] in ("legacy", "uninitialized", "active"):
        return now
    raise BindingRefused(
        {"fenced": state.WRITE_FENCED, "verify_only": state.VERIFY_TOKEN_INVALID}.get(
            now["mode"], state.STATE_DISALLOWED
        )
    )


def declared(now: dict, plan: dict) -> str | None:
    """A refusal code when the plan declares another workspace_id or generation."""
    if "workspace_id" in plan and plan["workspace_id"] != now["workspace_id"]:
        return state.STATE_DISALLOWED
    if "generation" in plan and plan["generation"] != now["generation"]:
        return state.STALE_GENERATION
    return None


def current(cwd: Path, plan: dict) -> dict:
    """The claim a check reports: `code` is set when it would refuse a start,
    and `match` is False when the plan's own declaration differs."""
    try:
        root = root_of(cwd)
        now = read(root)
        code = None
        try:
            require(root, now)
        except BindingRefused as error:
            code = error.code
    except BindingRefused as error:
        return {"mode": "unresolved", "code": error.code}
    mismatch = declared(now, plan)
    if mismatch:
        now["match"], code = False, code or mismatch
    return {**now, **({"code": code} if code else {})}


if __name__ == "__main__":
    print("workspace_binding: import helper; no command")
