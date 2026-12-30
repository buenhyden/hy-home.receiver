---
title: "Purpose Reference: Desktop Application"
version: "1.0.4"
type: "governance/skill-reference"
status: "active"
owner: "Platform Engineer"
updated: "2026-12-30"
scope: {"subject": "Project-Template agent execution", "layer": "agent"}
---
# Purpose Reference: Desktop Application

## Purpose

A native-installed app for Windows, macOS and Linux. The main path here is Tauri 2
(Rust core + web frontend in TS). Its contract is the UI, the IPC command surface and the OS permissions.

The [Repo Bootstrap](../../SKILL.md) Skill sends a reader here at step 2 of the initial setup, when intake records the purpose `desktop-app`. This reference carries the researched, source-recorded detail that the procedure deliberately leaves out: current versions, folder layouts, configuration defaults and the reasons behind each choice. It records what the generated configuration follows; the procedure, not this reference, decides what runs.

## Reference

Researched and accessed 2026-12-15.

### Recommended tree (Tauri 2) [D1]
```
<root>/
  package.json  index.html  vite.config.ts  tsconfig.json  <lint config>
  src/                         # web frontend (see web-app.md SPA layout)
  src-tauri/
    Cargo.toml  build.rs  tauri.conf.json
    capabilities/default.json  # allow-list of commands/plugins per window
    icons/  gen/ (generated; schemas, mobile projects)
    src/main.rs                # desktop entry: calls app_lib::run()
    src/lib.rs                 # builder, plugin + command registration
    src/commands/              # #[tauri::command] fns: thin, validate input, call core
    src/core/                  # domain logic, no tauri imports (or a separate crate)
  tests/e2e/                   # WebDriver (tauri-driver) flows
```
For bigger apps, use a root Cargo workspace with `members = ["src-tauri", "crates/*"]` and keep
domain crates free of Tauri so you can test them without a webview.

### Layering and dependency direction
- Frontend -> IPC (`invoke`) -> `commands` -> `core`. The frontend never gets filesystem or shell
  access directly. Capabilities grant the minimum [D1].
- Treat the command layer as an API boundary. Validate every argument, return typed errors, and
  share types (for example, generate TS bindings from Rust with specta or ts-rs).
- Edit `lib.rs`, not `main.rs` [D1].

### Tests
- Rust: inline unit tests in `core`, integration tests in `tests/` for commands with a mock runtime.
- Frontend: Vitest with `invoke` mocked.
- E2E: WebDriver via `tauri-driver` on CI runners for each OS.

### Config, lint, format
- Two toolchains, two configs. The frontend uses Oxlint with type-aware rules, and Biome or Prettier as its formatter (stack/typescript.md).
  `src-tauri` uses rustfmt and clippy (stack/rust.md). Put a root `rustfmt.toml` and `[workspace.lints]`
  in the workspace if there is one.
- Check `gen/schemas` handling and git-ignore generated mobile projects unless you commit them on purpose.

### Anti-patterns
- Wildcard capabilities (`"permissions": ["fs:default", "shell:allow-execute"]` granted to every window).
- Business logic in `#[tauri::command]` functions or in `main.rs`. Duplicated types on both sides by hand.
- One formatter config trying to cover both TS and Rust.

### Stack matrix

| Concern | TypeScript | Python | Rust |
| --- | --- | --- | --- |
| Role | frontend in `src/` (Vite SPA) | not used in Tauri. Python desktop (Qt/PySide, Toga) follows the cli.md core rule with a `ui/` layer | `src-tauri/` core, commands, plugins |
| Lint/format | Oxlint (type-aware) + Biome or Prettier | Ruff (if a PySide app) | rustfmt + clippy -D warnings |
| Tests | Vitest + WebDriver e2e | pytest + pytest-qt | inline + `tests/` |
| Alternative | Electron (main/preload/renderer split, same layering idea) | PySide6 | egui/iced (pure Rust UI) |

#### JVM note (Java, Kotlin)

| Concern | Kotlin (Compose Multiplatform desktop) | Java (JavaFX) |
| --- | --- | --- |
| Layout | `shared/` UI module (`commonMain`) + `desktopApp/` with `main.kt` calling `application { Window { App() } }` [D2] | `src/main/java/<pkg>/{ui,core}`; FXML/CSS in `src/main/resources` |
| Layering | UI composables -> ViewModel/state -> core (no Compose imports) | controllers thin; core without `javafx.*` imports |
| Packaging | Compose Gradle plugin native distributions (jpackage based) | `org.openjfx` artifacts (JavaFX 27.0.1 on Maven Central) + jlink/jpackage |
| Lint/format, tests | the template's stack/kotlin.md; JUnit/kotest for core, Compose UI tests | the template's stack/java.md; JUnit for core, TestFX for UI (not re-checked) |

### Sources
- [D1] https://v2.tauri.app/start/project-structure/ (Tauri 2, updated 2026-12-06), accessed 2026-12-15
- `@tauri-apps/cli` 2.13.1 (npm registry), queried 2026-12-15
- Capability model: https://v2.tauri.app/security/capabilities/ (Tauri 2; capabilities grant or deny permissions per window or webview), accessed 2026-12-15
- [D2] https://kotlinlang.org/docs/multiplatform/compose-multiplatform-new-project.html (page dated 2026-10-01), accessed 2026-12-15
- JavaFX version: Maven Central `org/openjfx/javafx-controls`, queried 2026-12-15

### Applicability
Tauri 2.x desktop. Mobile targets: see mobile-app.md.

### Review by
2027-06-15

### Refresh trigger
Tauri 3, changes to the capability or permission format, or new official e2e tooling. Compose Multiplatform template changes or a JavaFX LTS change.

## Related Documents

- [Repo Bootstrap](../../SKILL.md)
- [Reference Index](../README.md)
- [Quality Tooling Policy](../quality-tooling.md)
- [Reference Refresh Procedure](../REFRESH.md)
- [Environment Readiness](../../../../../docs/00.workspace/05.environment/0002-environment-readiness.md)
