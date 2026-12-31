---
title: "Workspace Architecture Decisions"
version: "2.0.1"
type: "common/readme"
status: "active"
owner: "System Architect"
updated: "2026-12-31"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
---
# Workspace Architecture Decisions

## Responsibility

### Purpose

현재 governance workspace와 제품의 구조를 왜 이렇게 선택했는지, 즉 문제·선택·이유·대안·결과를
결정 단위로 담습니다. 과거 Spec이나 Git history를 읽지 않아도 현재 결정을 이해할 수
있게 합니다.

#### Audience

구조를 바꾸려 하거나 현재 구조의 이유를 확인하는 유지 관리자, 아키텍트와 에이전트.

#### Inputs and Outputs

현재 정책·도구 소유자를 근거로 결정의 이유를 제공합니다. 운영 규칙 본문은 각 정책
소유자에게 남기고, 실제 실행 결과와 인수는 해당 Task에 남깁니다.

### Excluded Responsibilities

운영 규칙 본문, 현재 구조 설명, 작업 이력·시험별 승인 기록, 아직 구현하지 않은 제품의 결정은
각 정본을 따릅니다. 내용이 없는 결정 파일을 양식을 채우기 위해 만들지 않습니다.

## Current Contents

### Paths

실제 결정 문서는 다음과 같습니다.

#### Documents

| Path | Purpose |
| --- | --- |
| [0001-feature-modules.md](./0001-feature-modules.md) | 기능마다 나눈 Cargo crate: 앱의 기능을 창과 서로에게서 떼어 두는 배치 |
| [0002-design-in-the-spec-package.md](./0002-design-in-the-spec-package.md) | 만들 설계는 Spec Package 안에: 아직 만들지 않은 설계의 자리 |

### Owners

System Architect가 이 컬렉션의 결정을 소유합니다. 각 결정이 가리키는 운영 규칙은
그 정책의 소유자가 유지합니다.

## Usage

### Entry Points

#### Upstream and Downstream

- [Workspace Architecture](../README.md)
- [Workspace Architecture Descriptions](../01.descriptions/README.md)

#### Policy and Templates

문서 양식은 [문서 양식 허브](../../../99.templates/README.md)에서, 각 결정을 실행하는
정책은 결정 문서의 Canonical Owners에서 찾습니다. 이 색인과 결정 문서는 승인이나
실행 권한을 부여하지 않습니다.

### Checks

#### Create and Review

workspace decision profile을 사용하고, 파일 이름은 `0001-이름`처럼 다음 번호로
시작하며 날짜를 넣지 않습니다. 현재 유효한 의미만 기록하고 규칙 본문은 복제하지 않고 소유자를
연결합니다.

#### Transition and Exit

결정이 바뀌면 해당 문서를 현재 내용으로 고치고 `version`을 올립니다. 문서를 추가·
이동·제거하면 이 Documents 표와 링크 소비자를 함께 갱신합니다.
