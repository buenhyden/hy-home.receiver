"""Task agents: task-scoped projections of one canonical role (Role Activation).

The common projection manifest (`.agents/roles/role-projections.json`) lists
them under `task_agents`; the provider renderer projects each with its owner
role's model class and tools and adds its scope and first reads.
"""

from typing import Any


def projected_agents(common: dict[str, Any]) -> list[dict[str, Any]]:
    """Canonical roles, then task agents with their owner role's model class."""
    classes = {role["canonical_role"]: role["model_class"] for role in common["roles"]}
    return [*common["roles"]] + [
        {"role_id": a["agent_id"], "canonical_role": a["owner_role"], "task": a}
        | {"description": a["description"], "model_class": classes[a["owner_role"]]}
        for a in common.get("task_agents", [])
    ]


def task_lines(role: dict[str, Any], link: str | None) -> str:
    """Scope and first reads of a task agent; empty for a canonical role."""
    if not (task := role.get("task")):
        return ""
    reads = [
        f"[{link}{p[8:]}]({link}{p[8:]})" if link else p for p in task["instructions"]
    ]
    return f"\n\nScope: {task['scope']}\nRead first: {', '.join(reads)}."
