---
title: "Wiki Module"
version: "1.0.0"
type: "sdlc/task"
status: "completed"
initial_authorization: "SPEC-0003-TSK-0002"
owner: "Backend Engineer"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0003-TSK-0002"
parent_ids: ["SPEC-0003-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
lifecycle: "draft"
---
# Wiki Module

## Scope

### Objective and Parent

WU2 of the [Plan](../plan.md): `modules/wiki` searches the wiki, asks for an answer, and reads evidence and documents, against a server on this PC. It proves the parts of AC-0001, AC-0002, AC-0003, AC-0009 and AC-0012 that need no window.

#### Related Documents

- [Spec](../spec.md)
- [SPEC-0003-TSK-0001](tsk-0001-shared-https-client.md)

### Inputs and Authority

#### Ownership

The Backend Engineer owns the code.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | New behavior; medium Review risk | [Plan](../plan.md) |
| Plan authority and execution scope | Approved Spec and Plan | [SPEC-0003-TSK-0001](tsk-0001-shared-https-client.md) |
| Contract | The seven routes of the wiki that this Spec uses, contract 1 | The wiki at the commit that its owner approved as the base; every required field and the header `Wiki-Contract` were compared with its server code |

#### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0003-TSK-0002 | This document, initial status `ready` | The approval that SPEC-0003-TSK-0001 quotes: "승인" (approved), which includes the start of the implementation | Repository owner | [SPEC-0003-TSK-0001](tsk-0001-shared-https-client.md) |

## Execution Log

### Work Performed

- 2026-12-31: The tests came first. While the module sent nothing, 14 of 15 failed. The test of bad values, which passes without a request, was seen to fail while the check of values was switched off.
- 2026-12-31: `src/types.rs` holds what the screens use of the answers. An unknown value becomes `Unknown`; a missing field is an error, also where it may be null, because a missing end date would show an earlier version as the present one.
- 2026-12-31: After the review `evidence` names its argument after the document, and tests were added for the largest values, unknown values, the time of an answer, a CA file on the disk and the path of a file.
- 2026-12-31: The test of a faulty CA file found a defect of the shared check of paths: it added a backslash to the name of an existing file, which can then not be opened. It is corrected in `modules/https-client/src/check.rs`. The receiver was not affected, because it opens the path as it was entered and uses the checked one only to compare places.

### Blockers and Decisions

- A day goes to the wiki as `YYYY-MM-DD`. The wiki takes it as its end in Korea, and today as now; a time made here would lie in the future for today.
- A scope is always named, as one project or as everything, so a missing project never becomes a search of everything.
- `AUTH_UNAVAILABLE` and `AUTH_UNCONFIGURED` are known codes too. The server raises them where it handles the login; a request with a token is not expected to meet them.
- `.agents/config/stack-profile-bindings.json` is outside the scope of the Plan, as in TSK-0001: it needs the paths of the new crate.
- The test server of the receiver serves both modules from its present place. It moves when a third user needs it.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001, AC-0002, AC-0003, AC-0009, AC-0012 | WU2 | automated | The module without requests | cargo 1.100.1 | `cargo test -p wiki --test wiki` | 101 | FAIL | `modules/wiki/tests/wiki.rs` | true | none |
| EVD-0002 | AC-0001, AC-0002, AC-0003, AC-0009, AC-0012 | WU2 | automated | This change | cargo 1.100.1 | `cargo test --locked --workspace` | 0 | PASS | `modules/*/tests/`, `src-tauri/tests/` | true | EVD-0001 |
| EVD-0003 | none | WU2 | automated | This change | clippy 1.100.1 | `cargo clippy --locked --workspace --all-targets -- -D warnings` | 0 | PASS | terminal | true | none |
| EVD-0004 | none | WU2 | review | The first version, uncommitted | independent read-only reviewer | review | n/a | PASS | a misleading parameter name and missing tests, corrected here | true | none |
| EVD-0005 | AC-0001, AC-0003 | WU2 | automated | The corrected defect put back, the path of a file, and one fault put in, the usual time limit for an answer | cargo 1.100.1 | `cargo test --locked --no-fail-fast -p https-client --test check -p wiki --test wiki` | 101 | FAIL | four tests | true | none |
| EVD-0006 | AC-0001, AC-0003 | WU2 | automated | This change | cargo 1.100.1 | `cargo test --locked -p wiki -p https-client -p vault-receiver` | 0 | PASS | `modules/*/tests/` | true | EVD-0005 |
| EVD-0007 | AC-0001, AC-0002, AC-0003, AC-0009, AC-0012 | WU2 | automated | `4b6f437`, with `main` merged in | cargo 1.100.1 | `cargo test --locked --workspace` | 0 | PASS | `modules/*/tests/`, `src-tauri/tests/` | true | none |
| EVD-0008 | none | WU2 | automated | `4b6f437`, with `main` merged in | clippy 1.100.1 | `cargo clippy --locked --workspace --all-targets -- -D warnings` | 0 | PASS | terminal | true | none |
| EVD-0009 | none | WU2 | review | `4b6f437` | independent read-only reviewer | review | n/a | PASS | inexact words in EVD-0005, corrected here | true | none |
| EVD-0010 | AC-0001, AC-0002, AC-0003, AC-0009, AC-0012 | WU2 | automated | Pull request 31 at `630e6df` | GitHub Actions, windows-latest | `python scripts/project/checks.py run --stage pr` and the script tests | 0 | PASS | Checks (windows) of pull request 31, run 52900941681 | true | none |

### Resolution Links

EVD-0002 resolves the failure that the tests showed before the module sent requests. EVD-0006 resolves the failure that showed what the added tests catch.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0002 | Proven for the receiver and the module; the whole app is checked last | none | Backend Engineer | SPEC-0003-TSK-0005 |
| AC-0002 | undecided | pending | EVD-0002 | The answers are proven; the screen belongs to WU4 | none | Backend Engineer | SPEC-0003-TSK-0004 |
| AC-0003 | undecided | pending | EVD-0002 | The request is proven; one at a time and the question of Windows belong to WU3 | none | Backend Engineer | SPEC-0003-TSK-0003 |
| AC-0009 | undecided | pending | EVD-0002 | The module is proven; the words on the screen belong to WU4 | none | Backend Engineer | SPEC-0003-TSK-0004 |
| AC-0012 | undecided | pending | EVD-0002 | The codes are proven; the app belongs to WU3 | none | Backend Engineer | SPEC-0003-TSK-0003 |

### Remaining Conditions

None for this Task. The open parts of the criteria belong to the Tasks named above.

## Handoff

### Promotion Receipt

This Task promotes nothing. SPEC-0003-TSK-0005 promotes the border of the module.

### Next Owner

The Backend Engineer goes on with SPEC-0003-TSK-0003: settings, token, commands and dialogs.
