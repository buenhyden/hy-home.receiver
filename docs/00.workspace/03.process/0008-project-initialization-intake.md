---
title: "Project Initialization Intake"
version: "4.17.8"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2026-12-30"
artifact_id: "WS-PRC-0008"
scope: {"subject": "Project-Template", "layer": "workspace"}
lifecycle: "active"
kind: "ws-process-policy"
created: "2026-05-19"
---
# Project Initialization Intake

## Purpose

Require explicit project identity, scope, ownership, runtime, quality, security,
and operations decisions before a derived project creates governed artifacts or
stack-specific automation.

## Scope

Applies when this repository is converted from the reusable template into a
derived project or when a derived project activates a new application stack.

### Exclusions

Stack activation under this policy does not gate template release, validation,
documentation, security, and operations work; section 4 keeps that work available
without an application stack. Model and account selection follows
[Model Policy](../../../.agents/governance/model-policy.md), as section 3 records.

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Before project-specific generation | 1. Intake before generation | none | the intake record, in the Stage 01 Requirement after bootstrap has run on the clean template tree <!-- only:template --> |
| R2 | Choosing a stack | 1. Intake before generation | none | none <!-- only:template --> |
| R3 | Unknown or optional intake choices | 1. Intake before generation | none | the recorded owner and follow-up condition <!-- only:template --> |
| R4 | Bootstrap identity transition | 2. Template-to-derived transition | Bootstrap | a dry run leaves `.project-template.json` byte-identical and a successful bootstrap produces `workspace_mode: derived` <!-- only:template --> |
| R5 | Bootstrap seed creation | 2. Template-to-derived transition | the checks the project's selected stack provides | no undeclared stack or stage artifact appears <!-- only:template --> |
| R6 | Generated TODOs | 2. Template-to-derived transition | none | none |
| R7 | Template maintenance artifacts | 3. Release-template boundary | manual review | none <!-- only:template --> |
| R8 | Deriving a project | 3. Release-template boundary | Bootstrap refuses a history in which any ref retained Archive records, before it changes a file | none <!-- only:template --> |
| R9 | Release process | 3. Release-template boundary | strict distribution verification | none <!-- only:template --> |
| R10 | Model and account selection at intake | 3. Release-template boundary | none | the recorded provider, choice, access evidence and constraints |
| R11 | An unavailable observation at intake | 3. Release-template boundary | none | none |
| R12 | Activating a stack | 4. Conditional stack activation | none | the corresponding manifest and the enabled binding entry |
| R13 | Before activating an implementing role | 4. Conditional stack activation | none | the intake record |
| R14 | Work without an application stack | 4. Conditional stack activation | none | none |
| R15 | Once a stack is active | 4. Conditional stack activation | none | none |
| R16 | Base template | 4. Conditional stack activation | none | none |
| R17 | Runtime surfaces during bootstrap | 5. Runtime surfaces | none | none |
| R18 | After the identity transition | 6. Authoring sequence | none | the approved exception record when used |
| R19 | Deferring an intake item | Exceptions | none | the recorded owner, decision trigger and affected downstream work |
| R20 | Reading intake | 2. Template-to-derived transition | Bootstrap | the intake record <!-- only:template --> |
| R21 | Visibility, license and security channel | 2. Template-to-derived transition | Bootstrap | LICENSE, `.github/SECURITY.md` and the intake record |
| R22 | Generating the selected stack | 4. Conditional stack activation | Bootstrap | the generated binding and the intake record <!-- only:template --> |
| R23 | Generating the project purpose | 4. Conditional stack activation | Bootstrap | the intake record's generated `purpose_id` <!-- only:template --> |
| R24 | Generating integrated Git, review, hook, and 5-stage CI/CD strategy | 4. Conditional stack activation | Bootstrap (`scripts/setup/lib/project_strategy.py`) | the intake record `project-intake.json` in `.agents/config/`, generated pre-commit hook configuration, PR templates, `CONTRIBUTING.md`, `project-ci.yml` <!-- only:template --> |

The text is canonical; `Where` names the item or section that states each rule.

In a project that has started, the intake record `project-intake.json` in `.agents/config/`
states what was chosen,
the README states it, and a bootstrap is refused. What the project did not choose is not in
its policies, roles and Skills. A later choice, such as another language or a first screen, is a
change of the Stage 01 Requirement with the user's approval; its rules and references come
back from the template release the project started from.

<!-- only:template:start -->
#### 1. Intake before generation

Before project-specific generation, record:

- project name, purpose, stakeholders, and owning organization;
- product boundary, primary users, success criteria, and explicit non-goals;
- repository, license, security contact, data classification, and external
  service boundaries;
- selected runtime, language, package manager, framework, persistence, and
  deployment target, or an explicit `not selected` value;
