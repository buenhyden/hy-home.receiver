---
title: "Tray, Window and Commands"
version: "1.0.0"
type: "sdlc/task"
status: "completed"
initial_authorization: "SPEC-0002-TSK-0001"
owner: "Backend Engineer"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0002-TSK-0003"
parent_ids: ["SPEC-0002-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
lifecycle: "draft"
---
# Tray, Window and Commands

## Scope

### Objective and Parent

WU3 of the [Plan](../plan.md): the app lives in the tray, opens one window and answers the commands of the screen. A development app receives from a mock Gateway on this PC. It proves the answers of AC-0004, AC-0007 and the connection to Windows of AC-0011.

#### Related Documents

- [Spec](../spec.md)
- [Settings and Tokens](tsk-0001-settings-and-tokens.md)
- [Schedule](tsk-0002-schedule.md)

### Inputs and Authority

#### Ownership

The Backend Engineer owns the code.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | Behavior; high Review risk, because it decides what the window may do and learn | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Plan authority and execution scope | Approved Spec and Plan, with the three plugins and the tray feature | SPEC-0002-TSK-0001 |
| Settings, tokens and schedule | The functions of WU1 and WU2 | SPEC-0002-TSK-0001, SPEC-0002-TSK-0002 |

#### Integration Authorization

The standing instruction in SPEC-0002-TSK-0001 covers the commits, the push, the pull request and the merge once checks and review pass.

## Execution Log

### Work Performed

- 2026-12-31: `lib.rs` starts the app, `tray.rs` and `window.rs` hold the tray and the window, `commands/` the eight commands, and `domain/screen.rs` the answers without Tauri. The tests were written before this code, and first ran with it.
- 2026-12-31: The code was broken in nine places, one at a time: the question before a folder with records is left, the state of a switch, the code of a damaged file, the state of a token, two rules of the address, the list of permissions, the declared commands and the kind of token. The tests noticed all nine.
- 2026-12-31: `examples/gateway.rs` is a mock Gateway with one synthetic report. With `-- fill` it gives its settings and synthetic tokens to the development app. The mock server of the module can now answer without an end.
- 2026-12-31: The development app was tried with it on the PC of the owner. The report became a note. The app started without a window, a second start opened the window of the first and ended, the closed window left the app running, and it opened again. Nothing was registered for the sign-in. Without a window the app held 24 MB.
- 2026-12-31: The real window was asked from inside, over a debugging port that only this try had. The commands of the Spec answered. The commands of the plugins and other Tauri commands were refused, a move to another address and a new window did not happen, and no answer held a token.
- 2026-12-31: The settings, tokens and folders of these tries were deleted.
- 2026-12-31: The independent review passed at `bd956b8` with proposals; it read the same change as `1f6fa35`, before the branch moved onto the new `main`. A test now shows that the window asks the border and that the settings make no other window. A fault in the notice to the screen can no longer end the schedule or cost a run. The test for the first failed before; the second is shown by the code only. The screen gets its notice only when something changed, and no longer every 30 seconds while the app is not ready. `set_autostart` looks at Windows afterwards, because an entry that an administrator made for the whole PC stays.
- 2026-12-31: The development app was tried again after these changes, with the same results.
- 2026-12-31: An automated security review of the push named two points. A save looked for records in the earlier state folder also when that was a path of a network, and Windows would have signed in there. The save now uses the path rule of the module first, which became public as `on_a_drive`; the test failed before. So the app no longer asks when a person leaves a state folder that is not on a drive, also when the earlier receiver kept records there. The module never receives into such a folder. The second point, a changed window that saves another address and gets the stored tokens sent there, is the remaining risk that the Spec names.

### Blockers and Decisions

- Five new packages were younger than seven days: `zbus`, `zbus_macros`, `zvariant`, `zvariant_utils` and `async-trait`. The lock file holds the versions before them. Windows does not use them.
- A build for debugging is the development app, with `.dev` behind its identifier. A release build that somebody starts from the build folder is the real app and registers itself for the sign-in on its first run.
- `set_autostart` always asks Windows to remove the entry, also when the Task Manager has switched it off, so that off leaves nothing behind.
- When the settings or tokens change while the app waits, the screen gets its notice after the schedule has looked. The tooltip shows the state of the last look.
- The notice is not repeated, and it does not cover the start at sign-in. The screen of WU4 and WU5 listens first and reads the state after that, and again after each command and when the window gets the focus. WU5 must not replace what a person is typing when it reads the state again, and shows a fixed text for an error that is no known code.
- The tooltip waits for the main thread. The operator leaves the tray menu open once in WU5 and sees whether a run waits for it. WU5 also tries a link with another scheme and a download.
- The files of `permissions/autogenerated/` come from the build and are not tracked.
- The menu and the click of the tray, the dialogs and the start at sign-in were not tried by hand. The operator does this in WU5; the start at sign-in belongs to the Spec that installs the app.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0007 | WU3 | automated | The app with `core:default` of the scaffold in its list of permissions | cargo 1.100.1 | `cargo test --test borders` | 101 | FAIL | `src-tauri/tests/borders.rs` | true | none |
| EVD-0002 | AC-0004, AC-0007, AC-0011 | WU3 | automated | This change | cargo 1.100.1 | `cargo test --locked` | 0 | PASS | `src-tauri/tests/` | true | EVD-0001 |
| EVD-0003 | AC-0004, AC-0007 | WU3 | manual-review | The development app and the mock Gateway, tried by the Backend Engineer | Windows 11, WebView2 | `cargo run --example gateway -- fill` and the app | n/a | PASS | Work Performed | true | none |
| EVD-0004 | AC-0004, AC-0007, AC-0011 | WU3 | review | `bd956b8` | independent read-only code reviewer | review | n/a | PASS | seven proposals, none blocking | true | none |
| EVD-0005 | AC-0004, AC-0007, AC-0011 | WU3 | automated | The changes after the review | cargo 1.100.1 | `cargo test --locked` | 0 | PASS | `src-tauri/tests/` | true | none |
| EVD-0006 | AC-0004, AC-0007, AC-0011 | WU3 | review | The changes after `bd956b8` | independent read-only code reviewer | review | n/a | PASS | four proposals, none blocking | true | none |
| EVD-0007 | AC-0007 | WU3 | automated | A state folder with a device path that holds records | cargo 1.100.1 | `cargo test --test settings` | 101 | FAIL | `src-tauri/tests/settings.rs` | true | none |
| EVD-0008 | AC-0004, AC-0007, AC-0011 | WU3 | automated | The change after the security review | cargo 1.100.1 | `cargo test --locked` | 0 | PASS | `src-tauri/tests/` | true | EVD-0007 |
| EVD-0009 | AC-0004, AC-0007, AC-0011 | WU3 | review | `798fbb9` | independent read-only code reviewer | review | n/a | PASS | three proposals, none blocking | true | none |
| EVD-0010 | AC-0004, AC-0007, AC-0011 | WU3 | automated | `7361af5`, pull request 22 | GitHub Actions, Windows | Project CI | 0 | PASS | pull request 22 | true | none |

### Resolution Links

EVD-0002 resolves the failure that the test shows with the permissions of the scaffold. EVD-0008 resolves the look at a path that is not on a drive.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0004 | undecided | pending | EVD-0002 to EVD-0005 | The answers are proven; the input of the screen belongs to WU5 | none | Backend Engineer | SPEC-0002-TSK-0005 |
| AC-0007 | accept | accepted | EVD-0002 to EVD-0010 | The window calls only its commands, stays in the app and learns no address, path or title from the last result | QA Inspector | Backend Engineer | none |
| AC-0011 | undecided | pending | EVD-0002 to EVD-0005 | The rule and the development app are proven. The entry in Windows was not observed, neither made nor removed. SPEC-0002-TSK-0005 decides on the rule and names this open point for the Spec that installs the app | none | Backend Engineer | SPEC-0002-TSK-0005 |

### Remaining Conditions

None here. SPEC-0002-TSK-0005 decides AC-0004 and AC-0011.

## Handoff

### Promotion Receipt

This Task promotes nothing.

### Next Owner

The Backend Engineer goes on with WU6, the question before a token goes to a new server.
