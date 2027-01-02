---
title: "Document Lifecycle"
version: "3.0.2"
type: "governance/rule"
status: "active"
owner: "Docs Governance"
updated: "2027-01-01"
artifact_id: "WS-PRC-0003"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-process-policy"
created: "2026-12-01"
---
# Document Lifecycle

## Purpose

Keep the working tree limited to current authority, current evidence, and
current work. Status, completion, promotion, disposition, retention and removal
of governed documents follow the rules here, while each document's state
machine stays with its Stage 99 profile.

## Scope

Applies to governed documents, reusable forms, derived-project seeds, current
Spec Packages, `dev`-maintained Stage 90 evidence, and exceptional Stage 98
Tombstones, and to every actor that changes a governed document's status,
completes or promotes its meaning, or moves or removes it.

### Exclusions

The selected Registry profile owns each document's lifecycle states and
transitions. The [Documentation Protocol](0005-documentation-protocol.md) owns the
document contract, identity and Registry authority. [Document Links](0004-document-links.md)
owns citation and link rules, and [Document Language and Naming](0002-document-language-and-naming.md)
owns language and file naming. The SDLC Transition Events table in
[SDLC](0010-sdlc.md) remains the machine-read event table for Registry edges.

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Document path, identity, sections, lifecycle and retention | 1. Profiles, stages and retained content | manual review | none |
| R2 | Profile vocabulary | 1. Profiles, stages and retained content | manual review | none |
| R3 | Stage contents | 1. Profiles, stages and retained content | none | no replaced, withdrawn, or resolved payload remains current authority |
| R4 | Spec and Plan status under the authority-only contract | 2. Current status, execution and completion | Registry profiles | none |
| R5 | Package execution state | 2. Current status, execution and completion | `package_execution_view` | Its diagnostics (section 2). |
| R6 | Historical states | 2. Current status, execution and completion | manual review | none |
| R7 | Completion and Promotion | 2. Current status, execution and completion | none | The Promotion Receipt and Criterion Decisions table (section 2). |
| R8 | A cancelled Task or item, or a changed acceptance input | 2. Current status, execution and completion | none | none |
| R9 | A final rewrite of the current description | 2. Current status, execution and completion | the original strict reader | none |
| R10 | An `Authority Rebase` row | 2. Current status, execution and completion | none | The PASS owner-review Evidence the row points at (section 2). |
| R11 | A new run after a reviewed correction | 2. Current status, execution and completion | none | none |
| R12 | A completed package | 2. Current status, execution and completion | none | none |
| R13 | Lifecycle state, disposition, completion and removal | 3. Completion, promotion and Spec Package removal | none | none |
| R14 | Spec Package completion | 3. Completion, promotion and Spec Package removal | none | The Plan's declarations (section 3). |
| R15 | Promotion | 3. Completion, promotion and Spec Package removal | none | none |
| R16 | Removal eligibility | 3. Completion, promotion and Spec Package removal | none | none |
| R17 | Status axes | 2. Current status, execution and completion | Status Axes table | The single writer and location for each axis (section 2). |
| R18 | Maintenance surface, release projection and generated evidence | 1. Profiles, stages and retained content | manual review | The release output retains only the registered skeleton (section 1). |
| R19 | Derived-project bootstrap | 1. Profiles, stages and retained content | manual review | none |
| R20 | Completed Stage 03 packages | 1. Profiles, stages and retained content; section 5; Verification | none | The Task-recorded reason (section 1). |
| R21 | Retention mode | 5. Stage 98 dispositions and retention | none | none |
| R22 | A governed document that is no longer current | 5. Stage 98 dispositions and retention | manual review | none |
| R23 | The `move-frozen-body` mode | 5. Stage 98 dispositions and retention | none | The adoption record's exception (section 5). |
| R24 | Before moving or removing a candidate | 4. Removal of a candidate | none | The owning Task's record (section 4). |
| R25 | Disposition order | 4. Removal of a candidate | the checks steps 5 and 7 name (section 4); none for the other steps | The receipt (section 4). |
| R26 | The disposition receipt and authorization | 4. Removal of a candidate | none; automated observations may establish object reachability and byte equality but cannot authenticate consent or waive a hold (section 4) | The receipt (section 4). |
| R27 | Stages 01, 02 and 03 | 5. Stage 98 dispositions and retention | manual review | none |
| R28 | A Stage 98 disposition | 5. Stage 98 dispositions and retention | none | none |
| R29 | A retained body and supersession | 5. Stage 98 dispositions and retention | manual review | none |
| R30 | Retention modes and Stage 98 bodies | 5. Stage 98 dispositions and retention | none | none |
| R31 | Parallel Tasks | 5. Stage 98 dispositions and retention | the named checks (section 5) | none |
| R32 | A standing Incident or Postmortem | Exceptions | none | The owning Operations policy naming the need (Exceptions). |
| R33 | Incidents and Postmortems | 6. Conditional lifecycle evidence | none | The Incident's Resolution > Remaining Work (section 6). |
| R34 | Superseding a published Postmortem | 6. Conditional lifecycle evidence | Infra DevOps judges the actual handoff of open actions (section 6) | Review grounds comparing cause scope, current tracking owner of each action and verification condition (section 6). |
| R35 | Lifecycle dates, events and empty values | 6. Conditional lifecycle evidence | none | none |
| R36 | New documents reviewed, approved or executed before their first Git commit | 6. Conditional lifecycle evidence | the provider/human boundary authenticates approval; local checks verify declared scope and structure (section 6) | The owning Task's record (section 6). |
| R37 | Lifecycle migrations | 6. Conditional lifecycle evidence | none | none |
| R38 | A governed path the working tree changes against `HEAD` | Verification | manual review | none |
| R39 | Acceptance of an existing decision | 2. Current status, execution and completion | manual review | The Criterion Decisions row (section 2). |
| R40 | The two architecture folders | 7. Architecture split, identifiers, archive and reference reset | Registry retention mode; document validation | none |
| R41 | A governed document under `docs/00.workspace/` or `docs/02.architecture/` | 7. Architecture split, identifiers, archive and reference reset | manual review | none |
| R42 | An archived document other than the archive README | 7. Architecture split, identifiers, archive and reference reset | manual review | none |
| R43 | A persistent document | 7. Architecture split, identifiers, archive and reference reset | manual review | none |
| R44 | `docs/90.references/` | 7. Architecture split, identifiers, archive and reference reset | manual review | the owning Task |
| R45 | A Task delivered by a pull request | 2. Current status, execution and completion | manual review | The Task's Criterion Decisions, Promotion Receipt and Final candidate (section 2). |
| R46 | A design under `docs/02.architecture/` that is implemented, wholly or in part, before its Spec Package is completed | 7. Architecture split, identifiers, archive and reference reset | manual review | The Task's Promotion Receipt, or the pull request body and the message of the removing commit when no Spec Package exists (section 7). |

