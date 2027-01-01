---
title: "Workspace Architecture Diagrams"
version: "1.0.0"
type: "common/readme"
status: "active"
owner: "System Architect"
updated: "2027-01-01"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
---
# Workspace Architecture Diagrams

## Responsibility

### Purpose

현재 구현된 제품과 워크스페이스 아키텍처 문서(`docs/00.workspace/02.architecture/01.descriptions/`)에
연결되는 Mermaid(`.mmd`) 다이어그램 원본을 보관합니다.
[Documentation Protocol](../../03.process/0005-documentation-protocol.md) 2절(Architecture diagrams)에
따라 그림은 본문의 보조 표현이며, 글과 그림이 다르면 글이 정본입니다.

#### Audience

현재 데스크톱 앱과 모듈의 경계·의존·흐름을 빠르게 파악하는 개발자, 아키텍트, 리뷰어, AI 에이전트.

#### Inputs and Outputs

`01.descriptions/`의 현행 구조 문서를 근거로 다이어그램을 유지합니다. 결정 문서(`02.decisions/`)에는
다이어그램을 두지 않습니다. 구조나 흐름이 바뀌는 PR에서 연결된 다이어그램을 함께 갱신합니다.

### Excluded Responsibilities

정책 본문, 아키텍처 결정 근거, 아직 구현하지 않은 제품 설계의 그림(`docs/02.architecture/03.diagrams/`)은
이 폴더의 책임이 아닙니다.

## Current Contents

### Paths

현재 등록된 아키텍처 다이어그램 파일은 아래와 같습니다.

#### Documents

| Path | Purpose |
| --- | --- |
| [desktop-receiver-system-context.mmd](./desktop-receiver-system-context.mmd) | `WS-AD-0007` Context and Boundaries: Windows 11 PC 내부 경계와 HTTPS 외부 시스템 연결 |
| [desktop-receiver-crate-and-capability-structure.mmd](./desktop-receiver-crate-and-capability-structure.mmd) | `WS-AD-0007` Structure: `frontend/`, `src-tauri/`, `modules/*` 의존 방향과 `borders.rs`·Tauri capability 경계 |
| [desktop-receiver-runtime-flows.mmd](./desktop-receiver-runtime-flows.mmd) | `WS-AD-0007` Normal Flow: 보고서 수신(`pending`→노트→`current`→확인)과 위키 자료 보내기(`auth/me`→`MessageBoxW`→1회 전송) 흐름 |

### Owners

System Architect가 이 폴더의 다이어그램 색인을 소유하며, 각 다이어그램은 연결된
아키텍처 문서의 소유자가 함께 유지합니다.

## Usage

### Entry Points

#### Upstream and Downstream

- [Workspace Architecture](../README.md)
- [WS-AD-0007 데스크톱 수신 앱](../01.descriptions/0007-desktop-receiver.md)

#### Policy and Templates

- [Documentation Protocol](../../03.process/0005-documentation-protocol.md)
- [Document Language and Naming](../../03.process/0002-document-language-and-naming.md)

### Checks

#### Create and Review

다이어그램을 추가하거나 수정할 때는 연결된 `01.descriptions/` 문서의 해당 절(Context and Boundaries,
Structure, Normal Flow, Failure and Recovery)과 모순이 없는지 확인하고, Mermaid 문법 오류나
비공개 주소·토큰·경로 노출이 없는지 점검합니다.

#### Transition and Exit

구조가 폐기되거나 변경되면 같은 PR에서 다이어그램을 갱신하거나 제거하고 위 Documents 표를 함께 정리합니다.
