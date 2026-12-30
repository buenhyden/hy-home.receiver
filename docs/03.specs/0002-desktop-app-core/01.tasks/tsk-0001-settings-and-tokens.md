---
title: "Settings and Tokens"
version: "0.2.0"
type: "sdlc/task"
status: "in-progress"
initial_authorization: "SPEC-0002-TSK-0001"
owner: "Backend Engineer"
updated: "2026-12-30"
layer: "specs"
artifact_id: "SPEC-0002-TSK-0001"
parent_ids: ["SPEC-0002-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
lifecycle: "draft"
---
# Settings and Tokens

## Scope

### Objective and Parent

WU1 of the [Plan](../plan.md): the app stores its settings and tokens and reads the earlier settings file. It proves AC-0002 without its screen part, and the parts of AC-0001, AC-0004 and AC-0011 that need no window.

#### Related Documents

- [Spec](../spec.md)
- [Contracts of the module](../../0001-vault-receiver-module/02.contracts/data-model.md)

### Inputs and Authority

#### Ownership

The Backend Engineer owns the code. The Governance Architect owns the index of the stage, and Docs Governance the number in the Registry.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | Behavior; high Review risk, because it stores tokens | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Plan authority and execution scope | Approved Spec and Plan | Lifecycle Authorizations below |
| Module | `check_config` of `modules/vault-receiver` on `main` | SPEC-0001-TSK-0007 |

#### Lifecycle Authorizations

The owner was asked, in Korean, whether to approve the Spec and the Plan with five named decisions, and to put them into the public repository through a pull request that merges into `main` once review and checks pass. The answer on 2026-12-30 was "승인" (approved).

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0002 | `docs/03.specs/0002-desktop-app-core/spec.md` | "승인" | Repository owner | EVD-0001, EVD-0002 |
| SPEC-0002-PLAN-0001 | `docs/03.specs/0002-desktop-app-core/plan.md` | "승인" | Repository owner | EVD-0001, EVD-0002 |
| SPEC-0002-TSK-0001 | This document, initial status `ready` | "승인" | Repository owner | EVD-0001, EVD-0002 |

The five decisions:

1. Switching a feature off starts no new run, and a run in progress ends by itself. REQ-0002 AC-009 is read in this way.
2. The new packages: three official Tauri plugins, the React and Tailwind packages for the screens, and two packages for tests.
3. The design system in version 3.19.1.
4. The field names of the earlier settings file become public, without any value.
5. The hosted build uploads no artifact, as an exception to the CI/CD rule, because the repository is public and the design system is not.

#### Integration Authorization

The standing instruction that [the first Task of SPEC-0001](../../0001-vault-receiver-module/01.tasks/tsk-0001-module-and-item-ids.md) quotes covers the work on this app: commits, pushes of work branches, pull requests and merges into `main`, each merge only when the checks of the pull request and an independent review both pass. The approval request above said that this work goes on with the first work unit after the documents.

## Execution Log

### Work Performed

- 2026-12-30: Spec and Plan written, reviewed twice and approved. Pull request 13 merged them into `main` as `fa1fa52`.
- 2026-12-30: The settings file, the token store and the import, in `src-tauri/src/domain/`. The tests came first and failed against empty functions. The scaffold function `greet` is gone.
- 2026-12-30: The code was broken in 15 places, one at a time. The tests noticed 14. The last one is a guard for an empty state folder, which matters only when the working folder of the program holds a folder `rounds`.
- 2026-12-30: The independent review asked for two changes. Two saves at once could leave a broken file, so one waits for the other now. The copy of a damaged file is written down to the disk before the file is replaced. A token that cannot be read is now a problem of its own and does not hide the others.

### Blockers and Decisions

- The tests use credentials and folders with a new name each time and delete them. A test that is killed can leave one behind, with the name `hy-home-receiver-test-…`.
- `register` for the start at sign-in is a function that the caller gives. WU3 connects it to Windows.
- When the app stops between the first settings file and the registration, the start at sign-in stays off, and the person can switch it on.
- `Settings` can be printed for tests. WU2 and WU3 must not put it into an error, a log or a result, because it holds addresses and paths.
- No test cuts the power, so the order of the writes to the disk is shown by the code only.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | none | WU1 | review | The first draft of the Spec and the Plan | independent read-only reviewer | review | n/a | FAIL | this Task | true | none |
| EVD-0002 | none | WU1 | review | The corrected draft | independent read-only reviewer | review | n/a | FAIL | one finding with its correction | true | none |
| EVD-0003 | none | WU1 | review | Spec, Plan and this Task at `0e05b23` | independent read-only reviewer | review | n/a | PASS | this Task | true | EVD-0001, EVD-0002 |
| EVD-0004 | AC-0001, AC-0002, AC-0004, AC-0011 | WU1 | automated | The tests with empty functions | cargo 1.100.1 | `cargo test -p hy_home_receiver --test tokens --test settings` | 101 | FAIL | `src-tauri/tests/`, 13 of 14 | true | none |
| EVD-0005 | AC-0001, AC-0002, AC-0004, AC-0011 | WU1 | automated | This change | cargo 1.100.1 | `cargo test --locked` | 0 | PASS | `src-tauri/tests/` | true | EVD-0004 |
| EVD-0006 | AC-0001, AC-0004 | WU1 | review | The first version of the code | independent read-only code reviewer | review | n/a | FAIL | two findings to correct | true | none |
| EVD-0007 | AC-0001, AC-0004 | WU1 | automated | The added tests on the first version | cargo 1.100.1 | `cargo test -p hy_home_receiver --test settings` | 101 | FAIL | two saves at once, a token that cannot be read | true | none |
| EVD-0008 | AC-0001, AC-0002, AC-0004, AC-0011 | WU1 | automated | This change | cargo 1.100.1 | `cargo test --locked` | 0 | PASS | `src-tauri/tests/` | true | EVD-0007 |

### Resolution Links

EVD-0003 confirms the corrections of the documents. EVD-0005 resolves the failure that the tests showed before the code existed, and EVD-0008 that of the added ones. EVD-0006 waits for the next review.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0008 | The file and the problems are proven; the screen belongs to WU5 | none | Backend Engineer | SPEC-0002-TSK-0005 |
| AC-0002 | undecided | pending | EVD-0008 | The import is proven; the screen belongs to WU5 | none | Backend Engineer | SPEC-0002-TSK-0005 |
| AC-0004 | undecided | pending | EVD-0008 | The store is proven; the answers of the commands belong to WU3 | none | Backend Engineer | SPEC-0002-TSK-0003 |
| AC-0011 | undecided | pending | EVD-0008 | The rule is proven; Windows and the switch belong to WU3 | none | Backend Engineer | SPEC-0002-TSK-0003 |

### Remaining Conditions

The next review and the hosted checks.

## Handoff

### Promotion Receipt

This Task promotes nothing.

### Next Owner

The Backend Engineer goes on with WU2, the schedule.
