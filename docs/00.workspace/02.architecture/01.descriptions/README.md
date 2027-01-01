---
title: "Workspace Architecture Descriptions"
version: "2.0.1"
type: "common/readme"
status: "active"
owner: "System Architect"
updated: "2027-01-01"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
---
# Workspace Architecture Descriptions

## Responsibility

### Purpose

이 프로젝트가 만드는 제품의 현재 구현 구조·흐름·상태 소유자를 설명합니다.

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
| [0007-desktop-receiver.md](./0007-desktop-receiver.md) | 데스크톱 수신 앱: 이 프로젝트가 만드는 제품의 구성 요소, 흐름, 신뢰 경계와 결정 |

### Owners

System Architect가 이 컬렉션의 설명을 소유합니다.

## Usage

### Entry Points

#### Upstream and Downstream

- [Workspace Architecture](../README.md)
- [Spec Packages](../../../03.specs/README.md)

#### Policy and Templates

문서 양식은 [문서 양식 허브](../../../99.templates/README.md)에서 찾습니다.
아직 구현하지 않은 제품의 설계는 Stage 99 `design.md` 프로필 등록과 [WS-ADR-0002](../02.decisions/0002-design-in-the-spec-package.md)(초안) 승인 이후 각 Spec Package(`docs/03.specs/####-*/`)에 배치할 예정입니다. 제품 문서를 이 workspace의 runtime 정책으로 사용하지 않습니다.

### Checks

#### Create and Review

workspace architecture profile을 사용하고, 파일 이름은 `0001-이름`처럼 다음 번호로
시작합니다. 구현한 요구사항은 제품 기술서의 Adoption Boundaries에 번호와 맡은 곳만 적습니다.

#### Transition and Exit

문서를 이동하면 이 색인과 링크 소비자를 함께 갱신하고 기존 실행 근거는 보존합니다.
