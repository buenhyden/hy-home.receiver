---
title: "Numbers and Forms"
version: "1.0.0"
type: "sdlc/task"
status: "completed"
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

Final candidate: `8bd97082b6e666bcf97b33831170c44ddf68f1c0`, the verified head of pull request 41.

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
- 2026-12-31: The owner was asked, in Korean, whether both criteria of this package may be recorded as met and the package as completed. The question said that the three pull requests are merged and that three medium and six low findings outside the scope stay open. The answer was "승인" (approved).
- 2026-12-31: The owner was asked, in Korean, whether the folder of this completed package may be removed in the work of the next Spec. The answer was "승인 및 계속" (approved, and go on).

### Blockers and Decisions

- The Task form gets one more row. Tasks that exist keep their text; the checks accept both.
- SDLC, Documentation Protocol, the intake policy, the incident index and the Template Catalog get a minor version: each adds an answer where there was none, and no earlier valid document breaks. The other documents get a patch version.
- The one line of the Registry is written by the author of the document in every role. The rule stands in Documentation Protocol alone, and the role files stay as they are.
- The rests of G01, G17 and G19 are in SDLC, Document Lifecycle and the router of Stage 02, which joined the write scope of this work unit in the Plan, 1.0.3. They complete answers that the Spec gives and add none.
- Known remainder: the evaluation found places outside the thirty items of the Spec. Medium: whether an incident that is an ordinary regression needs a Spec, whether history may be rewritten after a leaked secret, and a limit of one draft Requirement in the Registry that nothing applies. Low: the end of an investigation that changes nothing, the Task that moves an incident, the branch that proves recovery, a merge at low review risk or of a policy, acceptance of a fix without a Task, and the status of an amended policy. They need a new approval.
- Known remainder: texts that the bootstrap writes still speak of a later review of `REQ-0001`, and a function of the library that nothing calls counts Stage 00 numbers in the map. Both are code, which this package does not change.
- This Task closes after the merge of pull request 41 and in another pull request, because the owner was asked to accept the result only when all three were merged.
- Known remainder of the first two Tasks: the catalog of Stage 99 still lists the forms of Stage 02 among those that can receive a promotion, and the bootstrap script still writes `feature/*`. The first describes a binding of the Registry and the second is code of the template. Neither is a document that G20 or G13 names, so AC-0001 is met without them. The question about acceptance named neither these two nor the two remainders in code above.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU3 | review | The first version, uncommitted | independent read-only reviewer | review | n/a | FAIL | [finding: rule-conflict] roles that may not write the Registry, [finding: false-statement] the first number of Stage 00 documents, [finding: risk-class-too-low] this Task | true | none |
| EVD-0002 | AC-0002 | WU3 | review | The first version, staged | independent evaluator that did not write the documents | review | n/a | PASS | six jobs, 0 blocked, 7 medium, 6 low | true | none |
| EVD-0003 | AC-0001 | WU3 | review | The corrected version, staged | the same reviewer as EVD-0001 | review | n/a | FAIL | [finding: missed-consumer] the router of Stage 02, [finding: record-mismatch] the count of the evaluation's findings in this Task | true | none |
| EVD-0004 | AC-0001 | WU3 | review | The version with those corrections, staged | the same independent reviewer | review | n/a | PASS | no open finding | true | EVD-0001, EVD-0003 |
| EVD-0005 | AC-0001 | WU3 | automated | Pull request 41 at `8bd9708` | GitHub Actions, windows-latest | `python scripts/project/checks.py run --stage pr --installed`, the script tests and the Skill tests | 0 | PASS | run 52921398858, Checks (windows) | true | none |

### Resolution Links

EVD-0004 confirms the corrections of both earlier reviews.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0004, EVD-0005 | All thirty items are corrected and reviewed in the documents that the Spec names, with the evidence of the first two Tasks; two remainders outside them stand under Blockers and Decisions; the owner answered "승인" on 2026-12-31 | Repository owner | Docs Governance | none |
| AC-0002 | accept | accepted | EVD-0002 | No job is blocked. The passages corrected afterwards were read by the reviewer and not followed again; the owner answered "승인" on 2026-12-31 | Repository owner | Docs Governance | none |

### Remaining Conditions

None for this package. The known remainders above need a new approval. The owner authorized the removal of this package on 2026-12-31. It stays until a Work Unit of the next package removes it.

## Handoff

### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PRM-0001 | The answers to G01 to G30 | `docs/00.workspace/03.process/0010-sdlc.md` | The sections that the table of the Spec names, there and in the other documents of the table | `8bd97082b6e666bcf97b33831170c44ddf68f1c0` | yes | PASS | Governance Architect | The remainders under Blockers and Decisions |

### Next Owner

Docs Governance removes this package with the next one. The owner decides whether the known remainders get a Spec.
