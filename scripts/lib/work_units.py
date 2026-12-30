"""The Work Unit contract shared by the parallel dispatcher and its checks.

A unit may narrow its resource budget and lists its own argv checks, which run
with a credential-free environment. Model work is not a unit kind: the lead
delegates it to its session's native subagents (Role Activation R15).
"""

import os
from dataclasses import asdict

from execution_resources import DEFAULT_BUDGET

EXCERPT = 2000
# A unit check runs with only these variables: no provider credential or config.
CHECK_ENV = ("PATH", "HOME", "USER", "LOGNAME", "LANG", "LC_ALL", "LC_CTYPE", "TMPDIR")
CHECK_ENV += ("XDG_RUNTIME_DIR", "DBUS_SESSION_BUS_ADDRESS")  # the user systemd route


def check_env() -> dict:
    return {k: os.environ[k] for k in CHECK_ENV if k in os.environ}


def check_unit(unit: dict) -> None:
    """A unit may narrow its budget and lists its own argv checks."""
    uid = unit["id"]
    if "provider" in unit:
        raise ValueError(
            f"{uid}: provider units are retired; delegate model work to the "
            "session's native subagents and use `check`"
        )
    budget = unit.setdefault("budget", {})
    if not isinstance(budget, dict) or not set(budget) <= set(asdict(DEFAULT_BUDGET)):
        raise ValueError(f"{uid}: budget names only cpu, memory_bytes, disk_bytes")
    checks = unit.setdefault("verification", [])
    if not isinstance(checks, list) or not all(
        isinstance(c, list) and c and all(isinstance(a, str) and a for a in c)
        for c in checks
    ):
        raise ValueError(f"{uid}: verification must list non-empty argv checks")


def verify(unit: dict, run) -> tuple[list, bool]:
    """Run the unit's own checks in its worktree; keep a failing check's tail."""
    checks = []
    for command in unit["verification"]:
        code, out, err = run(command)
        checks.append({"argv": command, "exit": code})
        if code != 0:
            checks[-1]["output_tail"] = (out + err)[-EXCERPT:].decode(errors="replace")
            return checks, False
    return checks, True
