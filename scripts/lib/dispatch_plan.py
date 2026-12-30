"""Parse and bound a parallel-dispatch plan (split out of parallel-dispatch.py)."""

from typing import Any
import graphlib
import json
import math
import posixpath
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from work_units import check_unit

# A unit ID names a worktree directory, so it may not leave the run directory.
UNIT_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}")


class PlanError(ValueError):
    pass


def bounded_number(value: Any, name: str, maximum: int, integer=False) -> float:
    try:
        number = float(value)
    except TypeError, ValueError, OverflowError:
        raise PlanError(f"{name} must be finite and in (0, {maximum}]") from None
    if (
        isinstance(value, bool)
        or not math.isfinite(number)
        or not 0 < number <= maximum
        or (integer and not number.is_integer())
    ):
        raise PlanError(f"{name} must be finite and in (0, {maximum}]")
    return number


def load_plan(path: Path) -> dict:
    plan = json.loads(path.read_text(encoding="utf-8"))
    units = plan.get("units")
    if not isinstance(units, list) or not units:
        raise PlanError("units must be a non-empty list")
    ids = [u.get("id") for u in units]
    if len(set(ids)) != len(ids) or not all(
        isinstance(i, str) and UNIT_ID.fullmatch(i) and i != "integration" for i in ids
    ):
        raise PlanError(
            "unit IDs must be unique, match [A-Za-z0-9][A-Za-z0-9._-]{0,63}, "
            "and not be 'integration'"
        )
    for unit in units:
        command = unit.get("command")
        if not isinstance(command, list) or not command:
            raise PlanError(f"{unit['id']}: command must be a non-empty argument list")
        for dep in unit.setdefault("depends_on", []):
            if dep not in ids:
                raise PlanError(f"{unit['id']}: unknown dependency {dep}")
        paths = []
        for raw in unit.setdefault("owned_paths", []):
            norm = posixpath.normpath(raw)
            if norm.startswith(("/", "..")) or norm == ".":
                raise PlanError(f"{unit['id']}: owned path {raw} leaves the repository")
            paths.append(norm)
        unit["owned_paths"] = paths
        unit.setdefault("resources", [])
        check_unit(unit)
        unit["timeout"] = bounded_number(unit.get("timeout", 3600), "timeout", 3600)
    try:
        order = list(
            graphlib.TopologicalSorter(
                {u["id"]: set(u["depends_on"]) for u in units}
            ).static_order()
        )
    except graphlib.CycleError as error:
        raise PlanError(f"dependency cycle: {' -> '.join(error.args[1])}") from None
    plan["order"] = order
    plan["max_workers"] = int(
        bounded_number(plan.get("max_workers", 2), "max_workers", 2, integer=True)
    )
    plan["lease_seconds"] = bounded_number(
        plan.get("lease_seconds", 7200), "lease_seconds", 7200
    )
    plan["integration_timeout"] = bounded_number(
        plan.get("integration_timeout", 3600), "integration_timeout", 3600
    )
    return plan


if __name__ == "__main__":
    print("dispatch_plan: import helper; no command")
