---
title: "Whole Run"
version: "0.1.0"
type: "sdlc/task"
status: "in-progress"
initial_authorization: "SPEC-0001-TSK-0001"
owner: "Backend Engineer"
updated: "2026-12-30"
layer: "specs"
artifact_id: "SPEC-0001-TSK-0007"
parent_ids: ["SPEC-0001-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
lifecycle: "draft"
---
# Whole Run

## Scope

### Objective and Parent

WU7 of the [Plan](../plan.md): one run from the settings to the signals. It proves AC-0009, AC-0011 and AC-0012, and what the earlier work units left of AC-0004, AC-0005, AC-0006, AC-0008 and AC-0010.

#### Related Documents

- [Spec](../spec.md)
- [Contract document](../02.contracts/data-model.md)
- [First Task](tsk-0001-module-and-item-ids.md)

### Inputs and Authority

#### Ownership

The Backend Engineer owns this Task. The Product Manager and the System Architect own the lines about the implementation in the requirement and the architecture.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | Behavior; high Review risk | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Plan authority and execution scope | Approved Spec and Plan | [First Task](tsk-0001-module-and-item-ids.md), Lifecycle Authorizations and Integration Authorization, which cover the seven work units |
| Earlier receiver | Its run and its settings check, read only | The operator's private checkout on this PC |

## Execution Log

### Work Performed

- 2026-12-30: `check_config` and `run`. The tests came first and failed against empty functions.
- 2026-12-30: The tests use a Gateway and a collector on this PC, a temporary Vault and synthetic reports. No real queue, token, Vault or signal was used.
- 2026-12-30: The code was broken in 17 places, one at a time. The tests noticed 16. The last one was a change of letter case that did nothing, because the real path has the case of the disk already; it is removed.
- 2026-12-30: The requirement and the architecture say what is implemented.

### Blockers and Decisions

- `check_config` returns every setting that breaks its rule, with its name and code and without its value. `run` takes only settings that passed.
- The rule for a bundle is stricter than the contract document 1.0.1 said, because the folder name becomes a part of a path. Version 1.0.2 states it, and the operator has to approve it before the merge.
- The volume is the drive of the real path. That is enough, because the settings refuse links, and a volume in a folder is one.
- A file that a stopped run left and that cannot be deleted now waits for the next run. The earlier receiver ended the run.
- A line of the log that ends early has all counts, also when they are zero.
- The code reads no environment variable at all, and a test holds that. So the variables of the earlier receiver need no test of their own.
- The app has to call `check_config` before each run, because folders can change. It must not turn on a log of the level TRACE, because `ureq` writes the token there. SPEC-0002 has to say both.
- The test for the other volume checks nothing on a PC with one drive.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0004, AC-0006, AC-0008, AC-0009, AC-0010, AC-0011, AC-0012 | WU7 | automated | The tests with empty functions | cargo 1.100.1 | `cargo test -p vault-receiver --test config --test run` | 101 | FAIL | `modules/vault-receiver/tests/`, 22 of 22 | true | none |
| EVD-0002 | AC-0004, AC-0006, AC-0008, AC-0009, AC-0010, AC-0011, AC-0012 | WU7 | automated | This change | cargo 1.100.1 | `cargo test -p vault-receiver` | 0 | PASS | `modules/vault-receiver/tests/` | true | EVD-0001 |

### Resolution Links

EVD-0002 resolves the failure that the tests showed before the code existed.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0004 | undecided | pending | EVD-0002 | Await the independent review | none | Backend Engineer | none |
| AC-0005 | undecided | pending | EVD-0002 | Await the independent review | none | Backend Engineer | none |
| AC-0006 | undecided | pending | EVD-0002 | Await the independent review | none | Backend Engineer | none |
| AC-0008 | undecided | pending | EVD-0002 | Await the independent review | none | Backend Engineer | none |
| AC-0009 | undecided | pending | EVD-0002 | Await the independent review | none | Backend Engineer | none |
| AC-0010 | undecided | pending | EVD-0002 | Await the independent review | none | Backend Engineer | none |
| AC-0011 | undecided | pending | EVD-0002 | Await the independent review | none | Backend Engineer | none |
| AC-0012 | undecided | pending | EVD-0002 | Await the independent review | none | Backend Engineer | none |

### Remaining Conditions

The independent review with a look at security, and the operator's approval of the contract document 1.0.2.

## Handoff

### Promotion Receipt

PRM-0001 is written in the architecture. Its receipt follows with the acceptance.

### Next Owner

The Backend Engineer goes on with SPEC-0002, the core of the app, once the operator has approved it.
