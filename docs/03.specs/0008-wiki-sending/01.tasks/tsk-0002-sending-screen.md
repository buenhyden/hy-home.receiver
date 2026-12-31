---
title: "Sending Screen"
version: "1.0.0"
type: "sdlc/task"
status: "completed"
owner: "Frontend Engineer"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0008-TSK-0002"
parent_ids: ["SPEC-0008-PLAN-0001"]
initial_authorization: "SPEC-0008-TSK-0002"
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
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Review risk | high | [Independent Review](../../../00.workspace/04.quality/0004-independent-review.md) |
| Plan authority and execution scope | Approved Spec and Plan | [SPEC-0008-TSK-0001](tsk-0001-sending-in-the-app.md) |
| Final candidate | `b0785aab1e030ff76c64843278a019fc60912c99` | Verified head of pull request 45 |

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
- Pre-closure metadata alignment (`spec.md` `1.0.1` canonical frontmatter key order; `plan.md` `1.0.1` canonical key order, WU2 single primary owner `Frontend Engineer`, semicolon-delimited WU1/WU2 `Acceptance` including `AC-0002`/`V-0008-02` in WU2, and `PRM-0001` `Origin: SPEC-0008`; `WS-AD-0007` `1.1.1` `#### Trust Boundaries` under `Normal Flow`) is committed separately before the R45 record-only closing commit. Earlier Evidence rows EVD-0001 through EVD-0005 remain preserved verbatim per Postflight R10 / Quality Standards R29 / Documentation Protocol R16.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0003, AC-0004, AC-0005, AC-0006, AC-0007, AC-0008 | WU2 | review | The first version, uncommitted | independent read-only reviewer | review | n/a | FAIL | [finding: reading-ends-silently] | true | none |
| EVD-0002 | AC-0003, AC-0004, AC-0005, AC-0006, AC-0007, AC-0008 | WU2 | automated | The corrected version, uncommitted | vitest 5.1.2, TypeScript 7.1.2, oxlint 1.99.0 | `npx vitest run`, `npx tsc --noEmit -p .` and `npx oxlint --type-aware src tests/*.ts tests/*.tsx vite.config.ts` in `frontend` | 0 | PASS | `frontend/tests/sending.test.tsx`; 151 tests in all | true | none |
| EVD-0003 | AC-0002, AC-0005, AC-0006 | WU2 | review | `3545707` with this screen and one line that opens a port, synthetic texts, the mock wiki | the executor in the development build, WebView2 159 | review | n/a | PASS | the table under Work Performed | true | none |
| EVD-0004 | AC-0003, AC-0004, AC-0005, AC-0006, AC-0007, AC-0008 | WU2 | review | The corrected code and the first documents, uncommitted | the reviewer of EVD-0001 | review | n/a | FAIL | the code has no open finding; [finding: forbidden-link], [finding: design-left-behind], [finding: statement-against-code], [finding: missing-evidence-row] in the documents | true | none |
| EVD-0005 | AC-0003, AC-0004, AC-0005, AC-0006, AC-0007, AC-0008 | WU2 | review | The same code and the corrected documents, staged | the reviewer of EVD-0001 | review | n/a | PASS | no open finding | true | EVD-0001, EVD-0004 |
| EVD-0006 | AC-0002; AC-0003; AC-0004; AC-0005; AC-0006; AC-0007; AC-0008 | WU2 | automated | Pull request 45 at `89bc3ed03a62496870d095185dd287c43484d481` | GitHub Actions, windows-latest | `python scripts/project/checks.py run --stage pr --installed` | 0 | PASS | run 52930245057, Checks (windows) | true | none |
| EVD-0007 | AC-0003; AC-0008 | WU2 | automated | Isolated seeded fault in `frontend/src/features/wiki/sending.ts` (`SENT_UNKNOWN` guard disabled via temporary Vite transform plugin; working tree untouched) | vitest 5.1.2, Node 26.15.1 | `node node_modules/vitest/vitest.mjs run --configLoader native --config <tmp>/vitest.red.config.mjs tests/sending.test.tsx` | 1 | FAIL | `frontend/tests/sending.test.tsx` (2 failed, 22 passed: `SENT_UNKNOWN` title assertions at lines 217 and 497) | true | none |
| EVD-0008 | AC-0003; AC-0008 | WU2 | automated | Unmodified `frontend/` at `89bc3ed03a62496870d095185dd287c43484d481` | vitest 5.1.2, Node 26.15.1 | `node node_modules/vitest/vitest.mjs run tests/sending.test.tsx` | 0 | PASS | `frontend/tests/sending.test.tsx` (24 passed) | true | EVD-0007 |
| EVD-0009 | AC-0002; AC-0003; AC-0004; AC-0005; AC-0006; AC-0007; AC-0008 | WU2 | review | First closure draft of `SPEC-0008` and `WS-AD-0007`, uncommitted | independent read-only reviewer (`SPEC-0008 Closure Reviewer`) | review | n/a | FAIL | [finding: rule-not-followed] Final candidate in prose, non-record edits bundled into closing commit, TSK-0001 pending rows while completed, missing RED-GREEN row in TSK-0002, spec.md version not raised, TSK-0001 Resolution Links incomplete; [finding: false-statement] AC-0002 cited EVD-0005; [finding: lost-duty] missing Stage 03 retention disposition | true | none |
| EVD-0010 | AC-0002; AC-0003; AC-0004; AC-0005; AC-0006; AC-0007; AC-0008 | WU2 | review | Aligned pre-closure `SPEC-0008` (`spec.md` `1.0.1`, `plan.md` `1.0.1`, `TSK-0001` `0.3.0`, `TSK-0002` `0.2.0`) and `WS-AD-0007` (`1.1.1`), uncommitted | independent read-only reviewer (`SPEC-0008 Closure Reviewer`) | review | n/a | PASS | zero blocking or advisory findings remain across all 5 files | true | EVD-0009 |
| EVD-0011 | AC-0002; AC-0003; AC-0004; AC-0005; AC-0006; AC-0007; AC-0008 | WU2 | automated | Pull request 45 at `b0785aab1e030ff76c64843278a019fc60912c99` | GitHub Actions, windows-latest | `python scripts/project/checks.py run --stage pr --installed` | 0 | PASS | run 52987290395, Checks (windows) | true | none |

