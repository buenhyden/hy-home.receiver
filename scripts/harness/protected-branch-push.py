#!/usr/bin/env python3
"""Refuse a push to main or dev, any force (non-fast-forward) update and any ref deletion.

Git Workflow section 4 owns the rule and gives no exception.

Run as a pre-push hook. The pre-push lines
`<local ref> <local sha> <remote ref> <remote sha>` on stdin are authoritative;
PRE_COMMIT_REMOTE_BRANCH, which pre-commit sets for its own hooks (and any
caller can export), only adds a ref and never replaces those lines.
"""

import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))

from protected_branches import PROTECTED, active_protected_refs

# The agent guard reads the same function (scripts/lib/protected_branches.py).
ZERO = re.compile(r"0+")


def is_ancestor(old: str, new: str) -> bool:
    """True only when git proves old is an ancestor of new (unknown: False)."""
    try:
        return (
            subprocess.run(
                ["git", "merge-base", "--is-ancestor", old, new],
                capture_output=True,
                timeout=20,
            ).returncode
            == 0
        )
    except OSError, subprocess.SubprocessError:
        return False


def _protected_reason(protected: frozenset[str]) -> str:
    names = " and ".join(sorted(ref.removeprefix("refs/heads/") for ref in protected))
    if protected == PROTECTED:
        return "main and dev change only through a merged pull request"
    verb = "changes" if len(protected) == 1 else "change"
    return f"{names} {verb} only through a merged pull request"


def refusals(
    lines: list[str], protected: frozenset[str] | None = None
) -> list[tuple[str, str, str, str]]:
    """(remote ref, old oid, new oid, reason) for each refused ref update."""
    active = PROTECTED if protected is None else protected
    found = []
    for number, line in enumerate(lines, start=1):
        parts = line.split()
        if len(parts) != 4 or not all(
            re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", parts[index]) for index in (1, 3)
        ):
            raise ValueError(f"malformed ref update at line {number}")
        _local_ref, new, ref, old = parts
        deleting, creating = ZERO.fullmatch(new), ZERO.fullmatch(old)
        if ref in active:  # a push to, or a deletion of, a protected branch
            reason = _protected_reason(active)
        elif deleting:
            reason = "ref deletion"
        elif creating or old == new:
            continue
        elif ref.startswith("refs/tags/") or not is_ancestor(old, new):
            reason = "force update (not a fast-forward)"  # a moved tag is one too
        else:
            continue
        found.append((ref, old, new, reason))
    return found


def main() -> int:
    # Installed as pre-commit's pre-push.legacy (install-push-guard.sh), this
    # reads Git's full stdin, so a ref-only push such as `dev:main` and a
    # deletion are seen; pre-commit's own pre-push hooks would see neither.
    # A client that skips hooks needs server-side protection.
    lines = [] if sys.stdin is None or sys.stdin.isatty() else sys.stdin.read()
    active = active_protected_refs() or PROTECTED  # an empty answer protects both
    try:
        found = refusals(lines.splitlines() if lines else [], protected=active)  # ty: ignore[missing-union-attribute]
    except ValueError as exc:
        print(f"ERROR: push guard: {exc}; refusing the push.", file=sys.stderr)
        return 2
    remote = os.environ.get("PRE_COMMIT_REMOTE_BRANCH")
    if remote in active and all(item[0] != remote for item in found):
        found.append((remote, "", "", _protected_reason(active)))
    for ref, _old, _new, reason in found:
        print(f"refused: {reason}: {ref}.", file=sys.stderr)
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
