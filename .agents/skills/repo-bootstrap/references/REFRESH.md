---
title: "Reference Refresh Procedure"
version: "1.0.3"
type: "governance/skill-reference"
status: "active"
owner: "Platform Engineer"
updated: "2026-12-30"
scope: {"subject": "Project-Template agent execution", "layer": "agent"}
---
# Reference Refresh Procedure

## Purpose

The [Repo Bootstrap](../SKILL.md) Skill sends a reader here at step 1 of the initial setup, when a reference's Review by date has passed or one of its refresh triggers has fired, and from the Skill's Refreshing References section. It carries the step-by-step refresh the procedure only names: where current versions come from, which primary source to re-read for each claim, how conflicts are settled and what the owning Task records.

## Reference

It applies to `references/stack/*.md` (typescript, python, rust, java, kotlin), `references/purpose/*.md`
(including `plugin.md` and the per-kind `plugin-*.md` files) and `references/quality-tooling.md`.

### When to run
- A document's **Review by** date has passed, or
- one of its **Refresh trigger** events happened (a major release, deprecation or default change), or
- a project initialization finds a mismatch (a scaffold command output differs from the document).

### Inputs and limits
- Send only generic queries to external services (package names, doc URLs). Never send repository content.
- Write drafts to transient scratch space first. Changing the tracked Skill references is a
  normal scoped edit under the owning Spec Task. Record the evidence there, not in chat.

### Steps

1. **Inventory.** For each target document, list its Sources (URL, version, access date), its
   version snapshot table, and its Refresh trigger lines.

2. **Collect current versions from registries (primary, machine-readable).**
   - npm: `npm view <pkg> version` for typescript, typescript-eslint, eslint, oxlint, oxlint-tsgolint, oxfmt, `@biomejs/biome`,
     prettier, vitest, jest, vite, next, expo, `@tauri-apps/cli`, pnpm, turbo, lefthook.
     Plugins: wxt, web-ext, `@types/chrome`, webextension-polyfill, `@crxjs/vite-plugin`, obsidian, esbuild,
     eslint-plugin-obsidianmd, `@modelcontextprotocol/server`, `@modelcontextprotocol/client`,
     `@modelcontextprotocol/sdk` (v1), `@modelcontextprotocol/inspector`, `@anthropic-ai/mcpb`,
     `@typescript-eslint/utils`, `@typescript-eslint/rule-tester`, eslint-plugin-eslint-plugin, eslint-plugin-n.
   - PyPI: `https://pypi.org/pypi/<pkg>/json` -> `info.version` for uv, ruff, mypy, pyright,
     ty, pytest, fastapi, pre-commit, mcp (MCP Python SDK).
   - crates.io: `https://crates.io/api/v1/crates/rmcp` -> `crate.max_stable_version` (send a generic User-Agent).
   - Rust: the latest post on `https://blog.rust-lang.org/` and the edition guide index.
   - JVM (Maven Central): `https://repo1.maven.org/maven2/<group/path>/<artifact>/maven-metadata.xml`
     -> `<release>`; check the `<version>` list too, because `<release>` can be a milestone (JUnit `-M1`,
     AssertJ `4.0.0-M1`, Maven `4.0.0-rc-*`, detekt `2.0.0-alpha.*`). Artifacts: spring-boot, kotlin-stdlib,
     junit-jupiter, assertj-core, testcontainers, error_prone_core, nullaway, checkstyle, pmd-java, spotbugs,
     google-java-format, palantir-java-format, ktfmt (`com.facebook`), ktlint-cli (`io.github.ktlint.core`;
     was `com.pinterest.ktlint`), detekt-cli (`dev.detekt`; 1.x was `io.gitlab.arturbosch.detekt`), kotest,
     ktor-server-core, quarkus-bom, micronaut-platform, picocli, javafx-controls,
     MCP `io/modelcontextprotocol/sdk/mcp` and `io/modelcontextprotocol/kotlin-sdk`.
   - Gradle plugin portal: `https://plugins.gradle.org/m2/<id path>/<id>.gradle.plugin/maven-metadata.xml`
     for com.diffplug.spotless, net.ltgt.errorprone, com.github.spotbugs, dev.detekt,
     org.gradle.toolchains.foojay-resolver-convention, io.ktor.plugin, com.vanniktech.maven.publish,
     com.gradle.plugin-publish.
   - Gradle: `https://services.gradle.org/versions/current`. JDK: `https://api.adoptium.net/v3/info/available_releases`
     (`most_recent_lts`). AGP and Compose BOM: `https://dl.google.com/dl/android/maven2/com/android/tools/build/gradle/maven-metadata.xml`
     and `.../androidx/compose/compose-bom/maven-metadata.xml`. Maven: `https://maven.apache.org/download.cgi`.
   Record the query date.

