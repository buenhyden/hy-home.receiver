---
title: "Settings and Tokens"
version: "0.1.0"
type: "sdlc/task"
status: "ready"
initial_authorization: "SPEC-0002-TSK-0001"
owner: "Backend Engineer"
updated: "2026-12-30"
layer: "specs"
artifact_id: "SPEC-0002-TSK-0001"
parent_ids: ["SPEC-0002-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
lifecycle: "draft"
---
# Settings and Tokens

## Scope

### Objective and Parent

WU1 of the [Plan](../plan.md): the app stores its settings and tokens and reads the earlier settings file. It decides AC-0002 without its screen part, and proves the parts of AC-0001, AC-0004 and AC-0011 that need no window.

#### Related Documents

- [Spec](../spec.md)
- [Contracts of the module](../../0001-vault-receiver-module/02.contracts/data-model.md)

### Inputs and Authority

#### Ownership

The Backend Engineer owns the code. The Governance Architect owns the index of the stage, and Docs Governance the number in the Registry.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | Behavior; high Review risk, because it stores tokens | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Plan authority and execution scope | Approved Spec and Plan | Lifecycle Authorizations below |
| Module | `check_config` of `modules/vault-receiver` on `main` | SPEC-0001-TSK-0007 |

#### Lifecycle Authorizations

The owner was asked, in Korean, whether to approve the Spec and the Plan with five named decisions, and to put them into the public repository through a pull request that merges into `main` once review and checks pass. The answer on 2026-12-30 was "승인" (approved).

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0002 | `docs/03.specs/0002-desktop-app-core/spec.md` | "승인" | Repository owner | EVD-0001, EVD-0002 |
| SPEC-0002-PLAN-0001 | `docs/03.specs/0002-desktop-app-core/plan.md` | "승인" | Repository owner | EVD-0001, EVD-0002 |
| SPEC-0002-TSK-0001 | This document, initial status `ready` | "승인" | Repository owner | EVD-0001, EVD-0002 |

The five decisions:

1. Switching a feature off starts no new run, and a run in progress ends by itself. REQ-0002 AC-009 is read in this way.
2. The new packages: three official Tauri plugins, the React and Tailwind packages for the screens, and two packages for tests.
3. The design system in version 3.19.1.
4. The field names of the earlier settings file become public, without any value.
5. The hosted build uploads no artifact, as an exception to the CI/CD rule, because the repository is public and the design system is not.

#### Integration Authorization

The standing instruction that [the first Task of SPEC-0001](../../0001-vault-receiver-module/01.tasks/tsk-0001-module-and-item-ids.md) quotes covers the work on this app: commits, pushes of work branches, pull requests and merges into `main`, each merge only when the checks of the pull request and an independent review both pass. The approval request above said that this work goes on with the first work unit after the documents.

## Execution Log

### Work Performed

- 2026-12-30: Spec and Plan written, reviewed twice and approved.

### Blockers and Decisions

None yet.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | none | WU1 | review | The first draft of the Spec and the Plan | independent read-only reviewer | review | n/a | FAIL | this Task | true | none |
| EVD-0002 | none | WU1 | review | The corrected draft | independent read-only reviewer | review | n/a | FAIL | one finding with its correction | true | none |

### Resolution Links

The approved version has the correction of EVD-0002 as the reviewer worded it. The review of the pull request confirms it.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0002 | undecided | pending | none | Not implemented yet | none | Backend Engineer | none |

### Remaining Conditions

The implementation, its tests, the review and the hosted checks.

## Handoff

### Promotion Receipt

This Task promotes nothing.

### Next Owner

The Backend Engineer implements WU1.
