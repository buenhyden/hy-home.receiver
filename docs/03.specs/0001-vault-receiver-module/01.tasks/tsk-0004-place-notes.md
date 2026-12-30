---
title: "Placing Notes"
version: "0.1.0"
type: "sdlc/task"
status: "in-progress"
initial_authorization: "SPEC-0001-TSK-0001"
owner: "Backend Engineer"
updated: "2026-12-30"
layer: "specs"
artifact_id: "SPEC-0001-TSK-0004"
parent_ids: ["SPEC-0001-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
lifecycle: "draft"
---
# Placing Notes

## Scope

### Objective and Parent

WU4 of the [Plan](../plan.md): one report goes into the Vault without a loss of what a person wrote, also after a stop. It proves AC-0002, the records and the round trip of AC-0003, AC-0004 without the next report, AC-0005, and AC-0006 up to the note.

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
| Earlier receiver | Its code that places a note, read only | The operator's private checkout on this PC |

## Execution Log

### Work Performed

- 2026-12-30: `place` with `Report::read` and `Places::place`. The tests came first and failed against an empty function.
- 2026-12-30: `insert_block` asks for the whole block of the first run in the body, as SPEC-0001-TSK-0002 left it to this Task.
- 2026-12-30: The app and the earlier receiver got the same reports and the same edits of a person, in random order, in temporary folders. No real Vault was used.

### Blockers and Decisions

- `Report::read` checks the whole item, its address and its time among them, before anything of it reaches a path or a note.
- The contract document 1.0.1 describes `FRONTMATTER_CHANGED` as the code behaves: it also covers a front matter without an end and a block that begins in it. The operator has to approve it before the merge.
- A note or a record that is no UTF-8 text gives `FILESYSTEM` or `STATE_INVALID` and stays as it is.
- Windows can deny the replacement of a file for a moment. The report then stays in the queue with `FILESYSTEM`, the note stays as it was, and the next run goes on from `pending`. There is no retry within a run.
- An editor that saves between the last check and the rename loses that change, as with the earlier receiver. The time between them is that of one system call.
- `PARSE_FAILED` belongs to the acknowledgement, so WU7 gives it.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0002, AC-0004, AC-0005, AC-0006 | WU4 | automated | The tests with an empty function | cargo 1.100.1 | `cargo test -p vault-receiver` | 101 | FAIL | `modules/vault-receiver/tests/place.rs`, 13 of 13; `tests/note_vectors.rs`, 1 of 4 | true | none |
| EVD-0002 | AC-0002, AC-0004, AC-0005, AC-0006 | WU4 | automated | This change | cargo 1.100.1 | `cargo test -p vault-receiver` | 0 | PASS | `modules/vault-receiver/tests/place.rs`, `modules/vault-receiver/tests/note_vectors.rs` | true | EVD-0001 |
| EVD-0003 | AC-0002, AC-0003 | WU4 | automated | This change and the earlier receiver, 8693 reports in 1363 random sequences: one Vault for each and one for both in turn | Node 26.15.1 | a script that compares every result, note and record | 0 | PASS | this PC only; equal but for 5 moments in which Windows denied one of them the replacement of a file; the repeated sequence had none at the same place | true | none |

### Resolution Links

EVD-0002 resolves the failure that the tests showed before the code existed.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0002 | undecided | pending | EVD-0002, EVD-0003 | Await the independent review | none | Backend Engineer | none |
| AC-0003 | undecided | pending | EVD-0003 and SPEC-0001-TSK-0003 | Await the independent review | none | Backend Engineer | none |
| AC-0004 | undecided | pending | EVD-0002 | Await the independent review, and the next report of WU7 | none | Backend Engineer | none |
| AC-0005 | undecided | pending | EVD-0002 | Await the independent review, and the acknowledgement of WU7 | none | Backend Engineer | none |
| AC-0006 | undecided | pending | EVD-0002 | Await the independent review, and the acknowledgement of WU7 | none | Backend Engineer | none |

### Remaining Conditions

The independent review, and the operator's approval of the contract document 1.0.1.

## Handoff

### Promotion Receipt

This Task promotes nothing.

### Next Owner

The Backend Engineer goes on with WU5, the connection to the Gateway.
