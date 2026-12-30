---
title: "CI/CD Workflow Governance"
version: "5.12.9"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2026-12-30"
artifact_id: "WS-PRC-0001"
scope: {"subject": "Project-Template", "layer": "workspace"}
lifecycle: "active"
kind: "ws-process-policy"
created: "2026-05-06"
---
# CI/CD Workflow Governance

## Purpose

Govern repository checks, branch promotion, release workflows, permissions,
and deployment approval with evidence appropriate to each execution boundary.

## Scope

Applies to the workflow files, their scripts, triggers, permissions,
artifacts, protected environments, a hosted build service configured from a
tracked file in this repository, and contributors who modify or approve them.

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | GitHub Actions jobs, local validators, hooks, and coverage enforcement | 1. Checks are not SDLC Gates | none | none |
| R2 | Workflow stage allocation | 2. Pull-request and integration checks | manual review | none |
| R3 | PR titles and commit messages | 2. Pull-request and integration checks | the `commit-msg` hook, for commit messages | none |
| R4 | Document-link validation | 2. Pull-request and integration checks | manual review | none |
| R6 | Where jobs run | 2. Pull-request and integration checks | operator readback | Operator readback (section 2) |
| R11 | Hosted results and integration exceptions | 2. Pull-request and integration checks | manual review | Current Task (section 2) |
| R12 | Each job | 3. Workflow security | manual review | none |
| R13 | Branch-filtered, scheduled, tag-triggered, `workflow_run`, and write-capable workflows | 3. Workflow security | manual review | none |
| R14 | Third-party actions and checkout credentials | 3. Workflow security | manual review | none |
| R15 | Cloud authentication and credentials | 3. Workflow security | manual review | none |
| R16 | Each consuming job | 3. Workflow security | runtime required-tool checks | none |
| R17 | Observations within a stage | 3. Workflow security | manual review | none |
| R18 | A skipped hook | 3. Workflow security | manual review | none |
| R19 | `pull_request_target`, deployment writes, generated branches, other elevated trust boundaries, and PR-controlled text in any step | 3. Workflow security | manual review | none |
| R20 | A `workflow_run` diagnostic | 3. Workflow security | manual review | none |
| R21 | Named evidence artifacts and secret scanner reports | 3. Workflow security | artifact producer | none |
| R22 | A coverage gate and the job result | 3. Workflow security | manual review | Summary records the non-applicability reason or failed result (section 3) |
| R23 | Coverage reports | 3. Workflow security | manual review | File identity and state before the producer run (section 3) |
| R24 | Merging application `test` and `test:coverage` | 3. Workflow security | manual review | none |
| R26 | Workflow-created PRs | 4. Release and deployment | none | none |
| R27 | Tags, GitHub Releases and release assets | 4. Release and deployment | none (conduct rules, not enforced by the guard) | none |
| R28 | Release steps | 4. Release and deployment | none | none |
| R29 | Generated changes and generated branches | 4. Release and deployment | index-aware validation | none |
| R30 | A real deployment | 4. Release and deployment | protected environment or human approval | none |
| R31 | Stack-specific jobs | 4. Release and deployment | none | none |
| R37 | Recording evidence | 5. Evidence boundaries | manual review | Evidence-boundaries table (section 5) |
| R40 | Retiring a test, production scanner, script or automation surface | 6. Active automation | manual review | Owning Task records caller, event/trust scope, inventory classification and disposition (section 6) |
| R41 | Housekeeping automation | 6. Active automation | none | none |
| R45 | A conditionally absent check | Exceptions | none | Owning policy's declared condition (Exceptions) |
| R46 | Derived project 5-stage non-redundant pipeline (`workspace_mode: derived`) | 7. Derived project 5-stage non-redundant lifecycle (`workspace_mode: derived`) | Bootstrap (`scripts/setup/lib/project_ci.py`, `scripts/setup/lib/project_strategy.py`); generated `checks.py` and `project-ci.yml` | Generated pre-commit hook configuration, `scripts/project/checks.py`, and `project-ci.yml` |

The text is canonical; `Where` names the item or section that states each rule.

#### 1. Checks are not SDLC Gates

GitHub Actions jobs, local validators, hooks, and coverage enforcement are
checks. The Scope Gate, Authorization Gate, and Integration Gate are the only
human authorization transitions named in [SDLC Gates](0011-sdlc-gates.md). A green check neither
substitutes for approval nor makes a failed required check pass.

#### 2. Pull-request and integration checks

