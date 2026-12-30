---
title: "Stack Reference: Kotlin"
version: "1.0.2"
type: "governance/skill-reference"
status: "active"
owner: "Platform Engineer"
updated: "2026-12-22"
scope: {"subject": "Project-Template agent execution", "layer": "agent"}
---
# Stack Reference: Kotlin

## Purpose

The [Repo Bootstrap](../../SKILL.md) Skill sends a reader here at step 2 of the initial setup, when intake selects the `kotlin-jvm` or `android-kotlin` recipe. This reference carries the researched, source-recorded detail that the procedure deliberately leaves out: current versions, folder layouts, configuration defaults and the reasons behind each choice. It records what the generated configuration follows; the procedure, not this reference, decides what runs.

## Reference

Researched and accessed 2026-12-15.
Pin the versions below when you scaffold. Re-check them with REFRESH.md before you rely on them.
Gradle, wrapper, version catalog, toolchain and `build-logic` rules are shared with stack/java.md and not repeated.

### Version snapshot (registries, 2026-12-15)

| Tool | Version | Note |
| --- | --- | --- |
| Kotlin (KGP, stdlib) | 2.5.0 | Language release 2026-12-02. 2.5.20 tooling release planned Mar 2027, 2.6.0 Jun 2027 [K1] |
| Gradle | 9.9.4 | Embeds Kotlin 2.4.21 for build scripts [K2] |
| Android Gradle Plugin | 9.5.3 | Gradle 9.6.0+, JDK 17+, max API level 37 [K3] |
| Compose BOM (AndroidX) | 2026.12.00 | Google Maven |
| Compose Multiplatform plugin | 1.13.0 | `org.jetbrains.compose` |
| kotlinx-coroutines | 1.11.0 | |
| Ktor | 3.6.2 | [K4] |
| Spring Boot | 4.2.0 | Needs Kotlin 2.2+ [K5] |
| kotest | 6.2.7 | |
| JUnit | 6.1.3 | Spring Boot's default for Kotlin tests [K5] |
| ktlint | 2.0.0 | 2026-12-07. Pinterest handed it over: coordinates moved from `com.pinterest.ktlint` to `io.github.ktlint.core` [K6] |
| ktfmt | 0.65.1 (GitHub) / 0.64 (Maven Central `com.facebook:ktfmt`) | Repo moved to `Kotlin/ktfmt` [K7] |
| detekt | 1.23.8 stable / 2.0.0-alpha.8 | 1.23.8 is built on Kotlin 2.0.21 (Feb 2025). 2.0.0-alpha.8 is built on Kotlin 2.5.0, Gradle 9.9.4, AGP 9.5.3, JDK 25 [K8] |
| Spotless Gradle plugin | 8.12.0 | `ktlint()`, `ktfmt()`, `diktat()` steps [K9] |

### Kotlin JVM with Gradle Kotlin DSL
```kotlin
// build-logic: kotlin-jvm-conventions
plugins { kotlin("jvm") }
kotlin {
  jvmToolchain(25)                       // same toolchain policy as stack/java.md
  compilerOptions { allWarningsAsErrors = true }   // strict profile; default profile leaves it off
  explicitApi()                          // libraries only: forces visibility + return types on public API
}
```
- Scaffold: `gradle init --type kotlin-application --dsl kotlin` (its default test framework is kotlin.test) [K10],
  or start.spring.io / start.ktor.io for services.
- Set `kotlin.code.style=official` in `gradle.properties` so the IDE uses the official conventions
  (property from KGP docs; not re-fetched this pass).

### Layout
```
<module>/src/main/kotlin/<package path without the common root>/...   src/main/resources/
<module>/src/test/kotlin/...
```
- Official convention: in pure Kotlin projects, directories follow packages with the **common root package omitted**
  (`org.example.app.network` lives in `network/`). Mixed Java/Kotlin modules share the full package path [K11].
