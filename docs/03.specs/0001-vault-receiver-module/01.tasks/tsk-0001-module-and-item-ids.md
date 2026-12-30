---
title: "Module Workspace and Item IDs"
version: "0.2.0"
type: "sdlc/task"
status: "ready"
initial_authorization: "SPEC-0001-TSK-0001"
owner: "Backend Engineer"
updated: "2026-12-30"
layer: "specs"
artifact_id: "SPEC-0001-TSK-0001"
parent_ids: ["SPEC-0001-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
lifecycle: "draft"
---
# Module Workspace and Item IDs

## Scope

### Objective and Parent

WU1 of the [Plan](../plan.md): the package `modules/vault-receiver` joins the Cargo workspace of `src-tauri` and gives the item IDs of the shared vectors. The secret scan accepts the two vector files and nothing else. It decides AC-0001 and AC-0014, and proves the dependency part of AC-0010.

#### Related Documents

- [Spec](../spec.md)
- [Contracts](../02.contracts/data-model.md)

### Inputs and Authority

#### Ownership

The Backend Engineer owns the module. The Platform Engineer owns the secret scan, its tests and the stack profile.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | Behavior; high Review risk, because it narrows a security check | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Plan authority and execution scope | Approved Spec and Plan | Lifecycle Authorizations below |
| Vector files | The two files with the SHA-256 values of the Spec | The operator's private checkout on this PC |

#### Lifecycle Authorizations

The owner was asked, in Korean, whether to approve the Spec, the Plan and the contract document with nine named decisions, and to start the seven pull requests of the Plan. The answer on 2026-12-30 was "승인" (approved).

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0001 | `docs/03.specs/0001-vault-receiver-module/spec.md` | "승인" | Repository owner | EVD-0001 |
| SPEC-0001-PLAN-0001 | `docs/03.specs/0001-vault-receiver-module/plan.md` | "승인" | Repository owner | EVD-0001 |
| Vault Receiver Contracts | `docs/03.specs/0001-vault-receiver-module/02.contracts/data-model.md` | "승인" | Repository owner | EVD-0001 |
| SPEC-0001-TSK-0001 | This document, initial status `ready` | "승인" | Repository owner | EVD-0001 |

The nine decisions:

1. The two vector files become public with the Vault folder and template paths in them. The format schema is not copied.
2. The lock names, the Vault resources folder, API paths, metric names, the run ID pattern and the log statuses become public.
3. The service name of the signals is a setting.
4. The secret scan passes the two files by exact path and SHA-256.
5. The packages `unicode-normalization`, `time`, `uuid` and `windows-sys`, and `rcgen` and `rustls` for tests. `ring` comes with `ureq`, as the Spec states.
6. Without a CA file the bundled Mozilla list is trusted, not the certificate store of Windows.
7. The timeout covers a whole request, at most 120 seconds. A large page on a slow link can fail.
8. While queue reading is off, waiting backup signals are not sent.
9. The mode that only counts is dropped.

#### Integration Authorization

The owner gave this instruction beforehand. The question of 2026-12-30: "이 앱 작업의 커밋, 작업 브랜치 push, PR 생성, `main` 병합을 매번 묻지 않고 맡기시겠습니까?" with the proposed answer "맡깁니다. 병합은 PR 검사와 독립 리뷰가 모두 통과했을 때만 합니다. 강제 push, `main` 직접 push, 태그, 릴리스, 원격 브랜치 삭제는 제외합니다." The owner answered "전부 예" the same day. Pull request 2 records it as well.

- Package and pull requests: SPEC-0001, the approving pull request and the seven of the Plan. The approval request above named the approving pull request and its merge once review and checks pass.
- Target branch: `main`.
- Conditions: the checks of the pull request and an independent review both pass.

## Execution Log

### Work Performed

- 2026-12-30: Spec, Plan and contract document written, reviewed and approved. The implementation has not started.

### Blockers and Decisions

`scripts/project/checks.py` is a generated file. A new render from the template drops the exception for the two vector files, and it has to be added again.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | none | WU1 | review | Spec and Plan 0.3.0, contract document 0.2.0 | independent read-only reviewer | review | n/a | PASS | this Task | true | none |
| EVD-0002 | none | WU1 | review | Spec, Plan and contract document 1.0.0, this Task 0.1.0 | independent read-only reviewer | review | n/a | FAIL | this Task | true | none |

### Resolution Links

Two earlier review rounds asked for changes, which are in the reviewed versions. Three small remarks of the last round were corrected afterwards, as the reviewer proposed. EVD-0002 found them correct and asked for one change: this Task claimed the merge authority without a quotation. Version 0.2.0 quotes it. The row that resolves EVD-0002 comes with the implementation, because a review cannot stand in the version it judges.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | undecided | pending | none | Await the implementation and its review | none | Backend Engineer | none |
| AC-0014 | undecided | pending | none | Await the implementation and its review | none | Platform Engineer | none |

### Remaining Conditions

The implementation and all its checks. WU7 decides AC-0010; this Task gives its dependency part.

## Handoff

### Promotion Receipt

This Task promotes nothing.

### Next Owner

The Backend Engineer starts the implementation when the approving pull request is merged.
