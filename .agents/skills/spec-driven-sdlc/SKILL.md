---
name: "spec-driven-sdlc"
description: "Create, execute, verify, and close one Spec Package through the canonical SDLC without introducing a second planning or completion workflow. Use this Skill when opening or resuming a Spec Package, when a Task needs the completion evidence its change kind requires, when checking Task-derived package completion against current Spec and Plan authority, when an ambiguous request must be narrowed into a Task-bound brief within the Task's shared question budget before the first write, or when unfinished work under the same Task moves to another session, branch or linked worktree. Initializing a derived project from the template belongs to repo-bootstrap."
metadata:
  title: "Spec-Driven SDLC"
  version: "9.7.0"
  type: "governance/skill"
  status: "active"
  owner: "Governance Architect"
  updated: "2026-12-31"
---

# Spec-Driven SDLC

## Trigger

### When to Use

Create, execute, verify, and close one Spec Package through the canonical SDLC
without introducing a second planning or completion workflow. The same
procedure narrows an ambiguous request into a goal and scope the Task records before
the first write (step 1) and hands unfinished work under the same Task to another
session, branch or linked worktree (steps 10 and 11).

### When Not to Use

Derived-project initialization belongs to
[Repo Bootstrap](../repo-bootstrap/SKILL.md), not to this package lifecycle.
Work that crosses two Tasks or two approval scopes is not one handoff: each
Task keeps its own brief, question budget and authority.

#### Examples

- Representative: "The user asked to tighten the Spec evidence check but did
  not say whether cancelled Tasks count; open the package, ask that one
  question, and record the brief before editing." This Skill applies: one
  unresolved execution choice, one Task, a brief bound to the first write.
- Near-miss: "Initialize this fresh clone of the template as `acme-billing`
  with a Rust stack." That is a template-to-derived transition owned by
  [Repo Bootstrap](../repo-bootstrap/SKILL.md), even though it also asks
  intake questions.
- Invalid: "Merge the brief of SPEC-0001-TSK-0001 into SPEC-0001-TSK-0002 and
  ask the user a sixth question, since the first five did not settle it." The
  two Tasks have separate authority and the budget is spent; Failure Handling
  applies: record the blocker in the affected Task and continue only
  independent work.

## Procedure

### Steps

1. Open or resume the active package listed by the Stage 03 index. Its authority
   file is `spec.md`, and it uses `SPEC-####` in `artifact_id`. Its Plan and
   Tasks use one-element `parent_ids`: Plan references Spec and Task references Plan.
   Before the first write, narrow an ambiguous request: read the decisions the
   user and the Task already record, and ask only about an unresolved choice
   that changes execution, as
   [Request Intake](../../../docs/00.workspace/03.process/0009-request-intake.md)
   R2 to R5 state. Every parent, child, resumed or other-provider
   session on the Task shares one question budget. Bind this checkout to the Task,
   with one `--request <request_ref>` for each request that asked before the Task
   existed, so those questions count here too:
   `python3 scripts/harness/workspace-admission.py bind --task <Task ID>`;
   `usage` of the same script then reports the bound Task, used and limit counts. Never re-ask an answered decision. Record the
   goal, scope, owned write paths, checks and dependencies in the Task before the
   first write; an independent scope may proceed while an affected one waits. The
   [handoff contract](../../prompts/agent-handoff.md) adds its record only when work
   leaves this session or worktree (step 10).
2. Keep a Spec to one observable change; what needs two is two Specs. Define observable scope, non-goals, contracts, acceptance criteria, failure
   modes, and traceability. Link applicable reviewed external or supplied source
   evidence to the adopted design and concrete work/checks through existing
   Spec references, Plan Work Units/Checks and Task Inputs. Reuse sufficient
   bundled research; no extra research stage, document count or repeated study
   is implied. Do not copy upstream policy or architecture. State each
   trace once: the Criteria table names the Requirement ID and the Verification
   Strategy table the check. Name the decisions that constrain the change under
   Owning Requirements; an undeclared identifier is a finding of the review.
