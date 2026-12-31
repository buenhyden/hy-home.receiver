---
title: "Wiki Reading Plan"
version: "1.1.0"
type: "sdlc/plan"
status: "approved"
owner: "Backend Engineer"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0003-PLAN-0001"
parent_ids: ["SPEC-0003"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
---
# Wiki Reading Plan

## Overview

### Outcome

[SPEC-0003](spec.md)을 PR 다섯 개로 만듭니다. 창이 없어도 시험할 수 있는 부분부터 만들고 화면을 나중에 붙입니다.

#### Scope

- `modules/https-client/**`, `modules/wiki/**`
- `modules/vault-receiver/**`: HTTPS 부분을 옮기는 데 필요한 만큼
- `src-tauri/**`, `frontend/**`
- `docs/01.requirements/0003-wiki-desktop.md`, `docs/00.workspace/02.architecture/**`, `docs/02.architecture/**`: 구현한 설계를 지금 구조의 문서로 옮기고 원본에서 뺍니다
- `docs/03.specs/0003-wiki-reading/**`
- `docs/03.specs/README.md`, `docs/99.templates/registry.json`: 새 package의 목록과 번호. TSK-0001을 만드는 PR에서 고칩니다

#### Related Documents

- [PROD-AD-0001](../../02.architecture/01.descriptions/0001-desktop-receiver.md)
- [PROD-ADR-0002](../../02.architecture/02.decisions/0002-shared-https-client.md)

### Constraints

실제 위키, 토큰, 문서를 쓰지 않고 앱을 설치하지 않습니다. 저장소가 공개이므로 주소와 컴퓨터, 프로젝트, 저장소, 노트의 이름을 적지 않습니다. 옮기는 파일은 운영자가 승인한 목록에 있는 것뿐입니다.

#### Risks and Mitigations

| 위험 | 알아채는 신호 | 대응 | 담당 |
| --- | --- | --- | --- |
| HTTPS 부분을 옮기다 수신의 동작이 바뀜 | AC-0001의 실패 | 옮기는 일만 먼저 병합하고, 시험은 `borders.rs`의 허용 이름 하나만 고칩니다 | Backend Engineer |
| 옮긴 코드나 시험에 비공개 이름이 남음 | 커밋 전에 이름의 목록으로 찾음. 목록은 저장소 밖에 둡니다 | 바꾸기 전에는 커밋하지 않습니다 | Frontend Engineer |
| 문서의 글이 창에서 실행됨 | AC-0004의 실패 | 병합하지 않습니다 | Security Engineer |
| 위키의 규약이 개발 중에 바뀜 | 모의 위키와 실제 응답이 다름 | 연결하기 전에 위키 쪽의 규약과 다시 견줍니다 | Backend Engineer |

#### Escalation

위키의 API를 바꿔야 하면 멈추고 위키 저장소에서 먼저 정합니다. 이 Spec에 적은 것보다 SPEC-0002의 토큰, 명령, 창의 경계를 더 바꿔야 하면 그 문서를 먼저 고쳐 승인받습니다.

## Dependencies

### Prerequisites

- 승인된 REQ-0003, PROD-ADR-0002, 이 Spec과 Plan
- WU4 전에: 운영자가 승인한 옮길 파일의 목록

### Shared Resources

모든 작업이 `src-tauri/Cargo.lock`이나 `frontend/src/`를 함께 쓰므로 하나씩 병합합니다. Backend Engineer의 범위 밖 파일은 소유 역할이 고치거나 리뷰합니다. 화면은 Frontend Engineer, 목록과 번호는 Governance Architect와 Docs Governance, 요구사항은 Product Manager, 설계 문서는 System Architect입니다.

## Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | HTTPS 부분과 주소, 토큰, 경로의 검사가 자기 crate에 있고 수신은 그대로입니다. 응답의 머리글도 넘겨줍니다 | none | Backend Engineer | `modules/https-client/`, `modules/vault-receiver/`, `src-tauri/`, 새 package의 목록과 번호 | AC-0001 | V-0003-01 |
| WU2 | 모듈이 모의 위키에서 찾고, 답을 받고, 읽습니다 | WU1 | Backend Engineer | `modules/wiki/`, `src-tauri/Cargo.toml`, `src-tauri/Cargo.lock` | AC-0001 (위키 모듈), AC-0002 (응답), AC-0003 (요청), AC-0009 (모듈), AC-0012 (코드) | V-0003-01 ~ V-0003-03, V-0003-09, V-0003-12 |
| WU3 | 앱에 위키 설정, 토큰, 명령, 링크 열기와 모의 위키가 있습니다 | WU2 | Backend Engineer | `src-tauri/` | AC-0003 (한 번에 하나, 확인), AC-0005 (앱), AC-0006 (앱), AC-0007 (앱), AC-0008 (앱), AC-0010 (수신과 다른 명령), AC-0012 (앱) | V-0003-03, V-0003-05 ~ V-0003-08, V-0003-10, V-0003-12 |
| WU4 | 설정, 검색, 답변, 근거의 화면이 있습니다 | WU3 | Frontend Engineer | `frontend/` | AC-0002, AC-0003, AC-0006, AC-0008 ~ AC-0010, AC-0012 (화면) | V-0003-02, V-0003-03, V-0003-06, V-0003-08 ~ V-0003-10, V-0003-12 |
| WU5 | 문서를 읽고 링크를 열며, 전체를 확인합니다 | WU4 | Frontend Engineer, Product Manager, System Architect | `frontend/`, 구현 증거 | AC-0004, AC-0005 (화면), AC-0007 (창), AC-0011, AC-0012 (링크) | V-0003-04, V-0003-05, V-0003-07, V-0003-11, V-0003-12 |

### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | SPEC-0003-TSK-0001 |
| WU2 | SPEC-0003-TSK-0002 |
| WU3 | SPEC-0003-TSK-0003 |
| WU4 | SPEC-0003-TSK-0004 |
| WU5 | SPEC-0003-TSK-0005 |

TSK-0001은 이 Spec과 Plan을 승인하는 PR에서 만들어 승인 기록을 담습니다. 나머지는 그 작업을 시작하는 PR에서 만듭니다.

#### Reading and Handoff

모든 작업은 `spec.md`와 이 Plan을 먼저 읽습니다.

| Work Unit | Read First | Done When | Hands Over | Over Limit |
| --- | --- | --- | --- | --- |
| WU1 | `modules/vault-receiver/src/gateway.rs`, `modules/vault-receiver/src/config.rs`, `modules/vault-receiver/tests/borders.rs` | 허용 이름 하나 말고는 시험을 고치지 않고 모두 통과하고, 새 crate에도 같은 경계 시험이 있습니다 | 함께 쓰는 HTTPS 부분 | none |
| WU2 | `modules/https-client/src/`, `modules/vault-receiver/tests/common/server.rs` | 규약, 한계, 코드의 시험이 통과합니다 | 위키의 함수와 형식 | none |
| WU3 | `src-tauri/src/domain/`, `src-tauri/src/commands/mod.rs` | 명령의 허용 목록과 응답 시험이 통과하고, 개발용 앱이 모의 위키에 붙습니다 | 화면이 부를 명령 | none |
| WU4 | `DESIGN.md`, `frontend/src/` | 화면 시험이 통과하고 개발용 앱에서 찾고 답을 받습니다 | 위키 화면의 틀 | none |
| WU5 | `frontend/src/features/wiki/` | 운영자가 화면을 확인합니다 | 다음 묶음이 이어 쓸 화면 | none |

### Dependency Edges

WU1, WU2, WU3, WU4, WU5의 차례로 이어집니다.

#### Change and Rollback

설치하지 않으므로 지금 쓰는 수신기와 위키의 웹 화면은 바뀌지 않습니다. 되돌릴 때는 해당 PR을 되돌리는 커밋을 만듭니다.

## Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-0001 | 모듈, 앱, 화면의 모든 자동 시험이 통과합니다 | `modules`, `src-tauri`, `frontend` | 합성 자료, PC 안의 모의 위키 | 모든 PR | 각 Task의 Results |
| CHK-0002 | 운영자가 화면을 봅니다 | 개발용 앱 | 합성 자료, PC 안의 모의 위키 | 마지막 PR | TSK-0005의 Results |

### Selected Checks

시험을 먼저 쓰고 실패를 본 뒤 구현합니다. WU1은 수신의 동작을 바꾸지 않으므로 있는 시험으로 확인하고, 새로 넘겨주는 머리글과 새 crate의 경계만 시험을 더합니다. 화면은 실제 앱을 띄워 찍은 그림으로도 확인합니다.

### Evidence Plan

포맷, 린트, 시험은 훅과 PR 검사가 돌립니다. Review risk는 WU1, WU3, WU5가 high, WU2와 WU4가 medium이며 모두 독립 리뷰를 받습니다. 결과는 각 Task에 적습니다.

## Promotion Map

### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PRM-0001 | AC-0001, AC-0003, AC-0005 | System Architect | `docs/00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md` | 구현된 블록과 명령, 링크를 여는 경계, 다른 회사의 모델을 확인하는 창을 더하고, PROD-AD-0001에는 다음 묶음의 설계만 남깁니다 | 독립 리뷰 | SPEC-0003-TSK-0005 |
| PRM-0002 | AC-0001 | System Architect | `docs/00.workspace/02.architecture/02.decisions/0001-feature-modules.md` | PROD-ADR-0002의 결정을 합치고 PROD-ADR-0002를 지웁니다 | 독립 리뷰 | SPEC-0003-TSK-0005 |

#### Durable Meaning

위키 모듈의 경계와 링크를 여는 규칙은 이 package보다 오래 남고 다음 묶음들도 따릅니다.

### Consumer Updates

REQ-0003의 Verification Links에 시험의 위치를 적습니다. WU5의 리뷰가 확인합니다.
