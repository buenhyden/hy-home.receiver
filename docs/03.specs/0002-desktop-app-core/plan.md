---
title: "Desktop App Core Plan"
version: "1.1.1"
type: "sdlc/plan"
status: "approved"
owner: "Backend Engineer"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0002-PLAN-0001"
parent_ids: ["SPEC-0002"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
---
# Desktop App Core Plan

## Overview

### Outcome

[SPEC-0002](spec.md)를 PR 여섯 개로 만듭니다. 창이 없어도 시험할 수 있는 부분부터 만들고 화면을 나중에 붙입니다.

#### Scope

- `src-tauri/**`, `frontend/**`
- `modules/vault-receiver/src/config.rs`: 주소의 서버를 알려 주는 함수
- `.github/workflows/project-ci.yml`, `.github/dependabot.yml`: 비공개 패키지의 설치와 제외, 결과물을 올리는 단계의 삭제
- `.agents/config/design-system-consumer.json`: 디자인 시스템의 버전
- `docs/01.requirements/0002-desktop-receiver.md`, `docs/00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md`: 구현 증거
- `docs/03.specs/0002-desktop-app-core/**`
- `docs/03.specs/README.md`, `docs/99.templates/registry.json`: 새 package의 목록과 번호. TSK-0001을 만드는 PR에서 고칩니다

#### Related Documents

- [WS-AD-0007](../../00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md)
- [WS-ADR-0001](../../00.workspace/02.architecture/02.decisions/0001-feature-modules.md)

### Constraints

실제 토큰, 대기열, Vault, 신호를 쓰지 않고 앱을 설치하지 않습니다. 저장소가 공개이므로 주소, 실제 묶음의 이름과 제목, 비공개 경로를 적지 않습니다.

#### Risks and Mitigations

| 위험 | 알아채는 신호 | 대응 | 담당 |
| --- | --- | --- | --- |
| GitHub 검사가 비공개 패키지를 받지 못함 | WU4의 설치 실패 | 운영자가 두 패키지에서 이 저장소의 읽기를 허용합니다. 그 전에는 WU4를 병합하지 않습니다 | 운영자 |
| 토큰이 화면이나 로그로 나감 | AC-0004의 실패 | 병합하지 않습니다 | Security Engineer |
| 시험이 PC의 실제 설정을 건드림 | 시험용이 아닌 이름의 자격 증명이나 파일 | 폴더와 자격 증명의 이름을 인자로 받고, 개발용 앱은 다른 식별자를 씁니다 | Backend Engineer |

#### Escalation

모듈의 계약을 바꿔야 하면 멈추고 SPEC-0001의 문서를 먼저 고쳐 승인받습니다.

## Dependencies

### Prerequisites

- 승인된 이 Spec과 Plan, 병합된 SPEC-0001의 일곱 작업
- WU4 전에: 두 패키지의 읽기 허용. 디자인 시스템은 3.16.3을 설치하고 `ws design upgrade`로 3.19.1로 올려 따로 커밋한 뒤 첫 화면 파일을 씁니다

### Shared Resources

WU1 ~ WU3과 WU6은 `src-tauri/Cargo.toml`과 `Cargo.lock`을, WU4와 WU5는 `frontend/package-lock.json`을 함께 쓰므로 하나씩 병합합니다. Backend Engineer의 범위 밖 파일은 소유 역할이 고치거나 리뷰합니다. 화면은 Frontend Engineer, 워크플로는 Infra DevOps, 목록과 번호는 Governance Architect와 Docs Governance, 요구사항은 Product Manager, 설계 문서는 System Architect입니다.

## Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | 설정과 토큰을 저장하고 이전 설정을 읽습니다 | none | Backend Engineer | `src-tauri/`, 새 package의 목록과 번호 | AC-0001, AC-0002, AC-0004 (저장), AC-0011 (정하는 규칙) | V-0002-01, V-0002-02, V-0002-04, V-0002-11 |
| WU2 | 일정에 따라 모듈을 부릅니다 | WU1 | Backend Engineer | `src-tauri/` | AC-0003, AC-0005, AC-0006, AC-0008 (노트까지) | V-0002-03, V-0002-05, V-0002-06, V-0002-08 |
| WU3 | 트레이, 창, 명령과 개발용 앱, 모의 Gateway가 있습니다 | WU2 | Backend Engineer | `src-tauri/` | AC-0004 (응답), AC-0007, AC-0011 (연결) | V-0002-04, V-0002-07, V-0002-11 |
| WU6 | 토큰을 받을 서버가 바뀌면 Windows 창에서 묻습니다 | WU3 | Backend Engineer | `src-tauri/`, `modules/vault-receiver/src/config.rs`, Spec과 Plan | AC-0012 | V-0002-12 |
| WU4 | 디자인 시스템으로 상태 화면이 보입니다 | WU6 | Frontend Engineer, Infra DevOps | `frontend/`, 워크플로, 디자인 시스템 설정 | AC-0008 (화면) | V-0002-08, V-0002-10 |
| WU5 | 설정 화면이 있고 앱 전체를 확인합니다 | WU4 | Frontend Engineer, Product Manager, System Architect | `frontend/`, 구현 증거 | AC-0001 (화면), AC-0002 (화면), AC-0009, AC-0010 | V-0002-01, V-0002-02, V-0002-04, V-0002-09, V-0002-10 |

### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | SPEC-0002-TSK-0001 |
| WU2 | SPEC-0002-TSK-0002 |
| WU3 | SPEC-0002-TSK-0003 |
| WU6 | SPEC-0002-TSK-0006 |
| WU4 | SPEC-0002-TSK-0004 |
| WU5 | SPEC-0002-TSK-0005 |

TSK-0001은 이 Spec과 Plan을 승인하는 PR에서 만들어 승인 기록을 담습니다. 나머지는 그 작업을 시작하는 PR에서 만듭니다.

#### Reading and Handoff

모든 작업은 `spec.md`와 이 Plan을 먼저 읽습니다.

| Work Unit | Read First | Done When | Hands Over | Over Limit |
| --- | --- | --- | --- | --- |
| WU1 | `modules/vault-receiver/src/config.rs`, SPEC-0001의 계약 문서 | 설정, 가져오기, 토큰 시험이 통과합니다 | 설정과 토큰을 읽고 쓰는 함수 | none |
| WU2 | `modules/vault-receiver/src/run.rs`, `src-tauri/src/` | 모의 Gateway의 보고서가 일정대로 노트가 됩니다 | 일정과 마지막 결과 | none |
| WU3 | `src-tauri/src/`, `src-tauri/build.rs`, `src-tauri/capabilities/`, `src-tauri/tauri.conf.json`, `modules/vault-receiver/tests/common/server.rs` | 명령의 허용 목록과 응답 시험이 통과하고, 개발용 앱이 모의 Gateway에서 받습니다 | 화면이 부를 명령 | none |
| WU6 | `src-tauri/src/domain/screen.rs`, `src-tauri/src/commands/mod.rs` | 저장 시험이 통과하고, 개발용 앱에서 거절과 확인이 모두 맞게 동작합니다 | 거절을 알리는 코드 | none |
| WU4 | `DESIGN.md`, `docs/00.workspace/04.quality/0003-design-system.md`, `docs/00.workspace/03.process/0001-ci-cd-workflow.md`, `src-tauri/src/commands/` | 상태 화면이 뜨고 GitHub 검사가 통과합니다 | 화면 틀 | none |
| WU5 | `frontend/src/` | 운영자가 화면과 트레이를 확인합니다 | 설치 전의 앱 | none |

### Dependency Edges

WU1, WU2, WU3, WU6, WU4, WU5의 차례로 이어집니다. WU6은 WU3의 보안 검토 뒤에 더했습니다.

#### Change and Rollback

설치하지 않으므로 지금 쓰는 수신기의 동작은 바뀌지 않습니다. 되돌릴 때는 해당 PR을 되돌리는 커밋을 만듭니다.

## Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-0001 | 앱과 화면의 모든 자동 시험이 통과합니다 | `src-tauri`, `frontend` | 합성 자료, PC 안의 모의 서버, 시험용 이름의 자격 증명 | 모든 PR | 각 Task의 Results |
| CHK-0002 | 운영자가 앱의 동작을 봅니다 | 개발용 앱 | 합성 자료, PC 안의 모의 서버 | 마지막 PR | TSK-0005의 Results |

### Selected Checks

시험을 먼저 쓰고 실패를 본 뒤 구현합니다. 화면은 실제 앱을 띄워 찍은 그림으로도 확인합니다.

### Evidence Plan

포맷, 린트, 시험은 훅과 PR 검사가 돌립니다. Review risk는 WU1 ~ WU3과 WU6이 high, WU4와 WU5가 medium이며 모두 독립 리뷰를 받습니다. 결과는 각 Task에 적습니다.

## Promotion Map

### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PRM-0001 | AC-0007 | System Architect | `docs/00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md` | 구현된 범위와 명령을 고칩니다 | 독립 리뷰 | SPEC-0002-TSK-0005 |

#### Durable Meaning

설정, 토큰, 명령의 경계가 이 package보다 오래 남고 위키 모듈도 따릅니다.

### Consumer Updates

요구사항의 Verification Links에 시험의 위치를 적습니다. WU5의 리뷰가 확인합니다.
