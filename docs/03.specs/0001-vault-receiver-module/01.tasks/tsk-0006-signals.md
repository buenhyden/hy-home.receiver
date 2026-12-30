---
title: "Signals"
version: "1.0.0"
type: "sdlc/task"
status: "completed"
initial_authorization: "SPEC-0001-TSK-0001"
owner: "Backend Engineer"
updated: "2026-12-30"
layer: "specs"
artifact_id: "SPEC-0001-TSK-0006"
parent_ids: ["SPEC-0001-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
lifecycle: "draft"
---
# Signals

## Scope

### Objective and Parent

WU6 of the [Plan](../plan.md): the module tells the collector how a run and a backup ended. It proves the names, values and delete condition of AC-0008.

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
| Earlier receiver | Its signal code, read only | The operator's private checkout on this PC |

## Execution Log

### Work Performed

- 2026-12-30: `signal` with `Signals::send_run` and `Signals::send_backup`. The tests came first and failed against functions that send nothing.
- 2026-12-30: The tests use a collector on this PC. No real collector, token or signal was used.
- 2026-12-30: The independent review passed. It found that a slow machine could make one test fail or check nothing, so the test now decides when the collector answers.
- 2026-12-30: Pull request 11 merged into `main` as `6c618c1` after the review and the checks.

### Blockers and Decisions

- A backup file that lacks one of the three gauges, or holds text in one, sends nothing and stays. The earlier receiver sent what the file held.
- After a 2xx answer a file that cannot be read stays. The earlier receiver deleted it. The contract document says that such a file stays.
- Between the last look at the backup file and its deletion a backup can end. Its signal is then lost, as with the earlier receiver, and the next backup sends its own.
- WU7 proves the rest of AC-0008: no run signal behind a lock, no request without an address, and no effect on the result.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0008 | WU6 | automated | The tests with functions that send nothing | cargo 1.100.1 | `cargo test -p vault-receiver --test signal` | 101 | FAIL | `modules/vault-receiver/tests/signal.rs`, 6 of 6 | true | none |
| EVD-0002 | AC-0008 | WU6 | automated | This change | cargo 1.100.1 | `cargo test -p vault-receiver` | 0 | PASS | `modules/vault-receiver/tests/signal.rs` | true | EVD-0001 |
| EVD-0003 | AC-0008 | WU6 | review | `d8f8c2b` with `b77268e` | independent read-only code reviewer | review | n/a | PASS | no blocking finding | true | none |
| EVD-0004 | AC-0008 | WU6 | automated | Pull request 11 at `f22d397` | GitHub Actions, windows-latest | `python scripts/project/checks.py run --stage pr` and the scan tests | 0 | PASS | Checks (windows) of pull request 11 | true | none |

### Resolution Links

EVD-0002 resolves the failure that the tests showed before the code existed.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0008 | undecided | pending | EVD-0002, EVD-0003, EVD-0004 | The names, the values and the deletion are proven; the run belongs to WU7 | none | Backend Engineer | SPEC-0001-TSK-0007 |

### Remaining Conditions

None here. SPEC-0001-TSK-0007 decides AC-0008.

## Handoff

### Promotion Receipt

This Task promotes nothing.

### Next Owner

The Backend Engineer goes on with SPEC-0001-TSK-0007.
