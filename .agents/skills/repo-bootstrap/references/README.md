---
title: "Repo Bootstrap Reference Index"
version: "1.2.2"
type: "governance/skill-reference"
status: "active"
owner: "Platform Engineer"
updated: "2026-12-25"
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
| `library` | Library (`purpose/library.md`) | `node-backend`, `python-backend`, `rust-backend`, `java-jvm`, `kotlin-jvm` |
| `service` | Service (`purpose/service.md`) | `node-backend`, `python-backend`, `rust-backend`, `java-jvm` (Spring Boot), `kotlin-jvm` (Ktor) |
| `cli` | CLI Tool (`purpose/cli.md`) | `node-backend`, `python-backend`, `rust-backend`, `java-jvm` and `kotlin-jvm` (picocli) |
| `web-app` | Web Application (`purpose/web-app.md`) | `web-frontend` (Vite or Next.js) |
| `mobile-app` | Mobile Application (`purpose/mobile-app.md`) | `expo-mobile`, `android-kotlin` |
| `desktop-app` | Desktop Application (`purpose/desktop-app.md`) | `tauri-application` |
| `monorepo` | Monorepo (`purpose/monorepo.md`) | every recipe, one per ecosystem, each under `apps/<recipe_id>/` |
| `plugin` | Plugin (`purpose/plugin.md`) and one `purpose/plugin-*.md` per kind | one recipe per kind, below |

| Stack recipe | Stack documents |
| --- | --- |
| `node-backend`, `web-frontend`, `expo-mobile` | TypeScript and JavaScript (`stack/typescript.md`) |
| `python-backend` | Python (`stack/python.md`) |
| `rust-backend` | Rust (`stack/rust.md`) |
| `tauri-application` | TypeScript and JavaScript (`stack/typescript.md`) and Rust (`stack/rust.md`) |
| `java-jvm` | Java (`stack/java.md`); also the Gradle and toolchain rules for every JVM recipe |
| `kotlin-jvm`, `android-kotlin` | Kotlin (`stack/kotlin.md`) and Java (`stack/java.md`) |

<!-- only:plugin:start -->
| Plugin kind (`project.plugin.kind`) | Kind document | Host fields | Stack recipe and framework |
| --- | --- | --- | --- |
| `agent-plugin` | `purpose/plugin-agent.md` | `host`: `claude-code` or `codex` for a declarative bundle; any other host for an in-process Python plugin, which also needs `entry_point_group` | bundle: `node-backend` or `python-backend`; in-process: `python-backend` |
| `mcp-server` | `purpose/plugin-mcp.md` | none | `python-backend`, or `web-frontend` with framework `mcp` (TypeScript SDK v2) |
| `app-host-plugin` | `purpose/plugin-app-host.md` | `host`, `min_host_version` | `web-frontend` with framework `app-host` |
| `browser-extension` | `purpose/plugin-browser-extension.md` | `min_host_version` (Firefox) | `web-frontend` with framework `wxt` |
| `build-tool-plugin` | `purpose/plugin-build-tool.md` | none | `node-backend` (ESLint plugin), `web-frontend` with framework `vite-plugin` (Vite plugin) or `kotlin-jvm` with framework `gradle-plugin` |
<!-- only:plugin:end -->

The bootstrap enforces the same mapping from its shared purpose catalog, which also holds each purpose's folder tree, layering rules and test layout. A purpose outside the list, a purpose without a recipe, or a recipe the purpose does not support is refused before any file changes.

### What generates now

Every recipe in the tables above and every purpose, `plugin` included, generate. The plugin frameworks `app-host`, `wxt`, `mcp`, `vite-plugin` and `gradle-plugin` are refused for any purpose other than `plugin`. Not generated, and set up by hand from the documents with a record in the owning Task: a Maven build, Kotlin Multiplatform and a Rust plugin of any kind.

### What the bootstrap generates

The stack recipe writes its manifests, sources, tests and quality configuration; the purpose adds its layer folders, each with one module that states its rule, and a monorepo moves every recipe under `apps/<recipe_id>/`, with one uv workspace root (`pyproject.toml`, one `uv.lock`) and one Cargo workspace root (`Cargo.toml` with resolver 3, one `Cargo.lock`) at the repository root for its Python and Rust packages; a JVM recipe keeps its own Gradle build and wrapper under `apps/<recipe_id>/`, and the catalog allows one JVM recipe per monorepo. The quality configuration follows these documents:

