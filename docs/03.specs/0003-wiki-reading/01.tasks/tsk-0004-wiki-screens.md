---
title: "Wiki Screens for Search, Answers and Evidence"
version: "0.1.0"
type: "sdlc/task"
status: "in-progress"
initial_authorization: "SPEC-0003-TSK-0004"
owner: "Frontend Engineer"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0003-TSK-0004"
parent_ids: ["SPEC-0003-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
lifecycle: "draft"
---
# Wiki Screens for Search, Answers and Evidence

## Scope

### Objective and Parent

WU4 of the [Plan](../plan.md): the window has the settings of the wiki, and a screen that searches it, asks for answers and shows the evidence. It proves the parts of AC-0002, AC-0003, AC-0006, AC-0008 to AC-0010 and AC-0012 that a person sees.

#### Related Documents

- [Spec](../spec.md)
- [SPEC-0003-TSK-0003](tsk-0003-wiki-commands.md)

### Inputs and Authority

#### Ownership

The Frontend Engineer owns the code.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | New behavior; medium Review risk | [Plan](../plan.md) |
| Plan authority and execution scope | Approved Spec and Plan, and the list of files of the web screens that the owner approved | [SPEC-0003-TSK-0001](tsk-0001-shared-https-client.md) |

#### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0003-TSK-0004 | This document, initial status `ready` | The approval that SPEC-0003-TSK-0001 quotes: "승인" (approved), which includes the start of the implementation | Repository owner | [SPEC-0003-TSK-0001](tsk-0001-shared-https-client.md) |

## Execution Log

### Work Performed

- 2026-12-31: `frontend/src/features/wiki/` has the screen, the answers, the evidence and the words. The words come from the web screens; names of a computer became general ones.
- 2026-12-31: The tests came after the first version of the screens. Without the screens 26 of 27 fail. Thirteen defects were then put into copies, one at a time: the tests noticed eleven, and the other two were covered twice. One of the two guards was not needed and left.
- 2026-12-31: The screens were looked at in a hidden browser with synthetic answers: wide and narrow, light and dark. Nothing runs over the side, and every control is at least 44 high.

### Blockers and Decisions

- The screen stays in place, hidden, while a person looks at another one, so a question outlives a visit to the settings. It asks the wiki nothing before it is opened.
- The value for the whole wiki and the names of projects cannot be mistaken for each other in the choice, whatever a project is called.
- What was found is shown only for the address that was asked. Another address in the settings takes it away.
- When the person says no in the dialog of Windows, or the app refuses because another dialog or answer is open, nothing was sent. The choice of the model and the earlier answer stay then.
- States that the app does not know are named as such, because a newer wiki may add some.
- A search by meaning that is switched off is told too. The web screen told only of one that does not answer.
- Problems of the wiki are shown in the settings only while it is on.
- The way from the evidence to its lines in the document comes with the documents in SPEC-0003-TSK-0005.
- The answer is hidden while the form says something else than what was searched, and comes back when the question is the same again. It may have cost something, so typing one letter does not throw it away.
- An incomplete date counts as an error of the form, because a date field reads as empty then and empty means now.
- Known limit: a date that a person only begins to type after a search changes nothing until it is complete, so the answer is still asked about now. The line above it names the question without a date.
- The web screens said that Anthropic does not keep what is sent. Its page says that it deletes it within 30 days. The words now follow the official pages of the three companies as read on 2026-12-31, and somebody has to look at them again when a company changes its policy.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0002, AC-0003, AC-0006, AC-0008, AC-0009, AC-0012 | WU4 | automated | The new tests with the screens of `a992820` | vitest 5.1.2 | `node node_modules/vitest/vitest.mjs run tests/wiki.test.tsx tests/wiki-words.test.ts` | 1 | FAIL | 26 of 27 tests | true | none |
| EVD-0002 | AC-0002, AC-0003, AC-0006, AC-0008, AC-0009, AC-0012 | WU4 | automated | The first version, uncommitted | vitest 5.1.2 | `node node_modules/vitest/vitest.mjs run` | 0 | PASS | 71 tests | true | EVD-0001 |
| EVD-0003 | AC-0002, AC-0003, AC-0008, AC-0012 | WU4 | review | The first version, uncommitted | independent read-only reviewer | review | n/a | FAIL | an answer to a changed question, a half date taken for now, wrong words about retention, nine smaller points | true | none |
| EVD-0004 | AC-0003, AC-0008, AC-0012 | WU4 | automated | The first version with the new tests | vitest 5.1.2 | `node node_modules/vitest/vitest.mjs run tests/wiki.test.tsx tests/wiki-words.test.ts` | 1 | FAIL | 8 of 44 tests | true | none |
| EVD-0005 | AC-0002, AC-0003, AC-0006, AC-0008, AC-0009, AC-0012 | WU4 | automated | The corrected version, uncommitted | vitest 5.1.2 | `node node_modules/vitest/vitest.mjs run` | 0 | PASS | 79 tests | true | EVD-0004 |
| EVD-0006 | AC-0003 | WU4 | review | The corrected version, uncommitted | independent read-only reviewer | review | n/a | FAIL | the focus was lost when evidence closed after its answer was hidden | true | none |
| EVD-0007 | AC-0003 | WU4 | automated | The corrected version with two more tests | vitest 5.1.2 | `node node_modules/vitest/vitest.mjs run tests/wiki.test.tsx` | 1 | FAIL | the focus, and the cost of another wiki | true | none |
| EVD-0008 | AC-0002, AC-0003, AC-0006, AC-0008, AC-0009, AC-0012 | WU4 | automated | The final version, uncommitted | vitest 5.1.2, tsc 7.1.2, oxlint 1.99.0 | `node node_modules/vitest/vitest.mjs run` | 0 | PASS | 81 tests | true | EVD-0007 |
| EVD-0009 | AC-0002, AC-0003, AC-0006, AC-0008, AC-0009, AC-0012 | WU4 | review | The final version but for one hook that the reviewer asked for | independent read-only reviewer | review | n/a | PASS | none that blocks | true | EVD-0003, EVD-0006 |

### Resolution Links

EVD-0002 resolves the failure without the screens. EVD-0005 and EVD-0008 resolve what the tests of the corrections showed. EVD-0009 confirms the corrections of both reviews.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0002 | undecided | pending | EVD-0008, EVD-0009 | The screens are proven; the owner looks at them in WU5 | none | Frontend Engineer | SPEC-0003-TSK-0005 |
| AC-0003 | undecided | pending | EVD-0008, EVD-0009 | The same | none | Frontend Engineer | SPEC-0003-TSK-0005 |
| AC-0006 | undecided | pending | EVD-0008, EVD-0009 | The same | none | Frontend Engineer | SPEC-0003-TSK-0005 |
| AC-0008 | undecided | pending | EVD-0008, EVD-0009 | The same | none | Frontend Engineer | SPEC-0003-TSK-0005 |
| AC-0009 | undecided | pending | EVD-0008, EVD-0009 | The same | none | Frontend Engineer | SPEC-0003-TSK-0005 |
| AC-0010 | undecided | pending | none | To be tried in the development app | none | Frontend Engineer | SPEC-0003-TSK-0005 |
| AC-0012 | undecided | pending | EVD-0008, EVD-0009 | The words of search, answers and evidence are proven; links belong to WU5 | none | Frontend Engineer | SPEC-0003-TSK-0005 |

### Remaining Conditions

The hosted checks. The development app with these screens has not been connected to the wiki of the example yet: the owner is trying an earlier build, and two of them share one place for settings and tokens. It follows when that try has ended, and this Task stays open until then.

## Handoff

### Promotion Receipt

This Task promotes nothing. SPEC-0003-TSK-0005 promotes the design of the module.

### Next Owner

The Frontend Engineer goes on with SPEC-0003-TSK-0005: documents, links and the check of the whole.
