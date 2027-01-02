---
title: "GitHub Repository Governance"
version: "5.6.0"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2027-01-02"
artifact_id: "WS-PRC-0007"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-process-policy"
created: "2026-04-10"
---
# GitHub Repository Governance

## Purpose

Define intended GitHub repository controls and the evidence required before
claiming that GitHub enforces them.

## Scope

Applies to branch rules, pull requests, reviews, CODEOWNERS, Actions,
permissions, tokens, environments, security features, repository metadata, and
GitHub-specific automation.

### Exclusions

This policy does not restate the branch roles, pull-request route, human
approval requirement, or merge and synchronization rules that
[Git Workflow](0006-git-workflow.md) owns, and it holds no time-bound repository
observation; sections 1 and 6 record both boundaries.

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Branch roles, pull-request route, human approval, merge and synchronization | 1. Branch and review intent | none | none |
| R2 | Claiming that GitHub enforces a control | 1. Branch and review intent | manual review | settings or API capture recorded in the owning work item |
| R3 | While the plan offers no server-side branch or tag protection | 1. Branch and review intent | local pre-push hook; Infra DevOps | none |
| R4 | CODEOWNERS review routing | 2. Ownership and metadata | none | none |
| R5 | Issue and PR templates | 2. Ownership and metadata | none | none |
| R6 | Recording requests, scope, execution and planning | 2. Ownership and metadata | none | links in PR metadata |
| R7 | Acceptance | 2. Ownership and metadata | none | the Task's Criterion Decisions row |
| R8 | Project synchronization | 2. Ownership and metadata | none | none |
| R9 | A local project view | 2. Ownership and metadata | manual review | none |
| R10 | Source references and hosted Project facts | 2. Ownership and metadata | none | separate actual readback |
| R11 | GitHub-native agent instructions | 2. Ownership and metadata | none | none |
| R12 | Workflow files | 3. Actions security | local workflow validation | none |
| R13 | Action pins | 3. Actions security | none | the change evidence |
| R14 | Self-hosted PR jobs | 3. Actions security | none | configuration and execution evidence |
| R15 | Workflow inventory | 3. Actions security | none | none |
| R16 | Tokens and credentials | 4. Tokens, secrets, and incidents | none | none |
| R17 | A secret incident | 4. Tokens, secrets, and incidents | manual review | the separate explicit authorization |
| R18 | Security features | 5. Security features and required checks | none | none |
| R19 | Required-check configuration | 5. Security features and required checks | none | none |
| R20 | Time-bound observations, account scopes, run results, and setting snapshots | 6. Current-state evidence | none | the owning record |
| R21 | Before integration | Verification | manual review | review and hosted check evidence for the same head commit |
| R22 | A GitHub control exception | Exceptions | manual review | the exception record |
| R23 | Dependency update cooldown | 5. Security features and required checks | the bot PR check in the PR workflow | the PR check result |
| R24 | Configuring the cooldown | 5. Security features and required checks | the bot PR check in the PR workflow | none |
| R25 | A bot PR | 5. Security features and required checks | the bot PR check in the PR workflow | the PR check result |
| R26 | A pinned dependency with a reviewed advisory | 5. Security features and required checks | manual review | the Task that updates the pin |
| R27 | A security pull request aimed at a default branch that is not the integration branch | 5. Security features and required checks | manual review | the pull request that makes the update on the integration branch |

The text is canonical; `Where` names the item or section that states each rule.

#### 1. Branch and review intent

[Git Workflow](0006-git-workflow.md) owns branch roles, the pull-request route,
the human approval requirement, and the merge and synchronization rules. They
are not restated here, so a change to them has one place to be made. This file
records which GitHub controls the repository intends to rely on, and what
evidence is required before claiming GitHub enforces them.

Repository files express intended controls. They do not prove branch
protection, required checks, review dismissal, code-owner enforcement, or
environment protection. Current server claims require settings or API evidence
captured for the relevant repository and time.

Where a repository's plan offers no server-side branch or tag protection, no policy
claims a server refusal; the local pre-push hook and the written rules in
[Git Workflow](0006-git-workflow.md) section 4 apply. Infra DevOps adopts the
protection, or records the compensating control, when the plan allows it.

