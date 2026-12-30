---
title: "Stack Reference: Java"
version: "1.0.2"
type: "governance/skill-reference"
status: "active"
owner: "Platform Engineer"
updated: "2026-12-22"
scope: {"subject": "Project-Template agent execution", "layer": "agent"}
---
# Stack Reference: Java

## Purpose

The [Repo Bootstrap](../../SKILL.md) Skill sends a reader here at step 2 of the initial setup, when intake selects the `java-jvm` recipe, and for the Gradle and toolchain rules every JVM recipe shares. This reference carries the researched, source-recorded detail that the procedure deliberately leaves out: current versions, folder layouts, configuration defaults and the reasons behind each choice. It records what the generated configuration follows; the procedure, not this reference, decides what runs.

## Reference

Researched and accessed 2026-12-15.
Pin the versions below when you scaffold. Re-check them with REFRESH.md before you rely on them.
Kotlin-specific material lives in stack/kotlin.md. Shared JVM build rules (Gradle, toolchains) are stated here once.

### Version snapshot (registries, 2026-12-15)

| Tool | Version | Note |
| --- | --- | --- |
| JDK (LTS) | 25 | GA Sep 2025, Temurin support at least to Sep 2033. 21 LTS to at least Sep 2031. 27 is the current non-LTS (Sep 2026) [J1] |
| Gradle | 9.9.4 | Runs on JVM 17 to 27. Toolchains up to Java 27 [J2] |
| Maven | 3.10.3 | Maven 4.0.0-rc-7 is still a release candidate. Maven 4 needs JDK 17 to run [J3] |
| Spring Boot | 4.2.0 | Java 17 minimum, compatible up to 27. Gradle 8.14+ or 9.x, Maven 3.6.3+ [J4] |
| Quarkus (BOM) | 4.0.2 | Maven Central |
| Micronaut platform | 5.2.10 | Maven Central |
| JUnit | 6.1.3 | Jupiter API. Needs Java 17 at runtime [J5]. 6.2.0-M1 is a milestone |
| AssertJ | 3.27.7 | 4.0.0-M1 is a milestone |
| Testcontainers | 2.0.5 | Use `testcontainers-bom` [J6] |
| Spotless Gradle plugin | 8.12.0 | Needs JRE 17+ and Gradle 7.3+ [J7] |
| google-java-format | 2.0.0 | New layout engine. Reformat the whole codebase in one commit when upgrading [J8] |
| palantir-java-format | 2.103.0 | |
| Checkstyle | 14.5.0 | 13.x and 14.x need JRE 21+ [J9] |
| PMD | 7.30.0 | Released 2026-11-27 [J10] |
| Error Prone | 2.54.0 | Must run on JDK 21+ [J11]. Gradle plugin `net.ltgt.errorprone` 5.2.0 |
| NullAway | 0.14.4 | Needs JDK 17+ and Error Prone 2.36.0+ [J12]. JSpecify 1.0.1 |
| SpotBugs | 4.10.5 | Gradle plugin `com.github.spotbugs` 6.5.15 |
| picocli | 4.7.7 | Released 2025-04-16. No release since [J13] |
| foojay-resolver-convention | 1.0.0 | Gradle plugin portal |

### Build tool: Gradle (Kotlin DSL) vs Maven

| Aspect | Gradle Kotlin DSL | Maven |
| --- | --- | --- |
| Default for | new multi-module builds, anything with Kotlin or Android | teams with existing Maven estate, simple single-artifact libraries |
| Config | `settings.gradle.kts`, `build.gradle.kts`, `gradle/libs.versions.toml` [J14] | `pom.xml`, parent POM / BOM `dependencyManagement` |
| Wrapper | `gradlew` + `gradle/wrapper/` (commit it) | `mvnw` + `.mvn/wrapper/` (commit it) |
| Shared build logic | convention plugins in an included `build-logic` build, not `buildSrc` [J15] | parent POM, plugin management |
| Scaffold | `gradle init --type java-application --dsl kotlin` (Kotlin DSL is the default; JUnit Jupiter is the Java default) [J16] | `mvn archetype:generate` or start.spring.io |

