---
title: "Sending in the App"
version: "0.1.0"
type: "sdlc/task"
status: "ready"
initial_authorization: "SPEC-0008-TSK-0001"
owner: "Backend Engineer"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0008-TSK-0001"
parent_ids: ["SPEC-0008-PLAN-0001"]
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
| Change kind | Feature | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Review risk | high | [Independent Review](../../../00.workspace/04.quality/0004-independent-review.md) |
| Plan authority and execution scope | Approved Spec and Plan | Lifecycle Authorizations below |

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

### Blockers and Decisions

- The wiki confirmed that the right to add documents is enough to read the list, that a changed PDF is kept beside the old one, and that it drops what follows `#` in an address.
- After the last review only optional remarks of that review were applied: the notices of both dialogs and the button that opens a document became part of the criteria, and names in the list write out characters that cannot be seen.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | review | The first drafts of the documents | independent read-only reviewer | review | n/a | FAIL | [finding: adds-only-is-false], [finding: unknown-after-send], [finding: token-warning], [finding: which-token], [finding: codes-not-listed], [finding: dialog-and-link-risk], [finding: architecture-owner] | true | none |
| EVD-0002 | AC-0001 | WU1 | review | The corrected drafts | the same reviewer | review | n/a | PASS | all findings closed | true | EVD-0001 |
| EVD-0003 | AC-0001 | WU1 | review | The drafts with the answers of the wiki | the same reviewer | review | n/a | PASS | no must-fix finding | true | none |

### Resolution Links

EVD-0002 confirms the corrections after EVD-0001.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | none | The implementation follows | none | Backend Engineer | none |
| AC-0002 | undecided | pending | none | The implementation follows | none | Backend Engineer | SPEC-0008-TSK-0002 |
| AC-0003 | undecided | pending | none | The implementation follows | none | Backend Engineer | SPEC-0008-TSK-0002 |
| AC-0004 | undecided | pending | none | The implementation follows | none | Backend Engineer | SPEC-0008-TSK-0002 |
| AC-0005 | undecided | pending | none | The implementation follows | none | Backend Engineer | SPEC-0008-TSK-0002 |
| AC-0006 | undecided | pending | none | The implementation follows | none | Backend Engineer | SPEC-0008-TSK-0002 |
| AC-0008 | undecided | pending | none | The implementation follows | none | Backend Engineer | SPEC-0008-TSK-0002 |

### Remaining Conditions

The implementation, its tests, the review and the hosted checks.

## Handoff

### Promotion Receipt

This Task promotes nothing. PRM-0001 belongs to SPEC-0008-TSK-0002.

### Next Owner

The Backend Engineer implements this work unit, and the Frontend Engineer goes on with SPEC-0008-TSK-0002.