[Validation Lifecycle](../04.quality/0007-validation-lifecycle.md) owns the stage allocation; workflows consume
that allocation, including stage ownership of implementation regression,
integrated-push jobs and the read-only format/lint of server build, deployment
and publication consumers, without a second phase table. [Quality Standards](../04.quality/0006-quality-standards.md)
owns purpose applicability and coverage evidence.

PR titles and commit subjects follow the grammar `.cz.toml` holds; the commit hook
refuses a subject that does not.
- Jobs run where the visibility recorded in `.project-template.json`
  (`repository_visibility`, written at intake) says. A public project uses
  GitHub-hosted runners only and never connects a public candidate to a self-hosted
  host. A private project uses only its own registered self-hosted runners; until it
  has one, its CI is unready. A project with no recorded visibility has no runner
  route. A visibility change re-decides runner routing, permissions and caches. A
  runner label proves no isolation: ephemeral teardown and the separation of host,
  network and credentials need operator readback before activation.

- Preserve actual failed, unavailable, skipped, queued and cancelled hosted
  results. Any permitted integration exception is scoped in its current Task
  under Approval Boundaries; it grants no standing waiver or server bypass.

Document-link validation follows Validation
Lifecycle R12, which owns that rule.

#### 3. Workflow security

- Each job declares least-privilege job-level `permissions` and a reviewed
  platform/process upper bound through `timeout-minutes`. That cancellation
  boundary is not a work deadline, reserve or execution reapproval gate.
  Termination preserves partial evidence and follows safe child cleanup.
- Branch-filtered, scheduled, tag-triggered, `workflow_run`, and write-capable
  workflows declare concurrency.
- Pull-request concurrency identifies the workflow, event, and pull-request
  number; non-PR lanes use the full ref so unrelated forks, schedules, and
  pushes cannot cancel one another.
- Third-party actions are pinned to full immutable commit SHAs. Checkout
  credentials use `persist-credentials: false` except in the narrowly approved
  generated-branch step that needs them.
- Prefer OIDC for cloud authentication. Do not place credentials in workflow
  files, fixtures, logs, or generated artifacts.
- Each consuming job prepares the runtime, tools and dependencies required by
  its selected validation and security producers. Installs in another job do
  not establish availability in that job. Installation recipes, setup-step
  order and package-install command spelling have no separate static QA check;
  runtime required-tool and version failures remain blocking. Actual security
  scanners and their failure propagation remain required.
- One job owns each observation within its assigned stage. Avoid repeating
  application lint, tests or measured coverage in a second job with identical
  purpose and inputs. Distinct scanner versions, trust boundaries and input
  scopes are not automatically equivalent.
- A skipped hook names a replacement whose event, branch, path, prerequisite,
  job and step execution conditions preserve execution and failure propagation
  for the adopted validation inputs. Hook existence or matching branches alone is
  insufficient. Confirm the actual producer route,
  not installation recipes or setup ordering. A static check does not establish
  hosted execution, server enforcement or input/version equivalence.
- `pull_request_target`, deployment writes, generated branches, and other
  elevated trust boundaries require explicit architecture and approval review.
  A job that holds a write permission or a publication credential never downloads
  an executable artifact that a PR job produced, and no step interpolates
  PR-controlled text into shell code: it reaches a script through an environment
  variable.
- A `workflow_run` diagnostic consumes allowlisted run metadata only. It does
  not check out or execute the completed run's head or download its artifacts.
- A named evidence artifact fails when its producer creates no file. Secret
  scanner reports must be redacted by their producer and have bounded retention.
- A coverage gate that a project adds fails its job when the producer or the
  threshold did not succeed, or when it is not known whether coverage applies.
  Where it does not apply, the summary records the reason. Applicable coverage
  retains its candidate-bound report producer and threshold.
- Coverage consumes only a report the current producer run generated. A file
  that merely exists at the expected path, parses or passes the threshold does
  not stand for the current run. A pre-existing file with a future timestamp is
  no evidence of generation either, so compare file identity and state with
  their values before the producer run and exclude unchanged candidates.
  A report in the example, template and build
  output paths that stack discovery excludes is not picked up by itself. When a report from such a path is
  needed, configure an explicit target path and confirm that the same producer
  run generated it.
  Application `test` and `test:coverage` merge into one producer only after the
  actual scripts, inputs, executed cases and the containment of their
  guarantees are confirmed. Neither the name nor a shared tool establishes
  equivalence, and the base template with no active application is not forced
  to run application checks.

