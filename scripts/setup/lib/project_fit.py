#!/usr/bin/env python3
"""Keep in a new project the rules, roles and references of what it chose.

The template carries the text for every choice. A bootstrap runs this once, after the
stack is generated:

- a Markdown line ending in `<!-- only:NAME -->` (a table row: just before its final
  pipe), or the lines between `<!-- only:NAME:start -->` and `<!-- only:NAME:end -->`, stay
  only where the project is NAME, or one of several names joined by commas. The markers
  themselves always go. `template` is never true in a project;
- roles nothing in the project calls for leave with their adapters, and references for
  other languages and purposes leave the Repo Bootstrap Skill;
- the README states what was chosen, and how a generated service starts.

What left can come back from the template release the project started from.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

LANGUAGES = {
    "node-backend": {"javascript"},
    "web-frontend": {"typescript"},
    "expo-mobile": {"typescript"},
    "python-backend": {"python"},
    "rust-backend": {"rust"},
    "tauri-application": {"typescript", "rust"},
    "java-jvm": {"java"},
    "kotlin-jvm": {"kotlin"},
    "android-kotlin": {"kotlin"},
}
# Recipes whose code is all screen; Next.js also renders on a server.
SCREEN_ONLY = {"web-frontend", "expo-mobile"}
STRATEGIES = {"git-flow-lite", "github-flow", "trunk-based"}
NAMES = {
    "template",
    "ui",
    "no-ui",
    "plugin",
    "mobile",
    "server",
    "client",
    "hy",
    "other-design",
    "no-design",
    *STRATEGIES,
    *set().union(*LANGUAGES.values()),
}
SKILL = ".agents/skills/repo-bootstrap/references"
MANIFEST = ".agents/config/template-manifest.json"
STACK = {
    "typescript": {"javascript", "typescript"},
    "python": {"python"},
    "rust": {"rust"},
    "java": {"java", "kotlin"},
    "kotlin": {"kotlin"},
}
PLUGIN_KINDS = {
    "agent-plugin": "plugin-agent",
    "mcp-server": "plugin-mcp",
    "app-host-plugin": "plugin-app-host",
    "browser-extension": "plugin-browser-extension",
    "build-tool-plugin": "plugin-build-tool",
}
# A file only a generated service has, and the command that starts that service. Each
# reads HOST and PORT and answers GET /health.
STARTS = {
    "src/*/app.py": "uv run --locked python -m {}",
    "src/config.js": "npm start",
    "app/src/main/java/**/Config.java": "./gradlew bootRun",
    "app/src/main/kotlin/**/Config.kt": "./gradlew run",
}
LINE = re.compile(r"[ \t]*<!-- only:([a-z,-]+) -->[ \t]*(\|?)[ \t]*$")
# What is left of a marker with a slip in it. A comment that only starts with the word
# "Only" is not one.
_NAME = "(?:" + "|".join(sorted(NAMES, key=len, reverse=True)) + ")"
WRONG = re.compile(
    r"<!--\s*(?:(?i:only)\s*:[^>]*|only[\s-]+(?:[^>]*:[^>]*|[a-z-]+\s*)"
    rf"|(?i:only)[\s-]+{_NAME}\s*:[^>]*"
    rf"|(?i:only)[\s-]+{_NAME}(?:[\s,]+(?:{_NAME}|start|end))*\s*)(?:-->|$)",
    re.MULTILINE,
)
EDGE = re.compile(r"^\s*<!-- only:([a-z,-]+):(start|end) -->\s*$")
ADAPTERS = (".agents/agents/{}.md", ".claude/agents/{}.md", ".codex/agents/{}.toml")
COMMON = ".agents/roles/role-projections.json"
PROVIDERS = (".claude/role-projections.json", ".codex/role-projections.json")
LINEAGE = ".agents/config/template-lineage.json"
README_BEFORE = "#### Boundaries\n"


def _read(path: Path) -> str:
    """The text with its own line endings."""
    return path.read_bytes().decode("utf-8")


def _save(path: Path, text: str) -> None:
    if path.is_symlink():
        raise ValueError(f"{path} is a symlink")
    path.write_bytes(text.encode("utf-8"))


DESIGNS = {"hy": "hy", "other": "other-design", "none": "no-design"}


def recipes(intake: dict) -> set[str]:
    return set(intake["stack"].get("recipe_ids") or ())


def facts(intake: dict) -> set[str]:
    """The names that hold for the project."""
    found = {"ui" if intake["project"].get("has_ui") else "no-ui"}
    found.add(intake["delivery"].get("git_strategy") or "git-flow-lite")
    if intake["project"].get("has_ui"):
        found.add(DESIGNS[intake["project"].get("design", {}).get("system", "hy")])
    if intake["project"].get("purpose_id") == "plugin":
        found.add("plugin")
    if recipes(intake) & {"expo-mobile", "android-kotlin"} or not recipes(intake):
        found.add("mobile")
    roles = {"backend-engineer": "server", "frontend-engineer": "client"}
    found |= {
        name for role, name in roles.items() if role not in unneeded_roles(intake)
    }
    chosen = [LANGUAGES[recipe] for recipe in recipes(intake)]
    return found.union(*(chosen or LANGUAGES.values()))


def fit(text: str, true: set[str], name: str) -> str:
    """The text without the lines of what the project is not."""

    def holds(names: str, number: int) -> bool:
        asked = set(names.split(","))
        if asked - NAMES:
            raise ValueError(f"{name}:{number}: unknown condition {names!r}")
        return bool(asked & true)

    kept: list[str] = []
    opened: str | None = None
    stays = True
    left = False  # a line went since the last kept one: its blank line goes too
    for number, line in enumerate(text.splitlines(keepends=True), 1):
        body = line.rstrip("\r\n")
        if edge := EDGE.match(body):
            names, side = edge.groups()
            if (side == "start") != (opened is None) or (
                side == "end" and names != opened
            ):
                raise ValueError(f"{name}:{number}: unbalanced condition {names!r}")
            opened, stays = (
                (names, holds(names, number)) if side == "start" else (None, True)
            )
            left = True
            continue
        if mark := LINE.search(body):
            if not holds(mark[1], number):
                left = True
                continue
            line = body[: mark.start()] + (" |" if mark[2] else "") + line[len(body) :]
        if not stays or (left and not line.strip() and kept and not kept[-1].strip()):
            left = True
            continue
        kept.append(line)
        left = False
    if opened is not None:
        raise ValueError(f"{name}: condition {opened!r} is never closed")
    fitted = "".join(kept)
    if wrong := WRONG.search(fitted):
        raise ValueError(f"{name}: a condition that is not understood: {wrong[0]!r}")
    return fitted


def documents(root: Path) -> list[Path]:
    """What a bootstrap may rewrite. In `.agents` and `.claude`, whose files the release
    manifest names one by one, a file it does not name is a person's own."""
    listed = subprocess.run(
        [
            "git",
            "-C",
            str(root),
            "ls-files",
            "-z",
            "-co",
            "--exclude-standard",
            "--",
            "*.md",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    found = [root / item for item in listed.stdout.split("\0") if item]
    found = found if listed.returncode == 0 else list(root.rglob("*.md"))
    manifest, shipped = root / MANIFEST, None
    if manifest.is_file():
        shipped = {root / name for name in json.loads(_read(manifest))["files"]}
    return sorted(
        path
        for path in found
        if path.is_file()
        and not path.is_symlink()
        and (
            shipped is None
            or path in shipped
            or not {root / ".agents", root / ".claude"} & set(path.parents)
        )
    )


def unneeded_roles(intake: dict) -> set[str]:
    """Roles nothing in the project calls for."""
    leave = {"project-initializer"}  # its one task is done
    if not recipes(intake):
        return leave
    if not intake["project"].get("has_ui"):
        leave.add("frontend-engineer")
    server = intake["stack"].get("framework") == "nextjs"
    if (
        recipes(intake) <= SCREEN_ONLY
        and intake["project"].get("has_ui")
        and not server
    ):
        leave.add("backend-engineer")
    return leave


def unneeded_references(root: Path, intake: dict) -> list[str]:
    if not recipes(intake):
        return []
    true, purpose = facts(intake), intake["project"].get("purpose_id")
    leave = [f"{SKILL}/stack/{name}.md" for name, of in STACK.items() if not of & true]
    kind = (intake["project"].get("plugin") or {}).get("kind")
    for path in sorted((root / SKILL / "purpose").glob("*.md")):
        if kind and path.stem.startswith("plugin-"):
            if path.stem != PLUGIN_KINDS[kind]:
                leave.append(path.relative_to(root).as_posix())
            continue
        if (
            path.stem != "README"
            and path.stem.split("-")[0] != (purpose or "").split("-")[0]
        ):
            leave.append(path.relative_to(root).as_posix())
    return leave


def remove(root: Path, paths: list[str]) -> None:
    """Remove files and the table rows and list items that lead to them."""
    gone = {(root / path).resolve() for path in paths}
    link = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)|`([\w./-]+/[\w.-]+\.md)`")
    for document in documents(root):
        if document.resolve() in gone:
            continue
        text = _read(document)
        kept = []
        for line in text.splitlines(keepends=True):
            found = [
                href
                for href, path in link.findall(line)
                if (document.parent / (href or path)).resolve() in gone
            ]
            row = line.lstrip().startswith(("|", "- "))
            if any(found) and not row:
                name = document.relative_to(root)
                raise ValueError(
                    f"{name}: a sentence links a file that leaves: {line!r}"
                )
            leads = found and row
            if not leads:
                kept.append(line)
        if "".join(kept) != text:
            _save(document, "".join(kept))
    for path in paths:
        (root / path).unlink(missing_ok=True)


def point_to_template(root: Path, paths: list[str]) -> None:
    """In the references that stay, say where one that left is."""
    names = sorted(re.escape("/".join(path.split("/")[-2:])) for path in paths)
    if not names:
        return
    named = re.compile(rf"(?<![\w/-])(`?)({'|'.join(names)})\b")
    for document in documents(root):
        if root / SKILL not in document.parents:
            continue
        text = _read(document)
        told = named.sub(r"the template's \1\2", text)
        if told != text:
            _save(document, told)


def drop_roles(root: Path, leave: set[str]) -> None:
    common = root / COMMON
    data = json.loads(_read(common))
    data["roles"] = [r for r in data["roles"] if r["role_id"] not in leave]
    data["task_agents"] = [a for a in data["task_agents"] if a["agent_id"] not in leave]
    _write(common, data)
    for name in PROVIDERS:
        provider = json.loads(_read(root / name))
        for role in leave & set(provider.get("role_overrides", {})):
            del provider["role_overrides"][role]
        _write(root / name, provider)
    registry = root / "docs/99.templates/registry.json"
    data = json.loads(_read(registry))
    gone = {f".agents/roles/{role}.md" for role in leave}
    for profile in data["profiles"]:
        if isinstance(profile.get("targets"), list):
            profile["targets"] = [x for x in profile["targets"] if x not in gone]
    _write(registry, data)
    paths = [
        form.format(role)
        for role in leave
        for form in (".agents/roles/{}.md", *ADAPTERS)
    ]
    remove(root, sorted(path for path in paths if (root / path).is_file()))


def start_commands(package: Path) -> list[str]:
    """How each service generated in this package folder starts."""
    return [
        command.format(found.parent.name)
        for pattern, command in STARTS.items()
        for found in package.glob(pattern)
    ]


def example_settings(text: str) -> str:
    """The example environment file with the settings a generated service reads."""
    kept = [x for x in text.splitlines(keepends=True) if not x.startswith("# PORT=")]
    return (
        "".join(kept).rstrip("\n")
        + "\n\n# The generated service reads both from its environment, not from this file.\n"
        "# Use 0.0.0.0 as HOST inside a container.\nHOST=127.0.0.1\nPORT=8080\n"
    )


def _write(path: Path, data: dict) -> None:
    _save(path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def summary(
    intake: dict,
    bindings: dict,
    roles: list[str],
    starts: list[tuple[str, str]],
    lineage: dict | None = None,
) -> str:
    """What was chosen, for the README. The intake record stays its source."""
    project, stack, delivery = (intake[key] for key in ("project", "stack", "delivery"))
    chosen = sorted(set().union(*(LANGUAGES[recipe] for recipe in recipes(intake))))
    checks = sorted(
        {
            check["check_id"].removeprefix(f"{profile['profile_id']}-")
            for profile in bindings["profiles"]
            if profile["enabled"]
            for check in profile["checks"]
        }
    )
    if intake.get("quality", {}).get("secret_scan", "none") != "none":
        checks.append("secret-scan")
    if project.get("plugin"):
        checks.append("plugin-version")
    framework = stack.get("framework") or "none"
    design = project.get("design") or {}
    rows = {
        "언어": ", ".join(chosen) or "아직 고르지 않음",
        "프레임워크": "없음" if framework in ("none", "not selected") else framework,
        "목적": " / ".join(
            x
            for x in (
                project.get("purpose_id"),
                (project.get("plugin") or {}).get("kind"),
            )
            if x
        )
        or "아직 고르지 않음",
        "화면": "있음 (`DESIGN.md`를 따름)" if project.get("has_ui") else "없음",
        "디자인 시스템": {
            "hy": "`hy.design-system`",
            "other": design.get("other", {}).get("name"),
            "none": "없음. `DESIGN.md`의 원칙과 디자인 값을 씀",
        }[design.get("system", "hy")],
        "Git 전략": delivery.get("git_strategy") or "git-flow-lite",
        "배포 환경": delivery.get("deploy_environment") or "none",
        "검사": ", ".join(checks) or "없음",
        "구현 역할": ", ".join(r for r in roles if r in IMPLEMENTERS) or "없음",
    }
    if starts:
        places = (
            f"`{c}`" if folder == "." else f"`{folder}`에서 `{c}`"
            for folder, c in starts
        )
        rows["서비스 시작"] = (
            f"{', '.join(places)}. 환경 변수 `HOST`와 `PORT`를 읽고 `GET /health`에 답함"
        )
    if not project.get("has_ui"):
        del rows["디자인 시스템"]
    if version := (lineage or {}).get("version"):
        rows["시작한 템플릿"] = version
    elif last := (lineage or {}).get("last_version"):
        rows["시작한 템플릿"] = f"{last} 다음의 배포본. 아직 버전이 없던 때"
    listed = "".join(f"- {name}: {value}\n" for name, value in rows.items())
    told = (
        "고르지 않은 언어, 화면, Git 전략, 목적의 규칙과 자료는 이 저장소에\n"
        "없습니다. 나중에 필요해지면 이 프로젝트가 시작한 템플릿 배포본에서 가져옵니다."
        if chosen
        else "스택을 고르지 않아 모든 언어의 규칙과 자료가 남아 있습니다."
    )
    return f"#### Configuration\n\n초기화할 때 고른 값입니다. {told}\n\n{listed}\n"


IMPLEMENTERS = ("backend-engineer", "frontend-engineer")


def apply(root: Path, intake: dict) -> None:
    true = facts(intake)
    for document in documents(root):
        text = _read(document)
        fitted = fit(text, true, document.relative_to(root).as_posix())
        if fitted != text:
            _save(document, fitted)
    drop_roles(root, unneeded_roles(intake))
    leave = unneeded_references(root, intake)
    remove(root, leave)
    point_to_template(root, leave)
    readme = root / "README.md"
    text = _read(readme)
    binding = root / ".agents/config/stack-profile-bindings.json"
    roles = json.loads(_read(root / COMMON))["roles"]
    bindings = json.loads(_read(binding))
    folders = {p["package_root"] for p in bindings["profiles"] if p["enabled"]}
    starts = [(x, c) for x in sorted(folders) for c in start_commands(root / x)]
    if starts:
        example = root / ".env.example"
        _save(example, example_settings(_read(example)))
    record = root / LINEAGE
    lineage = json.loads(_read(record)) if record.is_file() else None
    stated = summary(intake, bindings, [r["role_id"] for r in roles], starts, lineage)
    if text.count(README_BEFORE) == 1:
        text = text.replace(README_BEFORE, stated + README_BEFORE)
    else:
        text = text.rstrip("\n") + "\n\n" + stated.rstrip("\n") + "\n"
    _save(readme, text)


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--record", type=Path, required=True)
    args = parser.parse_args()
    try:
        record = json.loads(_read(args.record))
        apply(args.root, record["intake"])
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Error: cannot fit the project to its choices: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
