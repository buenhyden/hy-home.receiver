---
title: "Stack Reference: Python"
version: "1.0.3"
type: "governance/skill-reference"
status: "active"
owner: "Platform Engineer"
updated: "2026-12-28"
scope: {"subject": "Project-Template agent execution", "layer": "agent"}
---
# Stack Reference: Python

## Purpose

The [Repo Bootstrap](../../SKILL.md) Skill sends a reader here at step 2 of the initial setup, when intake selects the `python-backend` recipe. This reference carries the researched, source-recorded detail that the procedure deliberately leaves out: current versions, folder layouts, configuration defaults and the reasons behind each choice. It records what the generated configuration follows; the procedure, not this reference, decides what runs.

## Reference

Researched and accessed 2026-12-15.

### Version snapshot (PyPI, 2026-12-15)

| Tool | Version | Note |
| --- | --- | --- |
| uv | 0.13.15 | `uv init` builds with `uv_build` and uses the src layout for apps and libs [P1] |
| ruff | 0.17.7 | 0.16 (2026-07-23) grew the default rule set from 59 to 413 rules [P3] |
| mypy | 2.4.1 | `strict = true` is the stated goal for new code [P6] |
| pyright | 1.1.414 | |
| ty (Astral) | 1.4.0 | 1.0 stable on 2026-12-01 ("ready to recommend for production") [P7] |
| pytest | 9.2.0 | native TOML config (`[tool.pytest]`, `pytest.toml`) since 9.0 [P5] |
| fastapi | 0.168.1 | |
| pre-commit | 4.7.0 | |

### Project layout (uv)

`uv init <name>` makes a packaged application with the src layout and a `[project.scripts]` entry.
`uv init --lib` adds `py.typed`. `--no-package` makes a flat `main.py` script project.
The build backend is `uv_build>=0.13.15,<0.14` [P1].

```
<project>/
  pyproject.toml   uv.lock   .python-version   README.md
  src/<pkg>/__init__.py   (py.typed for libraries)
  tests/
    conftest.py
    unit/   integration/
```

- Use the src layout for anything you install, test or publish. It stops the
  working tree from shadowing the installed package and makes packaging mistakes
  show up early [P2]. Flat layout is acceptable only for scripts you never install,
  or notebooks [P2].
- Commit `uv.lock` for applications and services. Libraries commit it too, for
  reproducible dev, but never pin runtime dependencies exactly.
- Put dev tools in `[dependency-groups] dev = [...]` (PEP 735), not in extras.

### pyproject skeleton

```toml
[project]
name = "example"
requires-python = ">=3.14"
dependencies = []

[dependency-groups]
dev = ["ruff", "pytest", "mypy"]   # or "ty"

[build-system]
requires = ["uv_build>=0.13.15,<0.14"]
build-backend = "uv_build"

[tool.ruff]
line-length = 88          # Black-compatible width; say it explicitly
target-version = "py314"

[tool.ruff.lint]
# Ruff >= 0.16 default (413 rules incl. F, E, B, UP, RUF) is a good baseline [P3].
extend-select = ["I", "SIM", "PT", "C4", "TC", "N"]
# strict option: add "S", "ANN", "D", "PL", "PTH"
# formatter conflicts to avoid: W191, COM812, COM819, Q000-Q004 [P4]

[tool.ruff.format]
docstring-code-format = true

[tool.pytest]                        # pytest >= 9 native TOML [P5]
testpaths = ["tests"]
addopts = ["--import-mode=importlib", "-ra"]
strict = true                        # pytest 9 strict mode, optional

[tool.mypy]
strict = true
```

### Ruff policy

- One tool for lint, format and import sort. The formatter does not sort imports.
  Run `ruff check --fix` (with `I` selected) before `ruff format` [P4].
- The formatter is a drop-in Black replacement. It matches Black on over 99.9% of lines in
  Django and Zulip [P4]. Do not also run Black, isort or flake8.
- Default vs strict:
  - Default: keep Ruff's built-in default plus `I`. If an older repo needs the pre-0.16
    set, use `select = ["E4","E7","E9","F"]` [P3].
  - Strict: add security (`S`), annotations (`ANN`), docstrings (`D`, libraries only) and Pylint (`PL`).
    Ignore per file under `tests/**` (for example `S101`).
- The Ruff docs describe rule categories (correctness, suspicious, style, and so on) as a
  preview feature [P8]. Do not depend on them until they are stable.

### Type checking

