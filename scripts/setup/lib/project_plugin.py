#!/usr/bin/env python3
"""Resolve and check the `plugin` purpose per closed plugin kind (Project Initialization Intake).

`project_purpose.py` and `project_intake.py` import this module. The purpose
catalog's `plugin` entry holds `kinds`; each kind lists variants, chosen by
the intake's `project.plugin.host` (a variant without `hosts` takes any other
host), and each variant gives the layout per supported stack recipe. Stdlib only.
"""

import copy
import re

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

PURPOSE = "plugin"
CHECK_TIMEOUT = 1800


def variant(entry: dict, plugin: dict) -> dict | None:
    """The kind's variant for the intake's host, or None for an unknown kind."""
    kind = entry.get("kinds", {}).get(plugin.get("kind"))
    if kind is None:
        return None
    host = plugin.get("host")
    variants = kind["variants"]
    return next(
        (v for v in variants if host in v.get("hosts", ())),
        next((v for v in variants if "hosts" not in v), None),
    )


def resolve(entry: dict, intake: dict) -> dict:
    """The purpose entry with the recipes of the intake's kind and variant."""
    plugin = intake["project"].get("plugin", {})
    chosen = variant(entry, plugin)
    kind = entry.get("kinds", {}).get(plugin.get("kind"), {})
    return {
        **entry,
        "recipes": chosen["recipes"] if chosen else {},
        "kind": plugin.get("kind"),
        "tag_prefix": kind.get("tag_prefix", "v"),
        "needs": [*kind.get("needs", ()), *(chosen or {}).get("needs", ())],
        "name_pattern": (chosen or {}).get("name_pattern"),
    }


def problems(
    intake: dict, purpose: dict | None, frameworks: dict[str, str]
) -> list[str]:
    """Refusals for the plugin fields; `frameworks` maps recipe to its framework."""
    plugin = intake["project"].get("plugin")
    if purpose is None or purpose["purpose_id"] != PURPOSE:
        return [f"project.plugin applies only to purpose {PURPOSE!r}"] if plugin else []
    if not plugin or "kind" not in plugin:
        return [
            f"purpose {PURPOSE!r} needs project.plugin.kind"
            f" ({', '.join(purpose.get('kinds', {}))})"
        ]
    found = [
        f"plugin kind {plugin['kind']!r} needs project.plugin.{field}"
        for field in purpose["needs"]
        if not plugin.get(field)
    ]
    if "has_ui" in plugin and intake["contract_version"] == "1.0.0":
        found.append("project.plugin.has_ui needs intake contract_version 1.1.0")
    slug = intake["project"].get("slug", "")
    if purpose.get("name_pattern") and not re.fullmatch(purpose["name_pattern"], slug):
        found.append(
            f"project slug {slug!r} is not a plugin name the host accepts"
            f" ({purpose['name_pattern']}); set --slug"
        )
    recipe_ids = intake["stack"].get("recipe_ids", [])
    if len(recipe_ids) > 1:
        found.append(f"purpose {PURPOSE!r} takes one stack recipe, not {recipe_ids}")
    for recipe_id in recipe_ids:
        allowed = purpose["recipes"].get(recipe_id, {}).get("frameworks")
        if allowed and frameworks.get(recipe_id) not in allowed:
            found.append(
                f"plugin kind {plugin['kind']!r} with {recipe_id} needs framework"
                f" {' or '.join(allowed)}"
            )
    return found


def normalize(intake: dict, purpose: dict | None) -> None:
    """Record the default release files of the kind when intake names none."""
    if not purpose or purpose["purpose_id"] != PURPOSE:
        return
    for recipe_id in intake["stack"].get("recipe_ids", []):
        layout = purpose["recipes"].get(recipe_id, {})
        intake["project"]["plugin"].setdefault(
            "release_files", list(layout.get("release", {}).get("files", []))
        )


def layout(purpose: dict | None, recipe_id: str) -> dict:
    if not purpose:
        return {}
    return purpose["recipes"].get(recipe_id, {})


def extend_profiles(profiles: list[dict], extra: dict) -> list[dict]:
    """Add the layout's checks and toolchain to the recipe's first profile."""
    if not extra.get("checks") and not extra.get("toolchain"):
        return profiles
    profiles = copy.deepcopy(profiles)
    first = profiles[0]
    first["toolchain"].update(extra.get("toolchain", {}))
    impact = first["checks"][0]["impact_paths"] if first["checks"] else []
    for check in extra.get("checks", ()):
        first["checks"].append(
            {
                "check_id": f"{first['profile_id']}-{check['name']}",
                "stages": check["stages"],
                "impact_paths": [*impact, *check.get("impact_paths", ())],
                "argv": check["argv"],
                "cwd": ".",
                "timeout_seconds": check.get("timeout_seconds", CHECK_TIMEOUT),
                "required": True,
                "produces": check.get("produces", []),
            }
        )
    return profiles


def _builds(release: dict) -> list[list[str]]:
    """A kind's release build: one argv, or a list of argvs run in order."""
    build = release.get("build", [])
    return [build] if build and isinstance(build[0], str) else list(build)


def runner_config(purpose: dict | None, intake: dict, fill) -> dict | None:
    """The generated runner's plugin settings: version files, tag prefix, schemas."""
    if not purpose or purpose["purpose_id"] != PURPOSE:
        return None
    (recipe_id,) = intake["stack"]["recipe_ids"]
    extra = purpose["recipes"][recipe_id]
    return {
        "version_files": [[fill(p), kind] for p, kind in extra["version_files"]],
        "tag_prefix": purpose["tag_prefix"],
        "schemas": [[fill(m), fill(s)] for m, s in extra.get("schemas", ())],
        "release": {"builds": _builds(extra.get("release", {})), "cwd": "."},
    }
