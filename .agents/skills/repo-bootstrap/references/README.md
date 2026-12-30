---
title: "Repo Bootstrap Reference Index"
version: "1.2.4"
type: "governance/skill-reference"
status: "active"
owner: "Platform Engineer"
updated: "2026-12-30"
scope: {"subject": "Project-Template agent execution", "layer": "agent"}
---
# Repo Bootstrap Reference Index

## Purpose

The [Repo Bootstrap](../SKILL.md) Skill sends a reader here at step 1 of its initial setup, once intake names the stack recipes and the project purpose. This index says which researched references to read for that choice, and what the bootstrap generates from them; the procedure itself carries neither.

## Reference

### Which documents to read

Read the [Quality Tooling Policy](./quality-tooling.md) for every project. Then read the purpose document for the intake's `project.purpose_id`, listed in the [purpose index](./purpose/README.md), and the stack documents for each selected recipe, listed in the [stack index](./stack/README.md). Before relying on a document, compare its Review by date with today; when it has passed or a Refresh trigger has fired, follow the [Reference Refresh Procedure](./REFRESH.md) or record the document as stale in the owning Task.

| Purpose (`project.purpose_id`) | Purpose document | Supported stack recipes |
| --- | --- | --- |
| `desktop-app` | Desktop Application (`purpose/desktop-app.md`) | `tauri-application` |

| Stack recipe | Stack documents |
| --- | --- |
| `node-backend`, `web-frontend`, `expo-mobile` | TypeScript and JavaScript (`stack/typescript.md`) |
| `rust-backend` | Rust (`stack/rust.md`) |
| `tauri-application` | TypeScript and JavaScript (`stack/typescript.md`) and Rust (`stack/rust.md`) |

The bootstrap enforces the same mapping from its shared purpose catalog, which also holds each purpose's folder tree, layering rules and test layout. A purpose outside the list, a purpose without a recipe, or a recipe the purpose does not support is refused before any file changes.

### What generates now

Every recipe in the tables above and every purpose, `plugin` included, generate. The plugin frameworks `app-host`, `wxt`, `mcp`, `vite-plugin` and `gradle-plugin` are refused for any purpose other than `plugin`. Not generated, and set up by hand from the documents with a record in the owning Task: a Maven build, Kotlin Multiplatform and a Rust plugin of any kind.

### What the bootstrap generates

The stack recipe writes its manifests, sources, tests and quality configuration; the purpose adds its layer folders, each with one module that states its rule, and a monorepo moves every recipe under `apps/<recipe_id>/`, with one uv workspace root (`pyproject.toml`, one `uv.lock`) and one Cargo workspace root (`Cargo.toml` with resolver 3, one `Cargo.lock`) at the repository root for its Python and Rust packages; a JVM recipe keeps its own Gradle build and wrapper under `apps/<recipe_id>/`, and the catalog allows one JVM recipe per monorepo. The quality configuration follows these documents:

- TypeScript: `tsconfig.json` with `strict`, `noUncheckedIndexedAccess`, `isolatedModules` and `skipLibCheck`; an ESLint flat configuration through `defineConfig` and `globalIgnores`, typed through `typescript-eslint` `strictTypeChecked` and the project service, or for a Tauri frontend Oxlint with its type-aware rules and a test that proves they run; Biome, Oxfmt or Prettier as the only formatter; Vitest; `tsc --noEmit` as the type gate.
- Rust: edition 2024 with `rust-version = "1.85"`, a `rustfmt.toml` with `style_edition = "2024"`, a `[lints]` table with Clippy `all` at warn (CI denies warnings), and `unsafe_code` forbidden outside Tauri.

Deliberate differences from the documents, each from a real constraint observed on 2026-12-15: TypeScript is pinned to `~6.0` because `typescript-eslint` 8.76 and `eslint-config-next` 16.5 accept TypeScript below 6.1, except in a Tauri frontend, which has no ESLint and uses `~7.1`; Next.js and Expo stay on ESLint 9 because `eslint-config-next` and `eslint-config-expo` pull React and import plugins that accept ESLint up to 9, while the other recipes use ESLint 10; and the generated configuration turns on no formatting rule, so it needs no `eslint-config-prettier`. In a monorepo, a JavaScript or TypeScript recipe keeps its own `package.json` and lockfile under `apps/<recipe_id>/` rather than an npm workspace root, because the generated checks call each package's own `node_modules` tools and the catalog allows one such recipe per monorepo, so the repository still has one lockfile per ecosystem; and each package's format check runs in its own folder rather than once from the root, because the binding runs every check per profile. Ruff, mypy, Clippy `[lints]` and `rustfmt.toml` also stay in each member rather than in a root `[tool.ruff]` or `[workspace.lints]`, because each member is generated from its own recipe; and Rust packages sit under `apps/<recipe_id>/` beside the other recipes rather than under `crates/*`, so every recipe has one placement rule. Java and Kotlin, observed on 2026-12-15: google-java-format is pinned to 1.28.0 rather than 2.0.0, because Spotless runs it inside the Gradle daemon and 2.x needs JVM 21 while Gradle runs on the host JDK 17 (the user's decision 2-A); ktlint is pinned to 1.8.0 rather than 2.0.0, because Spotless 8.12 resolves only the old `com.pinterest.ktlint` group; Android `compileSdk` is 37 with minor level 1, because the Compose BOM 2026.12.00 requires API 37.1; Android lint runs on the JDK 25 toolchain, because lint must run on a JVM at least as new as the Java 21 target; every JVM build raises the Gradle daemon to a 1 GB metaspace and a 2 GB heap (4 GB for Android), because detekt's type resolution exhausted the default metaspace and Android dexing the default heap; a pure Kotlin module keeps the full package path in its folders rather than omitting the common root, so Java, Kotlin and Android share one layout; and a single-module build places its sources in `app/` for every framework, as the template's `stack/java.md` allows. Plugins: the app-host plugin's host API is an interface the plugin owns in `src/host.ts`, to be replaced by the host's typings package, because the generated tree names no host; the browser extension's minimum Firefox version should be 140 or later, since `web-ext lint` warns that the data-collection declaration needs Firefox 140 (and Firefox for Android 142); and the lockfile step runs npm without lifecycle scripts, because WXT's `postinstall` needs the packages the lock step does not install.

## Related Documents

- [Repo Bootstrap](../SKILL.md)
- [Project Initialization Intake](../../../../docs/00.workspace/03.process/0008-project-initialization-intake.md)
- [Environment Readiness](../../../../docs/00.workspace/05.environment/0002-environment-readiness.md)
