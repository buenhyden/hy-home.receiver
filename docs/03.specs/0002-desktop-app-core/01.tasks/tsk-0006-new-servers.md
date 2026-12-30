---
title: "Question Before a New Server"
version: "0.1.0"
type: "sdlc/task"
status: "in-progress"
initial_authorization: "SPEC-0002-TSK-0006"
owner: "Backend Engineer"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0002-TSK-0006"
parent_ids: ["SPEC-0002-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
lifecycle: "draft"
---
# Question Before a New Server

## Scope

### Objective and Parent

WU6 of the [Plan](../plan.md): before a token can go to another server, the app asks in a dialog of Windows. It proves AC-0012.

#### Related Documents

- [Spec](../spec.md)
- [Tray, Window and Commands](tsk-0003-tray-window-commands.md)

### Inputs and Authority

#### Ownership

The Backend Engineer owns the code.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | Behavior; high Review risk, because it decides where tokens go | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Plan authority and execution scope | The operator was asked: "Gateway나 신호 주소가 다른 서버로 바뀔 때 Windows 확인 창에서 승인해야 저장되도록 SPEC-0002의 Spec과 Plan을 고치고, 별도 PR로 구현해 리뷰와 검사를 통과하면 `main`에 병합할까요?" The answer was "승인." | The operator, 2026-12-31 |
| Commands and settings | The functions of WU1 and WU3 | SPEC-0002-TSK-0001, SPEC-0002-TSK-0003 |

#### Integration Authorization

The same answer covers the change of the Spec and the Plan, the pull request and the merge once checks and review pass.

## Execution Log

### Work Performed

- 2026-12-31: Spec 1.1.0 and Plan 1.1.0 state the rule, AC-0012 and this work unit.
- 2026-12-31: `screen::save` compares the servers of the two addresses with the saved ones and asks before it saves. The module gives the server of an address as `config::server`, with the rule that `check_config` uses, so an address without a question cannot be used either. The tests failed before the rule.
- 2026-12-31: The development app was tried with a debugging port that only this try had. The code of the window saved a new address. A no kept the settings, a yes saved them, and another path on the same server needed no question. The settings and folders of the try were deleted.

### Blockers and Decisions

- The first version used the message dialog of the approved plugin. In the try a save was accepted although the script had pressed nothing. That dialog has its yes as the default button and no way to change it, so a key that is meant for another window can accept. `MessageBoxW` of `windows-sys`, which the app uses already, has cancel as the default now.
- The first address is asked too, because the tokens may be there before it. Settings that cannot be read count as no accepted server.
- `ADDRESS_REFUSED` is the code for the screen. WU5 shows it as a choice of the person and not as a fault.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0012 | WU6 | automated | The command with the dialog, without the rule | cargo 1.100.1 | `cargo test --test borders` | 101 | FAIL | `src-tauri/tests/borders.rs` | true | none |
| EVD-0002 | AC-0012 | WU6 | automated | This change | cargo 1.100.1 | `cargo test --locked` | 0 | PASS | `src-tauri/tests/` | true | EVD-0001 |
| EVD-0003 | AC-0012 | WU6 | manual-review | The development app, tried by the Backend Engineer | Windows 11, WebView2 | the app with a script that presses the buttons | n/a | PASS | Work Performed | true | none |

### Resolution Links

EVD-0002 resolves the three tests that failed without the rule.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0012 | undecided | pending | EVD-0002, EVD-0003 | Waits for the review | none | Backend Engineer | none |

### Remaining Conditions

The independent review and the hosted checks.

## Handoff

### Promotion Receipt

This Task promotes nothing.

### Next Owner

The Frontend Engineer goes on with WU4, the state screen. The operator has let this repository read the design system packages.
