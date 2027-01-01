---
title: "Wiki Sending Plan"
version: "1.0.1"
type: "sdlc/plan"
status: "approved"
owner: "Backend Engineer"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0008-PLAN-0001"
parent_ids: ["SPEC-0008"]
initial_authorization: "SPEC-0008-TSK-0001"
scope: {"subject": "hy-home.receiver", "layer": "product"}
---
# Wiki Sending Plan

## Overview

### Outcome

[SPEC-0008](spec.md)을 PR 두 개로 만듭니다. 앱까지 먼저 만들고 화면을 붙입니다.

#### Scope

- `modules/https-client/**`, `modules/wiki/**`, `src-tauri/**`, `frontend/**`
- `docs/01.requirements/0003-wiki-desktop.md`
- `docs/00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md`, `docs/02.architecture/01.descriptions/0001-desktop-receiver.md`: 구현한 설계를 지금 구조의 문서로 옮기고 원본에서 뺍니다
- `docs/03.specs/0008-wiki-sending/**`, `docs/03.specs/README.md`, `docs/99.templates/registry.json`: 새 package의 목록과 번호

### Constraints

실제 위키, 토큰, 문서를 쓰지 않고 앱을 설치하지 않습니다. 저장소가 공개이므로 주소와 컴퓨터, 프로젝트, 노트의 이름을 적지 않습니다.

#### Risks and Mitigations

| 위험 | 알아채는 신호 | 대응 | 담당 |
| --- | --- | --- | --- |
| 사람이 모르게 파일이 나감 | AC-0002의 실패 | 병합하지 않습니다. 파일은 앱이 연 창에서만 고릅니다 | Security Engineer |
| 같은 자료를 두 번 보냄 | AC-0003의 실패 | 앱은 다시 보내지 않습니다. 내용이 같은 자료는 위키도 한 번만 보관합니다 | Backend Engineer |
| 함께 쓰는 HTTPS 부분을 고치다 보고서 수신이 바뀜 | 수신의 시험이 실패함 | 수신의 시험을 고치지 않고 모두 통과해야 합니다 | Backend Engineer |
| 위키의 규약이 바뀜 | 모의 위키와 실제 응답이 다름 | 연결하기 전에 위키 쪽의 규약과 다시 견줍니다 | Backend Engineer |

#### Escalation

위키의 API를 바꿔야 하면 멈추고 위키 저장소에서 먼저 정합니다.

## Dependencies

### Prerequisites

- 승인된 REQ-0003 1.1.0, PROD-AD-0001 2.1.0 이상, 이 Spec과 Plan
- SPEC-0003의 WU5가 병합되어 있음

### Shared Resources

두 작업이 `src-tauri/`와 `frontend/`를 다른 위키 묶음과 함께 쓰므로 하나씩 병합합니다.

## Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | 앱이 확인받고 파일과 주소를 모의 위키로 보내고 목록을 읽습니다 | none | Backend Engineer | `modules/`, `src-tauri/`, 새 package의 목록과 번호 | AC-0001; AC-0002; AC-0003; AC-0004; AC-0005; AC-0006; AC-0008 | V-0008-01; V-0008-02; V-0008-03; V-0008-04; V-0008-05; V-0008-06; V-0008-08 |
| WU2 | 보내기 화면이 있고 전체를 확인합니다 | WU1 | Frontend Engineer | `frontend/`, 구현 증거, 설계 문서 | AC-0002; AC-0003; AC-0004; AC-0005; AC-0006; AC-0007; AC-0008 | V-0008-02; V-0008-03; V-0008-04; V-0008-05; V-0008-06; V-0008-07; V-0008-08 |

### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | SPEC-0008-TSK-0001 |
| WU2 | SPEC-0008-TSK-0002 |

TSK-0001은 이 Spec과 Plan을 승인하는 PR에서 만들어 승인 기록을 담습니다. TSK-0002는 그 작업을 시작하는 PR에서 만듭니다.

#### Reading and Handoff

모든 작업은 `spec.md`와 이 Plan을 먼저 읽습니다.

| Work Unit | Read First | Done When | Hands Over | Over Limit |
| --- | --- | --- | --- | --- |
| WU1 | `modules/wiki/src/lib.rs`, `src-tauri/src/domain/wiki.rs`, `src-tauri/src/domain/tokens.rs` | 시험이 통과하고 개발용 앱이 모의 위키로 보냅니다 | 화면이 부를 명령 | none |
| WU2 | `frontend/src/features/wiki/` | 운영자가 화면을 확인합니다 | 보내기 화면 | none |

### Dependency Edges

WU1, WU2의 차례로 이어집니다.

#### Change and Rollback

설치하지 않으므로 지금 쓰는 것은 바뀌지 않습니다. 되돌릴 때는 해당 PR을 되돌리는 커밋을 만듭니다.

## Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-0001 | 모듈, 앱, 화면의 모든 자동 시험이 통과합니다 | `modules`, `src-tauri`, `frontend` | 합성 자료, PC 안의 모의 위키 | 모든 PR | 각 Task의 Results |
| CHK-0002 | 운영자가 화면을 봅니다 | 개발용 앱 | 합성 자료, PC 안의 모의 위키 | 마지막 PR | TSK-0002의 Results |

### Selected Checks

시험을 먼저 쓰고 실패를 본 뒤 구현합니다. 화면은 만든 앱을 보안 정책과 함께 띄워 찍은 그림으로도 확인합니다.

### Evidence Plan

포맷, 린트, 시험은 훅과 PR 검사가 돌립니다. Review risk는 둘 다 high이며 독립 리뷰를 받습니다. 결과는 각 Task에 적습니다.

## Promotion Map

### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PRM-0001 | SPEC-0008 | System Architect | `docs/00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md` | 보내기 토큰, 파일을 고르고 확인하는 경계, 답을 받지 못했을 때의 처리를 더합니다 | 독립 리뷰 | SPEC-0008-TSK-0002 |

#### Durable Meaning

파일은 앱이 연 창에서 사람이 고르고 확인해야만 나간다는 규칙은 이 package보다 오래 남습니다.

### Consumer Updates

REQ-0003의 Verification Links에 시험의 위치를 적습니다. WU2의 리뷰가 확인합니다.
