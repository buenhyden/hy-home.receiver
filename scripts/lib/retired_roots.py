#!/usr/bin/env python3
"""The retired filesystem roots a workspace must not carry.

Bootstrap refuses to start while one exists, and the dev harness check reports
one; this module is the list's only source. It imports nothing from
validation or QA code and ships with the runtime.
"""

from pathlib import Path
import sys

# A retired path below a root, a path another check already rejects, or a
# retired term belongs elsewhere.
RETIRED_GOVERNANCE_ROOT = "docs/00.agent-governance"
RETIRED_ROOTS = (
    RETIRED_GOVERNANCE_ROOT,
    ".agent",
    ".claude/personas",
    "GEMINI.md",
    ".gemini",
    "RTK.md",
)


def present(root: Path) -> list[str]:
    """Return the retired roots that exist, failing closed on unreadable paths."""
    found = []
    for relative in RETIRED_ROOTS:
        try:
            (root / relative).lstat()
        except FileNotFoundError:
            continue
        except OSError:
            pass
        found.append(relative)
    return found


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(f"usage: {sys.argv[0]} REPO_ROOT")
    existing = present(Path(sys.argv[1]))
    for relative in existing:
        print(f"Error: retired workspace root exists: {relative}", file=sys.stderr)
    raise SystemExit(1 if existing else 0)
