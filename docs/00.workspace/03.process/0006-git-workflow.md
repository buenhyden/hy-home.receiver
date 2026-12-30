---
title: "Git Workflow Governance"
version: "8.10.1"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2026-12-30"
artifact_id: "WS-PRC-0006"
scope: {"subject": "Project-Template", "layer": "workspace"}
lifecycle: "active"
kind: "ws-process-policy"
created: "2026-03-25"
---
# Git Workflow Governance

## Purpose

Define a reviewable, reversible Git and pull-request workflow without parallel
branch ledgers or copied commit provenance.

## Scope

Applies to contributors and agents that create branches, commits, tags, pull
requests, reviews, merges, worktrees, or release synchronization.

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Branch roles and topic branches | 1. Branch roles | none | none |
| R2 | Changes to `main` and `dev` | 1. Branch roles | PreToolUse guard (plain forms), Claude deny rules and the `protected-branch-push` pre-push hook where linked refuse direct pushes (section 4) | none |
| R4 | Each commit | 2. Commits | manual review | none |
| R5 | Commit message grammar | 2. Commits | the `commit-msg` hook | none |
| R6 | Generated Merge/Revert messages, PR titles and the `release` type | 2. Commits | the `commit-msg` hook, for commit messages | none |
| R7 | Breaking-change markers and version decisions | 2. Commits | manual review; [Versioning](0012-versioning.md) R10 and R11 | none |
| R8 | Validating commit messages and squash titles | 2. Commits | none | none |
| R9 | Agent-authored commits | 2. Commits | manual review | Commit body (section 2) |
| R10 | Issue references and branch tracking | 2. Commits | manual review | none |
| R11 | Commit SHAs in governed documents | 2. Commits | manual review (Verification) | none |
| R12 | Opening a pull request | 3. Pull requests and review | manual review | PR body (section 3) |
| R13 | Semantic verification of a PR | 3. Pull requests and review | manual review | none |
| R14 | Before merge | 3. Pull requests and review | manual review | Record of which authorization applied (section 3) |
| R15 | Local checks, hosted observations and hosted-success exceptions | 3. Pull requests and review | none | none |
| R16 | Merge method | 4. Merge and synchronization | none (the choice of merge method is conduct) | none |
| R17 | An agent merging a PR | 4. Merge and synchronization | none | Review disposition in the owning Task or the PR body (section 4) |
| R18 | A forced merge (`gh pr merge --admin`) | 4. Merge and synchronization | PreToolUse guard; Claude deny rules | none |
| R19 | Merging with a failed, pending, cancelled or unavailable Validation Lifecycle Pull request row check for the candidate head, or an open merge conflict or changes-requested review | 4. Merge and synchronization | none (no tool enforces it where server-side protection is absent) | Per-action approval (section 4) |
| R20 | Pushes to `main` or `dev` | 4. Merge and synchronization | PreToolUse guard (plain forms); Claude deny rules (`:main`/`:dev` text forms); `protected-branch-push` pre-push hook where linked; `install-push-guard.sh --check` verifies the installer's supported routes | none |
| R21 | A custom hook chain | 4. Merge and synchronization | manual verification | none |
| R22 | Git history and hooks | 4. Merge and synchronization | PreToolUse guard (plain forms); `protected-branch-push` pre-push hook where linked; bypassing hooks is agent conduct | none |
| R23 | Deleting a remote branch | 4. Merge and synchronization | none | Deletion record in the owning Task or PR (section 4) |
| R24 | Synchronizing `main` into `dev` | 4. Merge and synchronization | none | none |
| R25 | Worktree cleanup | 5. Worktree and incomplete-work handling | manual review | Explicit approval naming branch and path (section 5) |
| R26 | Incomplete but valuable work | 5. Worktree and incomplete-work handling | none | Owning Spec Task or PR record (section 5) |
| R27 | Verifying Git workflow compliance | Verification | manual review | Recorded actual executions (Verification) |
| R28 | A deviation from this policy | Exceptions | manual review | The named deviation record (Exceptions) |
| R29 | Starting work and before sending a branch | 4. Merge and synchronization, item 1 | none (agent conduct) | none |
| R30 | A work branch behind its target | 4. Merge and synchronization, item 2 | PreToolUse guard (plain forms) and native pre-push hook refuse the force push a rewrite of a pushed branch needs; the rest is agent conduct | none |
| R31 | A merge conflict | 4. Merge and synchronization, item 3 | the pre-commit hook on the staged merge result | the owning Task's evidence rows |
| R32 | Sending a work branch | 4. Merge and synchronization, items 4 and 5 | the pre-commit hook; the `commit-msg` hook; native pre-push hook where linked | none |
| R33 | A pull request head | 4. Merge and synchronization, items 6 and 7 | PR checks report per head; no server-side block is claimed (R19) | the owning Task |
| R34 | After integration | 4. Merge and synchronization, item 8 | `git worktree remove` refuses a dirty tree; otherwise agent conduct | none |
| R35 | Stating hook and remote enforcement | Limits | none | none |
| R36 | Derived project Git and review strategy (`workspace_mode: derived`) | 7. Derived project Git and code review strategy (`workspace_mode: derived`) | Bootstrap (`scripts/setup/lib/project_strategy.py`); `protected-branch-push.py` where linked | the intake record `project-intake.json` in `.agents/config/` and generated PR templates / `CONTRIBUTING.md` |
| R37 | A pull request built on another open one | 4. Merge and synchronization | none (agent conduct) | the pull request it waits for, named in the PR body |
| R38 | A tag or a release | 4. Merge and synchronization | PreToolUse guard (plain forms): Claude and Antigravity ask, Codex denies | the approving instruction in the owning Task |

