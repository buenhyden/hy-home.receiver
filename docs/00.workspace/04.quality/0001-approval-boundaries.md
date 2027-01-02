---
title: "Approval Boundaries"
version: "6.0.0"
type: "governance/control"
status: "active"
owner: "Governance Architect"
updated: "2027-01-02"
artifact_id: "WS-QUA-0001"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-quality-standard"
created: "2026-08-11"
---
# Approval Boundaries

## Purpose

Define the protected actions that need human authorization before mutation and
the single exception record used when a permitted check must be deferred.

## Scope

Applies to protected actions: changes to Stage 00 and Stage 99 contracts, Git
delivery, external systems, executable components, real data and credentials. The owner
who compares the current user instruction with the exact target enforces it.

### Exclusions

The Requirements state its boundary with other owners: real protected values remain
subject to [Data Handling](0002-data-handling.md), and routine review follows
[Independent Review](0004-independent-review.md).

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Stage 00 policy, roles, provider routes, or Stage 99 contracts | Requirements | the executing owner's comparison (Enforcement) | the owning Spec Task record (Evidence) |
| R2 | Git and remote collaboration | Requirements | the executing owner's comparison (Enforcement) | the owning Spec Task record, or a PR body when no Spec exists for a trivial approved Git action or a requested change that needs none (Evidence) |
| R3 | External systems or paid resources | Requirements | the executing owner's comparison (Enforcement) | the owning Spec Task record (Evidence) |
| R4 | Dependencies and executable AI components | Requirements | the executing owner's comparison (Enforcement) | the owning Spec Task record (Evidence) |
| R5 | Destructive local action | Requirements | the executing owner's comparison (Enforcement) | the owning Spec Task record (Evidence) |
| R6 | Secrets, credentials, and private data | Requirements | the executing owner's comparison (Enforcement) | the owning Spec Task record (Evidence) |
| R7 | Git delivery by agents working under an owning Task in this repository, or on a requested change that needs none | Requirements | none (agent conduct; the settings are a permission surface, not the scope) | the Evidence record (the owning Task or PR body) for each action |
| R8 | Withdrawal or narrowing of the Git delegation | Requirements | none | none |
| R9 | A derived project's shipped allow list | Requirements | none | none |
| R10 | A forced merge (`gh pr merge --admin`) or a direct push to `main` or `dev` | Requirements | PreToolUse guard and Claude settings (plain forms); native pre-push hook, once linked (pushes to `main` or `dev`); the guard denies, rather than asks, where it cannot decide on a push or a merge | none |
| R11 | Force push (any ref, including `+refspec`, `--force` and `--force-with-lease`) and ref deletion (`push --delete`, `:ref`, `--prune`; tags included) | Requirements | PreToolUse guard (plain forms); native pre-push hook, once linked (every ref) | none |
| R12 | Remote changes, `git reset --hard`, `git clean`, repository edits, and deleting remote branches | Requirements | Claude settings ask before the plain forms; manual review elsewhere | none |
| R13 | Approval for a Spec or Plan | Requirements | none | none |
| R14 | Applying approval | Requirements | none | none |
| R15 | An explicit request to amend a policy | Requirements | none | none |
| R16 | Historical approvals and document corrections | Requirements | manual review | none |
| R17 | Before a protected action | Mechanisms | manual review | the recorded target, reason, risk, recoverability, approving instruction and smallest safe action |
| R18 | Immediately before a protected operation | Mechanisms | manual review (the executing owner's comparison) | none |
| R19 | No automated authenticated route exists | Mechanisms | manual review | the named attestor |
| R20 | Recording a protected action | Evidence | none | the owning Spec Task or PR body record |
| R21 | Reviewing a protected action | Verification | manual review | none |
| R22 | Deferring a check | Exceptions | manual review | the exception record |
| R23 | An incident | Exceptions | none | the corrective Spec |
| R24 | Creating, changing or deleting a tag or a release: `git tag`, a tag push, `gh release`, the release producer and a dispatch of a release workflow | Requirements | PreToolUse guard (plain forms): Claude and Antigravity ask, Codex denies; Claude settings ask before the plainest forms | the approving instruction in the owning Task |

The text is canonical; `Where` names the item or section that states each rule.

| Surface or action | Default | Approval required before |
| --- | --- | --- |
| Stage 00 policy, roles, provider routes, or Stage 99 contracts | inspect and propose | changing authority, lifecycle, form, runtime route, permission, hook, or model selection |
| Git and remote collaboration | inspect and draft | staging, committing, pushing, opening/merging a PR, publishing, tagging, or changing remote settings |
| External systems or paid resources | inspect | creating, updating, deleting, dispatching, messaging, or spending |
| Dependencies and executable AI components | inspect | adding, enabling, upgrading, or repointing a dependency, model, MCP server, Skill, or agent runtime |
| Destructive local action | diagnose | deleting, overwriting, or irreversibly transforming material data |
| Secrets, credentials, and private data | do not access or expose | any read, write, copy, transmission, or commit unless the user explicitly authorizes a necessary secure workflow |

A user may give agents a standing delegation for Git-row actions. The instruction,
not a record of it, an allow rule or a passing check, is the approval, and the record
in this section quotes it and states what it covers. A project without such a record
has none: each Git-row action needs its own approval. The shipped allow list is a
default permission surface, not consent; the project's user confirms or narrows it at
intake. Where the settings allow more than the delegation, the delegation governs. On
withdrawal or narrowing, the agent stops and asks at once, and the record and the
settings are corrected in the same change.

The delegation of this project is of 2026-12-30. An agent asked it in Korean, as one of
ten numbered questions, each with a proposed answer:

- The question: "이 앱 작업의 커밋, 작업 브랜치 push, PR 생성, `main` 병합을 매번 묻지 않고 맡기시겠습니까?"
- The proposed answer: "맡깁니다. 병합은 PR 검사와 독립 리뷰가 모두 통과했을 때만 합니다. 강제 push, `main` 직접 push, 태그, 릴리스, 원격 브랜치 삭제는 제외합니다."
- The user's whole answer to the ten: "전부 예. 화면 틀, 테마, 공통 컴포넌트만 1차로" (yes to
  all; at first only the frame of the screens, the theme and the shared components). Its
  second sentence chooses the files of another question.

