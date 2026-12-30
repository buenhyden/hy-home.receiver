---
title: "Environment Readiness"
version: "4.17.15"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2026-12-30"
artifact_id: "WS-ENV-0002"
scope: {"subject": "Project-Template", "layer": "workspace"}
lifecycle: "active"
kind: "ws-environment-spec"
created: "2026-05-21"
---
# Environment Readiness

## Purpose

Define the reusable workspace assets, local prerequisite classes, conditional stack profiles, and report-only checks required for humans and AI agents to run this repository safely. This rule keeps environment checks report-only: agents may identify missing tools, but must not install tools, mutate local configuration, or assume stack-specific dependencies before project intake declares them. The one install path, the workspace validation toolset (installed only with `--apply` under the user's instruction), and the rest of the agent execution boundary belong to [Agent Environment](0001-agent-environment.md).

## Scope

Applies to local shells and tools, provider runtimes, repository scripts, project-declared package/runtime stacks, `.workspace/**` staging data, and personal configuration that must remain outside governed source.

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Agents checking the environment | Purpose | `bash scripts/ws.sh setup` (report-only) | The retained setup report |
| R2 | Provider runtime surfaces | Built-In Workspace Assets | manual review | none |
| R3 | A prerequisite class is missing | Local Prerequisite Classes | the selected stack's prerequisite diagnosis for the selected profile | The setup report or prerequisite check result |
| R4 | `bash scripts/ws.sh setup` | Local Prerequisite Classes | manual review | The retained setup report |
| R5 | A GitHub Actions job | Local Prerequisite Classes | The CI jobs that invoke each profile | The consuming job's result |
| R6 | A tool found in a local path | Local Tool Location Evidence | manual review | none |
| R7 | A derived project activates a stack profile | Conditional Technology Stack Profiles | manual review | The intake record and, for an activated profile, its enabled entry in the stack-profile binding |
| R8 | Local-only surfaces | Local-Only Surfaces | manual review | none |
| R9 | Choosing a readiness check | Readiness Checks | The commands in the Readiness Checks table | The command result |
| R10 | A provider-native change | Enforcement Coverage of Provider-Native Paths | The staged secret scanners the project selected | The recorded coverage |
| R11 | Before closing a task | Hard Stops | manual review | none |
| R12 | A task touches setup, validation, local tooling, runtime readiness, bootstrap, CI portability, or agent-environment consistency | Procedure | `bash scripts/ws.sh setup`; the selected stack's checks | Final-input evidence in handoff |
| R13 | Maintaining setup and reusable files | Constraints | manual review | none |
| R14 | Environment availability needs inspection, or a prerequisite or workflow contract changes | Verification | `bash scripts/ws.sh setup`; the affected checks | The retained report and check results |
| R15 | An optional tool is unavailable | Exceptions | manual review | The task's record of affected checks and fallback |
| R16 | A derived project uses the LLM Wiki | Optional Wiki Consumer | manual review of the binding's form and the intake record | The intake record and the enabled binding |

The text is canonical; `Where` names the item or section that states each rule.

#### Built-In Workspace Assets

The base template provides these reusable assets:

- Root routers: `AGENTS.md`, `CLAUDE.md`, and `README.md`.
- Canonical governance surface: workspace (W) policies under
  `docs/00.workspace/**`; agent-execution and enforcement policies, roles,
  providers, and governed Skills under `.agents/**`.
- Provider runtime surfaces: `.codex/README.md`, `.codex/agents/*.toml`, and
  `.codex/hooks.json` for Codex/GPT; `.claude/settings.json`, `.claude/agents/*.md`,
  and `.claude/hooks/**` for Claude; and the Antigravity native files under `.agents/`
  (`.agents/agents/*.md`, `.agents/hooks.json`, `.agents/rules/antigravity-workspace.md`,
  and `.agents/providers/antigravity/**`). [Provider Support](../../../.agents/governance/provider-support.md)
  owns repository adoption and its runtime evidence boundary. Local overrides,
  logs, auth state, and unapproved executable integrations are excluded from
  reusable runtime surfaces.
- Canonical document templates under `docs/99.templates/**`.
- The Stage 98 Archive catalog; former bodies live in Git history. Release
  output keeps only the registered empty catalog router.
- Workspace commands, setup, bootstrap, validation, docs, CI, QA, harness, and generation helpers under `scripts/**`.
- Clean release-template skeleton README guides and folder `AGENTS.md` routers on `main`.

#### Local Prerequisite Classes

| Class | Tools | Required When | Failure Semantics |
| --- | --- | --- | --- |
| Core governance runtime | `git`, `bash`, `python3` 3.14 or later, `rg`, Python `yaml` module | Every maintained template workspace and normal agent session | Missing tools block reliable local validation and must be reported before closure. |
| Selected-profile validation runtime | `detect-secrets-hook` 1.5.0 | Validation profiles that include the governed secret scan | A missing command blocks only a profile whose registered leaves require it |
| Review and publishing | `gh` | Local PR creation, PR inspection, and CI status review | Missing `gh` blocks local GitHub workflow actions only; it does not make the template invalid. |
| Documentation and lint | Node.js 26 for `markdownlint-cli2` and Prettier, `yamllint`, `shellcheck`, `actionlint`, `mkdocs` with the theme `mkdocs.yml` declares | Optional local linting or docs-site build/serve (`actionlint` 1.7.12 is the pinned version) | Missing tools downgrade to skip/warn unless the task explicitly requires that check. The site build needs both the command and the configured theme, so `ws setup` reports them separately; the command alone is not the prerequisite. |
| Security and dependency audit | `bandit` (`bandit[toml]==1.9.4`), `pip-audit`, `gitleaks`, `trivy`, `zizmor` (`1.33.1`) | Explicit local security validation, workflow security linting (`zizmor` 1.33.1 is the pinned version), Python SAST (`bandit[toml]` 1.9.4 is the pinned version), or active stack manifests | Missing tools may warn locally, but CI must fail closed when an active declared stack or selected workflow/Python security check requires the scanner. |
| Derived stack runtime | Any language, framework, package manager, emulator, SDK, database, or deployment tool declared by intake | Only after a derived project adopts the corresponding stack | Missing tools block only stack-specific tasks and must be tied to declared intake or manifests. |

`.python-version` and `.nvmrc`, where a repository has them, name the runtime lines (3.14 and 26 here).
CI installs those lines, a version manager reads the files, and `ws setup` reports a local runtime that differs.


`bash scripts/ws.sh setup` is the canonical local report command for these classes. It must remain non-mutating and must not install packages, write dotfiles, create environments, or change repository content.

GitHub Actions jobs are isolated consumers. Each job must install the pinned
prerequisites required by the profile or explicit workflow it invokes.
Installation in a separate job does not satisfy another
job's prerequisite. Local setup remains report-only.

#### Local Tool Location Evidence

Maintainers may have additional tools in local paths such as `~/.local/bin`,
but availability in one checkout or shell is not portable evidence that the
command is available to repository automation.

Treat such paths as local evidence only:

- do not encode machine-specific paths as portable template requirements
- do not mutate `.zshrc`, shell profiles, or global PATH from repository tasks
- before automation depends on a local tool, verify it with `command -v <tool>`
  or invoke it through an explicit, task-local PATH prefix
- prefer the selected stack's checks for canonical repository validation

#### Restricted Review Execution

A high-risk agent review uses an actually restricted parent, not the writable
implementation session with a different role label. Select one supported native
route, expose only the required source snapshot read-only and a distinct owned
scratch path, and withhold operational credentials, runtime sockets and arbitrary
tool network access. Provider authentication/model transport belongs to the
execution layer; it does not grant task tools general external communication.

Resolve runtime binaries dynamically and grant only their required read-only
installation paths. Do not expose a home or authentication store to task tools
merely because a runtime binary is installed beneath the home. A restrictive
profile that cannot launch is failed preparation, not a completed review.
Nested runtime restrictions may require a separate approved host-launched parent
whose own restrictions still apply; never fix that by bypass flags or widening
source writes. The provider notes own exact supported invocation mechanics.

Observe normal source reads, denied writes to a writable dummy target, protected
dummy reads where required, and actual new-context review results. Never probe a
real secret to test a restriction. Distinguish the command sandbox, native file
tools, MCP/apps, hooks and provider backend. A tool allowlist alone proves no OS
boundary; a shell-only denial proves no file-tool or hook denial. Disable
unneeded surfaces through supported settings and report precisely what remains.

The owning Task binds observations to the actual executable/version, selected
configuration and surface, source and account availability, resource/cancellation
controls and output. Reuse equivalent success once. Native capability evidence
is not a per-commit paid check or a mandate for every change to use two providers.
Record enforced, failed, unobserved or unsupported separately from source-write
outcome and semantic verdict. Missing construction may defer only that actual
observation to its named environment owner; a known unsafe boundary stays a
repair, not an unobserved success. Current account/model limits and any narrower
execution cap remain in force; unobserved monetary use is not zero cost.

#### Conditional Technology Stack Profiles

The base template does not ship an application stack. Derived projects may
activate one or more of the profiles below only after product/software and
stack intake records the selection. These profiles define the environment,
structure, QA, and CI/CD expectations that must be made project-specific in the
derived repository.

| Profile | Intake Must Declare | Environment / Structure | QA / Testing | CI/CD Baseline |
| --- | --- | --- | --- | --- |
| Backend - Node.js / Express.js | Node version, package manager (`npm`, `pnpm`, or `yarn`), framework, API style, persistence, deployment target | `package.json` plus lockfile; source/test directories chosen by the derived project; `.env.example` placeholder names only after dependencies are known | ESLint or equivalent, Prettier or formatter, unit/integration tests, API contract tests when public endpoints exist | GitHub Actions with `actions/setup-node`, deterministic install from lockfile, lint, test, build/typecheck when present <!-- only:javascript --> |
| Backend - Python / Django / FastAPI | Python version, package manager (`pip`, `uv`, `poetry`, or equivalent), framework, app/server entrypoint, database/migration strategy | `pyproject.toml` or `requirements.txt` plus lock strategy; framework-specific settings generated by the derived project, not this template | Ruff/flake8-equivalent lint, Black/Ruff format policy, pytest/unittest, type check when adopted, migration checks for Django | GitHub Actions with `actions/setup-python`, dependency install, lint, tests, coverage, security audit when manifests exist <!-- only:python --> |
| Frontend - React / Next.js | Node version, package manager, React or Next.js, rendering mode, browser support, design-system owner | `package.json` plus lockfile; app/source routes generated by the derived project; `project.has_ui` and `project.design` stated at intake, so bootstrap writes the design binding | ESLint, Prettier, TypeScript check when used, unit/component tests, Playwright or equivalent for critical flows | GitHub Actions with setup-node, install, lint, test, build, browser tests when configured <!-- only:ui --> |
| Mobile - React Native / Flutter | Runtime (`react-native` or Flutter), target platforms, native build requirements, signing/secret strategy | React Native uses Node package manager plus native project files; Flutter uses `pubspec.yaml`; platform folders are created only in derived projects | Framework lint/format, unit/widget tests, emulator or device tests when required | GitHub Actions may run JS/Flutter checks; platform build/signing jobs require protected environments and secrets <!-- only:mobile --> |
| Data Analysis - Python | Python version, package manager, notebook/script policy, data source classification, privacy constraints | `pyproject.toml`, `requirements.txt`, or notebook environment manifest; data folders and notebooks must follow the [Data Handling control](../04.quality/0002-data-handling.md) | Ruff/format policy, pytest for reusable logic, notebook validation when notebooks are committed, data quality checks when pipelines exist | GitHub Actions with setup-python, dependency install, lint/test, data-quality jobs only with non-sensitive test fixtures <!-- only:python --> |
| Testing / QA | Test frameworks, coverage targets, lint/format tools, fixture strategy, acceptance criteria | Tests live beside the adopted stack's structure; no template test tree is generated before stack intake | Project-declared coverage scope, risk, baseline, measurement environment and explicit threshold apply after active implementation stack manifests exist; RED-GREEN-REFACTOR evidence is required for `impl` tasks | CI must run stack-appropriate lint, format/check, tests, coverage, and artifact upload only when relevant |
| GitHub Actions CI/CD | CI target, deployment target, environments, approval requirements, secret storage | Base workflows remain governance-focused; derived workflows add stack jobs only after manifests and intake justify them | Workflow validation must pass; deployment jobs need rollback and operations docs | Protected environments and required reviewers are mandatory before real deployment pipelines promote to staging or production |

<!-- only:template:start -->
Bootstrap generates an activated profile from the Stage 99 recipe catalog
`docs/99.templates/01.contracts/stack-profile-recipes.json`: `node-backend` (Node
service or Electron), `web-frontend` (Vite or Next.js), `python-backend` (no
framework or FastAPI, locked with uv), `rust-backend`, `tauri-application`
(separate `frontend` and `src-tauri` profiles, the application depending on the
frontend), `expo-mobile` (Expo, with the native build adapter
`scripts/project/build-mobile.mjs`), `java-jvm` (no framework, Spring Boot or
picocli), `kotlin-jvm` (no framework, Ktor or picocli) and `android-kotlin`. It writes only the selected recipes'
manifests, tool configuration, sources and tests, their binding entries under
the closed binding contract, the project's check runner `scripts/project/checks.py`
and its CI workflow `project-ci.yml`. A framework outside the
catalog is refused; adding one is a catalog change with its own recipe. The
Prettier and detect-secrets defaults the template ships are removed unless
intake selects them. Lockfiles need the package registry, so the project
creates them with `python scripts/project/checks.py lock` and commits them
before its first check; a missing lockfile or tool fails that check rather than
skipping it, and the runner accepts no skip option. A recipe's `host_only`
check runs only on its listed host OS.

Catalog 1.1.0 brings the recipes to the releases the repo-bootstrap Skill's
references established on 2026-12-15 and writes their quality configuration:
ESLint 10 flat configuration (ESLint 9 for Next.js and Expo, whose framework
configurations accept no later major; the design system's starter takes Next.js to 10), typed `typescript-eslint` rules,
TypeScript `~6.0` with `strict` and `noUncheckedIndexedAccess`, Vitest 5, Vite 8,
Next.js 16, Expo SDK 58, Biome 2.6; Ruff with the default rules plus `I`,
`SIM`, `PT`, `C4` and `N`, and a mypy `strict` type-check check for Python;
Rust edition 2024 with `rustfmt.toml` and a Clippy `[lints]` table.

The stack binding contract grows additively. Edition 1.1.0 adds `java` and
`kotlin` to `languages`; edition 1.2.0 adds `hcl`, `yaml` and `shell`, and the
surface `infrastructure`. A binding that records an older `contract_version` stays
valid while it names only that edition's languages and surfaces. No recipe
generates infrastructure: the project writes that profile and its checks itself. The JVM recipes generate one
Gradle Kotlin DSL build with a single `app/` module, one version catalog
`gradle/libs.versions.toml` and convention plugins in an included `build-logic`
build. Gradle itself runs on the host JDK 17; the foojay resolver provisions the
JDK 25 build toolchain, which compiles with `release` 21. The wrapper is the
build's lockfile: `python scripts/project/checks.py lock` writes the pinned
Gradle wrapper (version and distribution checksum) once with a host Gradle run
in an empty build, and the project commits it; every check then runs
`./gradlew`. Java checks are Spotless with google-java-format, Checkstyle
naming and correctness rules, Error Prone with NullAway over JSpecify
`@NullMarked` packages at compile time, and JUnit 6; Kotlin checks are Spotless
with ktlint, the pinned detekt 2.0 alpha with a baseline and type resolution,
and JUnit 6; Android adds AGP 9 with built-in Kotlin, KSP, Compose,
`compileSdk` 37, `targetSdk` 36, `minSdk` 24 and Android lint. The generated CI
sets up a JDK for a JVM profile: a pinned `setup-java` (Temurin 17) on hosted
public runners, and on a private project's self-hosted runners a step that
fails unless the JDK on `PATH` is 17 or later, with the requirement stated in
the workflow; every job first validates the committed Gradle wrapper with a
pinned `gradle/actions/wrapper-validation`.
<!-- only:template:end -->

Language and surface axes. A profile is selected by its language axis and its
surface axis together. A language profile activates only from real files:

<!-- only:javascript,typescript:start -->
- JavaScript: a real `package.json` with a lockfile and the runtime version the
  intake names. Only the package's declared lint, test, and build scripts run;
  no script is assumed.
<!-- only:javascript,typescript:end -->
<!-- only:typescript:start -->
- TypeScript: the JavaScript evidence plus a real `tsconfig.json` that the
  package references. Its checks are the type check of the referenced project,
  then the impacted unit and integration tests.
<!-- only:typescript:end -->
<!-- only:python:start -->
- Python: `pyproject.toml` or the intake-named requirements file, with a lock
  strategy and source and test paths. Its checks are the lint, type, and test
  tools the project actually adopts (unittest or pytest) and the package build.
<!-- only:python:end -->
<!-- only:rust:start -->
- Rust: a Cargo workspace root (`Cargo.toml`), `Cargo.lock`, a toolchain pin,
  and crate paths. Its checks are `cargo fmt --check`, `cargo check --locked`,
  `cargo clippy --locked --all-targets`, `cargo test --locked -p <crate>` for the
  changed crate and its reverse dependents, and `cargo build --locked -p <crate>`
  where the crate ships a build target. The project's lint severity, features,
  and targets apply.
<!-- only:rust:end -->
<!-- only:java,kotlin:start -->
- Java and Kotlin: a Gradle build (`settings.gradle.kts` and the module
  `build.gradle.kts`) with its committed wrapper and version catalog. Its checks
  are the format, static-analysis, compile, test and assemble tasks run through
  `./gradlew`, on the toolchain the build names.
<!-- only:java,kotlin:end -->

The surface axis uses the rows above that this project keeps, plus
`application`: a CLI, desktop, or service that intake declares. Its checks are
the entrypoint, packaging, the OS target, and a config and error-contract smoke
check. Signing and distribution are separate from validation and need their own
intake and approval.

`infrastructure` covers configuration that provisions or deploys (`hcl`, `yaml` and
`shell` beside the application languages). No recipe selects its tools: the project
names its format, lint, validate and plan checks, leaves `install` empty when there
is nothing to install, and keeps an apply outside validation, under its own approval. A plan that
needs credentials never runs on untrusted pull-request code.

Activation is recorded in the binding `.agents/config/stack-profile-bindings.json`,
the machine record whose shape the schema
`docs/99.templates/01.contracts/stack-profile-contract.json` defines. Each active
entry declares `profile_id`, `enabled`, `languages`, `surfaces`, `package_root`,
`manifests`, `lockfiles`, `source_paths`, `test_paths`,
`dependency_profile_ids`, `toolchain`, `install`, `checks`, and `build_outputs`.
`enabled: true` requires an approved intake and manifests that exist and match
the entry. Paths are repository-relative and may not leave the root through `..`.
Each check declares `argv` as an array with its `cwd` and a timeout in seconds;
the runtime runs `argv` directly and never interprets a shell string.

A required check whose command, tool, or manifest is absent
fails; an optional flag never skips a required check. A
discovered manifest that no enabled profile covers is a finding.
An inactive profile installs no toolchain and launches
no job. The template default is `profiles: []`, and the template's required
checks pass without any stack. Stack discovery reports manifest candidates; it
never replaces the intake record or the binding entry.

Profile activation rules:

1. Intake must name the profile and concrete tool choices before the project
   creates stack manifests, package manager files, framework directories, or
   stack-specific CI jobs.
2. `scripts/lib/stack-discovery.*` may detect manifests after they exist, but
   detection does not replace the intake record.
3. `ws setup` may report optional profile tools, but it must not install them
   or fail the base template because they are missing.
4. Derived projects must update root `README.md`, stage READMEs, `.env.example`,
   and GitHub metadata to describe the selected
   profile as the project baseline.
5. CI/CD must remain governance-only in the base template and become
   stack-specific only in a derived project or a reviewed template extension.
6. Record activation as the enabled entry in the stack-profile binding, after
   intake names the profile and its real manifests exist. The binding is the
   machine record; detection never replaces intake.
7. An inactive profile installs nothing and launches no job. A required
   command, tool, or manifest that is missing is a failure, never a
   silent skip.

#### Optional Wiki Consumer

`.agents/config/wiki-consumer.json` lets a derived project use the LLM Wiki's
API or MCP server. The template ships it off and empty, and no shipped tool reads it.
 Setup, bootstrap and validation pass
without a Wiki, its credential or Kafka.

To use the Wiki, in this order:

1. Record the selection in the project's intake, with the Wiki owner's approval
   of the project, its namespace and its read scope.
2. Fill `base_url` (HTTPS), `wiki_contract_version`, `project_id`, `namespace`,
   `credential_ref` and `capabilities`, then set `enabled: true`.
   `project_id` is this project's own name in `.project-template.json`, so an
   enabled binding copied unchanged from another project fails; the Wiki enforces
   the namespace and credential separation. `credential_ref` names an environment
   variable (`ENV:NAME`); the value never enters the repository, and the secret
   scan, not this check, finds a value pasted where a name belongs.
3. Test a read and a refused read against the real Wiki, then enable each MCP
   client under `mcp_clients`, source export and telemetry one by one. Each is
   off by default and names its approved registration, source policy or
   telemetry contract in `ref`. The project's own provider configuration
   registers the client; the binding only records it.

To stop, set every `enabled` to `false` and revoke the credential at its issuer.
The binding holds no Wiki product schema, database or graph access, model
routing, web application settings, external-service connector or its secret,
or event transport such as Kafka; the Wiki owns those, and the check refuses
any other key. A service the project wants the Wiki to read or write is
registered through the Wiki's own per-project source and grant contract, not
in this file. Template lineage grants no Wiki access. An existing derived project
adopts the file and its check from a template release when it chooses to; a
project without the file does not use the Wiki.

#### Local-Only Surfaces

The following surfaces must not be copied into reusable template policy or committed as portable defaults:

- `.claude/settings.local.json`
- User-level Codex credentials or OAuth stores such as `~/.codex/.credentials.json`
- Unapproved provider hooks, MCP servers, and executable integrations
- `.workspace/**`
- `.agent-work/**`
- Repository files named with `temp_`, `_new`, `_old`, or `_backup`; delete
  scratch/comparison/backup artifacts before closure instead of committing or
  preserving them as local-only policy.
- `secrets/**`
- Credential files, auth databases, shell history, local logs, private keys, tokens, or machine-specific absolute paths

Agents may mention these paths as local-only examples, but must not read credentials or promote local state into governance documents without explicit user approval and a clear task need.

#### Readiness Checks

Use the smallest applicable check:

| Scenario | Command | Expected Interpretation |
| --- | --- | --- |
| Local prerequisite report | `bash scripts/ws.sh setup` | Reports required, optional, and conditional tools without mutating the workspace. |
| Explicit pre-commit validation | `pre-commit run --all-files` | Requires `pre-commit` on `PATH`; this workflow remains separate from profile prerequisite discovery. |
| Local Git hook activation report | `bash scripts/ws.sh setup` | Reports where hooks resolve, whether a `pre-commit` hook is installed, and whether a repository hook references a missing script. Report-only; it never changes user-owned hook or Git configuration. |

#### Enforcement Coverage of Provider-Native Paths

The enforcement point no longer excludes `.claude/**` and `.codex/**` from its
file list, so the filename-passing hooks receive provider-native paths like any
other tracked file. A commit touching only those paths reaches the secret
scanners directly, which is what the exclusion previously prevented.

The exclusion existed to keep formatters away from generated adapters. It was
removed only after every hook was run against the whole provider corpus in an
isolated copy and none of them reported a defect or rewrote a file, so the two
roots were being hidden from the scanners without protecting anything. The
formatter boundary that still matters is declared per hook rather than globally,
so a hook that must not rewrite a generated adapter names that path itself.

Record a provider-native change as covered by the staged secret scanners.

#### Hard Stops

Stop and resolve before closing the task when any of these conditions apply:

- A core governance runtime prerequisite is missing and the task depends on repository inspection, docs validation, or script validation.
- A binary required by the selected validation profile is missing when that profile's evidence is required.
- A selected validation or explicit pre-commit invocation lacks a required tool or its required version in the consuming job. Installation recipes and setup-step order are not separate QA checks; actual availability and failure propagation follow CI/CD Workflow.
- A tool is installed or local configuration is mutated from `ws setup`.
- a validation run mutates repository files instead of failing read-only; formatting/fix behavior belongs in the formatter run.
- A formatter/fixer pre-commit hook mutates files without explicit intent or the resulting diff is not reviewed.
- A stack-specific tool is treated as required before [Project Initialization Intake](../03.process/0008-project-initialization-intake.md) declares the stack.
- A profile-specific directory, manifest, CI job, linter, formatter, test runner, emulator, SDK, database, or deployment target is added before intake activates the profile. A configuration file that only refuses a tool is not an activation; see [Formatting and Linting Ownership](../../../.agents/governance/formatting-and-linting.md) section 4.
- Local-only surfaces are committed, copied into reusable policy, or used as canonical runtime authority.
- Optional missing tools are presented as proof that the base template itself is invalid without tying them to a declared task or stack.

#### Role definition

- Applies to all AI agents and maintainers validating whether the template can be used or maintained locally.

#### Procedure

1. Load this rule when a task touches setup, validation, local tooling, runtime readiness, bootstrap, CI portability, or agent-environment consistency.
2. Run `bash scripts/ws.sh setup` before environment-sensitive work when tool availability is unknown or relevant to the requested change.
3. Classify missing tools using the Local Prerequisite Classes table before deciding whether the task is blocked.
5. Select affected checks under [Validation Lifecycle](../04.quality/0007-validation-lifecycle.md) and [Quality Standards](../04.quality/0006-quality-standards.md); the selected stack's complete check set remains the complete local route when impact requires that scope. Missing required tools or versions leave the selected validation failed or incomplete. Check `pre-commit` separately before invoking an explicit pre-commit workflow.
6. In final handoff, record applicable final-input evidence and the review its Review risk requires, retaining valid observations and refreshing affected checks. Unknown impact requires broader verification; handoff alone does not. Label skipped or non-applicable checks as `skipped` or `N/A`; neither is a pass.

#### Constraints

- Keep setup commands report-only and non-mutating.
- Do not add default application stack requirements to the base template.
- Do not encode personal paths, local usernames, host-specific paths, secrets, or private endpoints in reusable files.
- Keep each common policy in its one owner: workspace (W) policies under
  `docs/00.workspace/**`, and agent-execution (A) and enforcement (I)
  policies, roles and Skills under `.agents/**` (SDLC Responsibility Layers).
  Each provider's native runtime surface (`.claude/**`, `.codex/**`, and the
  Antigravity native files under `.agents/`) must route to these owners without
  copying them.
- Update this rule, `scripts/setup/setup-environment.sh`, and `scripts/README.md` together when the prerequisite classes change.

### Exceptions

Environment Readiness may classify an optional tool as unavailable when the
task records the affected checks and a safe fallback. Missing required tools,
credentials, or runtime evidence must remain blockers rather than simulated
readiness.

#### Approval and Review

The task records the affected checks and the safe fallback, as the condition above
states.

## Enforcement

### Mechanisms

#### Verification

Use `bash scripts/ws.sh setup` when environment availability needs inspection and retain its report without installing or reconfiguring tools. Confirm that it distinguishes selected-profile tools from `pre-commit` for the explicit hook workflow. Exercise the affected prerequisite or workflow checks when their contracts change; a selected profile already performs its prerequisites. Final-input evidence and any broader profile selection follow Validation Lifecycle, Quality Standards and [Postflight](../04.quality/0005-postflight.md). Preserve local commit and server candidate checks at their required stages. Missing required tools or versions remain failures or incomplete evidence; installation declarations supply no substitute execution result.

### Limits

Availability of a tool in one checkout or shell is not portable evidence that
the command is available to repository automation (Local Tool Location
Evidence). Stack discovery may detect manifests, but detection does not replace
the intake record (Conditional Technology Stack Profiles). Installation
declarations supply no substitute execution result, and a skipped or
non-applicable check is not a pass (Verification; Procedure).

## Ownership

### Owner

Governance Architect writes this policy. Amending it is a Stage 00 policy change under
[Approval Boundaries](../04.quality/0001-approval-boundaries.md).

#### Related Documents

- [Bootstrap Governance](../../../.agents/governance/bootstrap.md)
- [Preflight Checklist](../../../.agents/governance/preflight.md)
- [Harness Library](../../../.agents/governance/harness-library.md)
- [Document Lifecycle](../03.process/0003-document-lifecycle.md)
- [Approval Boundaries](../04.quality/0001-approval-boundaries.md)
- [Agent Environment](0001-agent-environment.md)
- [Validation Lifecycle](../04.quality/0007-validation-lifecycle.md)
- [Common Agent Governance](../../../.agents/README.md)
- [Scripts & Utilities](../../../scripts/README.md)
- [Workspace Router](../../../AGENTS.md)
- [Claude root adapter](../../../CLAUDE.md)