Decision rule: Gradle Kotlin DSL by default. Choose Maven when the organisation standardises on it
or when the project is a single plain library and the team prefers declarative POMs. Do not mix both in one repo.

#### Gradle rules
- Commit the wrapper. Always run `./gradlew`, never a system Gradle.
- One version catalog `gradle/libs.versions.toml` (`[versions]`, `[libraries]`, `[bundles]`, `[plugins]`).
  It is imported as `libs` automatically. Use `alias(libs.plugins.x)` in `plugins {}` [J14].
  Catalogs request versions but do not enforce them. Use a platform/BOM when alignment matters [J14].
- Gradle best practices [J15]: do not put sources in the root project; prefer `build-logic` included
  builds over `buildSrc`; use convention plugins for shared Java/test/lint setup; modularize early.
- Avoid `allprojects {}`/`subprojects {}` blocks. Apply convention plugins per module instead.

#### Toolchains
```kotlin
// settings.gradle.kts
plugins { id("org.gradle.toolchains.foojay-resolver-convention") version "1.0.0" }
// build-logic convention plugin
java { toolchain { languageVersion = JavaLanguageVersion.of(25) } }
tasks.withType<JavaCompile>().configureEach { options.release = 21 } // only if the target is older than the toolchain
```
- The toolchain picks the JDK that compiles, tests and runs javadoc. `options.release` sets the API level
  the compiler enforces. Use both when you build with a newer JDK than you target [J17].
- Auto-provisioning uses the foojay plugin and downloads only GA JDKs. CI can disable it with
  `org.gradle.java.installations.auto-download=false` [J17].
- JDK choice: new code targets **25 LTS**. Libraries that need wide reach target `release = 17`
  (or 21) and build on 25. Error Prone and Checkstyle already need JDK 21+ to run, so the build JDK should be 21+ [J9] [J11].

### Standard layout
```
<root>/
  settings.gradle.kts  build.gradle.kts (root: no sources)  gradle/libs.versions.toml
  gradlew  gradlew.bat  gradle/wrapper/   .editorconfig
  build-logic/                      # included build: convention plugins (java-conventions, quality-conventions)
  config/checkstyle/checkstyle.xml  config/pmd/ruleset.xml (if used)
  app/  (or <module>/)
    build.gradle.kts
    src/main/java/<reverse-domain>/<app>/...   src/main/resources/
    src/test/java/...                          src/test/resources/
    src/integrationTest/java/...               # optional; JVM Test Suite plugin
```
- Packages use the reverse domain (`com.example.app`). Never use the default package [J18].
- Single-module projects can put `src/` in one subproject (`app/`) to follow the "no sources in root" rule.

### Formatting (Spotless)

| Option | google-java-format | palantir-java-format |
| --- | --- | --- |
| Style | Google Java Style, 2-space indent, 100 columns (`--max-line-length` since 2.0) [J8] | 4-space indent, 120 columns, lambda/stream-friendly |
| Variant | `.aosp()` gives 4-space AOSP style | none |
| Choose when | default; widest IDE and CI support | the team wants 4-space Java and fewer awkward breaks |

```kotlin
spotless {
  java { target("src/*/java/**/*.java"); removeUnusedImports(); googleJavaFormat("2.0.0"); formatAnnotations() }
  kotlinGradle { ktfmt() }      // or ktlint(); format the build scripts too
}
```
- Tasks: `spotlessApply` locally, `spotlessCheck` in CI. `ratchetFrom("origin/main")` limits enforcement
  to changed files when you adopt formatting on legacy code [J7].
- Pin the formatter version in the Spotless step. gjf 2.0 reformats more code than usual [J8].
- Do not run Checkstyle layout rules that fight the formatter. Disable whitespace/indent checks.

### Linting and static analysis

| Tool | Role | Default profile | Strict profile |
| --- | --- | --- | --- |
| Error Prone | compile-time bug patterns (javac plugin) | built-in ERROR checks | promote selected WARNINGs to ERROR, `-Werror` |
| NullAway | null safety on top of Error Prone | `OnlyNullMarked` with JSpecify `@NullMarked` packages, severity WARN | `NullAway` at ERROR for main sources [J12] |
| Checkstyle | naming, Javadoc, imports | `google_checks.xml` minus formatter-owned rules | + Javadoc on public API, `maxWarnings = 0` |
| PMD | design and code-smell rules | `rulesets/java/quickstart.xml` [J10] | curated ruleset, `isIgnoreFailures = false` |
| SpotBugs | bytecode bug patterns | `effort = DEFAULT`, `reportLevel = HIGH` | `effort = MAX`, `reportLevel = MEDIUM` |

