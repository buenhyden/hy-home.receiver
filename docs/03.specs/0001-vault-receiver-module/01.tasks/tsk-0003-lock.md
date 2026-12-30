---
title: "Lock"
version: "1.0.0"
type: "sdlc/task"
status: "completed"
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
| Change kind | Behavior; high Review risk | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Plan authority and execution scope | Approved Spec and Plan | [First Task](tsk-0001-module-and-item-ids.md), Lifecycle Authorizations and Integration Authorization, which cover the seven work units |
| Earlier receiver | Its lock code, read only | The operator's private checkout on this PC |

## Execution Log

### Work Performed

- 2026-12-30: `lock` with `Lock::acquire`. The tests came first and failed against an empty lock.
- 2026-12-30: The test in which eight threads recover one stale lock found that Windows denies access for the moment in which another run deletes its file. `create` now waits for that moment, at most 0.2 s.
- 2026-12-30: Both receivers worked on one temporary folder. No real Vault was used.
- 2026-12-30: The independent review of pull request 8 asked for changes. The earlier receiver could delete a living lock of the app after a change of the clock; a script with both receivers showed it. Now nobody can delete or rename a lock that is held. The tests for the crash and for the eight threads became stricter.
- 2026-12-30: Pull request 8 merged into `main` as `7567944` after the second review and the checks.

### Blockers and Decisions

- The holder keeps the file open with `FILE_FLAG_DELETE_ON_CLOSE`, so Windows deletes it with the last handle. The earlier receiver ends after each run, but the app goes on: a deletion that failed would leave a lock with the living process of the app and stop every run until its restart. A release also needs no comparison with the file it created, and a crash leaves no lock.
- The recovery deletes through the handle whose content it judged, so it cannot delete the new lock of another run.
- The files and their form are those of the contract document. A lock of the earlier receiver, or of a PC that lost its power, is recovered by its rules.
- While the app holds the lock, others may only read it. The rule for a stale lock compares two clocks, and a change of the clock can make a living lock look stale.
- Known limit of the changeover: the earlier receiver closes its lock file while it works, so the app could take that lock for a stale one after such a change of the clock. The rule of the contract document allows it, and the two receivers are not meant to run together.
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
| EVD-0006 | AC-0003 | WU3 | review | Pull request 8 at `5c52ec4` | independent read-only code reviewer | review | n/a | FAIL | the earlier receiver could delete a held lock | true | none |
| EVD-0007 | AC-0003 | WU3 | automated | The stricter tests on the code of `5c52ec4` | cargo 1.100.1 | `cargo test -p vault-receiver --test lock` | 101 | FAIL | `no_one_can_delete_a_held_lock` | true | none |
| EVD-0008 | AC-0003 | WU3 | automated | This change, once with all tests and 30 times with those of the lock | cargo 1.100.1 | `cargo test -p vault-receiver` | 0 | PASS | `modules/vault-receiver/tests/lock.rs` | true | EVD-0007 |
| EVD-0009 | AC-0003 | WU3 | automated | This change and the earlier receiver on one temporary folder, also with a changed clock | Node 26.15.1 | the script of EVD-0005 and one for the clock | 0 | PASS | this PC only; without the correction both held the lock after the change of the clock, with it the earlier one stops | true | none |
| EVD-0010 | AC-0003 | WU3 | review | Pull request 8 at `7776291` | independent read-only code reviewer | review | n/a | PASS | no blocking finding | true | EVD-0006 |
| EVD-0011 | AC-0003 | WU3 | automated | Pull request 8 at `7776291` | GitHub Actions, windows-latest | `python scripts/project/checks.py run --stage pr` and the scan tests | 0 | PASS | Checks (windows) of pull request 8 | true | none |

### Resolution Links

EVD-0003 resolves the failure that the tests showed before the code existed, and the race that they found in its first form. EVD-0008 resolves the stricter tests. EVD-0010 resolves the findings of the first review.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0003 | undecided | pending | EVD-0003, EVD-0005, EVD-0008 to EVD-0011 | The lock is proven; the records are not written yet | none | Backend Engineer | SPEC-0001-TSK-0004 |

### Remaining Conditions

None for this Task. WU4 proves the records of AC-0003 and decides it.

## Handoff

### Promotion Receipt

This Task promotes nothing.

### Next Owner

The Backend Engineer goes on with SPEC-0001-TSK-0004.
