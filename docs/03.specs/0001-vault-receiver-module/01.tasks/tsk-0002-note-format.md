---
title: "Note Format"
version: "0.1.0"
type: "sdlc/task"
status: "in-progress"
initial_authorization: "SPEC-0001-TSK-0001"
owner: "Backend Engineer"
updated: "2026-12-30"
layer: "specs"
artifact_id: "SPEC-0001-TSK-0002"
parent_ids: ["SPEC-0001-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
lifecycle: "draft"
---
# Note Format

## Scope

### Objective and Parent

WU2 of the [Plan](../plan.md): the text of a report becomes the text of a note of format 1, with its synchronized blocks and corrections. It decides AC-0013 and proves the text part of AC-0002. It reads and writes no file.

#### Related Documents

- [Spec](../spec.md)
- [First Task](tsk-0001-module-and-item-ids.md)

### Inputs and Authority

#### Ownership

The Backend Engineer owns this Task.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | Behavior; medium Review risk | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Plan authority and execution scope | Approved Spec and Plan | [First Task](tsk-0001-module-and-item-ids.md), Lifecycle Authorizations and Integration Authorization, which cover the seven work units |
| Earlier receiver | Its note code at the approved commit, read only | The operator's private checkout on this PC |

## Execution Log

### Work Performed

- 2026-12-30: `note` (run IDs, note, blocks, corrections), `report` (lines, headings, items) and `text` (inert text, links). The tests came first and failed against an empty converter.
- 2026-12-30: A comparison program outside the repository gave random synthetic reports, addresses and mail lines to both receivers. The reports hold white space and line ends of every kind, composed and decomposed Hangul, emoji and other characters above U+FFFF, tables, fences, links and lines around each bound.
- 2026-12-30: The comparison was tested with five rules broken on purpose; it found each of them.

### Blockers and Decisions

- Every rule with look-around sees only a few neighbouring characters, so it is written out. The standard `regex` package replaces `fancy-regex`: no search can end with a backtracking error, and no report is lost to one. Spec and Plan 1.0.1 say so.
- Known differences of an item ID, all in the `url` package and all in addresses that no report is expected to hold: a path segment such as `C:` or `C|` before `..`, and a host such as `xn--a.com` that is no valid encoding, which is refused here.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0002 | WU2 | automated | The tests with an empty converter | cargo 1.100.1 | `cargo test -p vault-receiver --test note_vectors` | 101 | FAIL | `modules/vault-receiver/tests/note_vectors.rs` | true | none |
| EVD-0002 | AC-0002 | WU2 | automated | This change: 12 cases with every step | cargo 1.100.1 | `cargo test -p vault-receiver` | 0 | PASS | `modules/vault-receiver/` | true | EVD-0001 |
| EVD-0003 | AC-0013 | WU2 | automated | 682,275 random synthetic inputs in four runs | Node 26.15.1 and a release build | comparison program with seeds 1, 22, 333 and 4444 | 0 | PASS | this PC only; no difference | true | none |
| EVD-0004 | AC-0013 | WU2 | automated | 23 unusual addresses | Node 26.15.1 and a release build | comparison program | 0 | FAIL | this PC only; the three known differences above | false | none |
| EVD-0005 | none | WU2 | automated | 17 lines of 200,000 characters that repeat one mark | a release build | comparison program with a clock | 0 | PASS | this PC only; each below 0.6 s | false | none |

### Resolution Links

EVD-0002 resolves the failure that the tests showed before the code existed. EVD-0004 stays open as a known difference.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0013 | undecided | pending | EVD-0003, EVD-0004 | Await the independent review | none | Backend Engineer | none |

### Remaining Conditions

The independent review. WU4 decides AC-0002 with the state records.

## Handoff

### Promotion Receipt

This Task promotes nothing.

### Next Owner

The Backend Engineer goes on with WU3, the lock.
