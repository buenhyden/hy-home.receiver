---
title: "Skill and Notice"
version: "1.0.0"
type: "sdlc/task"
status: "completed"
owner: "Ops Manager"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0005-TSK-0001"
parent_ids: ["SPEC-0005-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "draft"
---
# Skill and Notice

## Scope

### Objective and Parent

WU1 of the [Plan](../plan.md): the session start says when a report is due, and the Skill `template-feedback` does it.

#### Related Documents

- [Spec](../spec.md)
- [Template Feedback](../../../../.agents/skills/template-feedback/SKILL.md)

### Inputs and Authority

#### Ownership

The Ops Manager owns the Skill and the maintenance policy, the Platform Engineer the hook and the checks, the Governance Architect the notes about the providers and the list of Skills, and Docs Governance the Registry.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | New Skill, changed hook and policy | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Review risk | high: a procedure that writes outside this repository | [Independent Review](../../../00.workspace/04.quality/0004-independent-review.md) |
| Plan authority and execution scope | Approved Spec and Plan | Lifecycle Authorizations below |

#### Lifecycle Authorizations

On 2026-12-31 the owner was asked, in Korean, whether to turn pull request 29 into the Skill `template-feedback` with its scripts, tests, form, example and project notes in its own folder, a switch, a state file without the name of the template, and a session start that calls the script directly, and to start switched on, so that improvements are registered every week as issues of the template when there are any. The answer was "승인" (approved).

The owner was then asked, in Korean, whether to approve SPEC-0005 with its Plan and the changed maintenance policy, and, once the checks pass, to record the acceptance of pull request 29 and merge it into `main`. The answer on 2026-12-31 was "승인" (approved).

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0005 | `docs/03.specs/0005-template-feedback/spec.md` | "승인" | Repository owner | EVD-0010 |
| SPEC-0005-PLAN-0001 | `docs/03.specs/0005-template-feedback/plan.md` | "승인" | Repository owner | EVD-0010 |
| SPEC-0005-TSK-0001 | This document | "승인" | Repository owner | EVD-0010 |

#### Integration Authorization

The approval above covers the merge of pull request 29 into `main`, only when an independent review and the hosted checks pass.

Final candidate: `c5223d3ff1e0a020fd17e8742f6a4c09d0a94dbe`, the verified head of pull request 29.

## Execution Log

### Work Performed

- 2026-12-31: The first version put a script into `scripts/harness/` and a command into `scripts/ws.sh`. After the decision about the Skill both left again, and the files moved into the folder of the Skill.
- 2026-12-31: The tests were written first; seven of nine failed with the earlier script. The other two describe behavior that it had already.
- 2026-12-31: The session start of Claude Code stopped on Windows before its last lines, because Git and the shell write the same folder in two ways. It compares the real folders now.
- 2026-12-31: Run in the environment of a Git hook, one of three tests of the session start and all eleven tests of the secret scan failed, because they inherited the repository of the hook. The test files drop the variables of Git when they start.
- 2026-12-31: The review found that the procedure lost an answer and could lose changes. The Skill starts from the newest `main`, records the commit that it listed, and merges the switch too. A state file that cannot be read is named as such, and three tests were added.
- 2026-12-31: The switch was set to on, as the owner decided.

### Blockers and Decisions

- `on` does not repair a state file that cannot be read, because the last report would be lost without a word.
- The hosted checks run the tests of the Skill in a step of their own, because a second command in one step would hide a failure of the first.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | automated | The new tests with the earlier script | Python 3.14 | `python -m unittest discover -s .agents/skills/template-feedback/scripts` | 1 | FAIL | seven of nine tests | true | none |
| EVD-0002 | AC-0001 | WU1 | automated | This change | Python 3.14 | `python -m unittest discover -s .agents/skills/template-feedback/scripts` | 0 | PASS | twelve tests | true | EVD-0001 |
| EVD-0003 | AC-0003 | WU1 | automated | `tests/test_session_start.py` before the correction, with `GIT_DIR` of a decoy repository | Python 3.14 | `python -B -m unittest discover -s tests -p test_session_start.py` | 1 | FAIL | one of three tests | true | none |
| EVD-0004 | AC-0003 | WU1 | automated | `tests/test_secret_scan.py` before the correction, with `GIT_DIR` of a decoy repository | Python 3.14 | `python -B -m unittest discover -s tests -p test_secret_scan.py` | 1 | FAIL | eleven of eleven tests | true | none |
| EVD-0005 | AC-0002, AC-0003 | WU1 | automated | `tests/test_session_start.py` of this change, with `GIT_DIR` of a decoy repository | Python 3.14 | `python -B -m unittest discover -s tests -p test_session_start.py` | 0 | PASS | three tests; the decoy did not change | true | EVD-0003 |
| EVD-0006 | AC-0003 | WU1 | automated | `tests/test_secret_scan.py` of this change, with `GIT_DIR` of a decoy repository | Python 3.14 | `python -B -m unittest discover -s tests -p test_secret_scan.py` | 0 | PASS | eleven tests; the decoy did not change | true | EVD-0004 |
| EVD-0007 | AC-0003 | WU1 | automated | The tests of the Skill, with `GIT_DIR` of a decoy repository | Python 3.14 | `python -m unittest discover -s .agents/skills/template-feedback/scripts` | 0 | PASS | the decoy did not change | true | none |
| EVD-0008 | AC-0004 | WU1 | automated | The generated files of both providers | PyYAML 6.0.3 | `uvx --with pyyaml==6.0.3 python scripts/harness/render-provider-projections.py --check` | 0 | PASS | current | true | none |
| EVD-0009 | AC-0001, AC-0002, AC-0003, AC-0004 | WU1 | review | The first version of this change | independent read-only reviewer | review | n/a | FAIL | the switch was not brought to `main`, and changes between the list and the record were lost | true | none |
| EVD-0010 | AC-0001, AC-0002, AC-0003, AC-0004 | WU1 | review | `c5223d3` | independent read-only reviewer | review | n/a | PASS | nothing blocking | true | EVD-0009 |
| EVD-0011 | AC-0001, AC-0002 | WU1 | automated | Pull request 29 at `c5223d3` | GitHub Actions, windows-latest | `python scripts/project/checks.py run --stage pr --installed`, the script tests and the Skill tests | 0 | PASS | run 52900363342, Checks (windows) | true | none |

### Resolution Links

EVD-0002 resolves the failure of the tests before the change, and EVD-0005 and EVD-0006 the failures in the environment of a hook. EVD-0010, the review of the corrected version, resolves EVD-0009.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0002, EVD-0010, EVD-0011 | The owner answered "승인" on 2026-12-31 to the acceptance once the checks pass; review and checks have passed | Repository owner | Ops Manager | none |
| AC-0002 | accept | accepted | EVD-0005, EVD-0010, EVD-0011 | The owner answered "승인" on 2026-12-31 to the acceptance once the checks pass; review and checks have passed | Repository owner | Ops Manager | none |
| AC-0003 | accept | accepted | EVD-0005, EVD-0006, EVD-0007, EVD-0010 | The owner answered "승인" on 2026-12-31 to the acceptance once the checks pass; review and checks have passed | Repository owner | Ops Manager | none |
| AC-0004 | accept | accepted | EVD-0008, EVD-0010 | The owner answered "승인" on 2026-12-31 to the acceptance once the checks pass; review and checks have passed | Repository owner | Ops Manager | none |

### Remaining Conditions

None. The completed package stays in Stage 03, because nobody has authorized its removal.

## Handoff

### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PRM-0001 | The switch, the procedure and what never leaves the project | `.agents/skills/template-feedback/SKILL.md` | The whole document | `c5223d3ff1e0a020fd17e8742f6a4c09d0a94dbe` | yes | PASS | Ops Manager | none |

### Next Owner

The Ops Manager makes the first report after the merge.