The text is canonical; `Where` names the item or section that states each rule.

#### 1. Branch roles

<!-- only:template:start -->
- In the template repository, `main` is the starting point of other projects. It holds
  only what a new project needs and is released by version; no one develops there.
- `dev` exists for `main`. It improves and maintains the template, and holds the
  template's records, checks and tests. Its work reaches `main` only as a verified
  release copy.
<!-- only:template:end -->
<!-- only:git-flow-lite:start -->
- In a project with the strategy `git-flow-lite`, `main` holds what is released, and
  work comes together on `dev` before it.
<!-- only:git-flow-lite:end -->
<!-- only:github-flow,trunk-based:start -->
- In a project with the strategy `github-flow` or `trunk-based`, `main` is the one
  protected branch and always ready to release. There is no `dev`: where this policy, a
  command in it included, names `dev` as the branch work starts from or lands on, read
  `main`, and the rules about bringing `dev` and `main` together do not apply.
<!-- only:github-flow,trunk-based:end -->
- Development topics normally start from `dev`; `feat/`, `fix/`, `refactor/`,
  `docs/`, `ci/`, `test/`, `build/`, `chore/`, `perf/` and provider `codex/`
  names describe their work without a separate prefix gate. Hotfix branches
  start from `main`.
- `main` and `dev` change only through a merged pull request.

#### 2. Commits

- One commit represents one logical change and leaves the repository in a
  reviewable state.
- Use the Conventional Commit grammar in `.cz.toml`. That schema alone owns
  allowed types, optional scope and breaking-change markers and nonempty Unicode
  summary shape. No uppercase, character-count or trailing-period gate applies.
  The `commit-msg` hook enforces it; consumers
  read that schema instead of maintaining another grammar or type list.
- Preserve the empty-abort path.
  Pull-request titles follow the `.cz.toml` of the target branch, without the
  commit-only exceptions; the `commit-msg` hook does not read them. The `release` type is reserved for
  the Stage 05 release procedure.
- Authored `!` and footer-block `BREAKING CHANGE`/`BREAKING-CHANGE` share release
  classification; body prose mentioning a marker does not become a footer.
  A commit never makes a version.
  A commit type is an input to the version decision, never the decision itself;
  [Versioning](0012-versioning.md) judges the actual contract difference.
- Check the actual message and the proposed squash title against that grammar; the
  `commit-msg` hook reads only the message. Do not rewrite historical messages or add a historical-range gate to
  an ordinary change solely to impose the new authored grammar.
- Agent-authored commits include a short body explaining why the change exists
  and how it was verified.
- Reference an issue when known. The owning Spec Package supplies execution
  intent; do not create a separate branch/SHA tracking document.

Git already records branch ancestry and commit identity. Copy a full commit SHA
into a governed document only when an operational release, incident, rollback,
or external audit record needs that exact immutable identifier. The Documentation
Protocol also permits one immutable baseline input observation in the owning
Task. Do not maintain
branch-head snapshots, recovery-commit fields, or SHA inventories for ordinary
Spec progress.

#### 3. Pull requests and review

- Use `.github/PULL_REQUEST_TEMPLATE.md` as the PR body source and complete all
  sections before requesting review.
