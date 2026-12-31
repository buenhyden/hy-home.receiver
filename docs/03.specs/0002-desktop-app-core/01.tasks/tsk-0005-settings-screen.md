---
title: "Settings Screen"
version: "0.1.0"
type: "sdlc/task"
status: "in-progress"
initial_authorization: "SPEC-0002-TSK-0005"
owner: "Frontend Engineer"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0002-TSK-0005"
parent_ids: ["SPEC-0002-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
lifecycle: "draft"
---
# Settings Screen

## Scope

### Objective and Parent

WU5 of the [Plan](../plan.md): a person enters every setting and token in the app, and the whole app is checked. It proves the screens of AC-0001, AC-0002 and AC-0004, and AC-0009 to AC-0011.

#### Related Documents

- [Spec](../spec.md)
- [Design](../../../../DESIGN.md)
- [State Screen](tsk-0004-state-screen.md)

### Inputs and Authority

#### Ownership

The Frontend Engineer owns the screen. The Product Manager writes the evidence links of the requirement and the System Architect the architecture description.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | Behavior; medium Review risk | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Plan authority and execution scope | The operator approved SPEC-0002 with its five decisions | The operator, 2026-12-30 |

#### Integration Authorization

The standing delegation covers the commits, the pull request and the merge once checks and an independent review pass. The operator judges the screens and the tray, as the Spec says.

## Execution Log

### Work Performed

- 2026-12-31: The settings screen: switches, connection, folders, bundles, signals, tokens, the start at sign-in and the import of an earlier file. Settings that a person typed stay when the app sends a notice and when they look at the other screen; a typed token does not stay. The rules of the values stay in the module; the screen shows its reasons.
- 2026-12-31: The state screen says that a run goes on after the switch went off, and drops the refusal of a run that ended meanwhile.
- 2026-12-31: The development app was tried with the mock Gateway through a debugging port that only this try had: a changed value and folder saved, the question before leaving a folder with records, the reason at the field, a synthetic token saved and deleted, a bundle added, light and dark, 420 wide and 200% zoom. The token was in no part of the page after it was saved, nothing ran over the side, and every target of the screen itself was at least 44 high. The settings, tokens and folders of the try were deleted.
- 2026-12-31: The review of `60fa919` failed. After a save the screen could fall back to the old values, and the next edit could undo the save. The reason beside the bundles went away with a new read, and the hints did not say what the rules ask for. The screen now holds only the changed settings and waits for the newest read. Six tests failed first.

### Blockers and Decisions

- The switch of the design system tells its state by color and place, which are faint in the dark theme. The screen says it in words beside each switch.
- The close button of the dialog of the design system is 36 high with a mouse. WCAG 2.2 AA asks for 24, the Spec for 44. The `취소` button beside it does the same and is 44 high. Both points go to the design system as requests.
- The screen uses `FieldInput`, because the design system calls the `TextField` that the Spec names deprecated. It is the replacement that the design system names.
- Hints tell the rules of the module in words. The module alone judges the values.
- Values that were typed and not saved are lost when the window closes, because closing removes the window. The screen says that they are not saved.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001, AC-0002, AC-0004 | WU5 | automated | The tests with an empty settings screen | vitest 5.1.2 | `vitest run` | 1 | FAIL | `frontend/tests/settings.test.tsx` | true | none |
| EVD-0002 | AC-0001, AC-0002, AC-0004 | WU5 | automated | `60fa919` | vitest 5.1.2 | `vitest run` | 0 | PASS | `frontend/tests/` | true | EVD-0001 |
| EVD-0003 | AC-0001, AC-0004, AC-0010 | WU5 | manual-review | The development app of `60fa919` and the mock Gateway, tried by the Frontend Engineer | Windows 11, WebView2 | the app with a script that takes pictures | n/a | PASS | Work Performed | true | none |
| EVD-0004 | AC-0001, AC-0002, AC-0004 | WU5 | review | `60fa919` | independent read-only code reviewer | review | n/a | FAIL | three blocking findings | true | none |
| EVD-0005 | AC-0001 | WU5 | automated | The tests of the findings before the correction | vitest 5.1.2 | `vitest run` | 1 | FAIL | `frontend/tests/`, 6 of 33 | true | none |
| EVD-0006 | AC-0001, AC-0002, AC-0004 | WU5 | automated | The correction | vitest 5.1.2 | `vitest run` | 0 | PASS | `frontend/tests/` | true | EVD-0005 |
| EVD-0007 | AC-0001, AC-0002, AC-0004 | WU5 | review | `9489027` | independent read-only code reviewer | review | n/a | PASS | three small proposals, none blocking; all are taken in the next commit | true | EVD-0004 |
| EVD-0008 | AC-0001, AC-0004, AC-0010 | WU5 | manual-review | The development app of `9489027` and the mock Gateway, tried by the Frontend Engineer | Windows 11, WebView2 | the app with the same script, which also wrote down each value of a field after a save | n/a | PASS | The old value never came back | true | none |

### Resolution Links

EVD-0002 resolves the tests of the settings screen, and EVD-0006 those of the findings. EVD-0007 resolves EVD-0004.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0006 to EVD-0008 and SPEC-0002-TSK-0001 | Waits for the review and the hosted checks | none | Frontend Engineer | none |
| AC-0002 | undecided | pending | EVD-0006 to EVD-0008 and SPEC-0002-TSK-0001 | Waits for the review and the hosted checks | none | Frontend Engineer | none |
| AC-0004 | undecided | pending | EVD-0006 to EVD-0008 and SPEC-0002-TSK-0003 | Waits for the review and the hosted checks | none | Frontend Engineer | none |
| AC-0009 | undecided | pending | none | Waits for the operator | none | Frontend Engineer | none |
| AC-0010 | undecided | pending | EVD-0003, EVD-0008 | Waits for the operator | none | Frontend Engineer | none |
| AC-0011 | undecided | pending | SPEC-0002-TSK-0003 | The entry in Windows was never observed. The Spec that installs the app checks it | none | Frontend Engineer | none |

### Remaining Conditions

The review, the hosted checks, and the operator, who tries the screens and the tray of the development app.

## Handoff

### Promotion Receipt

PRM-0001 is written in the architecture description. Its receipt follows with the commit that the review passes.

### Next Owner

The operator tries the app.