| Checker | Use when |
| --- | --- |
| mypy `strict = true` | the conservative default. Plugin ecosystem (pydantic, django). Incremental adoption with per-module overrides [P6] |
| pyright (basic or strict) | VS Code/Pylance users. Fast. Good inference |
| ty 1.x | new projects that already use uv and ruff and want speed. Claims 95% typing-conformance pass vs 57% for mypy [P7] (vendor figure) |

Pick one gating checker in CI. New code is strict from day one. In legacy code, enable
`strict` and turn off modules with `ignore_errors` overrides [P6].

### Tests (pytest)

- Keep tests outside the package in `tests/`. Use `--import-mode=importlib` for new projects [P5b].
  Test against the installed package: `uv sync`, then `uv run pytest`.
- Split `tests/unit` (no I/O) from `tests/integration` (DB, network, containers) and
  mark the slow ones. Shared fixtures go in `tests/conftest.py`.
- Config precedence: `pytest.toml` > `pytest.ini` > `pyproject.toml` > `tox.ini` > `setup.cfg`.
  The first match wins and files are never merged [P5].

### FastAPI service structure

The FastAPI "bigger applications" layout is `app/main.py`, `app/dependencies.py`,
`app/routers/*.py` (one `APIRouter` each) and `app/internal/`, with routers
mounted through `include_router` [P9]. Set `[tool.fastapi] entrypoint = "app.main:app"`
in pyproject [P9]. For a governed template, put it under the src layout and layer it
(see purpose/service.md):

```
src/<svc>/
  main.py            # create_app(), include_router, lifespan
  config.py          # pydantic-settings Settings, env only
  api/routers/       # HTTP: request/response schemas, Depends
  domain/            # entities, services, ports (no FastAPI import)
  infra/             # db, repositories, external clients (implements ports)
tests/unit  tests/integration (httpx AsyncClient / TestClient)
```

### Anti-patterns

- `requirements.txt` as the source of truth next to pyproject. `setup.py` for new projects.
- Black + isort + flake8 + Ruff all configured at once. `ruff format` without the `I` fix.
- Tests inside `src/` that ship in the wheel without meaning to. Relying on the cwd for imports
  (`prepend` mode with no install).
- Global `# type: ignore`. `ignore_missing_imports = true` at the top level instead of per module.

### Sources
- [P1] https://docs.astral.sh/uv/concepts/projects/init/ (uv 0.13.x), accessed 2026-12-15
- [P2] https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/ (PyPA, undated), accessed 2026-12-15
- [P3] https://astral.sh/blog/ruff-v0.16.0 (Ruff 0.16, 2026-07-23), accessed 2026-12-15
- [P4] https://docs.astral.sh/ruff/formatter/ (Ruff 0.17.x), accessed 2026-12-15
- [P5] https://docs.pytest.org/en/stable/reference/customize.html (pytest 9.x), accessed 2026-12-15
- [P5b] https://docs.pytest.org/en/stable/explanation/goodpractices.html (pytest 9.x), accessed 2026-12-15
- [P6] https://mypy.readthedocs.io/en/stable/existing_code.html (mypy 2.4.1), accessed 2026-12-15
- [P7] https://astral.sh/blog/ty and https://simonwillison.net/2026/Dec/1/ty/ (ty 1.0, 2026-12-01), accessed 2026-12-15
- [P8] https://docs.astral.sh/ruff/linter/ and https://docs.astral.sh/ruff/rules/ (Ruff 0.17.x), accessed 2026-12-15
- [P9] https://fastapi.tiangolo.com/tutorial/bigger-applications/ (FastAPI 0.16x), accessed 2026-12-15
- Versions: PyPI JSON API, queried 2026-12-15

### Applicability
Python >= 3.14, uv >= 0.12 (apps get a build system), Ruff >= 0.16 (new defaults),
pytest >= 9 (native TOML), mypy >= 2 or ty >= 1. Older Ruff: the default set is E4/E7/E9/F.

### Review by
2027-06-15

### Refresh trigger
uv 0.14 or 1.0 (the `uv_build` bound changes). Ruff 0.18 or 1.0, or rule categories leaving preview.
A ty major release or a mypy major. pytest 10. FastAPI 1.0.

## Related Documents

- [Repo Bootstrap](../../SKILL.md)
- [Reference Index](../README.md)
- [Quality Tooling Policy](../quality-tooling.md)
- [Reference Refresh Procedure](../REFRESH.md)
- [Environment Readiness](../../../../../docs/00.workspace/05.environment/0002-environment-readiness.md)
