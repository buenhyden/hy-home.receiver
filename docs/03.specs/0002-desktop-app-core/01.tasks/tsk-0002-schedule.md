---
title: "Schedule"
version: "1.0.0"
type: "sdlc/task"
status: "completed"
initial_authorization: "SPEC-0002-TSK-0001"
owner: "Backend Engineer"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0002-TSK-0002"
parent_ids: ["SPEC-0002-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
lifecycle: "draft"
---
# Schedule

## Scope

### Objective and Parent

WU2 of the [Plan](../plan.md): the app calls the module by the schedule, with the settings of that moment. It decides AC-0003, AC-0005 and AC-0006, and proves AC-0008 up to the note.

#### Related Documents

- [Spec](../spec.md)
- [Settings and Tokens](tsk-0001-settings-and-tokens.md)

### Inputs and Authority

#### Ownership

The Backend Engineer owns the code.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | Behavior; high Review risk, because it decides when the app reads the queue | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Plan authority and execution scope | Approved Spec and Plan | SPEC-0002-TSK-0001 |
| Settings and tokens | The functions of WU1 | SPEC-0002-TSK-0001 |

#### Integration Authorization

The standing instruction in SPEC-0002-TSK-0001 covers the commits, the push, the pull request and the merge once checks and review pass.

## Execution Log

### Work Performed

- 2026-12-30: `schedule.rs` decides when a run starts, and `receiver.rs` calls the module. The tests came first and failed against empty functions.
- 2026-12-30: The code was broken in 13 places, one at a time. The tests noticed 11. A test for each of the other two followed: the app rests until something changes, and one request of a person starts one run.
- 2026-12-30: `Counts` and `Summary` of the module can be copied now, so that the app can show the last run. This is the only change outside `src-tauri/`.
- 2026-12-30: The tests failed in 7 of 40 repeats, because stored tokens were missing. SPEC-0002-TSK-0001 records the cause and the correction of the store. The tests here give the tokens to the app and use no store. 60 repeats passed.
- 2026-12-30: The independent review missed a test that the waiting app starts the next run by itself. The wait takes the time as an argument now, and a test shows it.
- 2026-12-30: A stored token is read again before another change of the app gets its turn, as the review of WU1 proposed.
- 2026-12-30: The next review passed. Pull request 15 merged into `main` as `ccca00b` after the review and the checks.

### Blockers and Decisions

- The schedule counts with `Instant`. It does not follow the clock of the PC, and on Windows it counts the sleep. A wait does not count the sleep, so the app looks at most every 30 seconds.
- While a run is not possible, the app looks at the settings every 30 seconds, because a missing folder can come back. While it is ready, it reads settings and tokens only for a run, a change or a request.
- A fault inside the module ends that run with the code `UNEXPECTED`. The code also stands for settings that stop being valid between the look and the run.
- The names of the environment variables of the earlier receiver are not in this repository. AC-0003 is shown by a run with proxy variables and by a test that no code of the app or the module reads the environment.
- WU3 must finish `SettingsStore::open` before a window or a command can save.
- No test puts the PC to sleep, and none waits the 30 seconds after which the app looks again while a run is not possible.
- Only one thread may call `work`, and WU3 starts it once. The lock of the module in the Vault is a second barrier. No build profile may set `panic = "abort"`, or a fault would end the app.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0003, AC-0005, AC-0006, AC-0008 | WU2 | automated | The tests with empty functions | cargo 1.100.1 | `cargo test -p hy_home_receiver --test schedule --test receive` | 101 | FAIL | `src-tauri/tests/`, 12 of 13 | true | none |
| EVD-0002 | AC-0003, AC-0005, AC-0006, AC-0008 | WU2 | automated | This change | cargo 1.100.1 | `cargo test --locked` | 0 | PASS | `src-tauri/tests/` | true | EVD-0001 |
| EVD-0003 | AC-0006 | WU2 | review | The first version of the code | independent read-only code reviewer | review | n/a | FAIL | one missing test | true | none |
| EVD-0004 | AC-0003, AC-0005, AC-0006, AC-0008 | WU2 | automated | This change | cargo 1.100.1 | `cargo test --locked` | 0 | PASS | `src-tauri/tests/` | true | none |
| EVD-0005 | AC-0003, AC-0005, AC-0006, AC-0008 | WU2 | review | The corrected code of pull request 15 | independent read-only code reviewer | review | n/a | PASS | no blocking finding | true | EVD-0003 |
| EVD-0006 | AC-0003, AC-0005, AC-0006, AC-0008 | WU2 | automated | Pull request 15 at `d5d2d11` | GitHub Actions, windows-latest | `python scripts/project/checks.py run --stage pr` and the script tests | 0 | PASS | Checks (windows) of pull request 15 | true | none |

### Resolution Links

EVD-0002 resolves the failure that the tests showed before the code existed. EVD-0005 confirms the correction that EVD-0003 asked for.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0003 | accept | accepted | EVD-0004, EVD-0005, EVD-0006 | A proxy in the environment changes nothing, and no code reads the environment | QA Inspector | Backend Engineer | none |
| AC-0005 | accept | accepted | EVD-0004, EVD-0005, EVD-0006 | A new app asks for nothing, and each switch stops its own requests | QA Inspector | Backend Engineer | none |
| AC-0006 | accept | accepted | EVD-0004, EVD-0005, EVD-0006 | The runs follow the 15 minutes, never overlap and go on after a fault | QA Inspector | Backend Engineer | none |
| AC-0008 | undecided | pending | EVD-0004, EVD-0005, EVD-0006 | The note is proven; the counts on the screen belong to WU4 | none | Backend Engineer | SPEC-0002-TSK-0004 |

### Remaining Conditions

None here. SPEC-0002-TSK-0004 decides AC-0008.

## Handoff

### Promotion Receipt

This Task promotes nothing.

### Next Owner

The Backend Engineer goes on with WU3, the tray, the window and the commands.
