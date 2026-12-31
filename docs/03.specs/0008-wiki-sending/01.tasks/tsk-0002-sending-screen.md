---
title: "Sending Screen"
version: "0.1.0"
type: "sdlc/task"
status: "in-progress"
initial_authorization: "SPEC-0008-TSK-0002"
owner: "Frontend Engineer"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0008-TSK-0002"
parent_ids: ["SPEC-0008-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
lifecycle: "draft"
---
# Sending Screen

## Scope

### Objective and Parent

WU2 of the [Plan](../plan.md): a person sends a PDF or an address from the screen and sees what became of it. The whole is then tried in the development app with the mock wiki.

#### Related Documents

- [Spec](../spec.md)
- [SPEC-0008-TSK-0001](tsk-0001-sending-in-the-app.md)
- [WS-AD-0007](../../../00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md)

### Inputs and Authority

#### Ownership

The Frontend Engineer owns the screen, the System Architect the description of the structure, and the Product Manager the requirement.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | Feature | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Review risk | high | [Independent Review](../../../00.workspace/04.quality/0004-independent-review.md) |
| Plan authority and execution scope | Approved Spec and Plan | [SPEC-0008-TSK-0001](tsk-0001-sending-in-the-app.md) |

#### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0008-TSK-0002 | This document, initial status `ready` | The approval that SPEC-0008-TSK-0001 quotes: "승인" (approved), which covers both pull requests of the implementation | Repository owner | [SPEC-0008-TSK-0001](tsk-0001-sending-in-the-app.md) |

#### Integration Authorization

The same approval covers the merge into `main`, only when an independent review and the hosted checks pass. The Plan also asks that the owner looks at the screen before the last pull request. A connection to the real wiki, a real token and an installation are not covered.

## Execution Log

### Work Performed

- 2026-12-31: The tests came first, and then the screen in `frontend/src/features/wiki/SendPanel.tsx` and `sending.ts`.
- 2026-12-31: Sixteen faults were put into the screen one after another. The tests noticed fifteen, and the last one after a test for a hidden window was added.
- 2026-12-31: The first review found that one refused reading ended the reading of what still waits. That and six of its smaller remarks were corrected, with five tests that failed before.
- 2026-12-31: The development app was tried with the mock wiki and the real dialogs. It showed that the focus was lost after an address was sent, because its button stays disabled while the field is empty. The field gets the focus now, with a test that failed before.
- 2026-12-31: WS-AD-0007 describes the wiki module, reading and sending, and REQ-0003 names the tests. The design of the sending left PROD-AD-0001.
- 2026-12-31: The owner was sent four pictures of the screen, one of them from the development app, and was asked in Korean whether to accept it as it is and to merge it into `main` when the review and the checks pass. The answer was "승인 및 계속" (approved, and go on).

The try in the development app, with synthetic texts only:

| Step | Seen |
| --- | --- |
| A PDF with Korean letters, two spaces and `&` in its name, answered with no | The question names the project, the size and the name, and writes the second space as `[U+0020]`. The button that cancels is the default. Nothing was sent |
| The same, answered with yes | One request with the exact name |
| An address with a value, a character that cannot be seen and a part after `#` | The question warns about the value, shows the character encoded and leaves out the part after `#`. One request |
| An address of 2,048 characters | The dialog is 556 units high on a screen of 1,080, and both buttons can be seen. Escape cancels |
| An address of 2,049 characters, one with `http`, a file that is no PDF | Refused with a reason before any question |
| The choice of a file cancelled | Nothing changes, and the button has the focus again |
| Another sending while the dialog for the file is open | Refused with `SENDING`; reading the projects goes on |
| A project without the right, asked for by the code of the window | Refused with `DENIED`, without a dialog |
| Opening a sent document and going back | The button of that document has the focus again |
| The mock wiki stopped | "보내지 않았습니다" with `OFFLINE`. When the view is opened again, the list of projects cannot be read, and both buttons are blocked |
| Settings, logs and the storage of the window afterwards | No address, name or token |

### Blockers and Decisions

- For the try, one line of a throwaway copy opened a port of the web view, so that a script could press the buttons of the screen. The dialogs were pressed through messages of Windows. That copy is not part of any commit. Apart from that line and the later change of the focus, it was the code of `3545707` with this screen.
- After an unexpected error the screen says that the outcome is unknown. Such an error can come from before or after the sending, and the other answer could be false.
- A project list that could not be read has no button to try again. Leaving the view and coming back reads it, as on the screen for searching. A press on the button for the list within ten seconds is carried out later and gives no sign until then; the text beside it names the ten seconds.
- PROD-AD-0001 keeps the design of the reading until SPEC-0003 is completed, whose Plan says so, and names WS-AD-0007 as the current authority until then.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0003, AC-0004, AC-0005, AC-0006, AC-0007, AC-0008 | WU2 | review | The first version, uncommitted | independent read-only reviewer | review | n/a | FAIL | [finding: reading-ends-silently] | true | none |
| EVD-0002 | AC-0003, AC-0004, AC-0005, AC-0006, AC-0007, AC-0008 | WU2 | automated | The corrected version, uncommitted | vitest 5.1.2, TypeScript 7.1.2, oxlint 1.99.0 | `npx vitest run`, `npx tsc --noEmit -p .` and `npx oxlint --type-aware src tests/*.ts tests/*.tsx vite.config.ts` in `frontend` | 0 | PASS | `frontend/tests/sending.test.tsx`; 151 tests in all | true | none |
| EVD-0003 | AC-0002, AC-0005, AC-0006 | WU2 | review | `3545707` with this screen and one line that opens a port, synthetic texts, the mock wiki | the executor in the development build, WebView2 159 | review | n/a | PASS | the table under Work Performed | true | none |
| EVD-0004 | AC-0003, AC-0004, AC-0005, AC-0006, AC-0007, AC-0008 | WU2 | review | The corrected code and the first documents, uncommitted | the reviewer of EVD-0001 | review | n/a | FAIL | the code has no open finding; [finding: forbidden-link], [finding: design-left-behind], [finding: statement-against-code], [finding: missing-evidence-row] in the documents | true | none |
| EVD-0005 | AC-0003, AC-0004, AC-0005, AC-0006, AC-0007, AC-0008 | WU2 | review | The same code and the corrected documents, staged | the reviewer of EVD-0001 | review | n/a | PASS | no open finding | true | EVD-0001, EVD-0004 |

### Resolution Links

EVD-0004 found the correction after EVD-0001 in the code, and EVD-0005 that of the documents. Three wordings that EVD-0005 left as optional were changed after it.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0002 | undecided | pending | EVD-0003 | The dialogs were pressed in the development app; waits for the owner | none | Frontend Engineer | none |
| AC-0003 | undecided | pending | EVD-0002 | Waits for the owner | none | Frontend Engineer | none |
| AC-0004 | undecided | pending | EVD-0002 | Waits for the owner | none | Frontend Engineer | none |
| AC-0005 | undecided | pending | EVD-0002 | Waits for the owner | none | Frontend Engineer | none |
| AC-0006 | undecided | pending | EVD-0002, EVD-0003 | Waits for the owner | none | Frontend Engineer | none |
| AC-0007 | undecided | pending | EVD-0002 | The owner accepted the look of the screen; the criterion waits for the completion | none | Frontend Engineer | none |
| AC-0008 | undecided | pending | EVD-0002 | Waits for the owner | none | Frontend Engineer | none |

### Remaining Conditions

The hosted checks, and the owner's decision about the criteria. SPEC-0008-TSK-0001 closes with this Task.

## Handoff

### Promotion Receipt

PRM-0001 is written in WS-AD-0007. Its receipt follows with the completion.

### Next Owner

The repository owner decides about the criteria.