- Target normal work to `dev`; target a reviewed release branch or hotfix to
  `main` as applicable.
- Record the owning Spec file, change summary, actual validation evidence,
  risks, and rollback.
- Semantic verification follows [Independent Review](../04.quality/0004-independent-review.md).
  Its review, matched to the Task's Review risk, satisfies that review obligation with
  the applicable checks; it is not the human authorization to merge.
- Keep a pull request to one Spec Package or one logical change. The advisory
  size band counts code and configuration only; above 500 such lines, split
  where independent parts exist or say why not.
- At least one authorized human integration authorization is required before
  merge. It is either a per-PR instruction or the standing delegation recorded
  in [Approval Boundaries](../04.quality/0001-approval-boundaries.md) while it is in force.
  Record which one applied, separately from the semantic-review verdict. An
  agent's approving review is neither that authorization nor the independent
  verdict on work it authored, and self-approval through any account is
  prohibited.
- The per-PR instruction may be given beforehand. It then names the package or
  pull request, the target branch and its conditions, such as an approving
  independent review and passing checks, and Approval Boundaries R18 is compared
  again when they are met. Approval of a Spec alone is not that instruction
  (Approval Boundaries R13). In a one-person repository no second person's
  review is asked for; with more than one maintainer the pull request also needs
  one approving review by a person other than the author. GitHub enforces
  neither while branch protection is unavailable, so the owning Task, or the pull request body of a change without one, records
  both.
- Local checks and hosted observations remain distinct. CI/CD Workflow owns
  current local aggregate and retained remote jobs. An authenticated scoped
  exception may permit integration without hosted success; preserve actual
  failures and do not claim server-side enforcement or bypass protection.

#### 4. Merge and synchronization

Delivery procedure. A work branch reaches `dev` through these steps, and a hotfix branch
reaches `main` through steps 5 to 8. No one sends commits to `dev` or `main` directly.

1. Fetch and inspect. At the start of work and again before sending, run
   `git fetch origin` and compare the branch with its target
   (`git status -sb`; `git rev-list --left-right --count origin/dev...HEAD`).
   Do not poll an unchanged remote. No hook reads the remote state; this is
   agent conduct.
2. Refresh a stale branch by merging its target into it
   (`git merge origin/dev`). Rebase only a branch that was never pushed. A
   pushed branch is shared: rewriting it needs a force push, which the
   PreToolUse guard and the native pre-push hook refuse. Never rewrite `dev`,
   `main` or another author's branch.
3. Resolve a conflict within the Task's scope, keeping the intent of both
   sides; never drop the other side's change to make the merge clean. Re-run
   the checks the resolved paths select and those whose consumers changed with
   the new base. The pre-commit hook runs on the
   staged merge result.
4. Re-verify before sending. Commit with the hooks active: the pre-commit hook
   runs the project's commit checks on the staged snapshot and the `commit-msg`
   hook checks the message. Do not bypass them (R22).
5. Send only the work branch, with an explicit refspec
   (`git push -u origin HEAD:<branch>`). At pre-push the native
   `protected-branch-push` hook refuses `main`, `dev`, a non-fast-forward and
   a deletion, in a clone where `scripts/harness/install-push-guard.sh` linked it;
   `--check` tells whether it is.
   Python SAST runs once, in the pull request. <!-- only:template -->
6. Open the PR against its target (section 3) and observe the Pull request
   row checks of [Validation Lifecycle](../04.quality/0007-validation-lifecycle.md)
   on its head. Results and review bind that exact head; a new head needs its
   own results, and a result on an earlier SHA is never copied to it. After a
   passed head, a change to Spec records alone selects the document checks
   (Validation Lifecycle, Evidence reuse).
7. Accept and integrate. Once the head's checks pass and the review its Review
   risk requires is recorded, ask the user for acceptance, unless the user gave
   it beforehand on conditions that are now met. Record the
   acceptance, the Promotion Receipt and the Task's completion in the same PR,
   with that verified head as the Final candidate
   ([Document Lifecycle](0003-document-lifecycle.md) section 2); no separate
   closure PR follows. Merge by the method below once the record commit's own
   checks pass, never with `--admin`.
