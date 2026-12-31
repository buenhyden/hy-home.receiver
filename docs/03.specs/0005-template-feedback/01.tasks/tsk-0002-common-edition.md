---
title: "Common Edition of the Skill"
version: "1.0.0"
type: "sdlc/task"
status: "completed"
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

Final candidate: `6ad56fe1b6a043828a67ae9ea1d917aa1732171f`, the verified head of pull request 35.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | Replaced Skill, changed path in hooks and policy | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Review risk | high: a procedure that writes outside this repository | [Independent Review](../../../00.workspace/04.quality/0004-independent-review.md) |
| Plan authority and execution scope | Approved Spec and Plan 1.1.0 | Lifecycle Authorizations below |

#### Lifecycle Authorizations

On 2026-12-31 the owner was asked, in Korean, whether to make a pull request that changes the Skill `template-feedback` of this repository to the common edition 1.0.0, and to merge it into `main` once review and checks pass. The answer was "승인" (approved).

The owner was then shown, in Korean, what the common edition does differently, and asked whether to approve SPEC-0005 1.1.0 with its Plan and to merge the pull request into `main` once review and checks pass. The answer on 2026-12-31 was "승인" (approved).

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0005 1.1.0 | `docs/03.specs/0005-template-feedback/spec.md` | "승인" | Repository owner | EVD-0007 |
| SPEC-0005-PLAN-0001 1.1.0 | `docs/03.specs/0005-template-feedback/plan.md` | "승인" | Repository owner | EVD-0007 |
| SPEC-0005-TSK-0002 | This document | "승인" | Repository owner | EVD-0002 |

#### Integration Authorization

The second approval above covers the merge of pull request 35 into `main`, only when an independent review and the hosted checks pass.

## Execution Log

### Work Performed

- 2026-12-31: The files of the common edition replaced ours. The notes of this project stayed, and the hooks, the policy and the notes about the providers name the new script.
- 2026-12-31: The state file got the empty field for the name of the template. The switch, the day and the commit are the same.
- 2026-12-31: One test of the common edition failed on Windows, because Windows does not start a shell script in the place of `git`. It answers every call of Git itself now and checks the limit of five seconds of each, on every system.

### Blockers and Decisions

The common edition does these things differently. The first approval did not name them, so the owner was asked about them before the merge and approved them. SPEC-0005 and the Plan say what holds now.

| Case | Until now | Common edition |
| --- | --- | --- |
| State file that cannot be read, or without the field `repository` | Named as such, and not overwritten | Taken for no answer yet: the user is asked again, the answer writes the file anew, and the list starts at the beginning of the project. No notice in the first seven days of a project or when Git is too slow |
| State file without the field `enabled` | Cannot be read | Counts as on |
| State file with another value than true or false there | Cannot be read | Counts as off |
| Clone without all its objects | Git fetched nothing | Git may fetch what is missing; the script still sends nothing |
| `on` in this project | Needs nothing more | Needs `--unnamed`, because no name is kept here |
| First `on` or `off` | Writes no day, so the first report is due at once | Writes the day and the commit of the start of the project |
| `on` or `off` in a clone with a cut history and no readable record | Writes no commit | Takes the first commit that is left for the start |
| `status` while off | Says only "off" | Lists the changes too, and fails in a clone with a cut history |
| Reported commit that is not in the history of `HEAD` | Said so, and listed from the start of the project | Lists what `HEAD` has beyond it, without a remark |
| Refused `on`, `off` or `record` | Ends with 1 | Ends with 2 |

- The notes of this project keep three safeguards that the common procedure does not state: a new list after the change to the newest `main`, a question to the user when it is unclear whether a text may leave, and no `record` after a failed search or registration. They also ask for the whole history before `on` or `off`.
- This Task closes after its merge and in the pull request of SPEC-0005-TSK-0003, and not in its own as Document Lifecycle R45 asks, because the owner was asked for the acceptance only then.
- The Skill names version 1.0.0, as in the first one here, because that is the number of the common edition.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU2 | automated | The common edition 1.0.0 without a change, on Windows | Python 3.14 | `python -B -m unittest test_template_feedback.TemplateFeedbackTests.test_a_git_that_hangs_holds_no_session` | 1 | FAIL | one of 21 tests; the others passed | true | none |
| EVD-0002 | AC-0001 | WU2 | automated | This change, uncommitted, on Windows | Python 3.14 | `python -B -m unittest` with the name of each of the 21 tests | 0 | PASS | 21 tests, six at a time | true | EVD-0001 |
| EVD-0003 | AC-0001 | WU2 | automated | This change, uncommitted | Python 3.14 | `python -B -m unittest discover -s tests -p test_session_start.py` | 0 | PASS | three tests | true | none |
| EVD-0004 | AC-0004 | WU2 | automated | The generated files of both providers | PyYAML 6.0.3 | `uvx --with pyyaml==6.0.3 python scripts/harness/render-provider-projections.py --check` | 0 | PASS | current | true | none |
| EVD-0005 | AC-0001, AC-0004 | WU2 | review | The first version of this change | independent read-only reviewer | review | n/a | FAIL | differences that nobody had named, and three safeguards lost from the procedure | true | none |
| EVD-0006 | AC-0001 | WU2 | automated | The corrected version, uncommitted, on Windows | Python 3.14 | `python -B -m unittest` with the name of each of the 21 tests | 0 | PASS | 21 tests; the changed one fails when the limit of a call is taken away | true | none |
| EVD-0007 | AC-0001, AC-0004 | WU2 | review | The corrected version | independent read-only reviewer | review | n/a | PASS | small notes, taken over here | true | EVD-0005 |
| EVD-0008 | AC-0001, AC-0004 | WU2 | review | The corrected records of pull request 35 at `6ad56fe1b6a043828a67ae9ea1d917aa1732171f` | independent read-only reviewer | review | n/a | PASS | none | true | none |
| EVD-0009 | AC-0001, AC-0004 | WU2 | automated | Pull request 35 at `6ad56fe1b6a043828a67ae9ea1d917aa1732171f` | `project-ci.yml` | `gh run view 52908058346 --exit-status` | 0 | PASS | hosted checks on Windows | true | none |

### Resolution Links

EVD-0002 resolves the failure of the unchanged edition on Windows, and EVD-0007 the findings of the first review.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0003, EVD-0006, EVD-0007, EVD-0009 | The owner answered "승인" on 2026-12-31 to the acceptance of this Task | Repository owner | Ops Manager | none |
| AC-0004 | accept | accepted | EVD-0004, EVD-0007, EVD-0009 | The same | Repository owner | Ops Manager | none |

SPEC-0005-TSK-0001 accepted both for version 1.0.0 of the Spec. This Task decides them again for 1.1.0, which changed the behavior.

### Remaining Conditions

None.

## Handoff

### Promotion Receipt

This Task promotes nothing new. The Skill stays the owner that SPEC-0005-TSK-0001 named.

### Next Owner

The Ops Manager makes the next report.