Recommendation: **Error Prone + NullAway** is the primary gate (fast, runs in `compileJava`, low noise).
Add Checkstyle only for rules a formatter cannot express. PMD and SpotBugs are optional; enable one,
not both, unless a policy requires it. All are applied from a `quality-conventions` plugin in `build-logic`.

```kotlin
plugins { id("net.ltgt.errorprone") }
dependencies { errorprone(libs.errorprone.core); errorprone(libs.nullaway); implementation(libs.jspecify) }
tasks.withType<JavaCompile>().configureEach {
  options.errorprone {
    check("NullAway", CheckSeverity.ERROR)
    option("NullAway:OnlyNullMarked", "true")   // exactly one of OnlyNullMarked / AnnotatedPackages [J12]
  }
}
```
Maven needs `-XDcompilePolicy=simple`, `--should-stop=ifError=FLOW` and `-Xplugin:ErrorProne` in
`maven-compiler-plugin` `compilerArgs` [J11]. Disable NullAway for test compilation if it is noisy.

### Testing
- JUnit 6 (Jupiter API, `org.junit.jupiter.*`) through `platform(libs.junit.bom)`; `useJUnitPlatform()`.
  The "JUnit 5" name in older guides means the same Jupiter API; JUnit 6 needs Java 17+ [J5].
- AssertJ for assertions. Mockito only at boundaries; prefer fakes.
- Testcontainers 2.x via its BOM for databases and brokers in `integrationTest` [J6]. With Spring Boot
  use `@ServiceConnection` (not re-fetched this pass).
- Unit tests in `src/test/java`. Slow container tests in a separate JVM Test Suite (`integrationTest`)
  so `./gradlew test` stays fast and CI runs `check` (which includes both).

### Spring Boot service layout [J4] [J18]
```
src/main/java/com/example/orders/
  OrdersApplication.java        # @SpringBootApplication in the root package
  order/   Order.java  OrderController.java  OrderService.java  OrderRepository.java
  customer/...
  config/                       # @ConfigurationProperties records
src/main/resources/application.yaml
```
- Spring recommends domain (feature) packages under a root package. Use Spring Modulith to enforce
  module boundaries [J18]. Map this to purpose/service.md: controllers are `api`, services and entities
  are `domain`, repositories and clients are `infra`.
- Spring Boot 4 / Framework 7 express null-safety with JSpecify, which suits NullAway [J19].
- Quarkus 4 (build-time DI, `src/main/resources/application.properties`, `quarkus dev`) and Micronaut 5
  (compile-time DI) keep the same Maven/Gradle layout. Choose them for fast startup and native images.

### CLI (picocli)
- `@Command(mixinStandardHelpOptions = true)` class implementing `Callable<Integer>`;
  `System.exit(new CommandLine(new App()).execute(args))` in `main` [J13].
- Add the `picocli-codegen` annotation processor (`-Aproject=group/artifact`) for compile-time checks
  and GraalVM native-image config [J13]. Gradle `application` plugin for start scripts; jlink/jpackage or GraalVM for distribution.
- picocli 4.7.7 is from April 2025. It is stable, but check activity before a long-lived commitment.

### Library publishing basics
- `java-library` plugin; `api` vs `implementation` to control the exported surface; `java { withSourcesJar(); withJavadocJar() }`.
- `module-info.java` (JPMS) or at least an `Automatic-Module-Name` manifest entry.
- Maven Central uses the Central Publisher Portal. Sonatype ships **no official Gradle plugin**; community
  plugins (JReleaser, vanniktech `com.vanniktech.maven.publish` 0.37.0) work and are unsupported by Sonatype [J20].
- Sign artifacts (GPG), complete POM metadata (license, SCM, developers). Keep keys in CI secrets only.

