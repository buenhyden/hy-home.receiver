---
title: "End of a Record"
version: "0.1.0"
type: "sdlc/task"
status: "in-progress"
owner: "Governance Architect"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0007-TSK-0002"
parent_ids: ["SPEC-0007-PLAN-0001"]
initial_authorization: "SPEC-0007-TSK-0002"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "draft"
---
# End of a Record

## Scope

### Objective and Parent

WU2 of the [Plan](../plan.md): the documents say when an incident, a reference and a finished package end, and who ends them. It corrects G14 to G20 of the Spec.

#### Related Documents

- [Spec](../spec.md)
- [Document Lifecycle](../../../00.workspace/03.process/0003-document-lifecycle.md)

### Inputs and Authority

#### Ownership

The Governance Architect owns the policies.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | Policy: the meaning of rules changes | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Review risk | high: procedures of completion and removal | [Independent Review](../../../00.workspace/04.quality/0004-independent-review.md) |
| Plan authority and execution scope | Approved Spec and Plan | [SPEC-0007-TSK-0001](tsk-0001-flow-of-a-change.md) |

#### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0007-TSK-0002 | This document, initial status `ready` | The approval that SPEC-0007-TSK-0001 quotes: "승인" (approved), which covers the three pull requests | Repository owner | [SPEC-0007-TSK-0001](tsk-0001-flow-of-a-change.md) |

#### Integration Authorization

The same approval covers the merge into `main`, only when an independent review and the hosted checks pass.

## Execution Log

### Work Performed

- 2026-12-31: G14 to G20 were corrected in the documents that the Spec names.

### Blockers and Decisions

- The move of a closed incident keeps the authorization that Document Lifecycle asks for. Closing only makes the bundle ready for it.
- The description of the postmortem form said "closed incident". The form is written while the incident is resolved, so the Registry and the comment of the template say "resolved" now.
- The template of a postmortem and the Skill for risks repeat rules of G17 and G20. They got the same answer and joined the write scope of the Plan, 1.0.2, after the approval; neither holds a rule of its own.
- Document Lifecycle and the incident index get a new major version: an incident must be closed before it moves, a recurrence after that is a new one, SRE Ops makes the decision about a postmortem, and the last Task of a package has a new duty. SDLC Gates only follows what SDLC already said.
- SDLC names the incident owner as the actor of every step of an incident. That is SRE Ops for the files of this folder, so the two do not differ.
- Known remainder: the catalog of Stage 99 still lists the forms of Stage 02 among those that can receive a promotion. It describes a binding of the Registry, which this package does not change.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU2 | review | The first version, uncommitted | independent read-only reviewer | review | n/a | FAIL | [finding: missed-consumer] the postmortem form and the Skill for risks, [finding: rule-conflict] Stage 02 in the promotion rule and a superseded postmortem, [finding: rule-not-followed] versions too low | true | none |
| EVD-0002 | AC-0001 | WU2 | review | The corrected version, uncommitted | the same reviewer | review | n/a | FAIL | [finding: lost-duty] nobody looked again when the reason to keep a package ends later | true | none |
| EVD-0003 | AC-0001 | WU2 | review | The same version, read before the correction was saved | the same reviewer | review | n/a | FAIL | the same finding, no new one | true | none |
| EVD-0004 | AC-0001 | WU2 | review | The version with that duty, uncommitted | the same reviewer | review | n/a | PASS | no open finding | true | EVD-0001, EVD-0002, EVD-0003 |

### Resolution Links

EVD-0004 confirms the corrections of the three earlier reviews.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0004 | The review and the last work unit follow | none | Governance Architect | SPEC-0007-TSK-0003 |

### Remaining Conditions

The hosted checks.

## Handoff

### Promotion Receipt

This Task promotes nothing. The corrected documents are the owners.

### Next Owner

Docs Governance goes on with SPEC-0007-TSK-0003.
