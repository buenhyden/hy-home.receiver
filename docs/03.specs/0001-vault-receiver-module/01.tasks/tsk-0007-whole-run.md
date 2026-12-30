---
title: "Whole Run"
version: "1.0.0"
type: "sdlc/task"
status: "completed"
initial_authorization: "SPEC-0001-TSK-0001"
owner: "Backend Engineer"
updated: "2026-12-30"
layer: "specs"
artifact_id: "SPEC-0001-TSK-0007"
parent_ids: ["SPEC-0001-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
lifecycle: "draft"
---
# Whole Run

## Scope

### Objective and Parent

WU7 of the [Plan](../plan.md): one run from the settings to the signals. It proves AC-0009, AC-0011 and AC-0012, and what the earlier work units left of AC-0004, AC-0005, AC-0006, AC-0008 and AC-0010.

#### Related Documents

- [Spec](../spec.md)
- [Contract document](../02.contracts/data-model.md)
- [First Task](tsk-0001-module-and-item-ids.md)

### Inputs and Authority

#### Ownership

The Backend Engineer owns this Task. The Product Manager and the System Architect own the lines about the implementation in the requirement and the architecture.

Final candidate: `eade7122f92978e38bbebaccfd0bd0df52f0e885`, the verified head of pull request 12. The changes after `4bab90c`, the reviewed commit, are the test that the review proposed, two blank lines and records.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | Behavior; high Review risk | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Plan authority and execution scope | Approved Spec and Plan | [First Task](tsk-0001-module-and-item-ids.md), Lifecycle Authorizations and Integration Authorization, which cover the seven work units |
| Earlier receiver | Its run and its settings check, read only | The operator's private checkout on this PC |

## Execution Log

### Work Performed

- 2026-12-30: `check_config` and `run`. The tests came first and failed against empty functions.
- 2026-12-30: The tests use a Gateway and a collector on this PC, a temporary Vault and synthetic reports. No real queue, token, Vault or signal was used.
- 2026-12-30: The code was broken in 17 places, one at a time. The tests noticed 16. The last one was a change of letter case that did nothing, because the real path has the case of the disk already; it is removed.
- 2026-12-30: The requirement and the architecture say what is implemented.
- 2026-12-30: The independent review of `a4b5a71`, which a rebase turned into `0a79d28`, asked for changes, and an automatic security check for a limit in memory. The settings now refuse the names that Windows keeps for devices and a drive of the network. The tests now reach every marked item and cover a failing backup signal, both signals in one run, and a waiting backup signal without an address.
- 2026-12-30: A first answer to the security check, a limit of 64 MiB, could keep a repeated run waiting for ever without a sign, as the second review found. Now no repeated run waits in memory: the list is read a second time for them.

### Blockers and Decisions

- `check_config` returns every setting that breaks its rule, with its name and code and without its value. `run` takes only settings that passed.
- The rule for a bundle is stricter than the contract document 1.0.1 said, because the folder name becomes a part of a path. Version 1.0.2 states it.
- The volume is the drive of the real path. That is enough, because the settings refuse links, and a volume in a folder is one.
- A file that a stopped run left and that cannot be deleted now waits for the next run. The earlier receiver ended the run.
- A line of the log that ends early has all counts, also when they are zero.
- The code reads no environment variable at all, and a test holds that. So the variables of the earlier receiver need no test of their own.
- The app has to call `check_config` before each run, because folders can change. It must keep `ureq` and `ureq_proto` out of any log at the levels DEBUG and TRACE, because they write the host there, and at TRACE the token. SPEC-0002 has to say both.
- The list is read twice only when it holds a repeated run. Spec 1.3.3 says so, and names the places of the evidence for AC-0004 and AC-0008. The operator approved both documents on 2026-12-30 with "승인", in answer to the question that named Spec 1.3.2 and 1.3.3, the contract document 1.0.2 and the merge of pull request 10.
- When both runs of a round arrive between the two readings, the repeated one counts as `FIRST_RUN_MISSING` once, and the next run takes both.
- A signal token of a wrong form refuses the settings, so nothing is received. The earlier receiver read that token only to send, and received anyway.
- No test covers a drive of the network, a short name and a replaced drive letter, because they would change the PC.
- The test for the other volume checks nothing on a PC with one drive.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0004, AC-0005, AC-0006, AC-0008, AC-0009, AC-0010, AC-0011, AC-0012 | WU7 | automated | The tests with empty functions | cargo 1.100.1 | `cargo test -p vault-receiver --test config --test run` | 101 | FAIL | `modules/vault-receiver/tests/`, 22 of 22 | true | none |
| EVD-0002 | AC-0004, AC-0005, AC-0006, AC-0008, AC-0009, AC-0010, AC-0011, AC-0012 | WU7 | automated | This change | cargo 1.100.1 | `cargo test -p vault-receiver` | 0 | PASS | `modules/vault-receiver/tests/` | true | EVD-0001 |
| EVD-0003 | AC-0008, AC-0009, AC-0012 | WU7 | review | `a4b5a71` | independent read-only code reviewer | review | n/a | FAIL | four findings to correct | true | none |
| EVD-0004 | AC-0012 | WU7 | automated | The added tests on the code of `0a79d28`, with a limit that did nothing | cargo 1.100.1 | `cargo test -p vault-receiver --test config --test run` | 101 | FAIL | 2 of 24, for the names of devices and the limit that is gone now | true | none |
| EVD-0005 | AC-0004, AC-0005, AC-0006, AC-0008, AC-0009, AC-0010, AC-0011, AC-0012 | WU7 | automated | This change | cargo 1.100.1 | `cargo test -p vault-receiver` | 0 | PASS | `modules/vault-receiver/tests/` | true | EVD-0004 |
| EVD-0006 | AC-0004, AC-0008, AC-0009, AC-0012 | WU7 | review | `b671e6c` | independent read-only code reviewer | review | n/a | FAIL | the four findings are corrected; the limit could starve a report | true | EVD-0003 |
| EVD-0007 | AC-0004 | WU7 | automated | The test for two readings on the code that read once | cargo 1.100.1 | `cargo test -p vault-receiver --test run` | 101 | FAIL | `a_repeated_run_waits_for_the_first_one` | true | none |
| EVD-0008 | AC-0004, AC-0005, AC-0006, AC-0008, AC-0009, AC-0010, AC-0011, AC-0012 | WU7 | automated | This change | cargo 1.100.1 | `cargo test -p vault-receiver` | 0 | PASS | `modules/vault-receiver/tests/` | true | EVD-0007 |
| EVD-0009 | AC-0004, AC-0005, AC-0006, AC-0008, AC-0009, AC-0010, AC-0011, AC-0012 | WU7 | review | `4bab90c` | independent read-only code reviewer | review | n/a | PASS | no blocking finding; a proposed test is added | true | EVD-0006 |
| EVD-0010 | AC-0004, AC-0005, AC-0006, AC-0008, AC-0009, AC-0010, AC-0011, AC-0012 | WU7 | automated | Pull request 12 at `eade712` | GitHub Actions, windows-latest | `python scripts/project/checks.py run --stage pr` and the scan tests | 0 | PASS | Checks (windows) of pull request 12 | true | none |

### Resolution Links

EVD-0002 resolves the failure that the tests showed before the code existed, EVD-0005 that of the added ones, and EVD-0008 that of the test for two readings. EVD-0006 resolves the findings of the first review, and EVD-0009 those of the second.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0004 | accept | accepted | EVD-0008, EVD-0009, EVD-0010 | Every such report stays with its code, and the next one is taken | QA Inspector | Backend Engineer | none |
| AC-0005 | accept | accepted | EVD-0008, EVD-0009, EVD-0010 | A removed note or block is acknowledged and not made again, and a repeated run waits | QA Inspector | Backend Engineer | none |
| AC-0006 | accept | accepted | EVD-0008, EVD-0009, EVD-0010 | After a stop behind each step the next run ends with one note and the acknowledgement | QA Inspector | Backend Engineer | none |
| AC-0008 | accept | accepted | EVD-0008, EVD-0009, EVD-0010 and SPEC-0001-TSK-0006 | With SPEC-0001-TSK-0006, names, values, deletion and the behavior of a run are proven | QA Inspector | Backend Engineer | none |
| AC-0009 | accept | accepted | EVD-0008, EVD-0009, EVD-0010 | No marked item appears in the log, the result or an error, and old logs go | QA Inspector | Backend Engineer | none |
| AC-0010 | accept | accepted | EVD-0008, EVD-0009, EVD-0010 | No environment variable is read, and the module depends on neither Tauri nor another module | QA Inspector | Backend Engineer | none |
| AC-0011 | accept | accepted | EVD-0008, EVD-0009, EVD-0010 | Such a report is acknowledged only after its text can be read | QA Inspector | Backend Engineer | none |
| AC-0012 | accept | accepted | EVD-0008, EVD-0009, EVD-0010 | Every rule gives the name and the code of the setting | QA Inspector | Backend Engineer | none |

### Remaining Conditions

None. The owner accepted beforehand on the conditions that the [first Task](tsk-0001-module-and-item-ids.md) records under Integration Authorization, and both are met.

## Handoff

### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PRM-0001 | The border of the module and its two public functions | `docs/02.architecture/01.descriptions/0001-desktop-receiver.md` | Adoption Boundaries | `eade7122f92978e38bbebaccfd0bd0df52f0e885` | yes | PASS | System Architect | none |

### Next Owner

The Backend Engineer goes on with SPEC-0002, the core of the app, once the operator has approved it.