3. Divide the work into atomic Tasks before anything is implemented
   ([SDLC](../../../docs/00.workspace/03.process/0010-sdlc.md) Contract, item 5):
   list the outcomes, split every one that needs "and", and add up the files each
   must read first. Split again whatever goes over the limit of
   [Budget and Context Control](../../governance/budget-and-context.md) section 6,
   by subject or by consumer, and never by a step that leaves the repository
   invalid. Read an index or a list instead of a large corpus. Check the result
   with one question per Task: could a session that saw nothing of this
   conversation do it from the named files?
   Write `plan.md` as an ordered set of these Tasks with owned paths, dependencies,
   risks, rollback and exact verification, and fill its Reading and Handoff table. Confirm the current instruction
   approves both Spec and Plan for their stated scope; request approval only
   when that authority is missing or no longer matches the proposed action.
4. Draft the Tasks with the Plan, at least the first one: its Lifecycle Authorizations
   hold the rows of the approval once it is given. Start a Task only after the Spec and
   the Plan are approved, and one at a time from its row of the Plan's Reading and Handoff table. When a Task outgrows its context, stop at a valid state, record what is done, and correct the Plan. Use the Registry-selected
   Task form and Documentation Protocol to choose its execution source. Record
   accountable acceptance and existing verification-check attribution alongside
   implementation or documentation results and review disposition. A document
   that starts past `draft` sets `initial_authorization` to the Task whose
   Lifecycle Authorizations table holds its row; each Task names itself. State
   `Change kind` and `Review risk` under Ownership; a missing risk counts as
   high.
5. For behavior changes, run the new or changed test on the unchanged base
   first. Record it as a `FAIL` row, then record a `PASS` row whose `Resolves`
   names that row, and an independent review row for the pair. Do it now:
   completion is refused without the pair, and no check reports the gap while
   the Task is in progress. For prose-only or
   mechanical changes, use the smallest deterministic check instead of
   ceremonial TDD.
6. Follow the Registry-owned authority edges for Spec and Plan. During re-review retain Task facts and stop active
   execution and completion until both parents are approved again.
7. Before completion, promote durable facts to their owning current surface,
   repair links, establish applicable final-input evidence under Quality
   Standards and Postflight, obtain the review its Review risk requires, and record residual
   risk. Raise `version` and `updated` in every governed document whose content
   changed (Versioning R6). In a README, do not name a Spec or decision ID as
   prose, because the release copy may not hold that document. Refresh affected checks and select broader verification when needed.
   For a Task delivered by a pull request, ask the user for acceptance once
   the PR head's checks pass, unless the user gave it beforehand on conditions that
   are now met, then record the acceptance, the Promotion
   Receipt and completion in that PR, with the verified head as the Final
   candidate ([Document Lifecycle](../../../docs/00.workspace/03.process/0003-document-lifecycle.md)
   R45); integrate under [Git Workflow](../../../docs/00.workspace/03.process/0006-git-workflow.md)
   section 4. No separate closure PR follows.
8. Query the coherent body's execution and completion through the shared
   read-only view under Document Lifecycle. Check its diagnostics and Task
   acceptance, evidence, review, cancellation and sole Promotion receipt.
   Authority-only Spec and Plan remain approved after completed execution; do
   not save execution summaries. Retain the package for review.
9. Any later removal of a completed Spec Package requires separate explicit authorization
   under [Document Lifecycle](../../../docs/00.workspace/03.process/0003-document-lifecycle.md).
   Apply its disposition-time hold, consumer and exact-byte Git recovery
   preconditions through Governance Audit before removal; retain that evidence
   in the owning Task without creating a parallel Archive record. Removal
   follows promotion, so no kept document needs the removed package or its Git
   history to be understood.
10. When work leaves this runtime or session unfinished, derive the
    [handoff contract](../../prompts/agent-handoff.md) from the owning Task
    rather than from conversation memory. Before resuming, verify the live
    repository, request revision and brief, owned paths, current approval and completed-work
    evidence required by that contract; never replay a completed Task solely
    because a previous handoff named it.
11. A same-request move to another branch or linked worktree of the same
    repository keeps the Task, request and authority: the receiver binds that
    checkout to the Task
    (`python3 scripts/harness/workspace-admission.py bind --task <Task ID>`,
    Request Intake R3), prepares its own brief there and accepts the packet as
    the handoff contract states,
    which records only the checkout switch. When the request or scope grows,
    re-confirm only the grown part with the user, within the Task's remaining
    question budget, and never past the approval the Task already records.

#### Inputs