8. Refresh after integration. Run `git fetch origin` and fast-forward the
   local `dev` (`git merge --ff-only origin/dev` on `dev`, or
   `git fetch origin dev:dev` where `dev` is not checked out). Confirm the PR
   is merged and its head equals the local branch tip
   (`gh pr view <n> --json state,headRefOid`), then remove the Task's own clean worktree
   (`git worktree remove <path>`, which refuses a dirty tree) and delete the
   local branch (`git branch -D <branch>`; after a squash its commits are not
   in `dev`, so `-d` refuses). This discards no work, so section 5's approval
   does not apply; uncommitted or unmerged work stays under section 5. GitHub
   deletes the remote head on merge (R23).

- Use squash merge for ordinary feature, fix, refactor, and documentation PRs.
  A PR whose commits carry a lifecycle-transition sequence, such as a new
  governed document's `draft → in-review → active`, or carry generation-9
  Task evidence whose Candidate (generation 11: Input) cells name the branch's own commits, merges
  with a merge commit instead, so those commits stay reachable from `dev`. A squash
  shows the base-to-head jump as one undeclared start.
  A PR that carries its own Task's
  completion record (step 7 above) is such a PR whenever that record's Final
  candidate or receipt Target Commit names a branch commit: both
  must stay reachable.
- Stacked pull requests: when a package builds on one that is still open, branch
  from that package's branch, target `dev` and name the pull request it waits
  for. Integrate in order: the upper branch contains the lower commits, so
  landing it first would bring in the lower package without its own review and
  authorization. After the lower one lands, its commits leave the upper diff by
  themselves; merge `dev` into the upper branch only when they conflict or its
  checks need the new base. The lower one uses a merge commit, because a squash
  would show its changes again in the upper diff.
- Preserve hotfix identity with the repository-approved merge strategy, then
  open a focused PR carrying the reusable fix from `main` to `dev`.
- An agent merges a PR only after the Pull request row checks of
  [Validation Lifecycle](../04.quality/0007-validation-lifecycle.md) pass for the candidate head and the disposition of the review its Review risk requires is
  recorded in the owning Task or the PR body.
- A forced merge is a merge with `gh pr merge --admin`. It is prohibited,
  and the PreToolUse guard and the Claude deny rules refuse it. Merging while
  a Validation Lifecycle Pull request row check for the candidate head is failed,
  pending, cancelled or unavailable, or while a merge conflict or a
  changes-requested review is open, is also prohibited as an agent conduct
  rule; no tool enforces it where server-side protection is absent.
  Integration without hosted success under the section 3 exception needs its
  own per-action approval.
- Do not push directly to `main` or `dev`. The PreToolUse guard refuses the
  plain forms of such a push (a destination, a deletion, a glob that can
  match either, `--all`, `--branches`, `--mirror`, and a bare push whose
  branch, upstream, push remote or `push.default=matching` reaches either);
  [Provider Support](../../../.agents/governance/provider-support.md) lists the forms it does not read.
  The Claude deny rules repeat the `:main`/`:dev` text forms; and the
  `protected-branch-push` pre-push hook
  (`scripts/harness/protected-branch-push.py`) refuses every pushed ref whose
  remote ref is `main` or `dev`, reading the pre-push stdin (an exported
  `PRE_COMMIT_REMOTE_BRANCH` only adds a ref), in a clone where
  the repository installer has linked its native guard or the operator has
  connected it with the original stdin in the effective hook chain.
  `bash scripts/harness/install-push-guard.sh --check` verifies the
  installer's supported routes. Verify a custom chain through its actual
  Git invocation and make any missing guard fail closed. The installer's
  legacy launcher refuses every push when the tracked guard is missing. The
  installer preserves a developer's own hook and honors `core.hooksPath`. A client
  that skips hooks, the GitHub web interface and the API stay outside these;
  where server-side protection is absent, they rely on review.
- Force pushes and ref deletions are refused. The PreToolUse guard denies `git push` with `-f`, `--force`,
  `--force-with-lease`, `--force-if-includes`, a `+` refspec, `--delete`, `-d`,
  `--prune` or a `:ref` refspec, and the `protected-branch-push` pre-push hook
  refuses every pushed ref that is not a fast-forward, a moved tag and every
  deletion, tags included. The guard also denies a `gh api` call on
  `git/refs` that is not provably a read, a merge or a commit through `gh api` or
  GraphQL, a GraphQL mutation that writes a ref, a GraphQL query it cannot read, and a
  `git send-pack` that forces or deletes. Where the guard
  cannot decide a push or a merge, it denies rather than asks. The guard
  honours no exception: an agent's tool call never forces or deletes a ref.
  Do not rewrite Git history, and do not bypass
  hooks with `--no-verify`, `SKIP` or a `core.hooksPath` override (agent
  conduct). A client that skips hooks and the GitHub web interface stay
  outside these. No delegation covers the actions that
  [Approval Boundaries](../04.quality/0001-approval-boundaries.md) R10 and R11 name.