- whether the project has a user interface and, if so, its platform, UI folders and
  design system: `hy.design-system` (the default, with its theme and motion), another
  one with its name, documentation and packages, or none;
- test, coverage, lint, format, type, build, release, rollback, and operations
  expectations;
- human and canonical agent role ownership.

Do not infer a stack from examples, installed local tools, or agent preference, and
do not infer a user interface from the stack: `node-backend` can hold an Electron app
and `web-frontend` a server without a screen. Bootstrap refuses a new project whose
stack may show a user interface while its intake does not say.

For a Next.js, Electron or Expo stack that uses `hy.design-system`, bootstrap adds its
starter from one pinned commit of its private repository, through the user's own
Git access. The intake then names the platform of that stack and, as the only UI folder,
the folder of its `package.json`; a named Node.js version is 26 or later. A starter that
cannot be downloaded does not undo the bootstrap, which names what is missing and the
command that adds it later. That command never overwrites a file changed since bootstrap.

The starter installs private packages, which needs access this repository cannot give:

- on a developer's machine, a separate token that can only read packages. Never use a
  token that can also write, because an installation can run code of the packages;
- in GitHub Actions, read access for the project's repository in the settings of each
  package. The generated workflow asks for `packages: read` and hands its token to the
  installation step only.

A pull request from a fork of a public project cannot read private packages, so its
checks fail at the installation.
Unknown mandatory choices remain blockers; optional choices may be deferred
with an owner and follow-up condition.

The intake record stays outside the repository until bootstrap has run on the
clean template tree, because bootstrap refuses uncommitted or untracked files.
After bootstrap has applied, the approved intake is recorded in the Stage 01
Requirement. This order follows the [repo-bootstrap](../../../.agents/skills/repo-bootstrap/SKILL.md)
steps 1 to 5. A derived workspace is never bootstrapped again; its readiness is
checked under that Skill's step 7.
<!-- only:template:end -->

#### 2. Template-to-derived transition

<!-- only:template:start -->
`.project-template.json` is the machine identity. Bootstrap accepts only a
valid schema-v1 identity with `workspace_mode: template`. Because it resets
stage folders and rewrites files, it also refuses a working tree with
uncommitted or untracked changes before it changes a file, so uncommitted work
is never lost; committed stage-folder content is still reset and stays
recoverable from Git history, and ignored files are outside this check. A dry
run leaves `.project-template.json`
unchanged. A successful non-dry run atomically changes the mode to `derived`
and sets the project name; failure restores the prior state. When intake has
decided the repository visibility, bootstrap's `--visibility public` or
`--visibility private` also records `repository_visibility` in the same
transition. [CI/CD Workflow](0001-ci-cd-workflow.md) routes the project's CI
runners by it: public uses GitHub-hosted runners, private its own registered
self-hosted runners, never the Template's. Until it is recorded, the project
has no runner route.

`scripts/setup/bootstrap-project.py` is the one bootstrap coordinator;
`scripts/setup/bootstrap-project.sh` only calls it. It reads `--intake-file`
JSON or the intake flags under the closed contract
`docs/99.templates/01.contracts/project-intake-contract.json`, answers `--help`
without a change, and refuses an invalid intake, an unknown stack recipe or a
framework outside the recipe catalog before any file changes. It then runs the
bootstrap transaction, which writes the validated intake to
the intake record `project-intake.json` in `.agents/config/` with what it generated. A derived workspace
is never bootstrapped again (NO_REINIT): every run on an existing derived
repository, a dry run or a re-run with exactly the recorded intake included,
is refused with a `NO_REINIT` message before any file changes, so bootstrap
runs zero times there.

Bootstrap may create the first draft Stage 01 Requirement seed. It must not
create Architecture, Spec Package, Operations, Reference, or Archive instances
before their applicable SDLC transition and Registry contract are satisfied.
Registered empty stage routers are reusable structure, not project instances.
<!-- only:template:end -->

A derived repository adopts a later template release only through its own reviewed
change; it does not copy the template's own QA tree or call a check the release does
not ship, and it generates the checks of its own stack after its own design.

Visibility and license are separate decisions. A new public project gets the
MIT license, naming the license holder or author, and GitHub private
vulnerability reporting as its security channel; a repository owner or admin
enables that reporting in the repository settings, which bootstrap does not
change. A new private project gets a LICENSE holding exactly "All rights
reserved. No license is granted." and a confidential channel: an issue in the
private repository, an internal channel, or an email address, with the contact
recorded at intake. An existing LICENSE is never changed. Without a recorded
visibility neither the license nor the channel is set, and `--security-email`
is no longer required.

Generated TODOs are draft intake prompts, not approved requirements.

#### 3. Release-template boundary