3. **Compare versions.** For each tool, classify the change since the snapshot:
   - patch or minor with no default change: update the table only.
   - **major** (or a 0.x minor for Ruff/uv, which carry breaking changes): read the release notes
     or changelog in full and continue to step 4.
   - removed or deprecated feature mentioned in the document: always step 4.

4. **Re-read the primary sources for the affected claims.** Check, at minimum:

   | Topic | Source to re-check |
   | --- | --- |
   | TS defaults, deprecations | TypeScript release blog (devblogs.microsoft.com/typescript), typescriptlang.org/tsconfig |
   | ESLint config format | eslint.org/docs/latest/use/configure/configuration-files, eslint.org/blog |
   | typescript-eslint, TS 7 support | typescript-eslint.io typed-linting; GitHub issue typescript-eslint#10940 |
   | Biome features, monorepo | biomejs.dev/blog, biomejs.dev/guides/big-projects |
   | Prettier + linters | prettier.io/docs/integrating-with-linters, prettier.io/blog |
   | Next.js layout and lint | nextjs.org/docs/app/getting-started/project-structure, /api-reference/config/eslint (`lastUpdated` field) |
   | Expo lint and SDK | docs.expo.dev/guides/using-eslint, expo.dev/changelog |
   | Tauri layout | v2.tauri.app/start/project-structure |
   | Vitest | vitest.dev/guide (requirements, naming) |
   | uv layout | docs.astral.sh/uv/concepts/projects/init, /workspaces |
   | Ruff defaults, formatter | astral.sh/blog (ruff-vX), docs.astral.sh/ruff/formatter, /linter |
   | Python packaging | packaging.python.org src-layout discussion |
   | pytest | docs.pytest.org goodpractices, reference/customize |
   | mypy / ty | mypy.readthedocs.io existing_code; astral.sh/blog (ty) |
   | FastAPI | fastapi.tiangolo.com/tutorial/bigger-applications |
   | Cargo / Clippy / rustfmt | doc.rust-lang.org/cargo guide + workspaces, doc.rust-lang.org/clippy/lints, rust-lang.github.io/rustfmt |
   | Monorepo | turborepo.dev structuring-a-repository |
   | CLI behaviour | clig.dev |
   | JDK LTS and support dates | adoptium.net/support (oracle.com roadmap blocks automated fetches) |
   | Gradle compatibility, toolchains, catalogs | docs.gradle.org/current/userguide/compatibility, /toolchains, /version_catalogs, /best_practices_structuring_builds, /build_init_plugin |
   | Spring Boot | docs.spring.io/spring-boot/system-requirements, /reference/using/structuring-your-code, /reference/features/kotlin |
   | Java format and lint | Spotless plugin-gradle README; google-java-format releases; errorprone.info/docs/installation; github.com/uber/NullAway; checkstyle.org; pmd.github.io |
   | JUnit, Testcontainers | docs.junit.org/current/user-guide; java.testcontainers.org |
   | Java CLI, publishing | picocli.info; central.sonatype.org/publish/publish-portal-gradle |
   | Kotlin releases, conventions, KMP | kotlinlang.org/docs/releases, /coding-conventions, /multiplatform/multiplatform-discover-project, /multiplatform/compose-multiplatform-new-project |
   | ktlint, ktfmt | github.com/ktlint/ktlint releases (moved from pinterest), github.com/Kotlin/ktfmt releases |
   | detekt | detekt.dev/docs/introduction/compatibility, /gettingstarted/gradle |
   | Ktor | ktor.io/docs/server-application-structure |
   | Android build, SDK, lint | developer.android.com/build/releases/gradle-plugin, /build/migrate-to-built-in-kotlin, /google/play/requirements/target-sdk, /topic/modularization/patterns, /studio/write/lint |
   | Hooks | pre-commit.com |
   | Claude Code plugins | code.claude.com/docs/en/plugins-reference, /plugins/marketplace-reference (check `claude plugin validate` messages) |
   | Codex plugins | developers.openai.com/plugins/build/plugins (redirects from /codex/plugins to learn.chatgpt.com/docs/plugins) |
   | In-process agent hosts | hermesagent.com/docs/user-guide/features/plugins (moved from hermes-agent.nousresearch.com) |
   | MCP | modelcontextprotocol.io/specification/latest (revision date), /docs/sdk (tiers), github.com/modelcontextprotocol/typescript-sdk README |
   | App-host plugins | docs.obsidian.md/plugins/releasing/submit-plugin, /community-directory/submission-requirements-for-plugins (pages move; search the site when a URL 404s) |
   | Browser extensions | developer.chrome.com/docs/extensions (mv2-deprecation-timeline, what-is-mv3, stay-secure); extensionworkshop.com MV3 guide; blog.mozilla.org/addons (data collection); wxt.dev guides |
   | Build/tool plugins | docs.gradle.org/current/userguide/implementing_gradle_plugins_binary, /testing_gradle_plugins; eslint.org/docs/latest/extend/plugins; vite.dev/guide/api-plugin |

   Prefer the official docs over blogs. Use secondary sources (news sites, aggregators) only for a
   release date, and mark them as secondary.

