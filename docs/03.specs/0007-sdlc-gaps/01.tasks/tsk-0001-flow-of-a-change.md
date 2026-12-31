---
title: "Flow of a Change"
version: "1.0.0"
type: "sdlc/task"
status: "completed"
owner: "Governance Architect"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0007-TSK-0001"
parent_ids: ["SPEC-0007-PLAN-0001"]
initial_authorization: "SPEC-0007-TSK-0001"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "draft"
---
# Flow of a Change

## Scope

### Objective and Parent

WU1 of the [Plan](../plan.md): a change can be followed from the request to the merge with the documents alone. It corrects G01 to G13 of the Spec.

#### Related Documents

- [Spec](../spec.md)
- [SDLC](../../../00.workspace/03.process/0010-sdlc.md)

### Inputs and Authority

#### Ownership

The Governance Architect owns the policies.

Final candidate: `3633bbb0fcfba5168c394c1988dc419a02363d40`, the verified head of pull request 38.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | Policy: the meaning of rules changes | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Review risk | high: procedures of review, acceptance and completion | [Independent Review](../../../00.workspace/04.quality/0004-independent-review.md) |
| Plan authority and execution scope | Approved Spec and Plan | Lifecycle Authorizations below |

#### Lifecycle Authorizations

On 2026-12-31 the owner was shown in Korean what changes in the procedure: requirements first, a small fix without a Spec, approval again only for a changed meaning, review again only for changed content, the class of a policy change, approvals outside the limit of five questions, the coverage threshold, the record of the Git delegation, the decision about a postmortem, and the question about finished packages. The path of the Spec with the whole table was named. The owner was asked whether to correct the policies and forms as the draft of SPEC-0007 says, in three pull requests that are merged into `main` once review and checks pass. The answer was "승인" (approved). It approved the drafts, version 0.1.0 of both documents, which became 1.0.0. Version 1.0.1 adds only files that repeat the same rules, as Blockers and Decisions says.

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0007 | `docs/03.specs/0007-sdlc-gaps/spec.md` | "승인" | Repository owner | The question and answer above |
| SPEC-0007-PLAN-0001 | `docs/03.specs/0007-sdlc-gaps/plan.md` | "승인" | Repository owner | The question and answer above |
| SPEC-0007-TSK-0001 | This document, initial status `ready` | "승인" | Repository owner | The question and answer above |

#### Integration Authorization

The approval above covers the merge into `main`, only when an independent review and the hosted checks pass.

## Execution Log

### Work Performed

- 2026-12-31: G01 to G13 were corrected in the documents that the Spec names.

### Blockers and Decisions

- `README.md`, the form of a pull request, the prompt for the intake, `.github/repository-surface.md` and `tests/README.md` repeat rules of G02, G03, G10, G11 and G13. They got the same answer and were added to the write scope after the approval, as consumers of the amended policies; none of them holds a rule of its own.
- The bootstrap script still writes `feature/*` for a new project. It is code of the template and out of scope.
- SDLC gets a new major version, because the records that a fix needs changed, and so does Request Intake, because approvals left the count, and so does Independent Review, because a changed rule now needs a second reader.
- The delegation is quoted as it was asked and answered. The sentence after it only says what the quotation covers.
- This Task closes after the merge of pull request 38 and in another pull request, because the owner was asked to accept the result only when all three were merged.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | review | The first version, uncommitted | independent read-only reviewer | review | n/a | FAIL | [finding: weaker-control] results without a review, [finding: rule-conflict] two answers about the closing record, [finding: missed-consumer] the coverage threshold in three files, [finding: false-statement] a proposed answer shown as the owner's words, [finding: rule-not-followed] versions not raised | true | none |
| EVD-0002 | AC-0001 | WU1 | review | The corrected version, uncommitted | the same reviewer | review | n/a | PASS | all findings closed; the executor compared the owner's answer with the original conversation | true | EVD-0001 |
| EVD-0003 | AC-0001 | WU1 | automated | Pull request 38 at `3633bbb` | GitHub Actions, windows-latest | `python scripts/project/checks.py run --stage pr --installed`, the script tests and the Skill tests | 0 | PASS | run 52916779838, Checks (windows) | true | none |

### Resolution Links

EVD-0002 confirms the corrections of the first review.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0002, EVD-0003 | G01 to G13 are corrected here, with rests of G01 in SPEC-0007-TSK-0003; the rest belongs to the next Tasks | none | Governance Architect | SPEC-0007-TSK-0002 |

### Remaining Conditions

None here. SPEC-0007-TSK-0003 decides AC-0001.

## Handoff

### Promotion Receipt

This Task promotes nothing separately: the rules stand in their owners. SPEC-0007-TSK-0003 records the receipt.

### Next Owner

The Governance Architect goes on with SPEC-0007-TSK-0002.
