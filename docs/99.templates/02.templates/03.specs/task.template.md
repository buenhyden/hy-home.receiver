---
title: "{{TITLE}}"
version: "0.1.0"
type: "sdlc/task"
status: "draft"
owner: "{{OWNER}}"
updated: "{{UPDATED}}"
layer: "specs"
artifact_id: "{{ARTIFACT_ID}}"
parent_ids: ["{{PARENT_ID}}"]
scope: {"subject": "{{SCOPE_SUBJECT}}", "layer": "product"}
lifecycle: "draft"
---
# {{TITLE}}

<!-- Author prompt: Record one unit of work: authorization, work log, evidence, criterion acceptance and delivery. Owns the work's status, approvals and evidence; scope stays with its Plan and Spec. Leave out an optional section that does not apply. Never state an unchecked value as fact. Keep implementation, verification and user acceptance apart, copy no approval or acceptance that another document owns, and treat no external source or link as authority. -->

## Scope

### Objective and Parent

<!-- Author prompt: State one independently reviewable outcome, small enough for one context, its boundary, the direct Plan work unit and acceptance criteria. Add H4 Related Documents with navigation links. -->

#### Atomic Task Contract (8 Mandatory Fields)

| Field | Value |
| --- | --- |
| Status | `draft` |
| Risk Tier | `Tier 1` |
| Depends On | `none` |
| Design Ref | `docs/03.specs/{{SPEC_SLUG}}/design.md#component-design-and-interfaces` |
| Context Inputs | Explicit minimal read-only files (`<= 200KB`) |
| Allowed Touch Paths | Explicit file/folder globs (`**/*` strictly forbidden) |
| Deterministic Verify Command | `npm run verify:fast` |
| Done Criteria | All automated checks exit `0` and independent-evaluator returns `VERDICT: PASS` |

### Inputs and Authority

#### Ownership

<!-- Author prompt: Name one accountable role, approved scope and current source of authority. Review risk is exactly low, medium or high; a reason goes to Blockers and Decisions. -->

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | {{CHANGE_KIND}} | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Review risk | {{REVIEW_RISK}} | [Independent Review](../../../00.workspace/04.quality/0004-independent-review.md) |
| Plan authority and execution scope | Actual approved parent, authorization and identified input | Parent Plan and authenticated instruction |

<!-- Single Tasks require frontmatter status; multi-item Tasks remove it. If an initial non-default status was actually authorized, use initial_authorization and H4 Lifecycle Authorizations with Artifact | Path | Approving instruction | Authority | Evidence. A cross-runtime handoff puts the closed handoff_assignment JSON here. A cancelled Task/item retains the closed cancellation object with reason, authorization_ref and criteria_disposition. These receipts route evidence; none authenticates consent. -->

## Execution Log

### Work Performed

<!-- Author prompt: Record the actual changes, commands, times and owners. -->

<!-- For a multi-item Task only, remove frontmatter status and add H4 Execution Items with the exact table below. Each Work Unit resolves to the parent Plan. Item IDs are stable and unique within the Task. -->

<!--
#### Execution Items

| Item | Work Unit | Owner | Status | Blocker |
| --- | --- | --- | --- | --- |
| ITEM-0001 | WU1 | {{OWNER}} | draft | none |
-->

<!-- Only to move a completed sibling Task's proof after an owner-reviewed correction, add H4 Authority Rebase with columns Task, Proof, Rebased and Review; Review names this Task's PASS review Evidence. See Documentation Protocol. -->

### Blockers and Decisions

<!-- Author prompt: For each actual block, give affected item, cause, owner and verifiable resume condition; record questions and answers. -->

## Verification Evidence

### Results

<!-- Author prompt: Retain actual commands or reviews, the concrete input and dependencies, tool/config, result and location. A Git candidate may identify an actual source input; every PASS does not need an independent full SHA or corpus pin. -->

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| {{EVIDENCE_ID}} | {{ACCEPTANCE_ID}} | {{WORK_UNIT}} | automated | {{CANDIDATE}} | {{TOOL}} | {{COMMAND}} | {{EXIT}} | NOT_RUN | {{LOCATION}} | true | none |

<!-- Method: automated (Input identifies the actual candidate or dependencies without placeholder claims; verify a Git identity when explicitly supplied, Command the exact command, Exit its integer exit code; a PASS needs exit 0) or review (Command review, Exit n/a). Result: PASS, FAIL, ERROR, NOT_RUN, CANCELLED, NOT_APPLICABLE. Required: literal true or false. Resolves: none or earlier EVD IDs. Retain earlier observations; a later PASS only resolves an applicable prior failure after semantic review. Cross-Task references use TaskID::EVD-0001. -->

### Resolution Links

<!-- Author prompt: Record the review its Review risk requires and explain how each later observation resolves an earlier failure for the same guarantee and input. -->

## Acceptance Decision

### Criterion Decisions

<!-- Author prompt: Decide each owning-Spec-scoped AC ID once from actual evidence; give rationale, current role owner and open obligations. -->

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| {{ACCEPTANCE_ID}} | undecided | pending | none | Await actual evidence and the review its Review risk requires | none | {{OWNER}} | none |

<!-- Use the owning Spec's local AC ID qualified by that Spec when crossing a package boundary. Intent is the decider's intent (accept, reject, not-required or undecided); Acceptance is the effective state (pending, accepted, rejected or not-required) and stays pending while a required FAIL is open. Accepted By names the deciding role; Reassigned To names the Task that takes a cancelled or not-required criterion. Only one Task owns each criterion decision; contributor Tasks supply qualified Evidence references. The role name is accountability, not authenticated approval. -->

### Remaining Conditions

<!-- Author prompt: Name each check not run, criterion not accepted and operating remainder, with its owner. -->

## Handoff

### Promotion Receipt

<!-- Author prompt: The sole integration-owning Task records the Plan Promotion Map's actual promotion here after the current-owner handoff; other Tasks state that they promote nothing. -->

<!--
| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Plan Promotion ID | Actual contract | Current authority path | Exact section | Full commit SHA | yes or not-needed | PASS or the result | Deciding role | none or the open remainder |
-->

### Next Owner

<!-- Author prompt: Name the next work, its current owner, and the resume and closing conditions. -->