### Anti-patterns
- Groovy DSL for new builds; versions hard-coded in module scripts; logic in `allprojects {}`.
- `buildSrc` for everything (it invalidates the whole build on change) [J15].
- No toolchain, so the build depends on whichever JDK is on `PATH`.
- Formatter plus Checkstyle whitespace rules on the same code. SpotBugs and PMD both at strict on day one.
- Testcontainers tests in the unit `test` task.

### Sources
- [J1] https://adoptium.net/support/ (Temurin support table) and https://api.adoptium.net/v3/info/available_releases (most_recent_lts 25), accessed 2026-12-15. Oracle roadmap page returned 403
- [J2] https://docs.gradle.org/current/userguide/compatibility.html (Gradle 9.9.4), accessed 2026-12-15
- [J3] https://maven.apache.org/download.cgi (Maven 3.10.3, 4.0.0-rc-7), accessed 2026-12-15
- [J4] https://docs.spring.io/spring-boot/system-requirements.html (Spring Boot 4.2.0), accessed 2026-12-15
- [J5] https://docs.junit.org/current/user-guide/ (JUnit 6.1.3), accessed 2026-12-15
- [J6] https://java.testcontainers.org/ (Testcontainers 2.0.5), accessed 2026-12-15
- [J7] https://github.com/diffplug/spotless/blob/main/plugin-gradle/README.md (Spotless 8.12.0), accessed 2026-12-15
- [J8] https://github.com/google/google-java-format/releases/tag/v2.0.0 (2026-10-30), accessed 2026-12-15
- [J9] https://checkstyle.org/ (Checkstyle 14.5.0), accessed 2026-12-15
- [J10] https://pmd.github.io/ (PMD 7.30.0), accessed 2026-12-15
- [J11] https://errorprone.info/docs/installation (Error Prone 2.5x), accessed 2026-12-15
- [J12] https://github.com/uber/NullAway (NullAway 0.14.x), accessed 2026-12-15
- [J13] https://picocli.info/ (picocli 4.7.7), accessed 2026-12-15
- [J14] https://docs.gradle.org/current/userguide/version_catalogs.html (Gradle 9.9.4), accessed 2026-12-15
- [J15] https://docs.gradle.org/current/userguide/best_practices_structuring_builds.html (Gradle 9.9.4), accessed 2026-12-15
- [J16] https://docs.gradle.org/current/userguide/build_init_plugin.html (Gradle 9.9.4), accessed 2026-12-15
- [J17] https://docs.gradle.org/current/userguide/toolchains.html (Gradle 9.9.4), accessed 2026-12-15
- [J18] https://docs.spring.io/spring-boot/reference/using/structuring-your-code.html (Spring Boot 4.2.0), accessed 2026-12-15
- [J19] https://docs.spring.io/spring-boot/reference/features/kotlin.html (Spring Boot 4.2.0, JSpecify statement), accessed 2026-12-15
- [J20] https://central.sonatype.org/publish/publish-portal-gradle/ (Central Portal), accessed 2026-12-15
- Versions: Maven Central `maven-metadata.xml`, Gradle plugin portal metadata, services.gradle.org/versions/current, queried 2026-12-15

### Applicability
JDK 17 to 27 targets, built on JDK 21+ (25 recommended). Gradle 9.x Kotlin DSL or Maven 3.9+/3.10.
Spring Boot 4.x, JUnit 6 (Jupiter), Error Prone 2.4x+. Use with care for Spring Boot 3 / JDK 11 estates.

### Review by
2027-06-15

### Refresh trigger
JDK 29 LTS (expected Sep 2027 under the two-year LTS cadence) or a JDK 25 support change. Gradle 10. Maven 4.0 GA.
Spring Boot 5 or 4.3. JUnit 7. google-java-format 3. A Sonatype official Gradle publishing plugin. picocli 5.

## Related Documents

- [Repo Bootstrap](../../SKILL.md)
- [Reference Index](../README.md)
- [Quality Tooling Policy](../quality-tooling.md)
- [Reference Refresh Procedure](../REFRESH.md)
- [Environment Readiness](../../../../../docs/00.workspace/05.environment/0002-environment-readiness.md)