It covers commits, pushes of work branches, pull
requests and merges into `main` for the work on this app that the user approved or
requested, and a merge only after the checks of the pull request and an independent review
have both passed. It does not cover a force push, a direct push to `main`, a tag, a release
or the deletion of a remote branch, and it approves no Spec, policy or other content.

### High-Autonomy 3-Tier Matrix (OWASP Agentic Top 10 & NIST AI RMF)

Enforced natively by `scripts/hooks/pre-tool-use.mjs` and `workspace-profile.yaml` (`2027.01.3`):

- **`Auto-Allow` (`Tier 0`–`Tier 2`):** Read/edit scoped workspace files, `npm run verify:fast`, `.worktrees/` branches, `git commit`, non-force `git push`, `gh pr create`/`edit`/`review`, **Guarded Autonomous Merge** (requires all 4 preconditions: local `verify:fast` PASS, `independent-evaluator` `VERDICT: PASS`, remote CI required checks PASS, and zero merge conflicts; programmatic enforcement in `pre-tool-use.mjs` activates when `ENFORCE_GUARDED_MERGE_FILE=1` is exported alongside `.workspace-sessions/merge-gate.json` or `GUARDED_MERGE_*` receipts), `.workspace-tmp/{session-id}/` auto-cleanup on stop, and declared Git-tracked `git rm`.
- **`Require Approval` (`Tier 3 Hold`):** Untracked/unrecoverable original file deletion, bulk (`>10`) non-temp deletion outside `git rm`, tag/release creation or deletion (R24), guardrail self-modification (`scripts/hooks/pre-tool-use.mjs`, `.claude/settings.json` deny list, `.agents/hooks.json`, `.codex/hooks.json`), and production/external irreversible mutations. (Providers that cannot prompt on `ask` — notably Codex — fail closed with `deny` and `exit 2`.)
- **`Hard Deny` (`exit 2` + corrective `stderr`):** Reading/writing/committing `.env`/`.env.*` (except `.env.example`), `secrets/**`, `*.pem`, `*.key`, `*credentials*`; destructive `rm -rf`; `git push --force`; ref deletion (`git push --delete`, `:ref`, `--prune`, R11); direct push to `main`; `gh pr merge --admin`; `git reset --hard` on `main`; DB `DROP`/`TRUNCATE`; creating forbidden legacy paths (`.agent/`, `.gemini/`, `.workspace/`, `docs/02.architecture/`, `GEMINI.md`, `AGENTS.override.md`, `CLAUDE.local.md`, `CODEX.md`).

Whatever is delegated, these limits hold:

- A forced merge (`gh pr merge --admin`) and a direct push to `main` or `dev` are
  prohibited under the no-exception rule for protected-branch bypass below. The
  PreToolUse guard and the Claude settings refuse the plain forms of both; the native
  pre-push hook, once linked, also refuses pushes to `main` or `dev`, but it cannot see
  a merge, so a forced merge in a form the guard does not read stays a conduct rule.
- A force push (any ref, including `+refspec`, `--force` and `--force-with-lease`) and a
  ref deletion (`push --delete`, `:ref`, `--prune`; tags included) are refused by the
  PreToolUse guard in their plain forms and by the native pre-push hook for every
  pushed ref. The guard honours no exception, and it denies, rather than asks, where it
  cannot decide on a push or a merge.
- What creates, changes or deletes a tag or a release waits for a person's approval of
  that action (R24): `git tag`, a push that publishes a tag, `gh release`, the release
  producer and a dispatch of a workflow that publishes a release. Reading them does not.