- Tags and releases wait for a person
  ([Approval Boundaries](../04.quality/0001-approval-boundaries.md) R24): the
  PreToolUse guard holds `git tag` except its listings, `git update-ref` on a tag,
  a push of a tag (`--tags`, `--follow-tags`, `tag <name>`, `refs/tags/`, a name
  that is only a tag, or `push.followTags`), `gh release` except its reads, a
  `gh api` write to releases or tags, the release producer, and
  `gh workflow run` of a release workflow or of one it cannot tell. Claude Code
  asks; Antigravity asks with `force_ask`, which no earlier "Always allow" skips;
  Codex cannot ask, so it denies and a person runs the command. A denial on the
  same line wins.
- A remote branch may be deleted only after its tip is contained in `dev` or
  `main`, or after its pull request was closed without a merge,
  `refs/pull/<number>/head` still names that tip and no open pull request uses the
  branch. The deletion is recorded in the
  owning Task or PR with the branch, its tip SHA, the ancestry check or the
  closed pull request, and the restore command an operator runs (`gh api -X POST repos/<owner>/<repo>/git/refs -f
  ref=refs/heads/<b> -f sha=<sha>`; the guard refuses it as an agent's
  call). Where GitHub's `delete_branch_on_merge` repository setting is on,
  GitHub deletes a PR's head branch when the PR merges, and the merged PR page can
  restore it.
  An agent deletes no remote
  branch: the guard refuses the plain `git push` and `gh api` forms, and
  `--delete-branch` on `gh pr close` or `gh pr merge` is agent conduct. An operator who deletes one by hand still
  follows this rule.
- Do not blanket-merge `main` back into `dev` when doing so would restore
  release-skeleton deletions; synchronize only reusable deltas.

#### 5. Worktree and incomplete-work handling

Before cleanup, inspect `git status`, the active branch, and whether the
checkout is a normal repository or worktree. Preserve host-managed, unknown,
or concurrently owned worktrees. Remove or discard work only with explicit
approval that names the exact branch and path. Removing the Task's own clean
worktree and its local branch whose tip equals a merged PR head (section 4, step 8)
discards no work and needs no further approval.

Incomplete but valuable work remains in its worktree and is recorded in the
owning Spec Task or PR. Do not create WIP commits or merge incomplete work
unless the user explicitly requests that workflow.

#### 6. Required checks

[Validation Lifecycle](../04.quality/0007-validation-lifecycle.md) states when each
check runs from authoring through release and when earlier evidence may be
reused.

#### 7. Derived project Git and code review strategy (`workspace_mode: derived`)

<!-- only:template:start -->
Sections 1 to 5 govern the template repository itself (`workspace_mode: template`,
fixed `dev -> main` release-template maintenance).
<!-- only:template:end -->
When a new project is derived
from `main` via bootstrap (`workspace_mode: derived`), intake selects one
`delivery.git_strategy` (`git-flow-lite` default, `github-flow`, or `trunk-based`)
so Git branches, protected-branch hooks, PR templates, review criteria, and CI/CD
triggers stay coherent as one set.

**Git strategies:**

| Strategy | Branches | Protected branches | Typical workspace purposes | Release & QA cadence | Transition trigger |
| --- | --- | --- | --- | --- | --- |
| `git-flow-lite` (Default) | `main` (prod/release) · `dev` (staging integration) · `feature/*` · `hotfix/*` | `main`, `dev` | `service`, `mobile-app`, `desktop-app`, `library`, `plugin`, `monorepo` | Scheduled/batched releases or dedicated `dev`/staging QA | Default safe choice; move to `github-flow` once staging separation is unnecessary <!-- only:git-flow-lite --> |
| `github-flow` | `main` (always deployable) · short-lived `feature/*`, `fix/*` | `main` | `web-app`, `service`, `cli`, rapid-iteration MVP | Continuous PR-driven delivery with preview/canary | Move to `trunk-based` when fast automated gates and feature flags are mature <!-- only:github-flow --> |
| `trunk-based` | Single `main` trunk · `<1-day` ultra-short branches + feature flags | `main` | High-frequency `service`, mature-CI `web-app`/`monorepo` | Multi-daily continuous deployment with feature flags | Revert to `git-flow-lite` when batched compliance or multi-version release freezes are required <!-- only:trunk-based --> |