- TypeScript: `tsconfig.json` with `strict`, `noUncheckedIndexedAccess`, `isolatedModules` and `skipLibCheck`; an ESLint flat configuration through `defineConfig` and `globalIgnores`, typed through `typescript-eslint` `strictTypeChecked` and the project service; Biome or Prettier as the only formatter; Vitest; `tsc --noEmit` as the type gate. <!-- only:javascript,typescript -->
- Python: the `uv_build` backend; Ruff for format and lint with the default rule set plus `I`, `SIM`, `PT`, `C4`, `TC` and `N`; mypy `strict = true` with `explicit_package_bases` as the single type gate, so test layers may each hold a `conftest.py` without becoming packages; pytest from `tests/` with `--import-mode=importlib`. <!-- only:python -->
- Rust: edition 2024 with `rust-version = "1.85"`, a `rustfmt.toml` with `style_edition = "2024"`, a `[lints]` table with Clippy `all` at warn (CI denies warnings), and `unsafe_code` forbidden outside Tauri. <!-- only:rust -->
- Java and Kotlin: one Gradle Kotlin DSL build with a single `app/` module, `gradle/libs.versions.toml`, convention plugins in an included `build-logic` build, the foojay resolver provisioning the JDK 25 toolchain and `release` 21, and the pinned Gradle 9.9.4 wrapper written by the lock step. Java: Spotless with google-java-format, Error Prone with NullAway (`OnlyNullMarked`) over JSpecify `@NullMarked` packages, Checkstyle with naming, import and correctness rules only, JUnit 6. Kotlin JVM: Kotlin 2.5.0, Spotless with ktlint (`ktlint_official`, four-space indent), detekt 2.0.0-alpha.8 (`dev.detekt`) with `buildUponDefaultConfig`, a baseline and the type-resolving `detektMain` and `detektTest`, JUnit 6. Android Kotlin: AGP 9.5.3 with built-in Kotlin, KSP, Compose, `compileSdk` 37 (minor level 1), `targetSdk` 36, `minSdk` 24, Android lint with `abortOnError` and `checkDependencies`, and detekt per variant. <!-- only:java,kotlin -->
- Plugins: each kind writes its host manifest skeleton, an entry file that alone imports the host API and a core without it, tests of the core and, where the host offers one, of the entry (an entry-point test with a fake host, an in-process MCP client with a reviewed tool-list snapshot, ESLint `RuleTester`, a Vite fixture build, Gradle TestKit); its checks add the host's validate step (`claude plugin validate --strict`, a JSON Schema check of the Codex manifest, `web-ext lint` on a Firefox build, the TestKit suite); the generated runner checks that the host manifest, the package manifest and the release tag share one version; and `plugin-release.yml` runs that check, the checks and the release build on a tag in a read-only job, then a separate job with write access publishes the release files as a draft, compares them with the built files and publishes the release; the TypeScript MCP server and the Vite plugin use `module` `nodenext` and emit `dist/` with `tsc`, the MCP server serves stdio through `serveStdio` and logs to stderr only, and the Vite plugin uses hook `filter`s with a `\0`-prefixed virtual module. Every generated CI job with a Gradle profile validates the committed wrapper (`gradle/actions/wrapper-validation`, pinned) before any `./gradlew` runs. <!-- only:plugin -->

Deliberate differences from the documents, each from a real constraint observed on 2026-12-15: TypeScript is pinned to `~6.0` because `typescript-eslint` 8.76 and `eslint-config-next` 16.5 accept TypeScript below 6.1; Next.js and Expo stay on ESLint 9 because `eslint-config-next` and `eslint-config-expo` pull React and import plugins that accept ESLint up to 9, while the other recipes use ESLint 10; and the generated configuration turns on no formatting rule, so it needs no `eslint-config-prettier`. In a monorepo, a JavaScript or TypeScript recipe keeps its own `package.json` and lockfile under `apps/<recipe_id>/` rather than an npm workspace root, because the generated checks call each package's own `node_modules` tools and the catalog allows one such recipe per monorepo, so the repository still has one lockfile per ecosystem; and each package's format check runs in its own folder rather than once from the root, because the binding runs every check per profile. Ruff, mypy, Clippy `[lints]` and `rustfmt.toml` also stay in each member rather than in a root `[tool.ruff]` or `[workspace.lints]`, because each member is generated from its own recipe; and Rust packages sit under `apps/<recipe_id>/` beside the other recipes rather than under `crates/*`, so every recipe has one placement rule. Java and Kotlin, observed on 2026-12-15: google-java-format is pinned to 1.28.0 rather than 2.0.0, because Spotless runs it inside the Gradle daemon and 2.x needs JVM 21 while Gradle runs on the host JDK 17 (the user's decision 2-A); ktlint is pinned to 1.8.0 rather than 2.0.0, because Spotless 8.12 resolves only the old `com.pinterest.ktlint` group; Android `compileSdk` is 37 with minor level 1, because the Compose BOM 2026.12.00 requires API 37.1; Android lint runs on the JDK 25 toolchain, because lint must run on a JVM at least as new as the Java 21 target; every JVM build raises the Gradle daemon to a 1 GB metaspace and a 2 GB heap (4 GB for Android), because detekt's type resolution exhausted the default metaspace and Android dexing the default heap; a pure Kotlin module keeps the full package path in its folders rather than omitting the common root, so Java, Kotlin and Android share one layout; and a single-module build places its sources in `app/` for every framework, as `stack/java.md` allows. Plugins: the app-host plugin's host API is an interface the plugin owns in `src/host.ts`, to be replaced by the host's typings package, because the generated tree names no host; the browser extension's minimum Firefox version should be 140 or later, since `web-ext lint` warns that the data-collection declaration needs Firefox 140 (and Firefox for Android 142); and the lockfile step runs npm without lifecycle scripts, because WXT's `postinstall` needs the packages the lock step does not install.

## Related Documents

- [Repo Bootstrap](../SKILL.md)
- [Project Initialization Intake](../../../../docs/00.workspace/03.process/0008-project-initialization-intake.md)
- [Environment Readiness](../../../../docs/00.workspace/05.environment/0002-environment-readiness.md)