### Resolution Links

Independent review EVD-0004 confirmed the code corrections after EVD-0001, and independent review EVD-0005 confirmed closure of EVD-0001 and EVD-0004 in the documents (three optional wording remarks were applied afterward). Automated GREEN run EVD-0008 (running the unmodified `tests/sending.test.tsx` without the fault-seeding config) resolves isolated seeded RED failure EVD-0007 for the same `SENT_UNKNOWN` contract guarantee (`AC-0003; AC-0008`, `WU2`). Independent review EVD-0010 confirmed closure of all findings from EVD-0009 and confirmed the EVD-0007 to EVD-0008 RED/GREEN resolution.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0002 | accept | accepted | EVD-0003; EVD-0006; EVD-0010; EVD-0011; SPEC-0008-TSK-0001::EVD-0007; SPEC-0008-TSK-0001::EVD-0008; SPEC-0008-TSK-0001::EVD-0009 | Real Windows dialogs verified in the development app, WU1 security/code reviews and follow-up independent review passed, and hosted PR 45 checks passed; accepted under the owner's "승인 및 계속" on 2026-12-31 and completion directive | Repository owner | Frontend Engineer | none |
| AC-0003 | accept | accepted | EVD-0002; EVD-0005; EVD-0006; EVD-0008; EVD-0010; EVD-0011; SPEC-0008-TSK-0001::EVD-0007; SPEC-0008-TSK-0001::EVD-0009 | Proven by automated RED/GREEN tests, independent reviews, and hosted PR 45 checks; accepted under the owner's "승인 및 계속" on 2026-12-31 and completion directive | Repository owner | Frontend Engineer | none |
| AC-0004 | accept | accepted | EVD-0002; EVD-0005; EVD-0006; EVD-0010; EVD-0011; SPEC-0008-TSK-0001::EVD-0007; SPEC-0008-TSK-0001::EVD-0009 | Proven by automated tests, independent reviews, and hosted PR 45 checks; accepted under the owner's "승인 및 계속" on 2026-12-31 and completion directive | Repository owner | Frontend Engineer | none |
| AC-0005 | accept | accepted | EVD-0002; EVD-0005; EVD-0006; EVD-0010; EVD-0011; SPEC-0008-TSK-0001::EVD-0007; SPEC-0008-TSK-0001::EVD-0009 | Proven by automated tests, independent reviews, and hosted PR 45 checks; accepted under the owner's "승인 및 계속" on 2026-12-31 and completion directive | Repository owner | Frontend Engineer | none |
| AC-0006 | accept | accepted | EVD-0002; EVD-0003; EVD-0005; EVD-0006; EVD-0010; EVD-0011; SPEC-0008-TSK-0001::EVD-0007; SPEC-0008-TSK-0001::EVD-0009 | Proven by automated tests, development-app inspection, independent reviews, and hosted PR 45 checks; accepted under the owner's "승인 및 계속" on 2026-12-31 and completion directive | Repository owner | Frontend Engineer | none |
| AC-0007 | accept | accepted | EVD-0002; EVD-0005; EVD-0006; EVD-0010; EVD-0011 | Owner accepted the screenshots ("승인 및 계속"), and automated accessibility tests, independent reviews, and hosted PR 45 checks passed | Repository owner | Frontend Engineer | none |
| AC-0008 | accept | accepted | EVD-0002; EVD-0005; EVD-0006; EVD-0008; EVD-0010; EVD-0011; SPEC-0008-TSK-0001::EVD-0007; SPEC-0008-TSK-0001::EVD-0009 | Proven by automated RED/GREEN contract tests, independent reviews, and hosted PR 45 checks; accepted under the owner's "승인 및 계속" on 2026-12-31 and completion directive | Repository owner | Frontend Engineer | none |

### Remaining Conditions

1. None for package execution or promotion. `SPEC-0008-TSK-0001` closes together with this Task.
2. Stage 03 retention disposition (`0003-document-lifecycle.md` R20): after completion, `docs/03.specs/0008-wiki-sending/` remains in Stage 03 because live documents `docs/02.architecture/01.descriptions/0001-desktop-receiver.md` and `docs/01.requirements/0003-wiki-desktop.md` still reference this package and separate removal authorization has not yet been requested or granted.
3. Real wiki connection, real token issuance, and app installation remain out of scope and require separate approval.

## Handoff

### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PRM-0001 | Wiki sending token isolation, native dialog confirmation boundary, and `SENT_UNKNOWN` non-retry contract | `docs/00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md` | Building Blocks, Stored Data, Interfaces, Normal Flow, Trust Boundaries, Failure and Recovery, Scenarios, Adoption Boundaries | `b0785aab1e030ff76c64843278a019fc60912c99` | yes | PASS | System Architect | none |

### Next Owner

None. Package execution and durable promotion are complete; Stage 03 retirement awaits separate owner authorization.
