---
title: "Module Workspace and Item IDs"
version: "1.0.0"
type: "sdlc/task"
status: "completed"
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

The owner gave this instruction beforehand. The question of 2026-12-30: "이 앱 작업의 커밋, 작업 브랜치 push, PR 생성, `main` 병합을 매번 묻지 않고 맡기시겠습니까?" with the proposed answer "맡깁니다. 병합은 PR 검사와 독립 리뷰가 모두 통과했을 때만 합니다. 강제 push, `main` 직접 push, 태그, 릴리스, 원격 브랜치 삭제는 제외합니다." The owner's answer of the same day began with "전부 예". Pull request 2 records it as well.

- Package and pull requests: SPEC-0001, the approving pull request and the seven of the Plan. The approval request above named the approving pull request and its merge once review and checks pass.
- Target branch: `main`.
- Conditions: the checks of the pull request and an independent review both pass.

## Execution Log

### Work Performed

- 2026-12-30: Spec, Plan and contract document written, reviewed and approved.
- 2026-12-30: Package `modules/vault-receiver` with `item_id`, in the workspace of `src-tauri`; versions and lints come from the workspace. Tests came first and failed against empty functions.
- 2026-12-30: The two vector files copied without change, and the list `SCAN_ACCEPTED` in `scripts/project/checks.py`. Its test failed first.
- 2026-12-30: `modules/` added to the paths of the stack profile, whose format, lint and test commands now reach the module. A badly formatted line in the module failed the format check, and a dependency on `tauri` failed the border test; both were removed again.
- 2026-12-30: After the first review: the scan test no longer depends on the line-ending setting of the machine, and a listed file passes only when the staged bytes match as well.
- 2026-12-30: Pull request 6 merged into `main` as `6433707` after the review and the checks passed.

### Blockers and Decisions

`scripts/project/checks.py` is a generated file. A new render from the template drops the exception for the two vector files, and it has to be added again.

Known difference: the `url` crate treats a path segment such as `C:` as a drive letter outside `file:` addresses too, so `https://example.com/C:/../b` gets another ID than in the earlier receiver. A web page with such an address is very unlikely. WU2 compares more addresses (AC-0013).

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | none | WU1 | review | Spec and Plan 0.3.0, contract document 0.2.0 | independent read-only reviewer | review | n/a | PASS | this Task | true | none |
| EVD-0002 | none | WU1 | review | Spec, Plan and contract document 1.0.0, this Task 0.1.0 | independent read-only reviewer | review | n/a | FAIL | this Task | true | none |
| EVD-0003 | none | WU1 | review | This Task 0.2.0 at `a31e9fb` | independent read-only reviewer | review | n/a | PASS | this Task | true | EVD-0002 |
| EVD-0004 | AC-0001 | WU1 | automated | Tests with empty functions | cargo 1.100.1 | `cargo test -p vault-receiver` | 101 | FAIL | `modules/vault-receiver/tests/item_id.rs` | true | none |
| EVD-0005 | AC-0001, AC-0010 | WU1 | automated | The module of this change | cargo 1.100.1 | `cargo test --locked` | 0 | PASS | `modules/vault-receiver/tests/` | true | EVD-0004 |
| EVD-0006 | AC-0014 | WU1 | automated | The new test with the scan before this change | detect-secrets 1.5.0 | `python -m unittest tests.test_secret_scan.SecretScan.test_accepted_files_pass_only_as_they_are` | 1 | FAIL | `tests/test_secret_scan.py` | true | none |
| EVD-0007 | AC-0014 | WU1 | automated | The scan of this change, 11 tests | detect-secrets 1.5.0 | `python -m unittest discover -s tests` | 0 | PASS | `tests/test_secret_scan.py` | true | EVD-0006 |
| EVD-0008 | AC-0010 | WU1 | automated | A dependency on `tauri` in the module | cargo 1.100.1 | `cargo test --offline -p vault-receiver --test borders` | 101 | FAIL | `modules/vault-receiver/tests/borders.rs` | false | none |
| EVD-0009 | none | WU1 | automated | A badly formatted line in the module | rustfmt of 1.100.1 | `cargo fmt --check` | 1 | FAIL | `modules/vault-receiver/src/lib.rs` | false | none |
| EVD-0010 | none | WU1 | automated | This change | rustfmt and clippy of 1.100.1 | `cargo fmt --check`, `cargo clippy --locked -- -D warnings` | 0 | PASS | `src-tauri`, `modules/vault-receiver` | true | EVD-0009 |
| EVD-0011 | AC-0001, AC-0014 | WU1 | review | The first version of this change | independent read-only code reviewer | review | n/a | FAIL | this Task | true | none |
| EVD-0012 | AC-0014 | WU1 | automated | The first version with `core.autocrlf=true`, and with a staged change that the working tree hides | detect-secrets 1.5.0 | `python -m unittest tests.test_secret_scan.SecretScan.test_accepted_files_pass_only_as_they_are` | 1 | FAIL | `tests/test_secret_scan.py` | true | none |
| EVD-0013 | AC-0014 | WU1 | automated | The corrected scan and test, 11 tests in three parts | detect-secrets 1.5.0 | `python -m unittest` with the test names | 0 | PASS | `tests/test_secret_scan.py` | true | EVD-0012 |
| EVD-0014 | AC-0001, AC-0010, AC-0014 | WU1 | review | Pull request 6 at `d2ec67a` | independent read-only code reviewer | review | n/a | PASS | pull request 6 | true | EVD-0011 |
| EVD-0015 | AC-0001, AC-0014 | WU1 | automated | Pull request 6 at `d2ec67a` | GitHub Actions, windows-latest | `python scripts/project/checks.py run --stage pr` and the scan tests | 0 | PASS | Checks (windows) of pull request 6 | true | none |

### Resolution Links

Two earlier review rounds asked for changes, which are in the reviewed versions. Three small remarks of the last round were corrected afterwards, as the reviewer proposed. EVD-0002 found them correct and asked for one change: this Task claimed the merge authority without a quotation. Version 0.2.0 quotes it. EVD-0003 confirms it.

EVD-0008 and EVD-0009 are mistakes made on purpose, to show that the checks reach the module; EVD-0005 passes without the dependency.

EVD-0011 asked for the correction that EVD-0013 shows. EVD-0014 is the review of the corrected change.

EVD-0005 and EVD-0007 resolve the failures that the tests showed before the code existed.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0005, EVD-0014, EVD-0015 | Every shared vector gives the same ID | QA Inspector | Backend Engineer | none |
| AC-0014 | accept | accepted | EVD-0013, EVD-0014, EVD-0015 | Only the two files with their exact content pass | QA Inspector | Platform Engineer | none |

### Remaining Conditions

None for this Task. WU7 decides AC-0010; this Task gives its dependency part.

## Handoff

### Promotion Receipt

This Task promotes nothing.

### Next Owner

The Backend Engineer goes on with SPEC-0001-TSK-0002.
