---
title: "Purpose Reference: Monorepo"
version: "1.0.2"
type: "governance/skill-reference"
status: "active"
owner: "Platform Engineer"
updated: "2026-12-22"
scope: {"subject": "Project-Template agent execution", "layer": "agent"}
---
# Purpose Reference: Monorepo

## Purpose

Several deployables and shared packages in one repository with one lockfile per ecosystem.
Its contract is package boundaries, task orchestration and shared tooling.

The [Repo Bootstrap](../../SKILL.md) Skill sends a reader here at step 2 of the initial setup, when intake records the purpose `monorepo`. This reference carries the researched, source-recorded detail that the procedure deliberately leaves out: current versions, folder layouts, configuration defaults and the reasons behind each choice. It records what the generated configuration follows; the procedure, not this reference, decides what runs.

## Reference

Researched and accessed 2026-12-15.

### Recommended tree
```
<root>/
  package.json (private, scripts -> turbo)  pnpm-workspace.yaml  turbo.json   # TS
  pyproject.toml ([tool.uv.workspace])  uv.lock                               # Python
  Cargo.toml ([workspace])  Cargo.lock  rustfmt.toml                          # Rust
  apps/<app>/          # deployables: web, mobile, desktop, services
  packages/<pkg>/      # shared libraries + tooling packages (TS/Python)
  crates/<crate>/      # Rust members (Cargo recommends flat crates/*) [N2]
  tooling/ or packages/config-*   # shared lint/ts configs as packages
```

### Workspace declaration
- TS: pnpm uses `pnpm-workspace.yaml` (`packages: ["apps/*", "packages/*"]`). npm, yarn and bun use
  root `package.json` `workspaces` [N1]. The root is `"private": true`, has `turbo` in devDependencies,
  and pins the package manager [N1].
- Python: `[tool.uv.workspace] members = ["packages/*", "apps/*"]`. One `uv.lock` [N3].
- Rust: a virtual manifest with `members = ["crates/*"]` and `resolver = "3"`, sharing
  `[workspace.package]`, `[workspace.dependencies]` and `[workspace.lints]` [N2].

### Boundaries and dependency direction
- `apps/* -> packages/*`. Never `packages -> apps`, and never app -> app.
- Packages are consumed through their manifest name (`@repo/ui`, `workspace:*`), never through `../`
  paths into another package [N1].
- Each package declares its own `exports`. Prefer `exports`/`imports` over `tsconfig.paths`. Avoid barrel files [N1].
- Do not nest packages inside packages. Turborepo does not support `packages/**` recursive globs.
  Use one level, or a `packages/group/*` folder without a package.json [N1].

### Shared lint/format/type config
- TS: shared `@repo/typescript-config` (base, node and react tsconfig JSONs) and
  `@repo/eslint-config` (flat config arrays) packages. Each package has its own
  `tsconfig.json` and `eslint.config.mjs` that extend them. Turborepo calls a root tsconfig
  usually unnecessary [N1].
  Biome alternative: a root `biome.json` and package-level `biome.json` files with `"extends": "//"` [N4].
- Python: one `[tool.ruff]` at the root. Ruff config is hierarchical, so a package can add a
  `ruff.toml` with `extend = "../../pyproject.toml"`. Put mypy/ty config at the root.
- Rust: `[workspace.lints]` plus `[lints] workspace = true` in each crate. One root `rustfmt.toml` [N2].
- Formatting runs once from the root over the whole tree. Lint and type-check run per package
  through the task runner (cached).

### Tests
- Every package owns its tests. Root CI runs `turbo run lint typecheck test --affected` (or
  `--filter=...[origin/main]`), `uv run --all-packages pytest`, and `cargo test --workspace`.
- Cross-package integration and e2e tests live in the consuming app or in a dedicated `apps/e2e`.

### Anti-patterns
- One root `package.json` holding every dependency. Phantom dependencies (imports that are not declared).
- Reaching across package boundaries with relative paths. Packages nested in packages.
- Per-package copies of lint rules that drift. Several formatters, or different formatter versions, across packages.
- Several lockfiles for the same ecosystem.

### Stack matrix

| Concern | TypeScript | Python | Rust |
| --- | --- | --- | --- |
| Workspace | pnpm workspace + Turborepo [N1] | uv workspace [N3] | Cargo workspace [N2] |
| Shared deps | `catalog:` (pnpm) / root devDeps for tools | root `[dependency-groups]` | `[workspace.dependencies]` |
| Shared lint | `@repo/eslint-config` package or root `biome.json` + `extends: "//"` [N4] | root `[tool.ruff]`, hierarchical override | `[workspace.lints]` |
| Shared types cfg | `@repo/typescript-config` | root mypy/ty config | n/a |
| Task runner | turbo (cache, `--affected`) | `uv run --package` | cargo `--workspace` / `-p` |

Polyglot repos: keep each ecosystem's workspace root at the repo root (they coexist), and run a single
pre-commit/lefthook config that dispatches by file type (see quality-tooling.md).

#### JVM (Gradle multi-project and composite builds)

| Concern | Gradle |
| --- | --- |
| Workspace | one `settings.gradle.kts` with `include(...)`; no sources in the root project [N5] |
| Shared deps | one `gradle/libs.versions.toml`; a platform (BOM) project where versions must be enforced [N6] |
| Shared build logic | `build-logic/` included build (`pluginManagement { includeBuild("build-logic") }`) with convention plugins, not `buildSrc` [N5] |
| Composite builds | `includeBuild("../other-repo")` to develop against a sibling build without publishing |
| Task runner | Gradle itself: build cache, configuration cache, `:module:check`; avoid `allprojects {}` |

Polyglot repo with a TS or Python workspace: the Gradle root and the pnpm/uv roots coexist at the repo root;
Gradle ignores non-included directories.

### Sources
- [N1] https://turborepo.dev/docs/crafting-your-repository/structuring-a-repository (Turborepo 2.x; turbo 2.11.14 on npm), accessed 2026-12-15
- [N2] https://doc.rust-lang.org/cargo/reference/workspaces.html (Cargo stable), accessed 2026-12-15
- [N3] https://docs.astral.sh/uv/concepts/projects/workspaces/ (uv 0.13.x; `members` is required and takes globs, `exclude` is optional), accessed 2026-12-15
- [N4] https://biomejs.dev/guides/big-projects/ (Biome 2.x), accessed 2026-12-15
- [N5] https://docs.gradle.org/current/userguide/best_practices_structuring_builds.html (Gradle 9.9.4), accessed 2026-12-15
- [N6] https://docs.gradle.org/current/userguide/version_catalogs.html (Gradle 9.9.4), accessed 2026-12-15

### Applicability
pnpm >= 9 (npm shows 12.29.0), Turborepo 2.x, uv workspaces, Cargo resolver 3. Nx and other runners
follow the same boundary rules with a different task config.

### Review by
2027-06-15

### Refresh trigger
A Turborepo major or a change to its structure guidance, pnpm catalog or workspace changes, uv workspace
changes (uv 0.14/1.0), or Biome nested-config changes. Gradle 10 or a change to Gradle build-structuring best practices.

## Related Documents

- [Repo Bootstrap](../../SKILL.md)
- [Reference Index](../README.md)
- [Quality Tooling Policy](../quality-tooling.md)
- [Reference Refresh Procedure](../REFRESH.md)
- [Environment Readiness](../../../../../docs/00.workspace/05.environment/0002-environment-readiness.md)