- File naming: one class per file named after it; files with only top-level functions get a descriptive
  UpperCamelCase name, never `Util.kt`. Multiplatform platform files take a suffix (`Platform.jvm.kt`) [K11].
- 4-space indent. Trailing commas at declaration sites are encouraged [K11].

### Formatting: ktlint vs ktfmt (through Spotless)

| Aspect | ktlint 2.0 | ktfmt 0.65 |
| --- | --- | --- |
| Nature | formatter + lint rules (fails on non-fixable violations) | pure formatter (gofmt-like, no config) |
| Styles | `ktlint_official` (default), `intellij_idea`, `android_studio`, set in `.editorconfig` (not re-fetched) | `--kotlinlang-style` (official conventions), Google, Meta default (not re-fetched) |
| Config | `.editorconfig` (`ktlint_code_style`, rule toggles) | style flag only |
| Choose when | Android and teams that want lint-like rules and per-rule toggles | teams that want zero formatting debate |

Decision rule: **ktlint via Spotless** by default (Android Studio and detekt both integrate with it).
Choose ktfmt `kotlinlangStyle()` when the team prefers a non-configurable formatter. Never run both.
- ktlint 2.0 changed Maven coordinates. Pin `ktlint("2.0.0")` in Spotless only after you confirm the Spotless
  release resolves the new group; otherwise pin the last 1.x (1.8.0) and note the follow-up.
- The Kotlin conventions page refers only to IDE formatting and names no linter [K11]. ktlint/ktfmt are community standards.
- Format build scripts too: `spotless { kotlinGradle { ktlint() } }` [K9].

### Linting: detekt
- Rule sets: comments, complexity, coroutines, empty-blocks, exceptions, naming, performance,
  potential-bugs, style, plus the `ktlint` wrapper rule set (not re-fetched this pass; see [K8] docs).
- Config: `config/detekt/detekt.yml` generated by `detektGenerateConfig`, with `buildUponDefaultConfig = true`
  so the file lists only your changes. `allRules = false` by default [K12].
- Baseline: `detektBaseline` (or `detektBaselineMain`/`detektBaselineTest`, Android per variant) for adopting
  on existing code. Ratchet it down; do not regenerate it to hide new findings [K12].
- Type resolution: run `detektMain` / `detektTest` (needs classpath + `jvmTarget`) in CI; plain `detekt` misses
  type-aware rules [K12].
- If the build forces `org.jetbrains.kotlin` versions (a global `resolutionStrategy` or Spring dependency
  management), exclude the `detekt` configuration or detekt fails with "compiled with Kotlin X but running with Y" [K12].
- Version conflict (see Conflicts): detekt 1.23.8 targets Kotlin 2.0.21. On Kotlin 2.5 projects use 2.0.0-alpha.8
  (`id("dev.detekt")`, group `dev.detekt`), or run 1.23.8 as the standalone CLI without type resolution. Record the choice.
- Do not enable the ktlint wrapper rule set when Spotless already runs ktlint.

### Testing
- JVM: JUnit 6 (Jupiter) with `kotlin("test")` or AssertJ; **kotest** 6.x when you want spec styles and
  property testing (runs on the JUnit Platform). Pick one per repo.
- MockK for Kotlin classes; SpringMockK `@MockkBean` in Spring tests [K5]. `kotlinx-coroutines-test` `runTest`.
- Integration: Testcontainers (stack/java.md).

### Services
#### Ktor [K4]
- Code is organised as `Application` extension modules (`fun Application.ordersModule()`), loaded from
  `application.yaml` `ktor.application.modules` with `EngineMain`, or wired in `main` with `embeddedServer`.
- The generator's single `Application.kt` "does not scale well". Move to feature packages
  (`orders/{Routes.kt, OrderService.kt, dto}`) for medium apps and a framework-free domain layer for larger ones [K4].
- Gradle plugin `io.ktor.plugin` 3.6.2 for fat jars and images. Tests use `testApplication { }` (not re-fetched).

