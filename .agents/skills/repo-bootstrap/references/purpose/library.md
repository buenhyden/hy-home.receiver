---
title: "Purpose Reference: Library"
version: "1.0.2"
type: "governance/skill-reference"
status: "active"
owner: "Platform Engineer"
updated: "2026-12-22"
scope: {"subject": "Project-Template agent execution", "layer": "agent"}
---
# Purpose Reference: Library

## Purpose

Code that other code imports. Its contract is the public API and the semver promise.
It has no process entry point, no global config and no logging setup.

The [Repo Bootstrap](../../SKILL.md) Skill sends a reader here at step 2 of the initial setup, when intake records the purpose `library`. This reference carries the researched, source-recorded detail that the procedure deliberately leaves out: current versions, folder layouts, configuration defaults and the reasons behind each choice. It records what the generated configuration follows; the procedure, not this reference, decides what runs.

## Reference

Researched and accessed 2026-12-15.

### Recommended tree (generic)
```
<root>/
  README.md  CHANGELOG.md  LICENSE
  <manifest>            # package.json | pyproject.toml | Cargo.toml
  src/                  # public API surface + internal modules
    <public entry>      # index.ts | <pkg>/__init__.py | lib.rs
    internal/           # not exported (TS: not in "exports"; Py: _private; Rust: pub(crate))
  tests/                # behaviour tests against the public API
  examples/             # runnable usage, compiled/run in CI
  docs/                 # optional; API docs are generated
```

### Layering and dependency direction
- public API -> core logic -> small internal helpers. Never the other way round.
- No dependency on frameworks, network or filesystem unless that is the library's purpose.
  Take I/O as parameters (dependency injection) so the caller decides.
- Keep the dependency count minimal. Use peer dependencies (TS) or wide version ranges
  (Python, Rust) for things the host already provides.
- Export explicitly: TS `exports` map [L1], Python `__all__` plus `py.typed` [L2],
  Rust `pub use` re-exports in `lib.rs`.

### Tests
- Unit tests for the internals. Contract tests in `tests/` that import only the public API,
  the same way a consumer would (Python with the src layout imports the installed package [L3].
  Rust `tests/` can reach only `pub` items [L4]).
- Run doctests and examples in CI (`cargo test` runs examples and doc tests. Use
  pytest `--doctest-modules` if you rely on them).
- Test against the oldest and newest supported runtime (`requires-python`, `engines`, `rust-version`).

### Config, lint and format placement
- One config at the package root. Strict profile by default, because a published API
  is expensive to fix later: TS `strictTypeChecked` plus `exactOptionalPropertyTypes`,
  Python `mypy strict` (or ty) plus Ruff `D` for the public API, Rust `clippy::pedantic` plus `missing_docs`.
- Emit types: TS `declaration: true`. Python `py.typed`. Rust gets this by nature.

### Anti-patterns
- Reading env vars or config files inside the library. Configuring the root logger or `console` output.
- Exporting everything ("barrel of everything"). Deep-import paths that consumers depend on.
- Pinning exact dependency versions in a library manifest. Bundling heavy deps.
- Tests that import internals only, so the public contract is untested.

### Stack matrix

| Concern | TypeScript | Python | Rust |
| --- | --- | --- | --- |
| Scaffold | `package.json` with `"type":"module"`, `exports`, build to `dist/` (tsc or tsdown) | `uv init --lib` (src layout, `py.typed`, `uv_build`) [L2] | `cargo new --lib` |
| Public surface | `exports` map, no barrel re-exporting internals [L1] | `src/<pkg>/__init__.py`, `__all__` | `lib.rs` + `pub use` |
| Tests | Vitest, `*.test.ts` + `tests/` contract tests | pytest `tests/`, importlib mode [L3] | inline `#[cfg(test)]` + `tests/` [L4] |
| Lint/format | Biome or ESLint+tseslint strict; one formatter | Ruff (default + I, D, ANN) | rustfmt + clippy pedantic, `missing_docs` |
| Types | `tsc --noEmit`, `declaration` | mypy strict / ty | compiler |

#### JVM matrix (Java, Kotlin)

| Concern | Java | Kotlin |
| --- | --- | --- |
| Scaffold | `gradle init --type java-library --dsl kotlin`; `java-library` plugin | `gradle init --type kotlin-library`; `kotlin("jvm")` + `explicitApi()` |
| Public surface | `api` vs `implementation` deps; `module-info.java` or `Automatic-Module-Name`; internals in non-exported packages | `public` only where intended (`explicitApi`), `internal` for the rest |
| Tests | JUnit 6 (Jupiter) + AssertJ in `src/test/java` | JUnit 6 + kotlin.test, or kotest |
| Lint/format | Spotless gjf; Error Prone + NullAway ERROR; Checkstyle Javadoc on public API | Spotless ktlint; detekt without baseline; `allWarningsAsErrors` |
| Types / target | toolchain 25, `options.release = 17` (or 21) for reach | `jvmToolchain(25)`, `jvmTarget` matching the Java release |
| Publish | `withSourcesJar()`/`withJavadocJar()`, signing, Central Portal via community plugin (JReleaser or vanniktech) [L5] | same; Dokka for API docs |

### Sources
- [L1] https://turborepo.dev/docs/crafting-your-repository/structuring-a-repository (`exports` over `main`, no barrels; Turborepo 2.x), accessed 2026-12-15
- [L2] https://docs.astral.sh/uv/concepts/projects/init/ (uv 0.13.x), accessed 2026-12-15
- [L3] https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/ and https://docs.pytest.org/en/stable/explanation/goodpractices.html (pytest 9.x), accessed 2026-12-15
- [L4] https://doc.rust-lang.org/cargo/guide/project-layout.html (Cargo stable), accessed 2026-12-15
- [L5] https://central.sonatype.org/publish/publish-portal-gradle/ (no official Sonatype Gradle plugin), accessed 2026-12-15

### Applicability
Any package consumed as a dependency. For an internal-only monorepo package, relax publishing
concerns (changelog, semver) and follow monorepo.md.

### Review by
2027-06-15

### Refresh trigger
Changes to packaging metadata (PEP for Python packaging, Node `exports` semantics, Cargo publish rules).
A major version of uv, TS or Cargo that changes library scaffolding. An official Sonatype Gradle plugin for the Central Portal.

## Related Documents

- [Repo Bootstrap](../../SKILL.md)
- [Reference Index](../README.md)
- [Quality Tooling Policy](../quality-tooling.md)
- [Reference Refresh Procedure](../REFRESH.md)
- [Environment Readiness](../../../../../docs/00.workspace/05.environment/0002-environment-readiness.md)
