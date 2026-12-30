---
title: "Workspace Quality Policies"
version: "2.2.1"
type: "common/readme"
status: "active"
owner: "Governance Architect"
updated: "2026-12-30"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
---
# Workspace Quality Policies

## Responsibility

### Purpose

품질·완료 정의, 보호 행위 승인, 데이터 처리, 디자인 적용 기준을 담습니다.
사람과 에이전트가 함께 지키는 워크스페이스(W) 계층 정책입니다.

#### Audience
워크스페이스 정책을 찾거나 바꾸는 사람과 에이전트.

#### Inputs and Outputs

규칙(rule)은 지속되는 의미를 서술합니다. 통제(control)는 그 의미를 시행
(enforcement), 증거, 예외, 검증에 결부시킵니다.

### Excluded Responsibilities

에이전트 실행(A)과 실행 강제(I) 규칙은 `.agents/governance/`에, 제품 요구와
구조는 Stage 01·02에, 운영 절차는 Stage 05에, 문서 형식은 Stage 99에, 실행
상태는 현재의 Spec Package에 속합니다.

## Current Contents

### Paths

이 디렉터리는 아래 Documents에 나열된 직접 하위 경로로 구성됩니다.

#### Documents

| Path | Purpose |
| --- | --- |
| [0001-approval-boundaries.md](./0001-approval-boundaries.md) | Approval Boundaries: 변경 전에 사람의 승인이 필요한 행위와 검사를 미룰 때의 예외 기록 |
| [0002-data-handling.md](./0002-data-handling.md) | Data Handling: 비밀 값, 자격 증명과 개인 정보를 읽고 저장하고 보낼 때의 보호 규칙 |
| [0003-design-system.md](./0003-design-system.md) | Design System Governance: 화면이 있는 프로젝트의 디자인을 디자인 시스템 저장소에 맡기고, 화면이 없는 곳에는 디자인 파일을 두지 않는 규칙 |
| [0004-independent-review.md](./0004-independent-review.md) | Independent Review: 위험에 따라 필요한 리뷰, 리뷰할 수 있는 주체와 리뷰가 주지 않는 권한 |
| [0005-postflight.md](./0005-postflight.md) | Postflight: 작업을 닫기 전에 구현, 문서, 증거, 위험과 인계를 맞추는 확인 |
| [0006-quality-standards.md](./0006-quality-standards.md) | Agent Quality and Safety Standards: 작업의 정확성, 안전, 시험과 증거를 위험에 비례해 요구하는 기준 |
| [0007-validation-lifecycle.md](./0007-validation-lifecycle.md) | Validation Lifecycle: 검사를 어느 단계에서 왜 돌리고 언제 앞선 결과를 다시 쓸 수 있는지 정하는 규칙 |

### Owners

이 색인의 소유자는 front matter `owner`에 기록된 Governance Architect입니다.

#### Authority Boundary

소유 파일을 다시 서술하는 대신 그 파일을 수정합니다. 각 정책의 책임 계층은
SDLC의 Responsibility Layers가 정합니다.

## Usage

### Entry Points

#### Upstream and Downstream

- [Workspace Policies](../README.md)
- [Agent Governance](../../../.agents/governance/README.md)

#### Policy and Templates

- Document Registry (`docs/99.templates/registry.json`)

### Checks

#### Create and Review

정책을 추가하기 전에, 어떤 현재의 소유자도 그 규칙을 흡수할 수 없음을
증명합니다. 공통 점검에는 프로젝트가 선택한 스택의 검사를 사용합니다.

#### Transition and Exit

이 색인 자체에는 상태 전이가 없습니다. 정책이 추가되거나 제거되면 Documents 표를 갱신합니다.