#### Spring Boot (Kotlin) [K5]
- Requires Kotlin 2.2+; the `kotlin("plugin.spring")` (all-open) plugin so beans can be proxied; `jackson-module-kotlin`.
- Add `-Xannotation-default-target=param-property` to compiler options (Kotlin 2.2 annotation target change).
- Spring uses JSpecify nullability, which Kotlin 2.1+ enforces strictly; no `-Xjsr305` flag needed for Spring's own APIs.
- `runApplication<App>(*args)`; `@ConfigurationProperties` on data classes. Same feature-package layout as stack/java.md.

### Android (Kotlin)
- AGP 9 has **built-in Kotlin**: do not apply `org.jetbrains.kotlin.android`. `kotlin-kapt` is incompatible;
  migrate to KSP (or `com.android.legacy-kapt` temporarily). `android.kotlinOptions {}` becomes
  `kotlin { compilerOptions {} }`; `jvmTarget` defaults to `compileOptions.targetCompatibility` [K13].
- AGP 9.0 to 9.5 bring KGP 2.2.10 by default; declaring the Compose compiler plugin (`org.jetbrains.kotlin.plugin.compose`)
  at 2.5.0 aligns KGP to 2.5.0 [K13]. `android.builtInKotlin=false` is a temporary opt-out removed in AGP 10 [K13].
- SDK levels: `targetSdk = 36` minimum for new apps and updates on Google Play since 2026-08-31 [K14];
  `compileSdk` = the newest level AGP supports (AGP 9.5: up to 37) [K3]; `minSdk = 24` (the AndroidX default minSdk; the
  research summary said 23, the re-fetched page says 24) unless product data says otherwise [K15].
- Jetpack Compose with `platform(libs.androidx.compose.bom)` and the Compose compiler Gradle plugin.
- Module layout follows Android's modularization guide [K16]:
```
app/                    # entry, root navigation, DI wiring, build variants
feature/<name>/         # screen(s) + ViewModel; depends on data modules
core/data/  core/model/  core/ui/  core/network/  core/testing/
<api>/ + <impl>/        # split only for interchangeable implementations
build-logic/  gradle/libs.versions.toml
```
  Prefer plain Kotlin/JVM modules over Android library modules where no Android API is needed;
  prefer `implementation` over `api` [K16].
- Android lint: `./gradlew lint` (default variant) or `lintRelease`. Lint does not run in the normal build, so
  run it in CI [K17]. Configure in `android { lint { ... } }`: `abortOnError = true` (default), `checkDependencies = true`
  in the app module, `warningsAsErrors = true` for the strict profile, `baseline = file("lint-baseline.xml")` when
  adopting on existing code. Per-issue severities go in `lint.xml` [K17].
- Tests: local JVM unit tests in `src/test` (JUnit + Robolectric where needed), instrumented tests in
  `src/androidTest` on Gradle Managed Devices in CI.

### Kotlin Multiplatform note
- `commonMain` compiles to all targets; platform source sets (`jvmMain`, `androidMain`, `iosMain`) may use platform
  APIs; common code cannot. Tests mirror them (`commonTest`, `kotlin.test`) [K18].
- With AGP 9 built-in Kotlin, a KMP library uses `org.jetbrains.kotlin.multiplatform` + `com.android.kotlin.multiplatform.library`;
  combining KMP with `com.android.application`/`com.android.library` is no longer allowed [K13].
  So the Android app becomes its own module (for example `androidApp/`) that depends on the shared KMP module.
- Compose Multiplatform template: a `shared/` UI module plus per-platform app modules (`desktopApp/`, `webApp/`, Android, iOS) [K19].

### Anti-patterns
- Applying `kotlin-android` or `kapt` on AGP 9. Hard-coded `compileSdk`/`targetSdk` in each module instead of a convention plugin.
- ktlint in Spotless and the detekt ktlint wrapper at the same time. A detekt baseline regenerated on every PR.
- `!!` and platform types leaking from Java APIs without nullability annotations.
- Android library modules for pure-Kotlin code. Everything in `app/`.

