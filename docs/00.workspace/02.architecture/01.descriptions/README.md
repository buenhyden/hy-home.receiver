---
title: "Workspace Architecture Descriptions"
version: "1.3.0"
type: "common/readme"
status: "active"
owner: "System Architect"
updated: "2026-12-31"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
---
# Workspace Architecture Descriptions

## Responsibility

### Purpose

현재 governance workspace와 이 프로젝트가 만드는 제품의 구조·흐름·상태 소유자를 설명합니다.
Template 유지보수 모드에 해당하는 흐름은 그 조건을 함께 표시합니다.

#### Audience

작업환경 모델, 현재 정책·도구의 연결, 제품의 지금 구조를 확인하는 사람과 에이전트.

#### Inputs and Outputs

현재 소유 문서와 실제 소비자를 참조하며, 실행 관측은 해당 Task로 연결합니다.

### Excluded Responsibilities

아직 구현하지 않은 제품의 설계, 공통 용어 정의와 운영 규칙은 각 정본을 따릅니다.

## Current Contents

### Paths

실제 설명 문서는 다음과 같습니다.

#### Documents

| Path | Purpose |
| --- | --- |
| [0001-workspace-control-plane.md](./0001-workspace-control-plane.md) | 워크스페이스 통제 평면 허브: 7개 계층과 5개 서브시스템의 전체 경계와 소유 관계 |
| [0002-document-contract-and-governance-plane.md](./0002-document-contract-and-governance-plane.md) | 문서 계약과 거버넌스 평면: Registry, 공통 계약, 양식 세대, Stage 경계와 보존 규칙 |
| [0003-agent-surface-and-provider-runtime.md](./0003-agent-surface-and-provider-runtime.md) | 에이전트 표면과 공급자 런타임: `.agents/`, 3개 공급자 어댑터, 요청 접수, 훅과 Git 가드 |
| [0004-validation-environment-and-delivery.md](./0004-validation-environment-and-delivery.md) | 검증·격리 환경과 전달: 단계별 검증, 격리 검증 환경, 자원 승인 풀과 CI/CD·보안 갱신 |
| [0005-memory-session-and-runtime-state.md](./0005-memory-session-and-runtime-state.md) | 메모리·세션과 런타임 상태: 공유 메모리, 세션 캡처·예약 분석, 임시 영역과 병렬 임대 |
| [0006-template-distribution-and-bootstrap.md](./0006-template-distribution-and-bootstrap.md) | 템플릿 배포·계보와 초기화: `dev`/`main` 표면 분리, 릴리스 계보, 파생 초기화와 조건부 디자인 결속 |
| [0007-desktop-receiver.md](./0007-desktop-receiver.md) | 데스크톱 수신 앱: 이 프로젝트가 만드는 제품의 구성 요소, 흐름, 신뢰 경계와 결정 |

### Owners

System Architect가 이 컬렉션의 설명을 소유합니다.

## Usage

### Entry Points

#### Upstream and Downstream

- [Workspace Architecture](../README.md)
- [Product Architecture](../../../02.architecture/README.md)

#### Policy and Templates

문서 양식은 [문서 양식 허브](../../../99.templates/README.md)에서,
아직 구현하지 않은 제품의 설계와 결정은 [제품 설계 허브](../../../02.architecture/README.md)에서
찾습니다. 제품 문서를 이 workspace의 runtime 정책으로 사용하지 않습니다.

### Checks

#### Create and Review

workspace architecture profile을 사용하고, 파일 이름은 `0001-이름`처럼 다음 번호로
시작합니다. 구현한 요구사항은 제품 기술서의 Adoption Boundaries에 번호와 맡은 곳만 적습니다.

#### Transition and Exit

문서를 이동하면 이 색인과 링크 소비자를 함께 갱신하고 기존 실행 근거는 보존합니다.
