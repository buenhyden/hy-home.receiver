---
title: "Numbers and Forms"
version: "0.1.0"
type: "sdlc/task"
status: "in-progress"
owner: "Docs Governance"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0007-TSK-0003"
parent_ids: ["SPEC-0007-PLAN-0001"]
initial_authorization: "SPEC-0007-TSK-0003"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "draft"
---
# Numbers and Forms

## Scope

### Objective and Parent

WU3 of the [Plan](../plan.md): the documents alone say which number a new document gets and where its form is. It corrects G21 to G30 of the Spec, and then the six jobs of the Spec are followed again.

#### Related Documents

- [Spec](../spec.md)
- [Documentation Protocol](../../../00.workspace/03.process/0005-documentation-protocol.md)
- [Template Catalog](../../../99.templates/README.md)

### Inputs and Authority

#### Ownership

Docs Governance owns the forms, and the Governance Architect the policies.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | Policy: the meaning of rules and one form change | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Review risk | high | [Independent Review](../../../00.workspace/04.quality/0004-independent-review.md) |
| Plan authority and execution scope | Approved Spec and Plan | [SPEC-0007-TSK-0001](tsk-0001-flow-of-a-change.md) |

#### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0007-TSK-0003 | This document, initial status `ready` | The approval that SPEC-0007-TSK-0001 quotes: "승인" (approved), which covers the three pull requests | Repository owner | [SPEC-0007-TSK-0001](tsk-0001-flow-of-a-change.md) |

#### Integration Authorization

The same approval covers the merge into `main`, only when an independent review and the hosted checks pass.

## Execution Log

### Work Performed

- 2026-12-31: G21 to G30 were corrected in the documents that the Spec names.
- 2026-12-31: an agent that did not write the documents followed the six jobs again. Nothing was blocked. Four of its seven medium findings were rests of G01 (two), G17 and G19 and were corrected here.

### Blockers and Decisions

- The Task form gets one more row. Tasks that exist keep their text; the checks accept both.
- SDLC, Documentation Protocol, the intake policy, the incident index and the Template Catalog get a minor version: each adds an answer where there was none, and no earlier valid document breaks. The other documents get a patch version.
- The one line of the Registry is written by the author of the document in every role. The rule stands in Documentation Protocol alone, and the role files stay as they are.
- The rests of G01, G17 and G19 are in SDLC, Document Lifecycle and the router of Stage 02, which joined the write scope of this work unit in the Plan, 1.0.3. They complete answers that the Spec gives and add none.
- Known remainder: the evaluation found places outside the thirty items of the Spec. Medium: whether an incident that is an ordinary regression needs a Spec, whether history may be rewritten after a leaked secret, and a limit of one draft Requirement in the Registry that nothing applies. Low: the end of an investigation that changes nothing, the Task that moves an incident, the branch that proves recovery, a merge at low review risk or of a policy, acceptance of a fix without a Task, and the status of an amended policy. They need a new approval.
- Known remainder: texts that the bootstrap writes still speak of a later review of `REQ-0001`, and a function of the library that nothing calls counts Stage 00 numbers in the map. Both are code, which this package does not change.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU3 | review | The first version, uncommitted | independent read-only reviewer | review | n/a | FAIL | [finding: rule-conflict] roles that may not write the Registry, [finding: false-statement] the first number of Stage 00 documents, [finding: risk-class-too-low] this Task | true | none |
| EVD-0002 | AC-0002 | WU3 | review | The first version, staged | independent evaluator that did not write the documents | review | n/a | PASS | six jobs, 0 blocked, 7 medium, 6 low | true | none |
| EVD-0003 | AC-0001 | WU3 | review | The corrected version, staged | the same reviewer as EVD-0001 | review | n/a | FAIL | [finding: missed-consumer] the router of Stage 02, [finding: record-mismatch] the count of the evaluation's findings in this Task | true | none |
| EVD-0004 | AC-0001 | WU3 | review | The version with those corrections, staged | the same independent reviewer | review | n/a | PASS | no open finding | true | EVD-0001, EVD-0003 |

### Resolution Links

EVD-0004 confirms the corrections of both earlier reviews.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0004 | The third work unit is reviewed | none | Docs Governance | none |
| AC-0002 | undecided | pending | EVD-0002 | No job is blocked. The passages corrected afterwards were read by the reviewer and not followed again | none | Docs Governance | none |

### Remaining Conditions

The hosted checks and the owner's acceptance.

## Handoff

### Promotion Receipt

PRM-0001 follows with the completion.

### Next Owner

The repository owner decides on both criteria.
