---
title: "Gateway"
version: "0.2.0"
type: "sdlc/task"
status: "in-progress"
initial_authorization: "SPEC-0001-TSK-0001"
owner: "Backend Engineer"
updated: "2026-12-30"
layer: "specs"
artifact_id: "SPEC-0001-TSK-0005"
parent_ids: ["SPEC-0001-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
lifecycle: "draft"
---
# Gateway

## Scope

### Objective and Parent

WU5 of the [Plan](../plan.md): the module speaks with the Gateway over HTTPS, and each failure becomes its code of the contract document. It proves AC-0007.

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
| Earlier receiver | Its transport code, read only | The operator's private checkout on this PC |

## Execution Log

### Work Performed

- 2026-12-30: `gateway` with `Client`, `Gateway::list` and `Gateway::ack`. The tests came first and failed against empty functions.
- 2026-12-30: The tests speak real TLS with a server on this PC. No real Gateway, token or queue was used.
- 2026-12-30: `place` refuses a note that is itself a link that leads nowhere, as the second review of pull request 9 proposed.
- 2026-12-30: The independent review of pull request 10 asked for changes. A CA file could lose an authority without a word, because the reader of such files skips a part that it does not know. Now such a file is refused. The tests also cover a break in the handshake, a time limit within the body, a cut chunk and an interim answer.

### Blockers and Decisions

- `ureq` runs without its default features, because they bring `aws-lc`, a large C library. The Spec names `ring`. The module names `rustls` directly to choose `ring` and to know a refused certificate from a broken connection; it is the package that `ureq` uses anyway. The Spec called it a package for tests only; Spec 1.3.2 corrects that, and the operator has to approve it before the merge.
- `rustls` marks its `ring` provider as deprecated since 0.23.48, because it has no post-quantum key exchange. The operator decides about a change to `aws-lc` when it is due.
- The system decides nothing here: no proxy, no redirect, no idle connection, no certificate store of Windows and no environment variable.
- A CA file with a part that is no certificate is refused as a whole. Else an authority would be missing without a word.
- An answer that is no HTTP gives `INVALID_RESPONSE` and ends the run. The earlier receiver tried it again as `OFFLINE`.
- Two more results differ from the earlier receiver. A TLS error after the handshake gives `TLS` and ends the run, where it was tried again. An answer without a length that ends early gives `INVALID_RESPONSE`, because its end cannot be told from a whole one. Neither can become a success.
- `ureq` writes the head of a request, with the token, to a log of the level TRACE. Nothing in this repository collects such a log. The app must not turn it on; SPEC-0002 has to say so.
- WU7 checks the address before it is used: an address with user information names another host than it seems to.
- A list takes only 200, as the contract document says. The earlier receiver took 201 too.
- The test for the dead link needs a right that a usual account does not have. It checks nothing on such a PC, and fails in the hosted checks if it cannot make the link.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0007 | WU5 | automated | The tests with empty functions | cargo 1.100.1 | `cargo test -p vault-receiver --test gateway` | 101 | FAIL | `modules/vault-receiver/tests/gateway.rs`, 12 of 12 | true | none |
| EVD-0002 | AC-0007 | WU5 | automated | This change | cargo 1.100.1 | `cargo test -p vault-receiver` | 0 | PASS | `modules/vault-receiver/tests/gateway.rs` | true | EVD-0001 |
| EVD-0003 | AC-0007 | WU5 | automated | This change, 6 times, and once with a dead proxy in the environment | cargo 1.100.1 | the test program of `gateway.rs` | 0 | PASS | this PC only | false | none |
| EVD-0004 | AC-0007 | WU5 | review | Pull request 10 at `d2d8a2a` | independent read-only code reviewer | review | n/a | FAIL | a CA file could lose an authority; the Spec named `rustls` for tests only | true | none |
| EVD-0005 | AC-0007 | WU5 | automated | The added tests on the code of `d2d8a2a` | cargo 1.100.1 | `cargo test -p vault-receiver --test gateway` | 101 | FAIL | 1 of 13 | true | none |
| EVD-0006 | AC-0007 | WU5 | automated | This change | cargo 1.100.1 | `cargo test -p vault-receiver` | 0 | PASS | `modules/vault-receiver/tests/gateway.rs` | true | EVD-0005 |

### Resolution Links

EVD-0002 resolves the failure that the tests showed before the code existed, and EVD-0006 that of the added test. EVD-0004 waits for the next review.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0007 | undecided | pending | EVD-0002, EVD-0004, EVD-0006 | Await the independent review | none | Backend Engineer | none |

### Remaining Conditions

The independent review of the corrections, and the operator's approval of Spec 1.3.2.

## Handoff

### Promotion Receipt

This Task promotes nothing.

### Next Owner

The Backend Engineer goes on with WU6, the signals.