The text is canonical; `Where` names the item or section that states each rule.

#### 1. Profiles, stages and retained content

The selected Registry profile owns path, identity, allowed keys and sections,
lifecycle states and transitions, form, exception class, and retention mode.
Prose explains meaning and must not define a second state graph. Profiles select
only the common vocabulary their family actually produces. Requirement approval,
ADR acceptance, Task execution, Incident response, and Postmortem publication
remain distinct domain semantics. Withdrawal or supersession exists only where
the profile declares and can satisfy it.

Stage 01, 02, 05, and standing Stage 00/99 documents retain current authority.
Stage 03 contains current Spec work. Stage 90 contains only selected current
Audit, Research, and Data evidence on the maintenance surface. Stages 01-03 hold
no superseded, deprecated, retired, rejected or cancelled document other than a
cancelled Task in a live package.

The maintenance surface retains its selected current Stage 90 evidence. The
release-template projection keeps the registered empty routing structure.
Generated evidence remains transient under `.workspace-tmp/** (ephemeral; .workspace-memory/** & .workspace-sessions/** for runtime state)` unless a registered
profile and approved owner explicitly promote it. Runtime caches, diagnostics,
previews, auth material, personal notes, and provider memory are never document
authority, and hosted or live outcomes are not inferred from repository-static
validation.

Derived-project bootstrap creates only the smallest current seed required by
intake. Template-maintenance Stage 90 bodies are omitted from the release
projection and are not copied into a derived project. Stage 03 completed packages
stay only for a reason a Task records.

#### 2. Current status, execution and completion

Under the authority-only contract, Spec and Plan status expresses authority
alone; Task owns actual execution. Draft and in-review permit authoring, research
and review within the current user-approved scope; their unapproved meaning
grants no implementation, operational or completion authority. Approved permits
scoped execution; cancelled and superseded withdraw it. Both parents must be
approved before starting, resuming or completing execution. Re-review retains
actual Task states and evidence while stopping active execution and completion.
Approval does not refresh stale proof. Completed execution leaves the parents
approved. Relationship arrays retain cardinality, including one reciprocal
successor.

