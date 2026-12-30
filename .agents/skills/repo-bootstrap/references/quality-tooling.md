---
title: "Quality Tooling Policy"
version: "1.0.4"
type: "governance/skill-reference"
status: "active"
owner: "Platform Engineer"
updated: "2026-12-30"
scope: {"subject": "Project-Template agent execution", "layer": "agent"}
---
# Quality Tooling Policy

## Purpose

The [Repo Bootstrap](../SKILL.md) Skill sends a reader here at step 2 of the initial setup, for every stack, before the formatter, linter and type checker are chosen. This reference carries the researched, source-recorded detail that the procedure deliberately leaves out: current versions, folder layouts, configuration defaults and the reasons behind each choice. It records what the generated configuration follows; the procedure, not this reference, decides what runs.

## Reference

Researched and accessed 2026-12-15.
Stack details: stack/*.md. Placement by purpose: purpose/*.md.

### Principles
1. Use one formatter per language, with no overlap. Lint rules that conflict with it are turned off.
2. Formatting is not reviewed. It is applied by the tool (`--write` locally, `--check` in CI).
3. Lint for bugs first, style second. The type checker is a separate gate, not a lint rule.
4. CI is the authority. Pre-commit hooks are a fast local mirror of a subset, never the only gate.
5. Pin tool versions in the lockfile (or `rev:`). Run upgrades as their own PR, because rule sets change
   (for example, Ruff 0.16 grew its default rules from 59 to 413 [Q4]).

### Per-stack policy

| Stack | Format | Lint (default -> strict) | Type-check | Rationale |
| --- | --- | --- | --- | --- |
| TypeScript | Biome, Oxfmt **or** Prettier (only one) | Biome recommended -> +nursery picks; or ESLint `tseslint.recommendedTypeChecked` -> `strictTypeChecked` + `stylisticTypeChecked` [Q2]; or Oxlint with `options.typeAware` (Tauri frontend) | `tsc --noEmit` (TS 7 native) with `strict` (6.0 default) + `noUncheckedIndexedAccess` -> + `exactOptionalPropertyTypes` [Q1] | Typed ESLint catches promise and any-leak bugs. Biome is one fast binary. Next/Expo need their ESLint configs [Q3] |
| Python | `ruff format` | Ruff default (>= 0.16) + `I` -> + `S`, `ANN`, `D`, `PL` [Q4] | mypy `strict` / pyright / ty 1.x (pick one gate) [Q6] | One Astral toolchain replaces Black, isort and flake8. The formatter does not sort imports, so run `ruff check --fix` first [Q5] |
| Rust | `cargo fmt` (rustfmt, `style_edition = "2024"`) | clippy defaults with `-D warnings` -> + `pedantic`, cherry-picked `restriction` [Q7] | compiler | Clippy says not to enable `restriction` as a whole group [Q7] |
| Java | Spotless + google-java-format (or palantir) | Error Prone built-ins + NullAway WARN -> NullAway ERROR, `-Werror`, Checkstyle (non-layout rules) [Q11] [Q12] | `javac` + NullAway (JSpecify `@NullMarked`) | Error Prone runs inside `compileJava`, so bugs fail the compile. PMD/SpotBugs are optional extras [Q13] |
| Kotlin | Spotless + ktlint (or ktfmt) | detekt `buildUponDefaultConfig` + baseline -> no baseline, `allWarningsAsErrors`; Android lint `abortOnError` -> `warningsAsErrors` [Q14] [Q15] | `kotlinc` (null safety built in) | detekt type resolution needs `detektMain`. detekt 1.x lags Kotlin 2.5 [Q14] |

#### ESLint vs Biome (TS)
- Choose ESLint when the framework ships a config (Next.js `eslint-config-next`, Expo `eslint-config-expo`)
  or when you need type-aware rules. Choose Biome for Vite, Node and libraries when speed
  and a single dependency matter more. A Tauri frontend uses Oxlint with type-aware rules on TS 7, and Oxfmt.
- ESLint 10 reads only flat config. Use `defineConfig` and `globalIgnores` from `eslint/config` [Q8].
- With Prettier, add `eslint-config-prettier/flat`. Do not use `eslint-plugin-prettier` [Q9].
- TS 7 caveat: typescript-eslint still needs the TS 6 API. Next documents an alias setup [Q3].

#### JVM (Java and Kotlin)
- One Spotless config in a `build-logic` convention plugin covers `java`, `kotlin` and `kotlinGradle`.
  `spotlessCheck` is wired into `check`. `ratchetFrom("origin/main")` only while adopting formatting on legacy code [Q11].
- Formatter owns layout. Checkstyle keeps naming/Javadoc/import rules only; detekt formatting (ktlint wrapper) stays off
  when Spotless runs ktlint.
- Static analysis gate per language: Java = Error Prone + NullAway; Kotlin = detekt (+ Android lint for Android modules).
  SpotBugs/PMD only when policy requires them, at default effort first.
- Baselines (detekt, Android lint) are an adoption ratchet with an exit date, like Ruff/mypy overrides.
- Version notes: Error Prone and Checkstyle 13+ need JDK 21+ to run, so CI builds on JDK 25 with a `release` target
  for older consumers [Q12] [Q13]. detekt 1.23.8 is built on Kotlin 2.0.21; Kotlin 2.5 builds use 2.0.0-alpha.8 or the CLI [Q14].

#### Plugins (host-specific gates)
Run the stack gates above plus the host's own validator; it is the authority for the manifest.

| Kind | Extra gate | Notes |
| --- | --- | --- |
| Claude Code plugin / marketplace | `claude plugin validate --strict <dir>` | Fails on unknown keys inside strict objects, `..` paths, reserved names [Q16] |
| Codex plugin | JSON Schema check of `plugin.json` against its `$schema` | No dedicated validator documented [Q17] |
| MCP server | tool-list snapshot test via the SDK client; stdout-clean check for stdio | Schemas generated from types, not hand-written |
| Browser extension | `wxt prepare` before `tsc`; `web-ext lint` on the Firefox build | Store policy checks |
| App-host plugin (Obsidian) | ESLint with the host plugin (`eslint-plugin-obsidianmd`) + typescript-eslint | Biome alone misses host rules |
| ESLint plugin | lint with `eslint-plugin-eslint-plugin` + `eslint-plugin-n` recommended; `RuleTester` | [Q18] |
| Gradle plugin | `validatePlugins` (from `java-gradle-plugin`), functional tests with `--configuration-cache` | |
| Any plugin | version equality check: host manifest == package manifest == tag | Fail the release job on mismatch |

### Where config lives
- Single project: a root config file per tool (`eslint.config.mjs` | `.oxlintrc.json`, `.oxfmtrc.json` | `biome.json`, `.prettierrc`,
  `pyproject.toml [tool.ruff]/[tool.mypy]/[tool.pytest]`, `rustfmt.toml`, `Cargo.toml [lints]`;
  JVM: `build-logic/` convention plugins, `config/checkstyle/`, `config/detekt/detekt.yml`, `.editorconfig` for ktlint, `lint.xml`).
- Monorepo: shared config packages or root config with inheritance (Biome `extends: "//"`, Ruff
  hierarchical config, Cargo `[workspace.lints]`). Formatting runs once from the root (see the template's purpose/monorepo.md).
- `.editorconfig` at the root for editors. Keep it consistent with the formatter's width and indent.

### CI usage (reference order, fail fast)
1. Install from the lockfile (`pnpm install --frozen-lockfile` | `uv sync --locked` | `cargo fetch --locked`;
   JVM: wrapper + `gradle/libs.versions.toml`, optional dependency locking / verification metadata).
2. Format check: `biome ci .`, `oxfmt --check` or `prettier --check .`; `ruff format --check`; `cargo fmt --all -- --check`; `./gradlew spotlessCheck`.
3. Lint: `eslint . --max-warnings=0`, `oxlint` or `biome ci`; `ruff check`; `cargo clippy --all-targets --all-features -- -D warnings`;
   `./gradlew detektMain detektTest lint` (Kotlin/Android), `checkstyleMain` (Java, if used).
4. Type-check: `tsc --noEmit` / `tsc -b`; `mypy` / `ty check` / `pyright`; JVM: `./gradlew compileJava compileTestJava`
   (Error Prone + NullAway run here) and Kotlin compile with `allWarningsAsErrors` in the strict profile.
   In practice `./gradlew check` runs steps 2 to 5 for JVM modules; keep it one CI step with `--continue`.
5. Tests: unit, then integration (see stack docs).
- Monorepo: run steps 3 to 5 per affected package (`turbo run ... --affected`). Gradle: build cache + configuration cache;
  run `:module:check` for affected projects.
- Optionally run `pre-commit run --all-files` in CI to keep hook and CI configs in step [Q10].

### Pre-commit placement
- Hooks run only fast, auto-fixing, staged-file steps: format, lint `--fix` on changed files, and secret
  scan. Type-check and tests stay in CI (or pre-push) because they need the whole program.
- Tool choice: `pre-commit` (one root configuration file, polyglot, `repo: local` hooks
  for project scripts) [Q10]. `lefthook` (npm 2.3.3) for JS-heavy repos. `lint-staged` with husky
  only when the repo is pure JS.
- Use `repo: local` hooks that call the project-pinned tool (`uv run ruff`, `pnpm exec biome`) so the hook
  and CI share one version. Note that `language: system` is being renamed to `unsupported` [Q10].
- JVM: a `repo: local` hook calling `./gradlew spotlessApply` is slow on cold daemons; prefer `spotlessCheck` at
  pre-push or CI only. Do not add Spotless's own `spotlessInstallGitPrePushHook` next to pre-commit (one hook system) [Q11].
- In a derived project from this template, reuse the existing hook entry point. Do not add a second hook system.

### Defaults vs strict: when to choose strict
- Strict by default for libraries, CLIs and new services (low cost at the start, expensive to retrofit).
- Default profile for apps that adopt existing code, prototypes, or generated code. Plan a ratchet
  (per-module overrides, `ignore_errors`, baseline files) with an exit date.

### Sources
- [Q1] https://devblogs.microsoft.com/typescript/announcing-typescript-6-0/ (TS 6.0, 2026-03-23) and https://www.typescriptlang.org/tsconfig/, accessed 2026-12-15
- [Q2] https://typescript-eslint.io/getting-started/typed-linting/ (typescript-eslint 8.76.0), accessed 2026-12-15
- [Q3] https://nextjs.org/docs/app/api-reference/config/eslint (Next 16.x) and https://docs.expo.dev/guides/using-eslint/ (Expo SDK 53+), accessed 2026-12-15
- [Q4] https://astral.sh/blog/ruff-v0.16.0 (Ruff 0.16, 2026-07-23), accessed 2026-12-15
- [Q5] https://docs.astral.sh/ruff/formatter/ (Ruff 0.17.x), accessed 2026-12-15
- [Q6] https://mypy.readthedocs.io/en/stable/existing_code.html (mypy 2.4.1) and https://astral.sh/blog/ty (ty 1.0, 2026-12-01), accessed 2026-12-15
- [Q7] https://doc.rust-lang.org/clippy/lints.html (Clippy stable), accessed 2026-12-15
- [Q8] https://eslint.org/docs/latest/use/configure/configuration-files (ESLint 10.17.0), accessed 2026-12-15
- [Q9] https://prettier.io/docs/integrating-with-linters (Prettier 3.x), accessed 2026-12-15
- [Q10] https://pre-commit.com/ (pre-commit 4.7.0), accessed 2026-12-15
- Biome 2.6: https://biomejs.dev/blog/ and https://biomejs.dev/guides/big-projects/, accessed 2026-12-15
- [Q11] https://github.com/diffplug/spotless/blob/main/plugin-gradle/README.md (Spotless 8.12.0), accessed 2026-12-15
- [Q12] https://errorprone.info/docs/installation (Error Prone 2.54.0) and https://github.com/uber/NullAway (0.14.4), accessed 2026-12-15
- [Q13] https://checkstyle.org/ (14.5.0) and https://pmd.github.io/ (7.30.0), accessed 2026-12-15
- [Q14] https://detekt.dev/docs/introduction/compatibility and https://detekt.dev/docs/gettingstarted/gradle (detekt 1.23.8 / 2.0.0-alpha.8), accessed 2026-12-15
- [Q15] https://developer.android.com/studio/write/lint (Android lint, AGP 9.5), accessed 2026-12-15
- [Q16] https://code.claude.com/docs/en/plugins-reference (Claude Code plugin validate), accessed 2026-12-15
- [Q17] https://developers.openai.com/plugins/build/plugins (Codex plugin packaging), accessed 2026-12-15
- [Q18] https://eslint.org/docs/latest/extend/plugins (ESLint 10.17.0), accessed 2026-12-15

### Applicability
The versions listed in the stack documents. Policy principles 1 to 5 hold independent of version.

### Review by
2027-06-15

### Refresh trigger
Any refresh trigger in a stack document. A new default rule set in Ruff, ESLint, Biome or Clippy.
pre-commit removing the `system` alias. A plugin host adding or changing its validator. detekt 2.0 stable. Spotless support for ktlint 2.x coordinates.

## Related Documents

- [Repo Bootstrap](../SKILL.md)
- [Reference Index](README.md)
- [Reference Refresh Procedure](REFRESH.md)
- [Environment Readiness](../../../../docs/00.workspace/05.environment/0002-environment-readiness.md)
