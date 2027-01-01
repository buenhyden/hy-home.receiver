---
title: "Workspace Architecture"
version: "2.1.0"
type: "common/readme"
status: "active"
owner: "System Architect"
updated: "2027-01-01"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
---
# Workspace Architecture

## Responsibility

### Purpose

현재 governance workspace의 개발·검증·에이전트·메모리 구성과 소유 관계를 설명합니다.
Template 유지보수 모드에서는 dev 작업환경의 실제 도구와 projection 흐름을 함께 다룹니다.
하네스는 새 프로젝트에 실리는 제품이기도 하며, 그 구조도 여기에 있습니다. 구조를 고른 결정 기록은
템플릿 저장소의 `dev`에 있습니다. 이 프로젝트가 만드는 제품의 지금 구조도 다른 파일에 담습니다.
아직 구현하지 않은 제품 설계는 [제품 설계 허브](../../02.architecture/README.md)가 소유합니다.

#### Audience

현재 작업환경과 제품의 구조, 운영 담당자를 찾는 유지 관리자, 아키텍트, QA와 에이전트.

#### Inputs and Outputs

현행 정책과 도구 소비자, 제품의 코드를 근거로 지금의 구조를 설명합니다. 실제 실행
결과와 인수는 해당 Task에 남기며 이 색인이 대신 기록하지 않습니다.

### Excluded Responsibilities

공통 용어 정의, 정책 본문과 실행 일지는 각 정본이 소유합니다. 제품의 기술서는 자기가 답하는
요구사항의 번호만 적고, 요구사항의 뜻은 Stage 01이 소유합니다. 현재 구조를 선택한 이유는 [02.decisions](./02.decisions/README.md)가 결정 단위로 담습니다.

## Current Contents

### Paths

현재 실제 설명·결정 문서 컬렉션은 아래와 같습니다.

#### Documents

| Path | Purpose |
| --- | --- |
| [01.descriptions](./01.descriptions/) | 작업환경의 통제 평면 허브와 5개 서브시스템, 그리고 제품의 지금 구조와 소유 관계 |
| [02.decisions](./02.decisions/) | 지금 구조를 선택한 이유와 결정 기록. 작업환경의 결정 원문은 템플릿 유지보수 브랜치 `dev`에 있고, 여기에는 이 프로젝트의 결정이 있습니다 |
| [03.diagrams](./03.diagrams/) | 현행 아키텍처 설명(`01.descriptions/`)에 연결된 Mermaid(`.mmd`) 다이어그램 원본 |

### Owners

System Architect가 현재 구조 설명과 결정을 소유합니다. 유지 절차는
[Workspace Maintenance](../06.maintenance/README.md)가 소유합니다.

## Usage

### Entry Points

#### Upstream and Downstream

- [Workspace Policies](../README.md)
- [Product Architecture](../../02.architecture/README.md)
- [Workspace Maintenance](../06.maintenance/README.md)

#### Policy and Templates

아직 구현하지 않은 제품의 설계와 결정은 [제품 설계 허브](../../02.architecture/README.md)에서,
문서 양식은 [문서 양식 허브](../../99.templates/README.md)에서 찾습니다. 이 링크는
정본을 찾기 위한 탐색 경로이며 제품 결정을 runtime 정책으로 승격하지 않습니다. 구현한 설계를 여기로
옮기는 기준과 순서는 [Document Lifecycle](../03.process/0003-document-lifecycle.md) 7절이 정합니다.

### Checks

#### Create and Review

등록된 workspace architecture 양식으로 실제 구조만 작성합니다. 제품
인터페이스나 정책 정의를 복제하지 않고 해당 소유자를 연결합니다.

#### Transition and Exit

구성원이 바뀌면 이 Documents 표와 실제 경로 소비자를 함께 갱신합니다. 현재
구조 설명을 실행 성공이나 승인 근거로 사용하지 않습니다.