All consumers obtain package execution from the shared read-only
`package_execution_view`. It reports parent authority, Task membership, execution
state (not-started, in-progress, blocked, completed or cancelled), completion and
diagnostics. Blocked work blocks the view; active work or
started work with unfinished obligations remains incomplete. Waiting work without
a start does not imply execution; retained actual start evidence distinguishes
waiting after execution. Invalid or unavailable inputs have no execution-state
value, are not complete, and retain diagnostics. A valid incomplete query is an
observation, not a check failure. No consumer writes the view back to Spec, Plan,
README, a cache or another progress store. A navigation index carries no
independent status, date or progress. Historical Spec and Plan states are
retained as recorded.
Checks never write, and structural checks
never authenticate consent.

The Task's execution source (single frontmatter or registered Execution Items)
is stated by the Documentation Protocol. Completion counts every required Task
and item, the Spec criteria, actual checks, the review each Task's Review risk
requires and the handoff to durable owners. The Plan records the Work Breakdown,
planned verification and Promotion Map. The actual Promotion sits in one place,
the Handoff > Promotion Receipt of the integrating Task. When several Tasks
supply evidence for one criterion, the Criterion Decisions table keeps one final
decision owner. A mechanical reference match or a role name is no authentication
of approval. Approval alone, an empty package or all-cancelled work cannot prove
completion. A merge, a passing hosted check, a tag or a release never accepts a
criterion by itself; only the Task's Criterion Decisions row does. The decision on one criterion, candidate or rule is updated in that one row; no new document, Task or criterion is created to accept an acceptance record. A new obligation arises only from a new failure, a changed requirement or a new operational observation, and an earlier user acceptance is never withdrawn retroactively.

A Task delivered by a pull request closes in that pull request, before
integration. Once the checks of the PR's head pass and the review its Review
risk requires is recorded, the user is asked for acceptance, unless the user gave
it beforehand on conditions that are now met ([Git Workflow](0006-git-workflow.md)
section 4). The Criterion
Decisions, the Promotion Receipt and the Task's completion are then recorded
in one record-only commit on the same PR. Its Ownership Final candidate names
that verified head (source: the verified PR head, not a later `dev` commit),
and each receipt Target Commit names a commit reachable from it. No separate
closure PR follows. A later change other than that record is a new head that
needs its own checks and acceptance. Git records the integration itself;
[Git Workflow](0006-git-workflow.md) section 4 states the merge method that
keeps those commits reachable from `dev`.

Each role keeps its own lifecycle vocabulary, and Task completion is
not Requirement approval, ADR acceptance, Operations activity, Incident resolution
or evidence publication.

A cancelled Task or item retains its reason, scoped approval and disposition of
every mandatory acceptance obligation. Cancellation does not waive required
verification. Completed Tasks may coexist with unfinished Tasks; issued members
cannot disappear silently. A changed Spec acceptance contract, scope or relevant
input invalidates affected completion evidence. Under the authority-only contract,
changed criterion identity, meaning or Check mapping also invalidates its bound
proof. New work gets a new Task rather than reopening completed work.

A final rewrite of the current description does not keep the execution
authorization of the time as a repeated instruction. The original Task's
failures, approvals, acceptance and remaining duties stay as they are, and the
current meaning is handed to the owning Stage 00, 01 or 05 owner; Stage 02 holds only
design that is not implemented. A changed
Scope is never accepted automatically on the strength of old completion evidence.
The existing Contracts, AC meanings and IDs, Work Unit assignments, Check links and
the completed Task text stay unchanged. An actual change of duty is never exempted
through this path; it goes through a new Task or an approved scope change. Criterion
evidence is rechecked with the original strict reader, and a nested rebase, shallow
or missing history or a review of another candidate is not allowed. A parent
re-review still blocks execution and completion, and the checker writes no record
or state.

Another Task of the same package may place one row in the H3 `Authority Rebase`
table (Task, Proof, Rebased, Review), an H4 under Execution Log > Work Performed.
That row moves a completed Task's first proof commit to a later reachable commit
at which that Task is still completed. Review must point at the PASS owner-review
Evidence of that Task. A rebase onto itself, a duplicate or a nested rebase is not
accepted. A Task, Spec or Plan change after the moved commit is refused again, and
an actual change of duty in a Criterion, Work Unit or observation row is never
exempted through this path.

