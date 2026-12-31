---
title: "Sending in the App"
version: "0.3.0"
type: "sdlc/task"
status: "in-progress"
owner: "Backend Engineer"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0008-TSK-0001"
parent_ids: ["SPEC-0008-PLAN-0001"]
initial_authorization: "SPEC-0008-TSK-0001"
scope: {"subject": "hy-home.receiver", "layer": "product"}
lifecycle: "draft"
---
# Sending in the App

## Scope

### Objective and Parent

WU1 of the [Plan](../plan.md): the app sends a PDF or an address that a person confirmed to the wiki, and reads the list of what was sent.

#### Related Documents

- [Spec](../spec.md)
- [PROD-AD-0001](../../../02.architecture/01.descriptions/0001-desktop-receiver.md)

### Inputs and Authority

#### Ownership

The Backend Engineer owns the code.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | behavior | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Review risk | high | [Independent Review](../../../00.workspace/04.quality/0004-independent-review.md) |
| Plan authority and execution scope | Approved Spec and Plan | Lifecycle Authorizations below |
| Final candidate | `35457071e2b2da4ff3a69774e0074a631f77e31e` | Verified head of pull request 43 |

#### Lifecycle Authorizations

The owner was asked, in Korean, whether to approve the requirement, the design, the Spec and the Plan for sending material as they are, and to make one pull request for the documents and two for the implementation, each merged into `main` when it passes review and checks. The answer on 2026-12-31 was "승인" (approved).

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| REQ-0003 1.1.0 | `docs/01.requirements/0003-wiki-desktop.md` | "승인" | Repository owner | EVD-0001 to EVD-0003 |
| PROD-AD-0001 2.1.0 | `docs/02.architecture/01.descriptions/0001-desktop-receiver.md` | "승인" | Repository owner | EVD-0002, EVD-0003 |
| SPEC-0008 | `docs/03.specs/0008-wiki-sending/spec.md` | "승인" | Repository owner | EVD-0001 to EVD-0003 |
| SPEC-0008-PLAN-0001 | `docs/03.specs/0008-wiki-sending/plan.md` | "승인" | Repository owner | EVD-0001 to EVD-0003 |
| SPEC-0008-TSK-0001 | This document, initial status `ready` | "승인" | Repository owner | EVD-0001 to EVD-0003 |

The request named these consequences: one PDF of at most 20 MB or one `https` address at a time; a dialog of Windows before each sending; no repetition when the result is unknown; one more token, used for sending only; older versions stay in the wiki, and the app deletes nothing; changed code of the window could still try to send a text inside an address, which a person has to refuse.

#### Integration Authorization

The same approval covers the merges into `main`, only when an independent review and the hosted checks pass. A connection to the real wiki, a real token and an installation are not covered.

## Execution Log

### Work Performed

- 2026-12-31: Requirement, design, Spec and Plan written, reviewed and approved by the owner.
- 2026-12-31: The tests came first. With the sending itself left out, ten of the new tests failed: five of the module and five of the app.
- 2026-12-31: `modules/wiki/src/library.rs` speaks with the wiki, and `src-tauri/src/domain/library.rs` lets a person choose, asks and sends. The dialogs come in as arguments, so no test opens one.
- 2026-12-31: `modules/https-client` got one more function, which sends bytes of a given media type. The tests of the receiver pass unchanged, except for the line that names the new token.
- 2026-12-31: Fourteen faults were put into the code one after another. The tests noticed thirteen, and the last one after one more case was added.
- 2026-12-31: After the reviews the dialogs name the project first and the long text last, a space after a space is written out, and the app leaves out a project whose name is blank, has control characters or is longer than 200 characters.

### Blockers and Decisions

