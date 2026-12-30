"""Antigravity's models and tool names (.agents/providers/antigravity/)."""

import re
from collections.abc import Set
from typing import Any

# An agent file's `model` takes only these tiers, and its presence overrides the
# model the caller names, so the adapters carry no `model` line.
TIERS = frozenset({"inherit", "flash_lite", "flash", "pro"})
# The registered form ends with this instruction, as the Claude form does.
ROLE_ORDER = (
    "Read the canonical role file before acting. Stay within its Allowed Changes "
    "and stop at its Hard Stops."
)
# Misspelled tool names may hang an Antigravity subagent, so the set is closed.
TOOLS = frozenset({"read_file", "write_file", "edit_file", "run_command"})


def require_shape(manifest: dict[str, Any], class_names: Set[str]) -> None:
    """Reject a manifest whose fixed fields differ from what the renderer reads."""

    parts = [manifest.get(key) for key in ("tools", "classes", "writing_source")]
    if (
        manifest.get("provider") != "antigravity"
        or manifest.get("schema_version") != "2.0.0"
        or "model" in manifest
        or manifest.get("output") != ".agents/agents"
        or not all(isinstance(part, dict) for part in parts)
        or set(parts[0]) != {"read_only", "writing"}  # ty: ignore[invalid-argument-type]
        or set(parts[1]) != set(class_names)  # ty: ignore[invalid-argument-type]
        or not isinstance(parts[2].get("write_tool"), str)  # ty: ignore[missing-union-attribute]
    ):
        raise ValueError("antigravity projection manifest is invalid")


def require_known_tools(tools: list[str]) -> None:
    """Reject a tool name that Antigravity does not define."""

    if not set(tools) <= TOOLS:
        raise ValueError(f"antigravity tools must be within {sorted(TOOLS)}")


def class_models(manifest: dict[str, Any]) -> dict[str, str]:
    """Return the named model of each class, or none for a derived intake."""

    classes = manifest["classes"]
    if manifest.get("model_selection") == "intake":
        if any(classes.values()):
            raise ValueError("antigravity intake classes must be empty")
        return {}
    if manifest.get("model_selection") != "configured":
        raise ValueError("antigravity model_selection must be configured or intake")
    models = {}
    for class_name, entry in classes.items():
        named = isinstance(entry, dict) and set(entry) == {"model"}
        model = entry["model"] if named else None
        if (
            not isinstance(model, str)
            or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 .()-]*", model)
            or re.sub(r"[\s-]+", "_", model.strip().lower()) in TIERS
        ):
            raise ValueError(
                f"antigravity {class_name} must name one model, not a tier"
            )
        models[class_name] = model
    return models


def intake(manifest: dict[str, Any]) -> dict[str, Any]:
    """Return the manifest without this workspace's model choices."""

    empty = {class_name: {} for class_name in manifest["classes"]}
    return {**manifest, "model_selection": "intake", "classes": empty}
