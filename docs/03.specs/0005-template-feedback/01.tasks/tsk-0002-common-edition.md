---
title: "Common Edition of the Skill"
version: "0.1.0"
type: "sdlc/task"
status: "in-progress"
initial_authorization: "SPEC-0005-TSK-0002"
owner: "Ops Manager"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0005-TSK-0002"
parent_ids: ["SPEC-0005-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "draft"
---
# Common Edition of the Skill

## Scope

### Objective and Parent

WU2 of the [Plan](../plan.md): the Skill `template-feedback` becomes the edition 1.0.0 that all repositories share, and stays switched on with the day of its last report.

#### Related Documents

- [Spec](../spec.md)
- [SPEC-0005-TSK-0001](tsk-0001-skill-and-notice.md)
- [Notes of this project](../../../../.agents/skills/template-feedback/references/project.md)

### Inputs and Authority

#### Ownership

The Ops Manager owns the Skill and the maintenance policy, the Platform Engineer the hooks, and the Governance Architect the notes about the providers.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | Replaced Skill, changed path in hooks and policy | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Review risk | high: a procedure that writes outside this repository | [Independent Review](../../../00.workspace/04.quality/0004-independent-review.md) |

#### Lifecycle Authorizations

On 2026-12-31 the owner was asked, in Korean, whether to make a pull request that changes the Skill `template-feedback` of this repository to the common edition 1.0.0, and to merge it into `main` once review and checks pass. The answer was "승인" (approved).

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0005-TSK-0002 | This document | "승인" | Repository owner | EVD-0002 |

## Execution Log

### Work Performed

- 2026-12-31: The files of the common edition replaced ours. The notes of this project stayed, and the hooks, the policy and the notes about the providers name the new script.
- 2026-12-31: The state file got the empty field for the name of the template. The switch, the day and the commit are the same.
- 2026-12-31: One test of the common edition failed on Windows, because Windows does not start a shell script in the place of `git`. It gives Git no time now, which shows the same on every system.

### Blockers and Decisions

- The common edition takes a state file that it cannot read for one without an answer, asks the user again, and writes the file anew after the answer. SPEC-0005 promised the opposite, so its text and the Plan change here. The approval above did not name this, so the owner is asked about it before the merge.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU2 | automated | The common edition 1.0.0 without a change, on Windows | Python 3.14 | `python -B -m unittest test_template_feedback.TemplateFeedbackTests.test_a_git_that_hangs_holds_no_session` | 1 | FAIL | one of 21 tests; the others passed | true | none |
| EVD-0002 | AC-0001 | WU2 | automated | This change, uncommitted, on Windows | Python 3.14 | `python -B -m unittest` with the name of each of the 21 tests | 0 | PASS | 21 tests, six at a time | true | EVD-0001 |
| EVD-0003 | AC-0001 | WU2 | automated | This change, uncommitted | Python 3.14 | `python -B -m unittest discover -s tests -p test_session_start.py` | 0 | PASS | three tests | true | none |
| EVD-0004 | AC-0004 | WU2 | automated | The generated files of both providers | PyYAML 6.0.3 | `uvx --with pyyaml==6.0.3 python scripts/harness/render-provider-projections.py --check` | 0 | PASS | current | true | none |

### Resolution Links

EVD-0002 resolves the failure of the unchanged edition on Windows.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0002, EVD-0003 | Waits for the owner | none | Ops Manager | none |
| AC-0004 | undecided | pending | EVD-0004 | Waits for the owner | none | Ops Manager | none |

### Remaining Conditions

The independent review, the hosted checks, and the answer of the owner about the changed Spec.

## Handoff

### Promotion Receipt

This Task promotes nothing new. The Skill stays the owner that SPEC-0005-TSK-0001 named.

### Next Owner

The Ops Manager makes the next report.