#### 2. Ownership and metadata

`CODEOWNERS` routes review only after placeholders are replaced by valid users
or teams and matching server rules are enabled. Issue and PR templates collect
evidence; they do not authorize actions or create new policy.

The `.github/**` surface is repository operations, not an instruction layer.
Issues own incoming requests and their priority; the Spec owns the approved
scope and acceptance contract; its Tasks own execution and evidence. GitHub
Project is a derived planning view of those records, not another approval,
execution or status ledger. Link these owners in PR metadata instead of copying
Spec or Task state into competing records. A closed Issue, including one closed
automatically by a `Resolves #` reference when its pull request merges, and a
Project or board state never stand in for a Task's acceptance, which only the
Task's Criterion Decisions row records. No hosted Project synchronization is
adopted, so a failed Project update has no fallback to state; one is added with
any synchronization adopted later, and it never overrides Task state.

A local project view derived from a Spec Package carries stable IDs, short titles
and derived Task state. An Issue URL and priority shown in it come only from the
same repository and are labelled external input rather than
verified server authority. The view writes neither documents nor Project state and
copies no Task body. Source references carry repository paths and local state;
immutable blob URLs require exact committed-byte equality. Local revision
identity does not establish hosted availability. Project configuration, fields,
App permissions and sync behavior require separate actual readback; unavailable
scope or HTTP errors remain unknown.

Common agent governance lives in Stage 00 and provider-native adapters live in
`.claude/**`, `.codex/**`, and the Antigravity native files under `.agents/`
(`.agents/agents/*.md`, `.agents/hooks.json`, `.agents/rules/antigravity-workspace.md`,
and `.agents/providers/antigravity/**`). GitHub-native agent instruction copies are
prohibited unless a future approved architecture explicitly changes this
boundary.

#### 3. Actions security

Workflow files follow the CI/CD policy: least privilege, bounded timeouts,
explicit concurrency where required, immutable third-party action pins,
disabled checkout credentials by default, no untrusted privileged trigger, and
no self-approval or self-merge. Resolve each approved action SHA from the
current workflow declaration and its change evidence; do not copy a dated pin
example from policy or replace an immutable pin with a mutable tag.

Self-hosted PR jobs use the untrusted-code isolation boundary defined by
[CI/CD Workflow](0001-ci-cd-workflow.md). Runner labels or read-only tokens alone
provide no proof of ephemeral isolation; retain configuration and execution
evidence before claiming that boundary is enforced.

The active workflow set and job topology are derived from
the workflow files. Do not maintain a frozen inventory or exact role matrix
in prose or validation fixtures.

#### 4. Tokens, secrets, and incidents

Use the narrowest token and permissions for the shortest necessary duration.
Never commit credentials or emit them in logs or artifacts. Prefer OIDC for
cloud access and protected environments for deployment.

A secret incident follows the current incident and credential-rotation
procedures. History rewriting, forced ref updates, or destructive cleanup
requires separate explicit authorization naming the affected refs, risk,
rollback, and coordination plan. This policy does not grant a blanket
force-push exception.

#### 5. Security features and required checks

Enable dependency, secret, and code-scanning features according to repository
risk and available licensing. Required-check configuration must reference
current hosted check identities and be reverified after a workflow rename.

A successful local or hosted check does not prove that GitHub requires it.
Conversely, a settings capture does not prove the check passed for a change.

Dependency updates follow the user's cooldown table: minor and patch 7 days,
major 14 days, an exact trusted entry its recorded 1 to 3 days (default 2),
and a **High or Critical** security fix (`severity in {"high", "critical"}` or `CVSS >= 7.0`, `POL-02`) 0 days with `security_automerge: false`. Low and moderate advisories retain their standard 7-day/14-day cooldown. The age counts from the later of the registry's
release time and the pinned commit's date, never from a rebase. Both dates are
set upstream, and only an immutable release fixes them; for a release that is
not immutable the age also counts from the PR's last update time, which
GitHub records, the upstream cannot set and a new head restarts, and a missing
update time is not adoptable; a missing or future timestamp,
or a tag that now points at another artifact, is not adoptable, and an earlier
release time is never reused for it. A security fix is one for which GitHub's
advisory database holds a reviewed, not withdrawn advisory that names the
package, holds the old version inside its vulnerable range and names a patched
version the update reaches; the PR's text, label or title names nothing; its 0 days means immediate review, never an automatic merge or a
skipped check. The trusted allowlist in `.github/dependency-policy.json` starts
empty; the 2-day wait applies only to an entry added later with its exact
package, update types, days, owner, reason and expiry.

