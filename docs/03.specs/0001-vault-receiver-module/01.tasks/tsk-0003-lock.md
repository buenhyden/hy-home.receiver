---
title: "Lock"
version: "0.1.0"
type: "sdlc/task"
status: "in-progress"
initial_authorization: "SPEC-0001-TSK-0001"
owner: "Backend Engineer"
updated: "2026-12-30"
layer: "specs"
artifact_id: "SPEC-0001-TSK-0003"
parent_ids: ["SPEC-0001-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
lifecycle: "draft"
---
# Lock

## Scope

### Objective and Parent

WU3 of the [Plan](../plan.md): only one receiver at a time writes into a Vault, and a stale lock does not stop the next run. It proves the lock part of AC-0003.

#### Related Documents

- [Spec](../spec.md)
- [Contract document](../02.contracts/data-model.md)
- [First Task](tsk-0001-module-and-item-ids.md)

### Inputs and Authority

#### Ownership

The Backend Engineer owns this Task.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | Behavior; medium Review risk | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Plan authority and execution scope | Approved Spec and Plan | [First Task](tsk-0001-module-and-item-ids.md), Lifecycle Authorizations and Integration Authorization, which cover the seven work units |
| Earlier receiver | Its lock code, read only | The operator's private checkout on this PC |

## Execution Log

### Work Performed

- 2026-12-30: `lock` with `Lock::acquire`. The tests came first and failed against an empty lock.
- 2026-12-30: The test in which eight threads recover one stale lock found that Windows denies access for the moment in which another run deletes its file. `create` now waits for that moment, at most 0.2 s.
- 2026-12-30: Both receivers worked on one temporary folder. No real Vault was used.

### Blockers and Decisions

- The holder keeps the file open with `FILE_FLAG_DELETE_ON_CLOSE`, so Windows deletes it with the last handle. The earlier receiver ends after each run, but the app goes on: a deletion that failed would leave a lock with the living process of the app and stop every run until its restart. A release also needs no comparison with the file it created, and a crash leaves no lock.
- The recovery deletes through the handle whose content it judged, so it cannot delete the new lock of another run.
- The files and their form are those of the contract document. A lock of the earlier receiver, or of a PC that lost its power, is recovered by its rules.
- `Lock` has no function for the release; the value releases when it goes. A failure there has nobody to act on it.
- The new packages `windows-sys` and `uuid` are named in the approved Spec. The module now builds on Windows only, as the app does.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0003 | WU3 | automated | The tests with an empty lock | cargo 1.100.1 | `cargo test -p vault-receiver --test lock` | 101 | FAIL | `modules/vault-receiver/tests/lock.rs` | true | none |
| EVD-0002 | AC-0003 | WU3 | automated | The first form of the lock: eight threads recover one stale lock | cargo 1.100.1 | `cargo test -p vault-receiver --test lock` | 101 | FAIL | `UNSAFE_PATH` in the moment of a deletion | true | none |
| EVD-0003 | AC-0003 | WU3 | automated | This change | cargo 1.100.1 | `cargo test -p vault-receiver` | 0 | PASS | `modules/vault-receiver/tests/lock.rs` | true | EVD-0001, EVD-0002 |
| EVD-0004 | AC-0003 | WU3 | automated | This change, 30 times | cargo 1.100.1 | the test program of `lock.rs` | 0 | PASS | this PC only | false | none |
| EVD-0005 | AC-0003 | WU3 | automated | This change and the earlier receiver on one temporary folder | Node 26.15.1 | a script that lets each hold the lock before the other, and leaves a stale one | 0 | PASS | this PC only; each stops before the lock of the other, and the app recovers a stale one | true | none |

### Resolution Links

EVD-0003 resolves the failure that the tests showed before the code existed, and the race that they found in its first form.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0003 | undecided | pending | EVD-0003, EVD-0005 | Await the independent review, and the records of WU4 | none | Backend Engineer | none |

### Remaining Conditions

The independent review. WU4 proves the records of AC-0003 and decides it.

## Handoff

### Promotion Receipt

This Task promotes nothing.

### Next Owner

The Backend Engineer goes on with WU4, placing the notes.
