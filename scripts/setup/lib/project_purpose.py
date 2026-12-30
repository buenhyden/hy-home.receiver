#!/usr/bin/env python3
"""Combine an intake's project purpose with its stack recipes (Project Initialization Intake).

`project_intake.py` imports this module: `problems` refuses an unknown purpose
or an unsupported stack and purpose combination before any mutation, and
`combine` adds the purpose's layer folders to one recipe's generated files and,
for a purpose with a `package_root`, moves the recipe's files and binding paths
under it. Stdlib only.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import project_plugin  # noqa: E402 - sibling module

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

CATALOG = "docs/99.templates/01.contracts/project-purpose-catalog.json"
# Binding fields that hold repository-relative paths (stack-profile-contract).
PROFILE_PATHS = (
    "manifests",
    "lockfiles",
    "source_paths",
    "test_paths",
    "build_outputs",
)
CHECK_PATHS = ("impact_paths", "produces")


def selected(intake: dict, root: Path) -> dict | None:
    """The catalog entry for the intake's purpose, or None when none is recorded."""
    purpose_id = intake["project"].get("purpose_id")
    if purpose_id is None:
        return None
    catalog = json.loads((root / CATALOG).read_text(encoding="utf-8"))
    entry = next(
        (p for p in catalog["purposes"] if p["purpose_id"] == purpose_id),
        {"purpose_id": purpose_id, "recipes": {}, "missing": True},
    )
    return project_plugin.resolve(entry, intake) if "kinds" in entry else entry


def problems(intake: dict, root: Path) -> list[str]:
    purpose = selected(intake, root)
    if purpose is None:
        return []
    name = purpose["purpose_id"]
    if purpose.get("missing"):
        return [f"purpose {name!r} is not in the purpose catalog"]
    recipe_ids = intake["stack"].get("recipe_ids", [])
    if "kinds" in purpose and not purpose["kind"]:
        return []  # project_plugin reports the missing kind
    if "kinds" in purpose and not purpose["recipes"]:
        return [f"plugin kind {purpose['kind']!r} has no generation for these inputs"]
    if not purpose["recipes"]:
        return [
            f"purpose {name!r} has no generation yet; set it up from its references"
        ]
    if not recipe_ids:
        return [f"purpose {name!r} needs a stack recipe (--stack)"]
    found = [
        f"purpose {name!r} does not support stack recipe {recipe_id!r};"
        f" supported: {', '.join(purpose['recipes'])}"
        for recipe_id in recipe_ids
        if recipe_id not in purpose["recipes"]
    ]
    if purpose.get("one_recipe_per_ecosystem"):
        catalog = json.loads((root / CATALOG).read_text(encoding="utf-8"))
        seen: dict[str, str] = {}
        for recipe_id in recipe_ids:
            for ecosystem in catalog["ecosystems"].get(recipe_id, ()):
                if ecosystem in seen:
                    found.append(
                        f"purpose {name!r} keeps one recipe per ecosystem:"
                        f" {seen[ecosystem]} and {recipe_id} are both {ecosystem}"
                    )
                seen[ecosystem] = recipe_id
    return found


def _move(prefix: str, path: str) -> str:
    return prefix if path in (".", "") else f"{prefix}/{path}"


def combine(
    purpose: dict | None,
    recipe_id: str,
    files: dict[str, str | bytes],
    profiles: list[dict],
    fill,
) -> tuple[dict[str, str | bytes], list[dict]]:
    """Add the purpose layout to one recipe's files, then relocate them if asked."""
    if purpose is None:
        return files, profiles
    layout = purpose["recipes"][recipe_id]
    files = dict(files)
    for path, spec in layout.get("files", {}).items():
        target = fill(path)
        if target in files:
            raise ValueError(f"purpose layout would overwrite the recipe's {target}")
        files[target] = fill(spec["text"])
    for path, spec in layout.get("replace", {}).items():
        target = fill(path)
        if target not in files:
            raise ValueError(
                f"purpose layout replaces {target}, which the recipe does not write"
            )
        files[target] = fill(spec["text"])
    for path, text in layout.get("append", {}).items():
        target = fill(path)
        if not isinstance(files.get(target), str):
            raise ValueError(
                f"purpose layout appends to {target}, which the recipe does not write"
            )
        files[target] += fill(text)
    root = purpose.get("package_root")
    if not root:
        return files, profiles
    prefix = root.replace("{recipe_id}", recipe_id)
    moved = {_move(prefix, path): body for path, body in files.items()}
    relocated = []
    for profile in profiles:
        profile = {**profile, "package_root": _move(prefix, profile["package_root"])}
        for key in PROFILE_PATHS:
            profile[key] = [_move(prefix, p) for p in profile[key]]
        profile["checks"] = [
            {
                **check,
                "cwd": _move(prefix, check["cwd"]),
                **{key: [_move(prefix, p) for p in check[key]] for key in CHECK_PATHS},
            }
            for check in profile["checks"]
        ]
        relocated.append(profile)
    return moved, relocated


# Lockfile -> the workspace root manifest that makes its members share it.
WORKSPACES = {
    "uv.lock": ("pyproject.toml", "[tool.uv.workspace]\nmembers = [{members}]\n"),
    "Cargo.lock": (
        "Cargo.toml",
        '[workspace]\nmembers = [{members}]\nresolver = "3"\n',
    ),
}


def workspace_roots(
    purpose: dict | None, files: dict[str, str | bytes], profiles: list[dict]
) -> tuple[dict[str, str | bytes], list[dict]]:
    """Give relocated uv and Cargo packages one workspace root and lockfile."""
    if not purpose or not purpose.get("package_root"):
        return files, profiles
    members: dict[str, list[str]] = {name: [] for name in WORKSPACES}
    for profile in profiles:
        for lock in profile["lockfiles"]:
            directory, _, name = lock.rpartition("/")
            if name in WORKSPACES and directory:
                members[name].append(directory)
    for profile in profiles:
        moved = {lock: lock.rpartition("/")[2] for lock in profile["lockfiles"]}
        moved = {old: new for old, new in moved.items() if new in WORKSPACES}
        # The member's root manifest and, for Cargo, the shared target/ belong to it.
        roots = [WORKSPACES[name][0] for name in moved.values()]
        targets = {
            p: "target/"
            for p in profile["build_outputs"]
            if "Cargo.lock" in moved.values() and p.endswith("/target/")
        }
        profile["lockfiles"] = [moved.get(p, p) for p in profile["lockfiles"]]
        profile["manifests"] += [r for r in roots if r not in profile["manifests"]]
        profile["build_outputs"] = [targets.get(p, p) for p in profile["build_outputs"]]
        for check in profile["checks"]:
            paths = [moved.get(p, p) for p in check["impact_paths"]]
            check["impact_paths"] = paths + [r for r in roots if r not in paths]
            check["produces"] = [targets.get(p, p) for p in check["produces"]]
    files = dict(files)
    for name, directories in members.items():
        if directories:
            manifest, text = WORKSPACES[name]
            if manifest in files:
                raise ValueError(f"the workspace root {manifest} is already written")
            listed = ", ".join(f'"{d}"' for d in sorted(directories))
            files[manifest] = text.format(members=listed)
    return files, profiles