- Current Requirement and applicable Architecture exist, or the user has
  explicitly approved a bounded governance-maintenance route.
- The protected-action scope is classified under Approval Boundaries.
- One primary role owns the next work unit, with named paths, applicable resource constraints
  and current approval; no work deadline or time/reserve approval is required.

#### Related Documents

- [SDLC](../../../docs/00.workspace/03.process/0010-sdlc.md)
- [SDLC Gates](../../../docs/00.workspace/03.process/0011-sdlc-gates.md)
- [Approval Boundaries](../../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- [Documentation Protocol](../../../docs/00.workspace/03.process/0005-documentation-protocol.md)
- Template Forms (`docs/99.templates/02.templates/README.md`)
- Spec Packages (`docs/03.specs/README.md`)
- [Agent Handoff Contract](../../prompts/agent-handoff.md)

### Failure Handling

Stop the affected Task when upstream authority, approval, ownership, rollback,
or meaningful verification is missing. Record the blocker and do not weaken a
check, invent evidence, or create a compatibility document.

A Task that the evidence checker reports as unavailable is not complete,
whatever its execution source declares. The checker reads the Task's effective
state, change kind and attributed evidence; when it reports unavailable input,
repair the record rather than weakening the reader.

If a tool is missing, a technical IO operation fails or the user cancels, retain
completed work and failed evidence, record the exact prerequisite and next
owner, and keep affected acceptance open. Resume only after that cause is
resolved under current approved scope and actual resource conditions; do not restart the
whole package or invent a successful exception.

When the Task's question budget is spent or its ledger cannot be read, the
question is refused, not asked in plain text: record the unresolved choice as a
blocker in the affected Task and continue the work it does not affect. A
handoff refused for a differing workspace, generation or authority stays
refused until the packet is re-derived from the current Task and request.

## Outputs

### Artifacts

A run produces one Spec Package: `spec.md`, `plan.md` and the Tasks that record
acceptance, evidence, review disposition and residual risk. Step 8 states that
execution summaries are not saved and the package is retained for review.
Step 1 adds the current request binding and the Task's question-ledger state;
steps 10 and 11 add the brief and, for a move, the accepted handoff packet. These live
in the private runtime stores that the [request intake contract](../../prompts/request-intake.md)
and the handoff contract name, and the Task records
only their references and outcome.

### Handoff

Preserve recorded verification with its original observation attribution only
while its relevant inputs and applicability remain unchanged under
[Validation Lifecycle](../../../docs/00.workspace/04.quality/0007-validation-lifecycle.md). Retaining a Task
record does not enable a persistent PASS cache or make a validator skip its
selected checks. For an evidence-only Task update, refresh affected document,
relationship, status and evidence checks; follow Validation Lifecycle R14 and R15 for retained
unchanged-input evidence, changed-profile selection and broad fallback when
impact is uncertain. A Task receipt or final handoff alone does not require a
new aggregate. Changed behavior, acceptance meaning or Check mapping
requires affected verification and review again. Do not refresh historical
evidence to a self-referential commit hash.

## Verification

### Checks

Select the diagnostic or verification route for the actual question below.
These are alternatives by concern, not a sequence of mandatory commands for
every handoff. A selected profile may already supply the relevant leaf; do not
repeat its observation on the same inputs. Record actual results and apply
Quality Standards to retained evidence.

| Question | Command |
| --- | --- |
| Is complete current-surface verification needed because impact cannot be bounded? | the complete checks of the selected stack |

Preserve the execution view and
structural checks for their distinct questions. Read each selected command's
output, not its exit code alone. An aggregate run can exit
non-zero for more than one reason at once, and matching the exit to the first
familiar explanation leaves the other reasons unread. The execution query is
read-only: valid incomplete work exits successfully, so inspect its completion
value and diagnostics rather than treating exit zero as completion.

Assign the semantic reading under Limits by the Review risk: the
writer's own check for `low`, another reviewer for `medium`, and a separate
read-only agent using [Change Review](../change-review/SKILL.md) for `high`;
record the returned verdict in the owning Task.

### Limits

The remaining three require semantic judgement under
[Independent Review](../../../docs/00.workspace/04.quality/0004-independent-review.md): that only approved
scope was executed, that the review matched the Task's Review risk, and that residual risk was
recorded rather than absorbed.