- Remote changes (`git remote`), `git reset --hard`, `git clean` and repository edits
  (`gh repo edit`) need approval per action. A remote branch is deleted only
  under [Git Workflow](../03.process/0006-git-workflow.md) section 4.

Approval for a Spec or Plan authorizes only its stated scope. It does not
authorize later scope expansion, a new protected action, or an external side
effect that was not named.

Apply approval to the actual operation, not words in its content. Scoped,
reversible authoring of ordinary documents, redacted examples, synthetic input,
and secret-free metadata may proceed under the existing user instruction and
the assigned writing role. Describing a secret read, live command, remote write,
or destructive step does not authorize performing it. Real protected values
remain subject to [Data Handling](0002-data-handling.md), including scanning.

An explicit request to amend a policy authorizes the bounded corrective edit;
the policy being repaired must not permanently veto that edit. Update its
affected consumers under the same scope. This creates no general permission
to change policy later and cannot override a provider sandbox or native refusal.
Historical approvals, quotations, review verdicts, and authored metadata grant
no current execution authority. Route document corrections from a read-only
reviewer to an assigned writer; routine review follows
[Independent Review](0004-independent-review.md) without duplicate human approval.

### Exceptions

Only a permitted check or an actual technical/resource requirement may be deferred.
Work deadlines, session time budgets and verification-reserve approvals are not
requirements and need no exception. Before use, its
record identifies the governing rule, accountable owner, approver, rationale,
compensating control, expiry, and return condition. There is no retroactive
approval and no exception for secret exposure, protected-branch bypass,
unscoped destructive action, or falsified evidence.
An incident may start
without a Spec only to contain immediate harm; create the corrective Spec as
soon as containment permits.

#### Approval and Review

The exception record names its accountable owner and approver before use.

## Enforcement

### Mechanisms

Before a protected action, record the exact target, reason, risk,
recoverability, approving instruction, and smallest safe action. Stop and seek
new authorization when target or risk expands. Provider adapters and Skills
cannot weaken this control.

Immediately before a protected operation, the executing owner compares the
authenticated current user instruction with the actor, operation, exact
subject, relevant revision or candidate state, and scope recorded in the owning
Task, or in the pull request body where the change has no Task. Confirm that approval has not been withdrawn and that no input or risk
has expanded. A prior instruction still covering these inputs needs no repeat
approval; a missing, mismatched, or withdrawn instruction blocks that operation
while independent safe work continues. User/provider authentication is the
approval source. Task tables, Git ancestry, hashes, and local validators check
record structure and integrity; they cannot authenticate consent. If no
automated authenticated route exists, retain this operator comparison and its
named attestor instead of generating an approval from a passing check.

#### Evidence

The owning Spec Task records authorization, before-state reference, command or
mutation, validation result, rollback route, and post-action outcome. A PR body
may carry the record when no Spec exists for a trivial approved Git action or for a
requested change that needs none.
That exception does not authorize archive disposition or replace its Task and
historical-source contract under
[Documentation Protocol](../03.process/0005-documentation-protocol.md).

#### Verification

Review the action against the Surface or action table and confirm that authorization predates
the mutation, target and scope match, required evidence exists, and rollback
remains executable.

### Limits

Task tables, Git ancestry, hashes, and local validators check record
structure and integrity; they cannot authenticate consent (Mechanisms). The
native pre-push hook cannot see a merge, so a forced merge in a form the guard
does not read stays a conduct rule, and a force push or deletion in a form the guard does not read, or from a
client that skips hooks, stays an agent conduct rule in Git Workflow
section 4 (Requirements). A tag or release change in a form the guard does not read,
such as a script, a heredoc inside a heredoc, a shell heredoc behind a redirect, a
wrapper with options or a compound command, a name `xargs` supplies, a rerun of an earlier release run, or a
workflow whose name does not say that it releases, stays a conduct
rule too (R24). The guard denies a merge, a commit and a ref write through
`gh api`; renaming a branch or updating the branch of a pull request there, or a
path that a variable holds in whole or in part, stays a conduct rule (R10, R11). The boundaries are the operator comparison under Mechanisms and
server-side protection, which is absent while the repository has no rulesets.

## Ownership

### Owner

The Governance Architect writes this policy. A human authorizes each protected action,
and the executing owner makes the comparison that Enforcement requires. Amending it is a
Stage 00 policy change, so the first row of the Surface or action table applies.

### Review Triggers

An explicit request to amend this policy authorizes the bounded corrective edit and the
update of its affected consumers under the same scope, as the Requirements state.

#### Related Documents

- [SDLC](../03.process/0010-sdlc.md)
- [Role Activation](../../../.agents/governance/role-activation.md)
- [Data Handling](0002-data-handling.md)
- [Git Workflow](../03.process/0006-git-workflow.md)
- Operations procedures (`docs/05.operations/README.md`)