#### 4. Release and deployment

- Workflows may create or update a PR but may not approve or merge their own PR.
- Dispatching a workflow that publishes no release, and observing its runs, need
  the approval that [Approval Boundaries](../04.quality/0001-approval-boundaries.md) asks for
  a Git-row action, or a standing delegation that covers them (R7) where the project
  records one.
- In a derived project, a tag or a GitHub Release is made only after a person's approval
  of that action ([Approval Boundaries](../04.quality/0001-approval-boundaries.md) R24).
  It names the exact merged commit and the version the project's manifests carry. An
  existing tag at another commit stops the release. A tag, a release and a published asset
  are never moved, overwritten or deleted; a correction takes a new version. Assets are
  uploaded to a draft and verified before it becomes public.
<!-- only:plugin:start -->
- The generated `plugin-release.yml` does this for a pushed version tag; the approval is
  the one for that tag.
<!-- only:plugin:end -->
- No release step pushes to `main` or `dev`; it publishes a work branch and
  opens a PR.
- Generated changes are staged before index-aware validation and validated
  before publishing their branch. An existing generated branch may advance only
  by normal fast-forward; an identical candidate tree is a no-op and divergence
  stops for manual reconciliation. Generated commits must not include CI-skipping
  markers. GITHUB_TOKEN-created PRs may await a
  maintainer's approval to run workflows; that approval starts checks and is
  separate from the human integration authorization required before integration.
- A real deployment uses a protected environment or equivalent explicit human
  approval and has current release, rollback, and incident procedures.
- Stack-specific jobs remain conditional until derived-project intake declares
  the stack and its toolchain.
- [Versioning](0012-versioning.md) owns what a version value means and when it
  increases; this policy owns how the tag and release are produced.

#### 5. Evidence boundaries

| Evidence | Proves | Does not prove |
| --- | --- | --- |
| Local command output | Checkout files and commands behaved as executed | Hosted run or server settings |
| Hook/runtime replay | Deterministic local adapter behavior | Human approval or branch protection |
| GitHub Actions run | The named hosted job ran for that ref | That the job is required by settings |
| Settings or API capture | Server-side configuration at capture time | Local checks passed |
| Human review or environment approval | The named authorization occurred | Automated checks passed |

Record pass, fail, skipped, cancelled, and unavailable outcomes accurately.
Commit SHAs may identify hosted runs or releases when operationally needed; do
not duplicate branch-head tracking in governance documents.


#### 6. Active automation


Retire a one-off, legacy, deprecated, duplicate or excessive test, production
scanner, script or automation surface only after preserving its still-valid
invariant in the durable current
owner and tracing live callers across
`.github/**`, hooks, profiles, Skills and operations. The owning Task records
caller, event/trust scope, inventory classification and keep/change/delete
disposition, including evidence when no deletion is justified. Update consumers
and focused checks together; rare but live commands and distinct security or
environment observations remain. Filename age or apparent duplication is not
proof of obsolescence.

Housekeeping automation may label an inactive Issue or pull request, but
inactivity alone never closes, cancels or completes work. Its status belongs to
the owner and, for execution, the owning Task.

Apply Quality Standards' necessity review to permanent checks as well as their
callers. A discontinued requirement receives its authorized retirement
disposition without a new substitute check. Preserve actual security producers,
required-tool failures and distinct trust-boundary observations. A scanner of
fixed historical vocabulary supplies no automatic proof of current authority.


#### 7. Derived project 5-stage non-redundant lifecycle (`workspace_mode: derived`)

Sections 1 to 6 hold for every workspace. For a
derived project initialized from `main` (`workspace_mode: derived`), bootstrap
separates QA and CI/CD responsibilities into five non-redundant stages paired
with `delivery.git_strategy` and `project.purpose_id`:

