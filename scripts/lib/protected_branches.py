"""The protected branches: one answer for the agent guard and the pre-push hook.

They are `main` and `dev` unless a derived project's `delivery.git_strategy`
narrows them. Anything missing or unreadable falls back to `main` and `dev`.
"""

import json
from pathlib import Path

PROTECTED = frozenset({"refs/heads/main", "refs/heads/dev"})
STRATEGY_PROTECTED = {
    "git-flow-lite": frozenset({"refs/heads/main", "refs/heads/dev"}),
    "github-flow": frozenset({"refs/heads/main"}),
    "trunk-based": frozenset({"refs/heads/main"}),
}


def active_protected_refs(root: Path | None = None) -> frozenset[str]:
    """Protected branch refs for the repository at `root` (default: this one).

    Only a repository whose `.project-template.json` says `workspace_mode`
    `derived` may narrow them, by its intake record's `git_strategy`. A
    template, a missing or unreadable mode and a missing or unreadable intake
    record all answer `main` and `dev`, so a local intake file in the Template
    never removes `dev`'s protection.
    """
    base = root or Path(__file__).resolve().parents[2]
    try:
        mode = json.loads((base / ".project-template.json").read_text("utf-8"))
        if mode.get("workspace_mode") != "derived":
            return PROTECTED
        record = json.loads(
            (base / ".agents/config/project-intake.json").read_text("utf-8")
        )
        strategy = record.get("intake", {}).get("delivery", {}).get("git_strategy")
    except OSError, ValueError, AttributeError:
        return PROTECTED
    if not isinstance(strategy, str):  # a list or number is not a strategy
        return PROTECTED
    return STRATEGY_PROTECTED.get(strategy) or PROTECTED


def branch_names(root: Path | None = None) -> tuple[str, ...]:
    """The same answer as short branch names, sorted."""
    refs = active_protected_refs(root)
    return tuple(sorted(ref.removeprefix("refs/heads/") for ref in refs))