### Sources
- [K1] https://kotlinlang.org/docs/releases.html (Kotlin 2.5.0), accessed 2026-12-15
- [K2] https://docs.gradle.org/current/userguide/compatibility.html (Gradle 9.9.4), accessed 2026-12-15
- [K3] https://developer.android.com/build/releases/gradle-plugin (AGP 9.5.3), accessed 2026-12-15
- [K4] https://ktor.io/docs/server-application-structure.html (Ktor 3.6.2), accessed 2026-12-15
- [K5] https://docs.spring.io/spring-boot/reference/features/kotlin.html (Spring Boot 4.2.0), accessed 2026-12-15
- [K6] https://github.com/ktlint/ktlint/releases/tag/2.0.0 (ktlint 2.0.0, 2026-12-07; via GitHub API) and Maven Central `io/github/ktlint/core/ktlint-cli`, accessed 2026-12-15
- [K7] https://github.com/Kotlin/ktfmt/releases (ktfmt v0.65.1, 2026-11-25) and Maven Central `com/facebook/ktfmt` (latest 0.64), accessed 2026-12-15
- [K8] https://detekt.dev/docs/introduction/compatibility (detekt 1.23.8, 2.0.0-alpha.8), accessed 2026-12-15
- [K9] https://github.com/diffplug/spotless/blob/main/plugin-gradle/README.md (Spotless 8.12.0), accessed 2026-12-15
- [K10] https://docs.gradle.org/current/userguide/build_init_plugin.html (Gradle 9.9.4), accessed 2026-12-15
- [K11] https://kotlinlang.org/docs/coding-conventions.html (Kotlin docs), accessed 2026-12-15
- [K12] https://detekt.dev/docs/gettingstarted/gradle and https://detekt.dev/docs/intro (detekt 2.0.0-alpha.8 docs), accessed 2026-12-15
- [K13] https://developer.android.com/build/migrate-to-built-in-kotlin (AGP 9.0 to 9.6), accessed 2026-12-15
- [K14] https://developer.android.com/google/play/requirements/target-sdk (Play target API, from 2026-08-31), accessed 2026-12-15
- [K15] https://developer.android.com/jetpack/androidx/versions (AndroidX libraries default to minSdk 24, updated yearly; re-fetched, the earlier summary said 23), accessed 2026-12-15
- [K16] https://developer.android.com/topic/modularization/patterns, accessed 2026-12-15
- [K17] https://developer.android.com/studio/write/lint, accessed 2026-12-15
- [K18] https://kotlinlang.org/docs/multiplatform/multiplatform-discover-project.html (page dated 2026-10-01), accessed 2026-12-15
- [K19] https://kotlinlang.org/docs/multiplatform/compose-multiplatform-new-project.html (page dated 2026-10-01), accessed 2026-12-15
- Versions: Maven Central, Google Maven (`dl.google.com/dl/android/maven2`) and Gradle plugin portal metadata, queried 2026-12-15

### Applicability
Kotlin 2.2 to 2.5, Gradle 9.x, AGP 9.x (built-in Kotlin), Spring Boot 4.x, Ktor 3.x. For AGP 8 projects the
`kotlin-android` plugin and `kotlinOptions` still apply; follow the AGP 9 migration guide before using this layout.

### Review by
2027-06-15

### Refresh trigger
Kotlin 2.6.0 (Jun 2027). detekt 2.0.0 stable. Spotless support for ktlint 2.x coordinates. AGP 10 (built-in Kotlin opt-out removed)
or AGP 9.6 (KGP default 2.5.0). A new Google Play target-API deadline (usually each August). ktfmt 1.0 or its Maven Central group change.

## Related Documents

- [Repo Bootstrap](../../SKILL.md)
- [Reference Index](../README.md)
- [Quality Tooling Policy](../quality-tooling.md)
- [Reference Refresh Procedure](../REFRESH.md)
- [Environment Readiness](../../../../../docs/00.workspace/05.environment/0002-environment-readiness.md)