5. **Resolve conflicts.** When sources disagree, the tool's maintainers win for their own tool.
   A framework vendor wins for framework integration. When two primary sources conflict
   (for example, Expo shows `eslint-plugin-prettier` and Prettier discourages it), keep both
   citations, state the chosen recommendation and the reason in the document, and list it in
   the change note.

6. **Edit the document.**
   - Update the version table, the affected claims and the inline source tags.
   - For every changed claim: update the Sources entry (URL, version it applies to, access date).
     Mark sources you did not re-fetch as "not re-fetched this pass".
   - Update **Applicability** (version ranges), set **Review by** to the refresh date + 6 months, and
     revise the **Refresh trigger** list (drop triggers that fired, add new ones such as announced majors).
   - Keep each document at about 250 lines or fewer. Move stack detail to the stack files rather than repeating it in purpose files.

7. **Cross-document consistency.** Search all references for the changed fact (a tool name or version)
   and update the purpose matrices and quality-tooling.md in the same change.

8. **Verify.** Where it is cheap, run the scaffold command in a throwaway directory outside the
   repository (`uv init --lib`, `cargo new --lib`, `npx expo lint`) and diff the generated tree
   or config against the document. Run the repository's changed-path validation on the edited files.

9. **Record.** In the owning Spec Task, record the documents changed, a table of
   tool / old version / new version / impact (none, wording, recommendation changed), the
   conflicts resolved, the checks run with their results, and any claims left unverified with
   their next trigger.

### Change note template (for the Task evidence)
```
Refresh <date>: <docs>
| Tool | Old | New | Impact |
Conflicts: <source A> vs <source B> -> chose <X> because <reason>
Unverified: <claim> (source not reachable) -> re-check on <trigger>
Checks: <command> -> <exit/result>
```

### Sources
- This procedure follows the source list of each reference document. It has no external source of its own.

### Applicability
All repo-bootstrap reference documents. Registry commands need network access to npm and PyPI.

### Review by
2027-06-15

### Refresh trigger
A new reference document is added, a primary source moves (URL redirect, for example turborepo.com -> turborepo.dev),
or the Skill's evidence rules change. A JVM project moves Maven coordinates (as ktlint and detekt did).
A plugin host moves its docs (Codex, Hermes Agent and Obsidian pages moved in 2026) or a new MCP spec revision ships.

## Related Documents

- [Repo Bootstrap](../SKILL.md)
- [Reference Index](README.md)
- [Quality Tooling Policy](quality-tooling.md)
- [Environment Readiness](../../../../docs/00.workspace/05.environment/0002-environment-readiness.md)