| Stage | Execution Surface | Jobs Run | Excluded to Prevent Duplication |
| --- | --- | --- | --- |
| **1. Local Dev (`edit`)** | IDE / `checks.py run --stage edit` | Fast format and non-JVM lint on active edits | Full-repo typecheck, JVM/native compile, full build, deploy |
| **2. Commit (`commit`)** | Derived pre-commit hook config (`pre-commit`, `commit-msg`) | `checks.py run --stage commit --staged` (staged-only lightweight format/lint + staged secret scan where selected) + Conventional Commit message check | `tsc`/`mypy`, Gradle compile/Android lint, unit/integration tests, full-repo secret scan |
| **3. Push / PR (`push`, `pr`)** | `pre-push` hook + `project-ci.yml` (`pr-triage`, `checks-<os>`) | Local `pre-push`: strategy-aware protected-branch guard + fast unit tests + secret scan where selected (`--stage push`). Remote PR CI (`concurrency` cancel-in-progress): advisory `pr-triage` summary + authoritative `checks-<os>` (`--stage pr`: format, lint, typecheck/compile, unit tests, full secret scan where selected) | Duplicate formatting at `push`, heavy production bundle/artifact builds (`merge` owns builds), deployment |
| **4. Merge (`merge`)** | `project-ci.yml` (`merge-build` on `push` to `dev`/`main` per strategy) | `checks.py run --stage merge` (**Build Once**): production/release build and immutable artifact upload (`build-artifact-<sha>`, 7-day retention) and the secret scan where selected; it tests nothing, and a private project's `workflow_dispatch`-only triggers run no remote scan until enabled | Re-running PR-only `pr-triage` or `checks-<os>` jobs (`checks-<os>` skips `push` events) |
| **5. Deploy (`deploy`)** | `project-ci.yml` (`deploy-promote`, when `deploy_environment != none`) | Downloads `build-artifact-<sha>` into protected environment (`staging`/`production` for `git-flow-lite`, `production` for `github-flow`/`trunk-based`) and runs `checks.py deploy`, which only checks that the artifact is present and deploys nothing until the project adds its own deploy step (`hotfix/*` follows fast-track PR to `main`) | Source rebuild, duplicate unit/integration test re-execution |

For `plugin` projects, `plugin-release.yml` runs `checks.py release`: the version check, `--stage pr`, `--stage merge` and the
kind release builds, with `concurrency` protection. It runs on Linux, so host-only
checks such as the Expo iOS build are skipped there. Private derived repositories keep
`workflow_dispatch:` only until their own self-hosted runner is registered (R6).

A push burst can skip intermediate commits in `merge-build`. A project that selected
the secret scan gets a `merge-build` job for it even with no merge-stage check. That
scan runs after the push, so it detects a leaked secret and does not prevent it; the
commit and push hooks prevent.

### Exceptions

A check may be conditionally absent only when its owning policy declares the
condition, such as no active application stack. Workflow security, human
approval, and protected-environment boundaries cannot be bypassed by a local
tool limitation.

#### Approval and Review

A permitted integration exception is scoped in its current Task under [Approval
Boundaries](../04.quality/0001-approval-boundaries.md), as section 2 states.

## Enforcement

### Mechanisms

#### Verification

Confirm that each changed workflow and metadata file follows the rules above. Final-input evidence follows
Validation Lifecycle and Quality Standards; use the selected stack's full check set when the
complete applicable scope is needed. For security-sensitive workflow changes
also run the security checks the repository has selected; for hosted claims capture the
actual run or settings evidence. Retained local evidence cannot substitute for
required hosted, generated-release or publication-candidate execution.

### Limits

A green check neither substitutes for approval nor makes a failed required
check pass (section 1). Read-only token permissions alone do not isolate a
persistent runner, the worker label proves no isolation, and configuration
edits do not activate a worker (section 2). Installation cost, a recipe or
installation declarations establish neither availability nor successful
execution; installation recipes, setup-step order and package-install command
spelling have no separate static QA check (sections 2 and 3). A static check of
a skipped hook does not establish hosted execution, server enforcement or
input/version equivalence (section 3). The ban on a hand-made tag or release
and on deleting, moving or overwriting a tag, Release or release asset is a
conduct rule, not enforced by the guard; a tag alone proves neither QA nor
successful publication (section 4). Each evidence type does not prove what the
evidence-boundaries table lists against it (section 5), and a tracked file
does not prove that a hosted service is connected or that a build ran (section 6). Retained local evidence cannot substitute for
required hosted, generated-release or publication-candidate execution
(Verification).

## Ownership

### Owner

Governance Architect writes this policy. Amending it is a Stage 00 policy change under
[Approval Boundaries](../04.quality/0001-approval-boundaries.md).

#### Related Documents

- [Git Workflow](0006-git-workflow.md)
- [Validation Lifecycle](../04.quality/0007-validation-lifecycle.md)
- [Quality Standards](../04.quality/0006-quality-standards.md)
- [Approval Boundaries](../04.quality/0001-approval-boundaries.md)
- [GitHub Repository Governance](0007-github-repository-governance.md)
- Operations procedures (`docs/05.operations/README.md`)