<!-- only:template:start -->
`main` is the starting point of other projects. It carries the required empty
README and folder `AGENTS.md` routing structure. Template
maintenance artifacts remain on `dev` and are not copied into a derived
project. Stage 98 keeps only its empty catalog router.

Derive a project only from a history without the maintenance surface: create
the repository from `main` with "Use this template", or clone it with
`git clone --single-branch --branch main`. Bootstrap refuses a history in which
any ref retained Archive records, before it changes a file.

Do not retain compatibility documents, redirects, historical
packages, or migration ledgers to explain the transition.
<!-- only:template:end -->

Model/account selection follows [Model Policy](../../../.agents/governance/model-policy.md). Generated
intake carries no upstream configured model or effort. Record destination
provider, authorized model/effort choice, available account access evidence and
permission constraints before configuring its native source. An unavailable
observation remains unobserved; do not collect credentials or private stores,
make a paid probe or change global runtime settings to complete intake.

Every role has one of four classes, and each provider gets one model and effort per
class. Choose the same intent on every provider; no equal behavior follows from it. Use
this table to choose; Model Policy owns the classes, and the common role manifest gives
each role its class:

| Class | Choose it for |
| --- | --- |
| reasoning | Decisions that are costly to reverse: requirements, architecture, risk, governance and independent review. Take the strongest model the account allows, and never lower it for review. |
| operations | Delivery and recovery steps that act on running services, where a wrong step costs more than a slow one. |
| implementation | Code, tests, security work and research, which are the bulk of the work and are checked by tests and review. |
| bounded | Commit messages, document structure and prose, whose result one reading can check. A fast model is enough. |

#### 4. Conditional stack activation

A stack becomes active only after intake names its concrete choices and creates
the corresponding manifest. Before activating an implementing
role, intake also names concrete implementation paths, accompanying
implementation-test paths, and independent verification paths with one writer
per file. Their available definitions and discovered adapters do not satisfy
this requirement. Template release, validation, documentation, security, and
operations work remains available without an application stack.

Once active, the derived project must align:

- source and test structure;
- deterministic dependency installation and lock strategy;
- lint, format, type, build, test, and project-declared coverage evidence
  with measured scope, risk, baseline, environment and explicit threshold;
- data and secret handling;
- stack-specific CI jobs and deployment approvals;
- root README and `.env.example` placeholder names;
- with a user interface, the `DESIGN.md` and the settings or design values that
  bootstrap wrote ([Design System](../04.quality/0003-design-system.md));
- current Stage 05 release, rollback, incident, and service procedures required
  by the operating model.