- The wiki confirmed that the right to add documents is enough to read the list, that a changed PDF is kept beside the old one, and that it drops what follows `#` in an address.
- After the last review only optional remarks of that review were applied: the notices of both dialogs and the button that opens a document became part of the criteria, and names in the list write out characters that cannot be seen.
- The tests of the app stand in `src-tauri/tests/library.rs`, not in `wiki.rs` as the Spec names it, because each of the two files is long already.
- The client does not tell a connection that never stood from one that broke, so both are `SENT_UNKNOWN` after the rights were read. The Spec asks for this where it is not certain.
- The client reads an answer only after it wrote the whole file. A refusal that comes earlier, such as `TOO_SLOW`, can therefore show as `SENT_UNKNOWN`. How the real wiki closes a connection is to be looked at before the connection.
- A refusal counts without the header of the contract, because only a 202 needs it.
- The Plan asks that the development app sends to the mock wiki in this work unit. That moves to SPEC-0008-TSK-0002, because without a screen nothing calls the commands. Until then the real dialogs for the file and the question are unproven. An address of 2,048 characters is to be tried there too.
- Remaining risk: changed code of the window can open the question again after each no, and can influence when it appears and where its buttons land. The default button is the one that cancels, and saving the settings and opening a link have the same risk.
- This Task is the sole decision owner for AC-0001 and contributes qualified WU1 evidence for AC-0002 through AC-0006 and AC-0008, whose sole decision owner is `SPEC-0008-TSK-0002`.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | review | The first drafts of the documents | independent read-only reviewer | review | n/a | FAIL | [finding: adds-only-is-false], [finding: unknown-after-send], [finding: token-warning], [finding: which-token], [finding: codes-not-listed], [finding: dialog-and-link-risk], [finding: architecture-owner] | true | none |
| EVD-0002 | AC-0001 | WU1 | review | The corrected drafts | the same reviewer | review | n/a | PASS | all findings closed | true | EVD-0001 |
| EVD-0003 | AC-0001 | WU1 | review | The drafts with the answers of the wiki | the same reviewer | review | n/a | PASS | no must-fix finding | true | none |
| EVD-0004 | AC-0001, AC-0002, AC-0003, AC-0004, AC-0005, AC-0006, AC-0008 | WU1 | automated | The code with the sending left out | cargo 1.100.1 | `cargo test --locked -p wiki -p https-client -p hy_home_receiver --no-fail-fast` | 101 | FAIL | `modules/wiki/tests/library.rs`, `src-tauri/tests/library.rs` | true | none |
| EVD-0005 | AC-0001, AC-0002, AC-0003, AC-0004, AC-0005, AC-0006, AC-0008 | WU1 | review | The first version, uncommitted | independent read-only reviewer | review | n/a | PASS | six optional remarks, four of them about the tests | true | none |
| EVD-0006 | AC-0002, AC-0005, AC-0006 | WU1 | review | The first version, uncommitted | independent read-only security reviewer | review | n/a | PASS | four optional remarks about the dialogs and the names | true | none |
| EVD-0007 | AC-0001, AC-0002, AC-0003, AC-0004, AC-0005, AC-0006, AC-0008 | WU1 | automated | The version after the reviews, uncommitted | cargo and clippy 1.100.1 | `cargo clippy --locked --workspace --all-targets -- -D warnings` and `cargo test --locked --workspace --no-fail-fast` | 0 | PASS | `modules/*/tests/`, `src-tauri/tests/` | true | EVD-0004 |
| EVD-0008 | AC-0001, AC-0002, AC-0003, AC-0004, AC-0005, AC-0006, AC-0008 | WU1 | review | The version after the reviews, uncommitted | the reviewers of EVD-0005 and EVD-0006 | review | n/a | PASS | no must-fix finding in the code or in this record | true | none |
| EVD-0009 | AC-0001; AC-0002; AC-0003; AC-0004; AC-0005; AC-0006; AC-0008 | WU1 | automated | Pull request 43 at `35457071e2b2da4ff3a69774e0074a631f77e31e` | GitHub Actions, windows-latest | `python scripts/project/checks.py run --stage pr --installed` | 0 | PASS | run 52925446983, Checks (windows) | true | none |

### Resolution Links

EVD-0002 confirms the corrections after EVD-0001. EVD-0007 resolves the automated RED failure EVD-0004 for the same WU1 criteria and guarantee: `EVD-0007` ran `--workspace` clippy and tests (a superset covering the `wiki`, `https-client`, and `hy_home_receiver` crates tested in `EVD-0004`), and independent review `EVD-0008` confirmed that `EVD-0007` closed `EVD-0004`.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0007; EVD-0008; EVD-0009 | The sending is proven in WU1 tests, independent reviews, and hosted PR 43 checks; closes in the PR 45 record-only commit | none | Backend Engineer | none |

### Remaining Conditions

Record final acceptance and completion in the PR 45 record-only closing commit once the aligned head passes hosted checks. AC-0002 through AC-0006 and AC-0008 are decided in SPEC-0008-TSK-0002 using qualified WU1 evidence from this Task.

## Handoff

### Promotion Receipt

This Task promotes nothing. PRM-0001 belongs to SPEC-0008-TSK-0002.

### Next Owner

Closes together with SPEC-0008-TSK-0002 in the PR 45 record-only commit.
