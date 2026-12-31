---
title: "Common Edition 1.0.3"
version: "0.1.0"
type: "sdlc/task"
status: "in-progress"
initial_authorization: "SPEC-0005-TSK-0003"
owner: "Ops Manager"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0005-TSK-0003"
parent_ids: ["SPEC-0005-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "draft"
---
# Common Edition 1.0.3

## Scope

### Objective and Parent

WU3 of the [Plan](../plan.md): the Skill `template-feedback` becomes the edition 1.0.3 that all repositories share. The switch and the day of the last report stay.

#### Related Documents

- [Spec](../spec.md)
- [SPEC-0005-TSK-0002](tsk-0002-common-edition.md)
- [Notes of this project](../../../../.agents/skills/template-feedback/references/project.md)

### Inputs and Authority

#### Ownership

The Ops Manager owns the Skill.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | Changed script and procedure | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Review risk | high: a procedure that writes outside this repository | [Independent Review](../../../00.workspace/04.quality/0004-independent-review.md) |
| Plan authority and execution scope | Approved change to the edition 1.0.3; Spec and Plan 1.2.0 say what it changes | Lifecycle Authorizations below |

#### Lifecycle Authorizations

On 2026-12-31 the owner was asked, in Korean, whether to approve a pull request that changes the Skill `template-feedback` to the common edition 1.0.3 and its merge into `main` once review and checks pass, and the acceptance of SPEC-0005-TSK-0002. The answer was "승인" (approved).

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0005 1.2.0 | `docs/03.specs/0005-template-feedback/spec.md` | "승인", for the behavior of the edition 1.0.3 | Repository owner | This section |
| SPEC-0005-PLAN-0001 1.2.0 | `docs/03.specs/0005-template-feedback/plan.md` | "승인", for the pull request of the edition 1.0.3 | Repository owner | This section |
| SPEC-0005-TSK-0003 | This document | "승인" | Repository owner | This section |

#### Integration Authorization

The approval above covers the merge of the pull request of this Task into `main`, only when an independent review and the hosted checks pass.

## Execution Log

### Work Performed

- 2026-12-31: The Skill, its script and its tests are those of the common edition, without a change. The state file is untouched: it holds the switch, so it still counts as on.
- 2026-12-31: The notes of this project gave up what the common edition says now: the new list on the newest `main`, the question about an unclear text, no `record` after a failure, the warning about a cut history, and the test that was different on Windows. They keep one sentence that the common edition does not state: a switch that is off on the newest `main` stops the report.

### Blockers and Decisions

| Case | 1.0.0 | 1.0.3 |
| --- | --- | --- |
| State file without a name of the template and without the field `enabled` | Counts as on | Counts as off |
| `on` or `off` in a clone with a cut history, and no readable record | Takes the first commit that is left for the start | Refuses and says why |
| `on` or `off` in a clone without old files, and no readable record | Git may fetch them | Refuses and says why |
| `status` in a clone without old files | Git may fetch them | Refuses and says why; Git fetches nothing |
| `.project-template.json` that nests too deep | The script ends with an error that names no reason | Names no kind of project, as any other broken file |
| State file written on Windows | Lines end with CRLF | Lines end with LF |

- Git honours the ban on fetching since version 2.45. An older one could still fetch in `notice`, within the limit of five seconds, and only in a clone without old files and without a record.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU3 | automated | The tests of 1.0.3 with the script of 1.0.0, on Windows | Python 3.14 | `python -B -m unittest` with the name of each of the 23 tests | 1 | FAIL | three of 23 tests: a nested `.project-template.json`, a cut clone, a record without a decision | true | none |
| EVD-0002 | AC-0001 | WU3 | automated | This change, uncommitted, on Windows | Python 3.14 | `python -B -m unittest` with the name of each of the 23 tests | 0 | PASS | 23 tests, six at a time | true | EVD-0001 |
| EVD-0003 | AC-0001, AC-0004 | WU3 | review | The first version of this change, uncommitted | independent read-only reviewer | review | n/a | FAIL | [finding: false-record] two untrue statements in this Task; [finding: lost-safeguard] one stop lost from the notes; [finding: weak-test] the ban on fetching has no test; the script has no defect that blocks | true | none |
| EVD-0004 | AC-0001, AC-0004 | WU3 | review | The corrected change, uncommitted | the same reviewer | review | n/a | PASS | all three required corrections confirmed | true | EVD-0003 |

### Resolution Links

EVD-0002 resolves what the new tests showed in the script of 1.0.0, and EVD-0004 the findings of the first review. The weak test belongs to the common edition and was reported there.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0002, EVD-0004 | Waits for the owner | none | Ops Manager | none |
| AC-0004 | undecided | pending | EVD-0004 | Waits for the owner | none | Ops Manager | none |

### Remaining Conditions

The hosted checks and the acceptance of the owner.

## Handoff

### Promotion Receipt

This Task promotes nothing new. The Skill stays the owner that SPEC-0005-TSK-0001 named.

### Next Owner

The Ops Manager makes the next report.
