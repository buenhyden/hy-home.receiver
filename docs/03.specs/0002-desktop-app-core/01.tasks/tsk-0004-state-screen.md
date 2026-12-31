---
title: "State Screen"
version: "1.0.0"
type: "sdlc/task"
status: "completed"
initial_authorization: "SPEC-0002-TSK-0004"
owner: "Frontend Engineer"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0002-TSK-0004"
parent_ids: ["SPEC-0002-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
lifecycle: "draft"
---
# State Screen

## Scope

### Objective and Parent

WU4 of the [Plan](../plan.md): the window shows, with the design system, whether the receiver works and how the last run ended. It proves AC-0008 on the screen.

#### Related Documents

- [Spec](../spec.md)
- [Design](../../../../DESIGN.md)
- [Question Before a New Server](tsk-0006-new-servers.md)

### Inputs and Authority

#### Ownership

The Frontend Engineer owns the screen. Infra DevOps owns the workflow and Platform Engineer the scripts, and the review covers both.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | Behavior; medium Review risk | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Plan authority and execution scope | The operator approved SPEC-0002 with the packages, the design system 3.19.1 and the hosted build without an artifact | The operator, 2026-12-30 |
| Read access to the two packages | The operator wrote "패키지 읽기 권한 완료." | The operator, 2026-12-31 |
| Runs of outside contributors | The operator was asked: "`hy-home.receiver` 저장소의 Actions 설정을 \"외부 기여자의 PR은 모두 승인해야 실행\"으로 바꾸고, SPEC-0002의 포크 PR 설명을 바로잡을까요?" The answer was "승인". | The operator, 2026-12-31 |

#### Integration Authorization

The standing delegation covers the commits, the pull request and the merge once checks and an independent review pass.

## Execution Log

### Work Performed

- 2026-12-31: The setting of the repository for workflow runs of forks went from `first_time_contributors` to `all_external_contributors` and was read back. The former value brings it back. Spec 1.1.1 says that a fork could read the packages, and what holds it off.
- 2026-12-31: The packages that the Spec names were installed and pinned in the lock file, all but the two of the design system at least seven days old. No package runs a script at installation.
- 2026-12-31: Only the install step of the workflow gets the package token. The secret scan runs even when the installation fails.
- 2026-12-31: `ws design upgrade` could not start npm on Windows. A failing test came first, then the correction. The command then raised the design system from 3.16.3 to 3.19.1 with all pull request checks.
- 2026-12-31: The screen, its words for the codes and its tests. The lint rules of the design system apply to it, and wrong code was reported.
- 2026-12-31: The development app was tried with the mock Gateway and a debugging port that only this try had: off, a result, a failed run, a missing token, light, dark, 420 wide, and the keyboard. The report became a note and its count stood on the screen. The console had no error of the content policy. The button was 40 high, the counts of a narrow window were out of sight, and the numbers had a bitmap font; all three were corrected and seen again. The settings, tokens and folders of the try were deleted.
- 2026-12-31: The review of `563d854` failed on two false statements. A run that another receiver kept out read as if this app were receiving, and a refusal stayed after the state had changed. Two smaller ones went with them: a next time beside missing settings, and the advice to switch on beside a damaged file. Four tests failed first, then the correction. A code that the app never sends lost its text.

### Blockers and Decisions

- Exception to the [CI/CD rule](../../../00.workspace/03.process/0001-ci-cd-workflow.md) that the merge build uploads an artifact. Owner: Infra DevOps. Approver: the operator, with SPEC-0002. Reason: the repository is public and the build holds the private design system. Control instead: the build still runs on every merge. It ends when the repository is private or an installer is released under its own Spec.
- The design system has no guard for Tauri. The guard was not run.
- The app loads no web font, because it needs no network for its window. The number style of the design system falls back to a bitmap font in Korean Windows, so counts and codes use the font of the text.
- The button to receive stays usable during a run, so the keyboard focus is not lost. The app answers that it is receiving already.
- `vite.config.ts` is linted and formatted in this project only. The recipe of the Template has no such file.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0008 | WU4 | automated | The tests with an empty screen | vitest 5.1.2 | `vitest run` | 1 | FAIL | `frontend/tests/status.test.tsx` | true | none |
| EVD-0002 | AC-0008 | WU4 | automated | `563d854` | vitest 5.1.2 | `vitest run` | 0 | PASS | `frontend/tests/` | true | EVD-0001 |
| EVD-0003 | AC-0008 | WU4 | manual-review | The development app of `563d854` and the mock Gateway, tried by the Frontend Engineer | Windows 11, WebView2 | the app with a script that takes pictures | n/a | PASS | Work Performed | true | none |
| EVD-0004 | AC-0008 | WU4 | review | `563d854` | independent read-only code reviewer | review | n/a | FAIL | two blocking findings, twelve proposals | true | none |
| EVD-0005 | AC-0008 | WU4 | automated | The tests of the findings before the correction | vitest 5.1.2 | `vitest run` | 1 | FAIL | `frontend/tests/status.test.tsx` | true | none |
| EVD-0006 | AC-0008 | WU4 | automated | The correction | vitest 5.1.2 | `vitest run` | 0 | PASS | `frontend/tests/` | true | EVD-0005 |
| EVD-0007 | AC-0008 | WU4 | review | `78055ad` | independent read-only code reviewer | review | n/a | PASS | three small proposals, none blocking | true | EVD-0004 |
| EVD-0008 | AC-0008 | WU4 | automated | Pull request 24 at `78055ad` | GitHub Actions, windows-latest | `python scripts/project/checks.py run --stage pr` and the script tests | 0 | PASS | Checks (windows) of pull request 24 | true | none |

### Resolution Links

EVD-0002 resolves the ten tests of the screen. EVD-0006 resolves the four tests of the findings. EVD-0007 resolves EVD-0004.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0008 | accept | accepted | EVD-0003, EVD-0006 to EVD-0008 | A report of the mock Gateway becomes a note on the schedule of the app, and its count stands on the screen | QA Inspector | Frontend Engineer | none |

### Remaining Conditions

None. The hosted checks can install the private packages. The app was not tried again at `78055ad`; SPEC-0002-TSK-0005 tries it with the settings screen.

## Handoff

### Promotion Receipt

This Task promotes nothing.

### Next Owner

The Frontend Engineer goes on with WU5, the settings screen.