The bot's native cooldown carries the table only where its ecosystem supports
the key: Dependabot takes `default-days` for every ecosystem and the
`semver-*-days` keys only where they are supported, which excludes GitHub
Actions, Docker and Helm. A wait the bot cannot express is enforced on the bot
PR by the bot PR check, never by `cooldown.exclude`, which removes the
wait, or by a second update block. A native cooldown delays when the PR opens;
the check decides when it may be adopted. Renovate is not installed, so no
second bot competes for the same dependency.

The bot PR check is `scripts/dependency-bot-pr.mjs` (Node 26 ESM); the PR workflow runs the
base commit's copy with the base commit's policy. In a derived project bootstrap writes
one update entry per package manager of the selected stack, the bot policy that names
the files those entries change, and the step that runs the check. A project that adds a
package manager later adds its entry and its paths in one change. When the base lacks the
check or its policy, every pull request fails until a maintainer restores the file on the
base; a missing file is never read as nothing to check.

A PR from a declared bot, or on a declared bot's branch prefix, must match that
bot's numeric account and `Bot` type, come from a branch of this repository
rather than a fork, target its declared base and change only its declared
paths (`.github/dependency-policy.json`). The login alone trusts nothing, and a
bot PR still passes every required check and review.

Every pin named here has one updater. A declared bot proposes updates of GitHub Actions pins;
Infra DevOps takes them in and updates the other pins under `.github/`. Platform
Engineer updates the validation environment's lock and the hook revisions. A pin with a reviewed `high` or `critical` (`CVSS >= 7.0`) advisory is updated on a work branch without waiting out a cooldown (`security_automerge: false`); `low` and `moderate` advisories observe the standard cooldown.

A security pull request always targets the default branch. Where that branch is not the
integration branch it is not adopted: the same update is made on the integration branch
and reaches the default branch by the ordinary route.

The lowest old version classifies a dependency update, and every changed line of its
pull request is a full commit pin with its version comment.

#### 6. Current-state evidence

Time-bound observations, account scopes, run results, and repository-setting
snapshots belong in the owning Spec Task, audit, incident, release, or
operations record. Active policy contains durable rules only.

### Exceptions

A GitHub control exception requires the approving human, exact repository and
ref or setting, reason, compensating control, expiry, rollback, and
reconciliation path. Urgency does not authorize self-approval, unreviewed
protected-branch changes, secret exposure, or destructive history mutation.

## Enforcement

### Mechanisms

#### Verification

Validate repository metadata and workflows locally. For actual enforcement,
inspect current GitHub settings or API results and record the capture in the
owning work item. Confirm that review and hosted check evidence refer to the
same head commit before integration.

### Limits

Repository files express intended controls; they do not prove branch
protection, required checks, review dismissal, code-owner enforcement, or
environment protection. The private Template repository's plan offers no
server-side branch or tag protection (1. Branch and review intent); a derived
project observes its own. A
successful local or hosted check does not prove that GitHub requires it, and a
settings capture does not prove the check passed for a change (5. Security
features and required checks). Local revision identity does not establish
hosted availability (2. Ownership and metadata).

## Ownership

### Owner

Governance Architect writes this policy. Amending it is a Stage 00 policy change under
[Approval Boundaries](../04.quality/0001-approval-boundaries.md).

#### Related Documents

- [Git Workflow](0006-git-workflow.md)
- [CI/CD Workflow](0001-ci-cd-workflow.md)
- [Approval Boundaries](../04.quality/0001-approval-boundaries.md)
- [Quality Standards](../04.quality/0006-quality-standards.md)
- Operations procedures (`docs/05.operations/README.md`)
- [GitHub Repository Surface](../../../.github/repository-surface.md)