**Code Review Optimization Model (Automated vs. Human Focus):**

- Automated hooks and CI own Conventional Commit grammar, the format, lint, secret
  and unit checks the repository has selected, and advisory PR triage
  (diff size band and review lane).
- Human and independent reviewers focus exclusively on architecture boundaries,
  domain logic, edge cases, security/trust boundaries, backward compatibility,
  and rollback safety.
- Strategy-specific review lanes:
<!-- only:git-flow-lite:start -->
  - `git-flow-lite`: `feature/* -> dev` focuses on design/domain/test sufficiency
    (`<= 400` lines target, 1 business day SLA); `dev -> main` uses the
    bootstrap-generated lightweight `.github/PULL_REQUEST_TEMPLATE/release.md`
    checklist (integration/staging QA and rollback, no style re-review of
    already-approved features); `hotfix/* -> main` uses the bootstrap-generated
    `.github/PULL_REQUEST_TEMPLATE/hotfix.md` emergency fast-track (`<= 150`
    lines target, immediate review, followed by a focused `dev` back-sync PR).
<!-- only:git-flow-lite:end -->
<!-- only:github-flow:start -->
  - `github-flow`: `feature/* | fix/* -> main` combines feature design and
    production readiness (rollback, monitoring, compatibility; `<= 300` lines
    target, same-day review).
<!-- only:github-flow:end -->
<!-- only:trunk-based:start -->
  - `trunk-based`: ultra-short branches (`<= 150` lines target, hours-scale review)
    verify feature-flag default-off safety alongside fast automated CI gates.
<!-- only:trunk-based:end -->

A derived project aligns to its selected strategy without copying template
maintenance residue.

### Exceptions

A deviation must name the exact branch or commit, approving user, reason,
rollback, and reconciliation path before integration. Urgency does not
authorize an unreviewed protected-branch action or destructive worktree cleanup.

#### Approval and Review

The approving user named in the deviation grants it before integration.

## Enforcement

### Mechanisms

#### Verification

Inspect `git status`, branch ancestry, staged diff, commit messages, PR body,
human review, and check results. Confirm ordinary progress depends on Git and
the owning Spec rather than a separate SHA ledger, then retain applicable
final-input evidence and the review its Review risk requires. Record actual affected or
aggregate executions without inventing a new run for retained evidence.

### Limits

The guard and settings enforce the two exclusions
[Approval Boundaries](../04.quality/0001-approval-boundaries.md) R10 names and,
in the plain forms they read, the force-push and ref-deletion refusal of R11;
other history rewriting and hook bypass are agent conduct (section 4). Git
hooks run only in a clone where they are installed and only for a client that
runs them: `--no-verify`, `SKIP`, a `core.hooksPath` override, another client,
the GitHub web interface and the API skip them, so delivery steps 1 to 5 of
section 4 are conduct that the PR checks and review back. Remote branch
rulesets and required-check settings are repository settings outside these
files; this policy neither reads them as proof nor changes them
(`gh repo edit` and ruleset API writes need per-action approval under
Approval Boundaries R2 and R12). Merging over a failed, pending, cancelled or unavailable
Pull request row check, a merge conflict or a changes-requested review is an
agent conduct rule that no tool enforces where server-side protection is absent
(section 4). The push guard does not read every form, as Provider Support
lists; a client that skips hooks, the GitHub web interface and the API stay
outside these guards and, where server-side protection is absent, rely on
review (section 4). Commit message shapes identify syntax, not authenticated
Git authorship (section 2).

When stating hook and remote enforcement, name only the enforcement that exists.

## Ownership

### Owner

Governance Architect writes this policy. Amending it is a Stage 00 policy change under
[Approval Boundaries](../04.quality/0001-approval-boundaries.md).

#### Related Documents

- [Agent Governance](../../../.agents/README.md)
- [Approval Boundaries](../04.quality/0001-approval-boundaries.md)
- [CI/CD Workflow](0001-ci-cd-workflow.md)
- [Validation Lifecycle](../04.quality/0007-validation-lifecycle.md)
- [Quality Standards](../04.quality/0006-quality-standards.md)
- Operations procedures (`docs/05.operations/README.md`)
