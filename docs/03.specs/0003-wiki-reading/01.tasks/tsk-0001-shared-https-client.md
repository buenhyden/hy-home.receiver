---
title: "Shared HTTPS Client"
version: "1.0.0"
type: "sdlc/task"
status: "completed"
initial_authorization: "SPEC-0003-TSK-0001"
owner: "Backend Engineer"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0003-TSK-0001"
parent_ids: ["SPEC-0003-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
lifecycle: "draft"
---
# Shared HTTPS Client

## Scope

### Objective and Parent

WU1 of the [Plan](../plan.md): the HTTPS client and the checks of an address, a token and a local path live in `modules/https-client`, and the receiver works as before. It proves the part of AC-0001 that needs no wiki.

#### Related Documents

- [Spec](../spec.md)
- [PROD-ADR-0002](../../../02.architecture/02.decisions/0002-shared-https-client.md)

### Inputs and Authority

#### Ownership

The Backend Engineer owns the code. The Governance Architect owns the index of the stage, and Docs Governance the number in the Registry.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | Refactoring with one addition, the headers of an answer; high Review risk, because the code carries tokens | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Plan authority and execution scope | Approved Spec and Plan | Lifecycle Authorizations below |
| Client | `modules/vault-receiver/src/gateway.rs` and `config.rs` on `main` | SPEC-0001 |

#### Lifecycle Authorizations

The owner was asked, in Korean, whether to approve the requirement of the wiki, the structural decision, the first Spec and its Plan and the list of files to move, and to start the implementation, with merges into `main` only for pull requests that pass review and checks. The answer on 2026-12-31 was "승인" (approved).

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| REQ-0003 | `docs/01.requirements/0003-wiki-desktop.md` | "승인" | Repository owner | EVD-0001 to EVD-0003 |
| PROD-ADR-0002 | `docs/02.architecture/02.decisions/0002-shared-https-client.md` | "승인" | Repository owner | EVD-0001 to EVD-0003 |
| SPEC-0003 | `docs/03.specs/0003-wiki-reading/spec.md` | "승인" | Repository owner | EVD-0001 to EVD-0003 |
| SPEC-0003-PLAN-0001 | `docs/03.specs/0003-wiki-reading/plan.md` | "승인" | Repository owner | EVD-0001 to EVD-0003 |
| SPEC-0003-TSK-0001 | This document, initial status `ready` | "승인" | Repository owner | EVD-0001 to EVD-0003 |

The request named five consequences:

1. The HTTPS client and its checks leave the receiver and serve both modules.
2. Windows asks before a link leaves the app and before each question to another company's model.
3. A search of a past day finds documents only.
4. No new package.
5. The text-size buttons of the document view are 36 units on wide windows.

The approved files of the wiki's web frontend, of which only the parts for this Spec move, with general names in place of private ones:

- `app/page.tsx`, `app/documents/[id]/page.tsx`
- `components/`: `answer`, `evidence`, `reader`, `parts`, `render.worker.ts`
- `lib/`: `answer`, `markdown`, `show`, `types`
- tests: `answer`, `beside`, `markdown`, `show`

#### Integration Authorization

The standing instruction that [the first Task of SPEC-0001](../../0001-vault-receiver-module/01.tasks/tsk-0001-module-and-item-ids.md) quotes covers commits, pushes of work branches, pull requests and merges into `main`, each merge only when the checks of the pull request and an independent review both pass.

## Execution Log

### Work Performed

- 2026-12-31: Requirement, decision, Spec and Plan written, reviewed three times and approved by the owner with "승인". Pull request 27 merged them into `main` as `eb582fc`.
- 2026-12-31: `modules/https-client` holds the client (`src/lib.rs`) and the checks (`src/check.rs`), moved without a change of behavior. `no_link` moved as well, because the check of a local path and the lock of the Vault both use it. The receiver passes `Client`, `server` and `on_a_drive` on under their earlier names, so the app and the tests of the receiver stay as they are.
- 2026-12-31: An answer brings its headers. The test came first and failed while the client dropped them.

### Blockers and Decisions

- The restore hold, the error texts and the retries stay in the receiver, because only the Gateway means them.
- Of the tests of the receiver only `tests/borders.rs` changed: it allows the one local name `https-client`.
- `.agents/config/stack-profile-bindings.json` was edited outside the scope of the Plan: it lists the paths of every crate, and without the new ones the checks would not know them.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | none | WU1 | review | The first drafts, `3ccb18a` | independent read-only reviewer | review | n/a | FAIL | six blocking findings | true | none |
| EVD-0002 | none | WU1 | review | The corrected drafts, `a4ee7e0` | independent read-only reviewer | review | n/a | FAIL | two findings to correct and four small ones | true | none |
| EVD-0003 | none | WU1 | review | The corrected drafts, `8fe9f3e` | independent read-only reviewer | review | n/a | PASS | nothing open | true | EVD-0001, EVD-0002 |
| EVD-0004 | none | WU1 | review | The approved documents and this Task, `b62b431` | independent read-only reviewer | review | n/a | PASS | two small notes, taken over here | true | none |
| EVD-0005 | none | WU1 | automated | Pull request 27 at `b62b431` | GitHub Actions, windows-latest | `python scripts/project/checks.py run --stage pr` and the script tests | 0 | PASS | Checks (windows) of pull request 27 | true | none |
| EVD-0006 | AC-0001 | WU1 | automated | The client without the headers | cargo 1.100.1 | `cargo test -p https-client` | 101 | FAIL | `modules/https-client/tests/client.rs` | true | none |
| EVD-0007 | AC-0001 | WU1 | automated | `cb359a9` | cargo 1.100.1 | `cargo test --locked` | 0 | PASS | `modules/*/tests/`, `src-tauri/tests/` | true | EVD-0006 |
| EVD-0008 | AC-0001 | WU1 | automated | `cb359a9` | clippy 1.100.1 | `cargo clippy --locked --workspace --all-targets -- -D warnings` | 0 | PASS | terminal | true | none |
| EVD-0009 | AC-0001 | WU1 | review | `cb359a9` | independent read-only reviewer | review | n/a | PASS | small notes, taken over in WU2 | true | none |
| EVD-0010 | AC-0001 | WU1 | automated | Pull request 28 at `cb359a9` | GitHub Actions, windows-latest | `python scripts/project/checks.py run --stage pr` and the script tests | 0 | PASS | Checks (windows) of pull request 28 | true | none |

### Resolution Links

EVD-0003 confirms the corrections of both earlier reviews. EVD-0007 resolves the failure that the test showed before the headers were passed on.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | EVD-0007 to EVD-0010 | The move is proven; the rest, the wiki module, belongs to WU2 | none | Backend Engineer | SPEC-0003-TSK-0002 |

### Remaining Conditions

None for this Task. The part of AC-0001 about the wiki module belongs to SPEC-0003-TSK-0002.

## Handoff

### Promotion Receipt

This Task promotes nothing.

### Next Owner

The Backend Engineer goes on with SPEC-0003-TSK-0002.