A new run after a reviewed correction does not rewrite the original completion
record. The exact candidate of the correction receipt and both reviews keep
verifying at the same reachable historical commit. Adding a new AC, Work Unit or
Task to the parent after that candidate compares both parents under the existing
prospective extension rule. The original Contracts, AC rows, Work Unit rows, Global
Constraints and the candidate marker must stay unchanged, and the new Task needs an
actual instruction and new ID assignments. When the candidate is gone, the history
is incomplete or an existing meaning changed, the evidence is unavailable. This
path allows no new description correction, nested rebase, receipt reissue, acceptance
of a new duty from past completion evidence or PASS cache.

A completed package grants no permission to resume and no current policy authority.
Once its durable contracts are promoted to their current owners, it leaves Stage 03
for Git history under the Spec, Plan and Task `git-history-only` retention mode,
with its native contracts; it does not move to Stage 98.

The Status Axes table in this policy states the single writer of each status axis.
Its meaning is as follows.

| Axis | Meaning | Single writer and location | Never inferred from |
| --- | --- | --- | --- |
| Document effect | Whether a document is current authority | The document's front matter `status`, under its Registry profile lifecycle; a stated `lifecycle` follows from it and is never set on its own | Task completion; a merge |
| Approval | Authority granted for a named change or execution | The authenticated user instruction, recorded where [Approval Boundaries](../04.quality/0001-approval-boundaries.md) requires, such as the owning Task's Lifecycle Authorizations | A passing check; an agent verdict; a merge |
| Execution | A Task's work state | The Task's `status`, or its registered Execution Items | A Plan, README, Project board, Issue or memory |
| Verification | An executed check and its result | The Task's Verification Evidence rows | A test's existence; a planned command |
| Acceptance | An owner's decision on one criterion | The Task's Criterion Decisions row | A PASS; a merge; a tag or release; an Issue or board state, as [GitHub Repository Governance](0007-github-repository-governance.md#2-ownership-and-metadata) states |
| Completion | Required execution, checks and acceptance met | Derived from the Task, and for a package from its Tasks and Promotion receipt, by the shared package view | A word in prose; a merge |
| Promotion | Durable meaning held by its current owner | Planned in the Plan's Promotion Map, written in the current owner, receipted in the Task | A merge; a deployment |
| Integration | A change reached a branch | Git: the merge on `dev` or `main`; never written into a document as state | Acceptance; completion |
| Operations | Behavior observed in a real environment | Stage 05 records and Task evidence; NOT_RUN until observed | A release tag; a local check |
| Disposition | The end of a document's currency: supersession, retirement or removal | The successor's supersession link, the Stage 98 catalog and Git history, under this policy | Package completion |

Each axis has one writer and one place. No axis implies another: merged does
not mean accepted, a passing check does not mean accepted, an accepted ADR does
not mean implemented, and completed does not mean released or operated. No new
lifecycle key is added for an axis that an existing record already carries. A
version value is none of these axes; [Versioning](0012-versioning.md) owns it.

A cancelled obligation is disposed of by reassignment to a valid Task that is not
cancelled, or by an approved scope change.

#### 3. Completion, promotion and Spec Package removal

Completion and removal are separate actions. After explicit removal approval,
delete the completed package from Stage 03, which Git history keeps, and repair
the Stage 03 index and current links in the same change. Before that approval,
keep the completed package for review in Stage 03; do not automatically remove or
reopen it.

Completion requires that every durable contract the package implemented is already
stated by current Stage 00 governance, Requirement, Architecture, or Operations
authority, and that the Plan declares each statement and the document carrying it.
A package that promoted nothing declares that in one explicit statement, so an
unwritten declaration and an empty one stay distinguishable.

Promotion does not choose a stage; the kind of contract does. The receiving stage
is the one that already owns that kind of rule under the Documentation Protocol's
stage boundaries, so a reusable agent-governance rule is stated in Stage 00, a
stakeholder need in Stage 01, an implemented structure or structural decision in
`docs/00.workspace/02.architecture/` as section 7 states, and a stable
operating procedure in Stage 05. A Registry-realized contract is stated by the
Stage 00 or 01 rule that delegates it to Stage 99, never by a restatement of
the mechanic. Stage 00 is an authority a package may promote into; it does not
thereby become an SDLC stage.

Eligibility is a computed and reported fact rather than an authorization, and it
never derives from package age, package count, completion date, commit identity,
branch, or merge.

Lifecycle state and disposition are contracts separate from completion and removal.

#### 4. Removal of a candidate

Completion does not authorize removal. Before moving or removing a candidate, its
owning Task records the exact path and source revision, current and historical
consumers, retention value, and any legal, audit, recovery or owner hold. An unresolved hold or consumer blocks the candidate. A
standing README, folder `AGENTS.md` router or folder `CLAUDE.md` shim is
retained in place, and a Stage 90 pack README leaves with its pack under
`git-history-only`.

The order is fixed, and a failed step stops the candidate there:

1. Acceptance: every criterion of the package is accepted, or validly cancelled
   with its reassignment, as the Complete event of [SDLC](0010-sdlc.md#transition-events)
   requires. The owning Task is the live Task that records the disposition, which
   may be the removing Task.
2. Promotion check: each durable meaning the Plan maps is receipted in its current
   owner.
3. Hold and authorization: the accountable owner answers the hold question above,
   and the removal has its own authorization, except as section 7 states for a moved
   design. The receipt names who was asked and
   when ("owner X asked on DATE: no hold"); "none recorded" states only that
   nothing was found and does not answer it.
4. Recovery proof: the `commit:path` source is reachable from the retained delivery
   branch and its temporary restore equals the candidate byte for byte. The
   retained delivery branch is the Git Workflow branch that carries the document,
   observed as its fetched remote-tracking ref: `dev` for maintenance documents.
   The source commit must be an ancestor of that ref; an unpushed local branch does
   not qualify. An object found only through a reflog, a dangling object, or a commit
   on a feature or temporary branch that a squash merge or branch cleanup leaves
   behind is not retained. A presumed remote copy, missing object, shallow history
   that does not contain the source, or uncommitted-only source is not recovery
   evidence. Where the source is a Git LFS pointer or a submodule gitlink, the
   restore compares the payload or the referenced commit's content, not the pointer. Keep the
original until this comparison succeeds.
5. Removal impact check: links, readiness and everything else the removal affects are
   checked on the candidate with the removal staged.
6. Removal: one change that removes the candidate and, atomically with it, rewires
   its consumers and reconciles its inbound links.
7. Regression and security checks on the result.

The receipt names the executing owner, current approving instruction and its exact
scope, hold assessment, source `commit:path`, restore comparison, consumer and link
disposition, and executable rollback route. Automated observations can establish
object reachability and byte equality, but cannot authenticate consent or waive a
hold. These are disposition-time preconditions in the existing Task, not a new
retention ledger or recurring Stage 98 scan. When the candidate includes the Task
that completed it, that Task fixes its acceptance decision, promotion and lifecycle
authorization before the final source commit. The removal authorization is recorded
in a Task before the removal. Only the post-commit receipt may instead rest in the
current owner's existing removal record. A removed body is never edited to carry its
own final hash.

A removal, when it happens, does not leave a redirect, compatibility copy or
SHA-based recovery contract in the tree.

#### 5. Stage 98 dispositions and retention

The active stages carry current authority, not narrative history. A governed
document that is no longer current leaves its stage. A `move-frozen-body` profile
(Stages 01 and 05) moves it to the Stage 98 disposition that matches what
happened; a `git-history-only` profile (Stages 02, 03 and 90) removes it from the tree;
a `retain-in-place` profile (Stage 00) and Stage 99 documents are edited in place.
Disposition requires its own authorization, except as section 7 states for a moved
design, and is atomic with inbound-link
reconciliation and any required replacement or current-owner record.

Stage 03 holds open changes. A completed package stays only while a named live
consumer, an unresolved hold, or a removal still awaiting its authorization keeps
it. A live consumer is a current document or check that links or reads the package,
or an open handoff that a later change will take up. The last Task of a package
reviews this when it closes the package and records the reason to keep it under its
Remaining Conditions; the Stage 03 index carries no status. Without a reason, the Task
asks the user to authorize the removal. When a recorded reason ends later, the live
Task that finds it records that and asks in the same way. The package leaves only under that
authorization, removed by a Work Unit of its own in
the next package.

The disposition kinds are fixed as follows. A `superseded/` body names its
replacement. A `retired/` body names why it was withdrawn; citing it or a Tombstone
follows [Document Links](0004-document-links.md) R7. A `resolved/` record names its closure evidence and current corrective-work
owner. A `tombstones/` record is metadata-only, names the retired external route and
its successor or absence, and holds no body. Under the Archive catalog, Stage 98
keeps its catalog README and the disposition directories a later move creates; a
disposition directory is created by the change that first uses it, so an absent
directory means no record currently holds that disposition. No Stage 98 record
carries an envelope, Retention Assessment, Archive Authorization, capture erratum,
Migration record, recovery ledger, redirect, path ledger, body digest or compatibility copy, and validation inspects
neither Stage 98 bodies nor catalog rows; it reads only the archive front matter that
section 7 requires. A frozen Stage 98 body keeps the form it had
when it froze: it is read and reviewed as a historical document and never checked
against a current form or contract. A Stage 98 body is never edited in place; a
correction uses a current successor. Git history is the only recovery record for a
former Stage 98 body: its original path, the commit that moved it and its bytes. That
record holds only within the current lineage. A new lineage starts a new Git commit
and tag lineage; after it, a body removed earlier has no recovery source, and no current
document depends on one.
Secret-bearing history follows security policy before retention policy. No
lifecycle state creates a redirect or current-authority dependency by itself.

Every profile declares one `retention_mode`: `move-frozen-body`, `sealed-record`,
`git-history-only`, or `retain-in-place`. The `move-frozen-body` mode is a
conditional extension of the common end state, in which a non-current body leaves
through Git history. It is recorded as an exception on the role core adoption record
with its condition, owner, verification, review and removal criteria, and lapses when
that exception is removed.

A retained body is historical evidence, never current Requirement, Architecture,
Spec, or Operations authority. Historical approval is not re-evaluated by current
validation, and no current document depends on the Task or Registry at its approval
revision. Missing history or approval provenance is unavailable, never approval. Current
documents use the current Registry form. Stages 01, 02 and 03 therefore hold no
document in a `superseded`, `deprecated`, `retired`, `rejected` or `cancelled`
status, except a cancelled Task in a live package.
Both sides of a supersession pair are written in the same change.

Each `superseded_by` link and its successor's
reciprocal `supersedes` entry agree, and a single `supersedes` entry is checked only while its
predecessor is in an active stage. A `supersedes` entry that names a Stage 98 body or
a body that left the tree is not resolved.

A canonical role name is no exclusive executor ID, so the number of Tasks is not
limited by role name. Independent parallel work names write scopes that do not
overlap the actual assignees under Role Activation and is reviewed separately.
The checks for a non-empty Task owner, duplicate paths, authority, state and
history stay.

#### 6. Conditional lifecycle evidence

Registry profiles declare fields only when their lifecycle needs the meaning. A
resolved Incident records an actual timezone-qualified resolution timestamp and
observed closure evidence. Infra DevOps decides whether a Postmortem is needed, from the
incident's risk, the importance of the recovery, the chance of a repetition and whether
somebody will read the analysis; the decision,
rationale and owner are recorded in the Incident's Resolution > Remaining Work. A
resolved Incident may stand without a Postmortem. Infra DevOps closes a resolved Incident
once that decision is recorded, a chosen Postmortem is published or superseded and the
corrective work has a current owner. Docs Governance moves the closed bundle to Stage 98 under the
authorization that section 5 requires. An existing Postmortem retains its
package identity and requires a resolved Incident before publication. Published
Postmortems retain substantive analysis and corrective actions with accountable
owner, observable review or resume trigger, current tracking owner and verification.

A published Postmortem becomes `superseded` only when the owner, with the operations
decision owner, names a published Postmortem in another Incident bundle that
re-analyzes the same causal scope and carries every open corrective action; both
record the reciprocal `superseded_by` and `supersedes`. `superseded` keeps the
analysis and action body and the resolution grounds of the linked Incident. The
machine check confirms that the immediate successor is `published` or `superseded`
after publication, and preserves the later replacement chain and the frozen bundle.
Infra DevOps judges the actual handoff of open actions from review grounds that compare
the cause scope, the current tracking owner of each action and the verification
condition. A passing relation or state check alone never declares the handoff
complete. Otherwise the Postmortem stays `published`; a predecessor already under
`resolved/` is replaced by a current successor, never by editing the retained body.

A voluntarily chosen date is an action detail, not a work-permission deadline.
Resolving an incident, publishing its analysis, completing corrective work, and
approving disposition are separate events. Optional fields with no value are omitted;
placeholders, empty values, impossible dates, and fake transitions do not supply
evidence. Native and frozen documents keep their applicable form.

New documents may pass through review, approval and execution before their first Git
commit. For only the profiles and destinations explicitly registered for this case,
an owning Task records the target identity, valid lifecycle path, actual prospective
approving instruction, applicable authority and observed evidence. The document
references that record through the Registry's conditional authorization field. A new
accepted decision record additionally has an adoption reference from current
authority; a new completed package meets all ordinary completion checks. This records
authoring transitions, not invented intermediate commits or permission to skip
states. A bare terminal status, version, actor name or empty evidence does not
qualify. The provider/human boundary authenticates approval; local checks verify its
declared scope and structure. No actual unit action inherits authorization from this
authoring mechanism.

Lifecycle migrations are owned by the Registry. A later schema change adds a
document-contract generation only through a decision that states how current
documents move to it. The current generation is the only one validated as current;
history before it is not validated as current.

#### 7. Architecture split, identifiers, archive and reference reset

Two architecture folders hold different documents. `docs/02.architecture/` holds only
design that is not implemented yet, and `docs/00.workspace/02.architecture/` only the
structure that exists now: that of the workspace, its harness and governance, and that of
the product, each in its own file. Code and settings show whether a design is implemented,
not the `status` of its document. `docs/00.workspace/02.architecture/` is persistent: it
moves `draft` to `active` to `deprecated`, and other persistent documents and `.agents/`
may cite it. `docs/02.architecture/` is ephemeral: its content moves as the next
subsection states, and the document leaves the tree through Git history rather than the
archive. A persistent document (`docs/00.workspace/`,
`docs/05.operations/`, `.agents/` and the root `README.md`) never links a file under
`docs/02.architecture/` or `docs/98.archive/` other than the index `README.md`; it states the promoted rule itself or
names the owner that holds it.

##### Moving an implemented design

The content moves before the Spec Package that implemented it is completed. When only a
part is implemented, only that part moves; the design keeps the rest, and its first
section names what it will change in the description of the current structure. A withdrawn
design does not move; only a choice that is likely to be proposed again stays, as a
rejected option. When no Spec Package implemented the design, the body of the pull request
holds the plan and the record of the move, and the message of the commit that removes the
source repeats the record, because Git keeps no pull request body. This is about moving
content; a change of a policy needs its Spec Package as [SDLC](0010-sdlc.md) states.

One description (`WS-AD`) holds the current structure of the product. When it is too large
to read at once, it is divided by building block, and one file stays the map.

| Content of the design | Receiving owner |
| --- | --- |
| Building blocks, borders, dependencies, main flows | The description of the product |
| Invariants, trust boundaries, behavior when another system fails or refuses, the store that is the source of a fact, accepted risks, code that clears traces of an earlier design | The description of the product |
| Quality targets | The target in the Requirement; how the structure keeps it in the Quality Scenarios of the description |
| Constraints such as license, host and budget; owners and operators of the parts | Context and Boundaries of the description |
| A rule that operators or many files use as current | The policy that owns the control, in Stage 05 or Stage 00, with its reason and rejected options |
| Any other decision in force | A policy, a row of the description or a `WS-ADR`, chosen as below |
| The requirements that the structure answers | Adoption Boundaries of the description, by number |
| Procedures, checks and values of settings | Stage 05 or the file that is executed |
| Behavior, interfaces and formats promised to others | The Requirement or the contract file of the product, which may be outside `docs/` |
| A function that is switched off on purpose | The row of its decision, with the condition for switching it on |
| Requirement Disposition table, review history, work records, replaced text | Not moved; Git history keeps them |

For each decision: when a policy owns the control that it sets, the reason and the
rejected options go there. Otherwise one row of the description states the choice, the
reason, the rejected options and the condition for another look. It becomes a `WS-ADR`
instead of a row when it is hard to undo, binds several building blocks, keeps a trust
boundary, or has parts that depend on each other.

A sentence moves only when all three answers are yes; a reason or a rejected option needs
only the second and the third:

1. Does it agree with the present implementation? An exception in the code moves with it.
2. Does it limit later changes, or would a person who does not know it change something
   wrongly?
3. Is it absent from every current document?

When the source names no condition for another look, the row says so, and none is made up.

The order is: list the content by the table in the Promotion Map, with the removal of the
source; compare each sentence with the implementation, and where they differ decide first
which is right; write new text in the form of the receiving document, under a new
identifier, by a role that may write there; repair the consumers, first the checks that
read the design as authority; let someone who did not write it compare the source, the
new document and the implementation; remove the source and correct the index; record the
path and commit of the source, the new documents, and what did not move and why, in the
Task's Promotion Receipt.
In one pull request the removal and the record may come in either order; acceptance and
the Promotion Receipt follow section 2.
Completed Specs, Tasks, incidents and change records keep their text; only a link becomes
an identifier or a path.

One pull request does this. When the consumers do not fit into one, three steps do, each
with its Task: the meaning moves and the source says in its first lines that the new
document is current, once that one is `active`, and the comparison is done before this
step is merged; the consumers follow, in more than one pull request if needed; the
source leaves and the last Task records it. A decision and its amendments move together.

Section 4 applies to the removal of the source with these differences:

- The comparison of the source, the new document and the implementation, by someone who
  did not write the new document, replaces its steps 1 and 2. The package may still be open, and the Promotion Receipt
  follows in the same pull request as the removal.
- The source is on the default branch before it is removed, and that branch is the
  retained delivery branch.
- The approval of the plan that lists the removal, or of the pull request without a Spec
  Package that names it, is the authorization of the removal.
- Without a Spec Package, the body of the pull request and the message of the removing
  commit stand for the record of the Task.

A decision about the workspace itself, such as a new instruction surface or document
family, is no product design. It is written in
`docs/00.workspace/02.architecture/02.decisions/` from the start and active before its
Spec runs.

##### Identifiers and the archive

Each folder issues its own identifier prefix, and a document's file name is
`NNNN-slug.md` where `NNNN` is the number of its identifier: `01.project/` `WS-PRJ`,
`02.architecture/01.descriptions/` `WS-AD`, `02.architecture/02.decisions/` `WS-ADR`,
`03.process/` `WS-PRC`, `04.quality/` `WS-QUA`, `05.environment/` `WS-ENV` and
`06.maintenance/` `WS-MNT` under `docs/00.workspace/`; `PROD-AD` and `PROD-ADR` under
`docs/02.architecture/`. Folder routers and READMEs keep their names. An identifier
re-issued by a renumbering resolves from its former value through the recorded
identifier map, as a retired path resolves through its retired link, so a completed
record keeps the identifier it cited. Each folder also fixes
the `kind` its documents declare. The `kind` selects no form: the Registry profile
that names the document does, and a numbered document no profile names is refused.

The archive keeps only a document from a `move-frozen-body` stage (a Stage 01
Requirement or a Stage 05 operations document) that was formally deprecated and is
still needed as audit, security or historical evidence, and a closed Incident bundle; a Stage 00 document is edited
in place under its `retain-in-place` profile. An ephemeral product architecture
document, a completed Spec Package and a one-off `.workspace-tmp/** (ephemeral; .workspace-memory/** & .workspace-sessions/** for runtime state)` artifact are not
archived; they leave through Git history once their lasting content is
promoted, so redundant, obsolete or trivial records do not accumulate. Every archived
document except the archive README carries `lifecycle: "deprecated"`, `archived_at`,
`archive_reason` and `superseded_by` (the successor's identifier, or `none`). That
front matter is written once, when the document is archived, and is the only part of
an archived document validation reads; the body stays frozen and is never checked
against a current form. An archived document is a read-only snapshot and never
current authority.

`docs/90.references/` holds research, audits and data while something current uses them:
an open decision, or a current document that cites them. The Task that records the
decision also records whether the reference stays, and for whom. One that nothing uses
leaves under the authorization that section 5 requires.
Like a Stage 03 record, a reference record is dated evidence: it keeps the
paths it was written with, and a renamed target resolves through the retired links.

### Exceptions

A standing Incident or Postmortem may remain when law, audit, or operations policy
defines a current retention need. The owning Operations policy must name that need.
No exception creates a redirect or SHA-based recovery contract.

#### Approval and Review

The owning Operations policy names the retention need, as Exceptions states.

## Enforcement

### Mechanisms

#### Verification

Confirm that each changed document matches its registered form and that current links
resolve. Confirm no replaced, withdrawn, or
resolved payload remains current authority, completed Stage 03 packages stay only for
a reason a Task records and leave only by explicitly authorized removal to Git
history, and unselected Stage 90 packages, compatibility copies, and redirects are
absent.
Lifecycle movement is read for
every governed path the working tree changes against `HEAD`. A changed status moves
only along an edge its profile declares. A new document starts at a status no
declared edge reaches. A relocated document keeps the lifecycle of its previous
path. A path that cannot be paired with exactly one previous path, or resolved to
one profile, is reported, not passed. An edit to a native-format path is not a
lifecycle movement.

### Limits

Hosted or live outcomes are not inferred from repository-static validation
(Verification). Retention and expiry of a removal candidate are recorded by
its owner; a validator reports lifecycle structure, not the owner's hold assessment.

## Ownership

### Owner

Docs Governance is accountable for this policy; Governance Architect writes it. Amending
it is a Stage 00 policy change under [Approval
Boundaries](../04.quality/0001-approval-boundaries.md).

#### Related Documents

- [Documentation Protocol](0005-documentation-protocol.md)
- [Document Links](0004-document-links.md)
- [Document Language and Naming](0002-document-language-and-naming.md)
- [SDLC](0010-sdlc.md)
- [Approval Boundaries](../04.quality/0001-approval-boundaries.md)
- Document Registry (`docs/99.templates/registry.json`)