Activating a stack writes its entry to the stack-profile binding
`.agents/config/stack-profile-bindings.json` with `enabled: true` only after
intake names the concrete choices and the real manifests exist. Stack discovery
may detect manifests, but it never replaces the intake record or the binding
entry. The binding's shape, path, and execution rules are in
[Environment Readiness](../05.environment/0002-environment-readiness.md#conditional-technology-stack-profiles).

<!-- only:template:start -->
Bootstrap generates an activated stack from the recipe catalog that
[Environment Readiness](../05.environment/0002-environment-readiness.md#conditional-technology-stack-profiles)
describes: only the selected recipes' files, their binding entries with
`enabled: true`, the project's check runner `scripts/project/checks.py` and its
workflow `project-ci.yml`, one job per supported OS on the
runner route the visibility sets; a private project's workflow starts only by
manual dispatch until its own runner is registered. It writes the lineage record
`template-lineage.json` in `.agents/config/`, which names the version and the template release the project
started from; `bash scripts/ws.sh lineage --against <release>` compares the two and
changes nothing. The changelog of the template leaves; one with entries of its own
stays. It also writes the update entries
of `.github/dependabot.yml` and the bot policy for the package managers of the stack,
unless either file is no longer the one the template ships; it then says so
([GitHub Repository Governance](0007-github-repository-governance.md) section 5). It removes the template's
Prettier and detect-secrets defaults unless intake selects them, and seeds the
intake's question budget into `.agents/config/interaction-policy.json` once.
A selected detect-secrets scan runs in that runner and workflow over the
tracked files, except those the Template's own hook skips and the intake
record, in batches that fit a Windows command line. A check a recipe scopes to one host OS, such as the Expo iOS
native build on macOS, runs only in that host's job, and intake that omits
that host is refused. The recipes enforce no coverage threshold, so intake
refuses a threshold above 0 rather than recording one nothing checks.

Intake may also record the closed project purpose `project.purpose_id`. The
purpose catalog `docs/99.templates/01.contracts/project-purpose-catalog.json`
gives each purpose its supported recipes, folder tree, layering rules and test
layout; bootstrap adds the purpose's layer folders to the selected recipes, or
for `monorepo` places each recipe under `apps/<recipe_id>/` with its binding
paths and gives its Python and Rust packages one uv and one Cargo workspace
root and lockfile, and refuses an unknown purpose, a purpose without a recipe, an
unsupported stack and purpose combination, two recipes of one ecosystem in a
monorepo, and a framework reserved for another purpose. The
repo-bootstrap Skill's references record the researched sources behind each
layout and quality setting.

For `plugin`, intake also records `project.plugin`: the closed plugin kind
(`agent-plugin`, `mcp-server`, `app-host-plugin`, `browser-extension` or
`build-tool-plugin`) and, where the kind needs them, the host, the minimum host
version, the Python entry-point group and the release files (the kind's
defaults when none are named). `project.plugin.has_ui` states whether the plugin
shows a user interface; intake never infers it, and an intake of contract
edition 1.0.0 has no such field. The catalog's `plugin` entry gives each kind and
host variant its supported recipe and framework, its tree with the host-API
boundary (only the entry file imports the host API), its manifest skeleton, its
checks including the host's own validate step where one exists, and its release
build. Bootstrap refuses a missing or unknown kind, a missing host field, more
than one recipe and any unlisted combination before any file changes, and
writes a generated version check (`python scripts/project/checks.py version`)
that requires the host manifest, the package manifest and the release tag to
share one version, and a tag-driven release workflow `plugin-release.yml` that
runs that check, the checks and the release build in a read-only job, then
publishes and verifies the release files in a separate job with write access;
a release file is a safe relative path or glob, and a bundle's slug must be a
plugin name its host accepts. Every kind is generic: it carries no name, file or setting
of a specific plugin repository.

The base template remains stack-neutral and must not fail because optional
application tooling is absent. Its binding is `profiles: []`.

Intake also supports `delivery.git_strategy` (`git-flow-lite` default, `github-flow`,
or `trunk-based`) and optional `delivery.deploy_environment` (`none`,
`staging-and-production`, or `production-only`). While `Project-Template` itself
stays on fixed `dev -> main` maintenance, bootstrap configures the derived project
from these choices by writing its pre-commit hook configuration, strategy-aligned
PR templates, derived `.github/CODEOWNERS` entries, customized `CONTRIBUTING.md`,
`scripts/harness/protected-branch-push.py` strategy rules, and `project-ci.yml`;
[Git Workflow](0006-git-workflow.md) section 7 owns the branch/review lanes and
[CI/CD Workflow](0001-ci-cd-workflow.md) section 7 owns the 5-stage non-redundant
pipeline.

Bootstrap records `delivery.git_strategy` and `delivery.deploy_environment` in both
`project-intake.json` and the Stage 01 Requirement seed.
<!-- only:template:end -->

#### 5. Runtime surfaces

`.claude/**`, `.codex/**`, and the Antigravity native files under `.agents/`
(`.agents/agents/*.md`, `.agents/hooks.json`, `.agents/rules/antigravity-workspace.md`,
and `.agents/providers/antigravity/**`) remain provider-native adapters subordinate to
Stage 00. Do not create cross-provider hook stores, a tracked default MCP
server, or a parallel policy tree during bootstrap. `.workspace/**` and
`.agent-work/**` remain local, transient, and untracked.

#### 6. Authoring sequence

After the identity transition, use the Stage 99 Registry and forms in canonical
SDLC order: Requirement, Architecture, Spec Package, then Operations. A new
stage artifact is authored only when the upstream authority is sufficient or
an approved exception records the missing input and risk.

### Exceptions

An optional intake item may be deferred when its owner, decision trigger, and
affected downstream work are recorded. Project purpose, authority ownership,
security contact, protected-action boundaries, and any runtime required for the
next stage cannot be inferred or silently deferred.

## Enforcement

### Mechanisms

#### Verification

Confirm a dry run leaves `.project-template.json` byte-identical, a successful
bootstrap produces `workspace_mode: derived`, and no undeclared stack or stage
artifact appears. Then run the checks the project's selected stack provides.

### Limits

An available role definition and a discovered adapter do not satisfy the activation requirement (4. Conditional
stack activation). Generated TODOs are draft intake prompts, not approved
requirements (2. Template-to-derived transition), and an unavailable model or
account observation remains unobserved (3. Release-template boundary).

## Ownership

### Owner

Governance Architect writes this policy. Amending it is a Stage 00 policy change under
[Approval Boundaries](../04.quality/0001-approval-boundaries.md).

#### Related Documents

- [Bootstrap](../../../.agents/governance/bootstrap.md)
- [Environment Readiness](../05.environment/0002-environment-readiness.md)
- [Documentation Protocol](0005-documentation-protocol.md)
- [SDLC Gates](0011-sdlc-gates.md)
- [Document Lifecycle](0003-document-lifecycle.md)
- Stage 99 Templates (`docs/99.templates/README.md`)
- Project Operations guides (`docs/05.operations/README.md`)
