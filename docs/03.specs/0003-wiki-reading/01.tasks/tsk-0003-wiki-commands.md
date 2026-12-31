---
title: "Wiki Commands of the App"
version: "1.0.0"
type: "sdlc/task"
status: "completed"
initial_authorization: "SPEC-0003-TSK-0003"
owner: "Backend Engineer"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0003-TSK-0003"
parent_ids: ["SPEC-0003-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
lifecycle: "draft"
---
# Wiki Commands of the App

## Scope

### Objective and Parent

WU3 of the [Plan](../plan.md): the app has the settings and the token of the wiki, the nine commands of the window, the questions of Windows, and a wiki on this PC to try them. It proves the parts of AC-0003, AC-0005 to AC-0008, AC-0010 and AC-0012 that need no screen.

#### Related Documents

- [Spec](../spec.md)
- [SPEC-0003-TSK-0002](tsk-0002-wiki-module.md)

### Inputs and Authority

#### Ownership

The Backend Engineer owns the code.

Final candidate: `7a2ad8550f99d77ffed12e9271fd229d40b1464e`, the verified head of pull request 34.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | New behavior; high Review risk | [Plan](../plan.md) |
| Plan authority and execution scope | Approved Spec and Plan | [SPEC-0003-TSK-0001](tsk-0001-shared-https-client.md) |

#### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0003-TSK-0003 | This document, initial status `ready` | The approval that SPEC-0003-TSK-0001 quotes: "승인" (approved), which includes the start of the implementation | Repository owner | [SPEC-0003-TSK-0001](tsk-0001-shared-https-client.md) |

## Execution Log

### Work Performed

- 2026-12-31: The tests came first. Against a reader that refused everything, 9 of 11 failed. The other two test the settings alone.
- 2026-12-31: `src-tauri/src/domain/wiki.rs` reads the wiki for the window and decides what may be opened. The functions that ask a person and that start the browser come in as arguments, so no test opens anything.
- 2026-12-31: The example `gateway` answers as a wiki too, so one start gives the development app both.
- 2026-12-31: Two files outside `src-tauri/` changed, both of the same owner. `check_question` in `modules/wiki/src/lib.rs` refuses a question before a person is asked about it. The test server in `modules/vault-receiver/tests/common/server.rs` answers each connection on a thread of its own, because an answer that is held back stopped every other test request. It stays there, since the other modules reach it by its path.

### Blockers and Decisions

- Each request runs on a thread of its own. The worker threads of Tauri are few, and silent requests would hold up every other command.
- One lock stands for every question of Windows, so saving is refused as well while a link or a model is asked about.
- The question to another company stands last in its dialog, so that nothing in it can pass for words of the app.
- A path with a tab or a line break has no source on GitHub, because the address would lose the sign and name another file.
- The settings and the token are read again after the yes, so a token that was deleted meanwhile is not sent.
- The problems of the wiki are looked for while it is off too, so that the screen can name them. A CA file on a network drive that is gone would delay each look; it is not worth a second rule.
- The browser is started on the main thread, because Windows wants COM for it and Tauri has set it up there. This needs one more feature of `windows-sys`, as the Spec says, and no more.
- The problems of the wiki have their own list in the answer of `read_state`. In the list of the receiver they would read as a reason why it does not receive.
- `.agents/config/stack-profile-bindings.json` is outside the scope of the Plan, as in the earlier Tasks.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0003, AC-0005, AC-0006, AC-0007, AC-0008, AC-0010, AC-0012 | WU3 | automated | The reader that refuses everything | cargo 1.100.1 | `cargo test --no-fail-fast --test wiki --test borders` | 101 | FAIL | `src-tauri/tests/wiki.rs` | true | none |
| EVD-0002 | AC-0003, AC-0005, AC-0006, AC-0007, AC-0008, AC-0010, AC-0012 | WU3 | automated | The first version, uncommitted | cargo 1.100.1 | `cargo test --locked --workspace` | 0 | PASS | `src-tauri/tests/`, `modules/*/tests/` | true | EVD-0001 |
| EVD-0003 | none | WU3 | automated | The first version, uncommitted | clippy 1.100.1 | `cargo clippy --locked --workspace --all-targets -- -D warnings` | 0 | PASS | terminal | true | none |
| EVD-0004 | AC-0005 | WU3 | review | The first version, uncommitted | independent read-only reviewer | review | n/a | FAIL | a path with a tab or a line break opened another file on GitHub; four gaps in the tests | true | none |
| EVD-0005 | AC-0005, AC-0008 | WU3 | automated | The first version with the new tests | cargo 1.100.1 | `cargo test --locked --test wiki` | 101 | FAIL | the path, and a token deleted while the question was open | true | none |
| EVD-0006 | AC-0003, AC-0005, AC-0006, AC-0007, AC-0008, AC-0010, AC-0012 | WU3 | automated | The corrected version, uncommitted | cargo and clippy 1.100.1 | `cargo clippy --locked --workspace --all-targets -- -D warnings` and `cargo test --locked --workspace` | 0 | PASS | `src-tauri/tests/`, `modules/*/tests/` | true | EVD-0005 |
| EVD-0007 | AC-0003, AC-0005, AC-0006, AC-0007, AC-0008, AC-0010, AC-0012 | WU3 | review | The corrected version, uncommitted | independent read-only reviewer | review | n/a | PASS | four small notes, taken over here | true | EVD-0004 |
| EVD-0008 | AC-0003, AC-0005, AC-0006, AC-0007, AC-0008, AC-0010, AC-0012 | WU3 | automated | Pull request 34 at `7a2ad85` | GitHub Actions, windows-latest | `python scripts/project/checks.py run --stage pr --installed`, the script tests and the Skill tests | 0 | PASS | run 52907059450, Checks (windows) | true | none |

### Resolution Links

EVD-0002 resolves the failure that the tests showed before the reader was written. EVD-0006 resolves the two that the review led to, and EVD-0007 confirms the corrections.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0003 | undecided | pending | EVD-0006, EVD-0008 | The commands are proven; the screen belongs to WU4 | none | Backend Engineer | SPEC-0003-TSK-0004 |
| AC-0005 | undecided | pending | EVD-0006, EVD-0008 | The decisions are proven; the dialogs are pressed in the development app in WU5 | none | Backend Engineer | SPEC-0003-TSK-0005 |
| AC-0006 | undecided | pending | EVD-0006, EVD-0008 | The app is proven; the screen belongs to WU4 | none | Backend Engineer | SPEC-0003-TSK-0004 |
| AC-0007 | undecided | pending | EVD-0006, EVD-0008 | The app is proven; the folder of the window is searched in WU5 | none | Backend Engineer | SPEC-0003-TSK-0005 |
| AC-0008 | undecided | pending | EVD-0006, EVD-0008 | The app is proven; the screen belongs to WU4 | none | Backend Engineer | SPEC-0003-TSK-0004 |
| AC-0010 | undecided | pending | EVD-0006, EVD-0008 | The receiver is proven; a late answer is tried in the development app in WU5 | none | Backend Engineer | SPEC-0003-TSK-0005 |
| AC-0012 | undecided | pending | EVD-0006, EVD-0008 | The codes of the app are proven; the words belong to WU4 | none | Backend Engineer | SPEC-0003-TSK-0004 |

### Remaining Conditions

None for this Task. The open parts of the criteria belong to the Tasks named above. SPEC-0003-TSK-0004 connects the development app to the wiki of the example, because without a screen nothing in the app calls the commands.

## Handoff

### Promotion Receipt

This Task promotes nothing. SPEC-0003-TSK-0005 promotes the commands and the border of the links.

### Next Owner

The Frontend Engineer goes on with SPEC-0003-TSK-0004: settings, search, answers and evidence.
