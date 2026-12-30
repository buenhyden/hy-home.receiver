---
title: "Vault Receiver Module Plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Backend Engineer"
updated: "2026-12-30"
layer: "specs"
artifact_id: "SPEC-0001-PLAN-0001"
parent_ids: ["SPEC-0001"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
---
# Vault Receiver Module Plan

## Overview

### Outcome

[SPEC-0001](spec.md)을 작은 PR 일곱 개로 만듭니다. 순수한 변환부터 시작해 파일, 통신, 전체 실행의 순서로 쌓습니다. 한 번에 옮기는 방법은 리뷰하기 어렵고 어디서 틀렸는지 찾기 힘들어 고르지 않았습니다.

#### Scope

- `modules/vault-receiver/**`
- `src-tauri/Cargo.toml`, `src-tauri/Cargo.lock`
- `.agents/config/stack-profile-bindings.json`: `modules/` 경로 추가
- `scripts/project/checks.py`, `tests/test_secret_scan.py`: 벡터 파일 두 개의 예외
- `docs/01.requirements/0002-desktop-receiver.md`, `docs/02.architecture/01.descriptions/0001-desktop-receiver.md`: 마지막 작업의 구현 증거
- `docs/03.specs/0001-vault-receiver-module/**`

#### Related Documents

- [PROD-AD-0001](../../02.architecture/01.descriptions/0001-desktop-receiver.md)
- [PROD-ADR-0001](../../02.architecture/02.decisions/0001-feature-modules.md)

### Constraints

모듈은 Tauri와 다른 모듈에 의존하지 않습니다. 시험은 합성 자료만 씁니다. 저장소가 공개이므로 비공개 저장소의 이름, 내부 주소, 실제 묶음의 이름과 제목, 실제 노트를 적지 않습니다.

#### Risks and Mitigations

| 위험 | 알아채는 신호 | 대응 | 담당 |
| --- | --- | --- | --- |
| JavaScript와 Rust의 정규식, 유니코드 처리가 다름 | 벡터 시험 실패 | 규칙마다 시험을 두고, 벡터에 없는 입력은 WU2에서 이전 수신기의 결과와 견줍니다(AC-0013). `fancy-regex`가 규칙을 모두 처리하는지 WU2에서 가장 먼저 확인합니다 | Backend Engineer |
| 계약이 바뀜 | 보내는 쪽의 알림 | 새 계약을 읽고 Spec을 다시 검토합니다 | Backend Engineer |
| 노트 손실 | AC-0004 ~ AC-0006의 실패 | 병합하지 않습니다 | QA Inspector |

#### Escalation

계약과 이전 수신기의 동작이 다르면 그 작업을 멈추고 운영자에게 묻습니다. 답을 받으면 다시 시작합니다.

## Dependencies

### Prerequisites

- 승인된 요구사항, 설계, 이 Spec, Plan, 계약 문서
- WU1은 승인된 벡터 파일 두 개가, WU2와 WU4는 이전 수신기 코드가 필요합니다. 운영자가 작업을 시작할 때 이 PC의 경로를 알려 주며, 없으면 그 작업을 멈춥니다. 나머지 작업은 [계약 문서](02.contracts/data-model.md)만으로 합니다

### Shared Resources

일곱 작업이 `Cargo.toml`과 `Cargo.lock`을 함께 쓰므로 하나씩 병합합니다. 패키지 버전은 모두 `src-tauri/Cargo.toml`의 `[workspace.dependencies]`에 적어 자동 갱신의 허용 경로를 그대로 둡니다. `checks.py`는 템플릿이 만든 파일이라, 다시 만들면 예외 목록이 사라진다는 점을 TSK-0001에 적습니다.

Backend Engineer의 범위 밖 파일은 소유 역할이 고치거나 리뷰합니다. `checks.py`와 그 시험, 스택 설정은 Platform Engineer, 요구사항은 Product Manager, 설계 문서는 System Architect입니다.

## Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | 작업 공간 안의 모듈이 항목 ID를 만듭니다 | none | Backend Engineer, Platform Engineer | `src-tauri/Cargo.*`, `modules/vault-receiver/`, 스택 설정, 비밀정보 검사의 예외 | AC-0001, AC-0010 (의존 금지), AC-0014 | V-0001-01, V-0001-10, V-0001-14 |
| WU2 | 보고서 글이 노트 글이 됩니다 | WU1 | Backend Engineer | `modules/vault-receiver/` | AC-0002 (글), AC-0013 | V-0001-02, V-0001-13 |
| WU3 | 잠금을 얻고 풉니다 | WU1 | Backend Engineer | `modules/vault-receiver/` | AC-0003 (잠금) | V-0001-03 |
| WU4 | 노트를 Vault에 안전하게 놓습니다 | WU2, WU3 | Backend Engineer | `modules/vault-receiver/` | AC-0002 (기록), AC-0003 (기록, 왕복), AC-0004, AC-0005, AC-0006 (노트까지) | V-0001-02 ~ V-0001-06 |
| WU5 | Gateway와 HTTPS로 말합니다 | WU1 | Backend Engineer | `modules/vault-receiver/` | AC-0007 | V-0001-07 |
| WU6 | 신호를 보냅니다 | WU5 | Backend Engineer | `modules/vault-receiver/` | AC-0008 (이름, 값, 지우는 조건) | V-0001-08 |
| WU7 | 수신 한 번이 끝까지 돕니다 | WU4, WU6 | Backend Engineer, Product Manager, System Architect | `modules/vault-receiver/`, 요구사항과 설계의 구현 증거 | AC-0004 (다음 보고서), AC-0006 (확인까지), AC-0008 (실행), AC-0009, AC-0010 (환경 변수), AC-0011, AC-0012 | V-0001-04, V-0001-06, V-0001-08 ~ V-0001-12 |

### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | SPEC-0001-TSK-0001 |
| WU2 | SPEC-0001-TSK-0002 |
| WU3 | SPEC-0001-TSK-0003 |
| WU4 | SPEC-0001-TSK-0004 |
| WU5 | SPEC-0001-TSK-0005 |
| WU6 | SPEC-0001-TSK-0006 |
| WU7 | SPEC-0001-TSK-0007 |

TSK-0001은 이 Spec, Plan, 계약 문서를 승인하는 PR에서 만들어 승인 기록을 담습니다. 나머지 Task 문서는 그 작업을 시작하는 PR에서 만듭니다.

#### Reading and Handoff

모든 작업은 `spec.md`, 이 Plan, `02.contracts/data-model.md`를 먼저 읽습니다. WU2와 WU4가 읽는 이전 수신기 코드는 약 40 KB입니다.

| Work Unit | Read First | Done When | Hands Over | Over Limit |
| --- | --- | --- | --- | --- |
| WU1 | `src-tauri/Cargo.toml`, `docs/02.architecture/02.decisions/0001-feature-modules.md`, `scripts/project/checks.py` | 벡터 두 개가 복사되고, 항목 ID 시험이 통과하고, 포맷·린트·시험 명령이 모듈까지 닿습니다 | 모듈, 벡터, `item_hash` | none |
| WU2 | `modules/vault-receiver/src/`, 노트 벡터, 이전 수신기의 노트 코드 | 벡터의 노트 글이 모두 같고 비교 결과가 Task에 있습니다 | 블록을 만들고 바꾸는 함수 | none |
| WU3 | `modules/vault-receiver/src/` | 잠금 시험이 통과합니다 | 잠금을 얻는 함수 | none |
| WU4 | `modules/vault-receiver/src/`, 이전 수신기의 수신 코드 | 벡터의 기록까지 같고, 충돌, 중단, 왕복 시험이 통과합니다 | 보고서 하나를 놓는 함수 | none |
| WU5 | `modules/vault-receiver/src/` | 모의 Gateway의 모든 실패가 정한 코드가 됩니다 | 목록, 확인, JSON 요청 함수 | none |
| WU6 | `modules/vault-receiver/src/` | 모의 수집기로 신호 시험이 통과합니다 | 신호 함수 | none |
| WU7 | `modules/vault-receiver/src/` | 모의 Gateway와 임시 Vault로 전체 실행이 통과합니다 | `check_config`와 `run` | none |

### Dependency Edges

WU2, WU3, WU5는 WU1 뒤에 서로 독립입니다. WU4는 글과 잠금이, WU6은 통신이, WU7은 쓰기와 신호가 있어야 합니다.

#### Change and Rollback

병합된 앱은 이 모듈을 아직 부르지 않으므로 사용자 동작은 바뀌지 않습니다. 되돌릴 때는 해당 PR을 되돌리는 커밋을 만듭니다.

## Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-0001 | 모듈의 모든 시험이 통과합니다 | `modules/vault-receiver` | 합성 자료, PC 안의 모의 서버 | 모든 PR | 각 Task의 Results |

### Selected Checks

시험을 먼저 쓰고 실패를 본 뒤 구현합니다. 재시도 시험은 기다리는 시간을 인자로 줄여 실제로 기다리지 않습니다.

### Evidence Plan

포맷, 린트, 시험은 push 훅과 PR 검사가 돌립니다. Review risk는 WU2가 medium, 나머지가 high이며 모두 독립 리뷰를 받습니다. 결과는 각 Task에 적습니다.

## Promotion Map

### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PRM-0001 | AC-0010 | System Architect | `docs/02.architecture/01.descriptions/0001-desktop-receiver.md` | 구현된 범위를 고칩니다 | 독립 리뷰 | SPEC-0001-TSK-0007 |

#### Durable Meaning

모듈의 경계와 공개 함수가 이 package보다 오래 남습니다.

### Consumer Updates

요구사항의 Verification Links에 시험의 위치를 적습니다. WU7의 리뷰가 확인합니다.
