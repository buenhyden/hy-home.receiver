---
title: "Workspace Process Policies"
version: "2.0.7"
type: "common/readme"
status: "active"
owner: "Governance Architect"
updated: "2026-12-30"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
---
# Workspace Process Policies

## Responsibility

### Purpose

작업 흐름, 변경 통제, 문서 생명주기, 버전, Git·CI·초기화 절차의 의미를 담습니다.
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
| [0001-ci-cd-workflow.md](./0001-ci-cd-workflow.md) | CI/CD Workflow Governance: 저장소 검사, 브랜치 승격, 릴리스 워크플로와 권한, 배포 승인의 기준 |
| [0002-document-language-and-naming.md](./0002-document-language-and-naming.md) | Document Language and Naming: 문서의 언어를 실제 독자에 맞추고 폴더와 파일 이름을 짓는 규칙 |
| [0003-document-lifecycle.md](./0003-document-lifecycle.md) | Document Lifecycle: 문서의 상태, 완료, 승격, 보존과 삭제를 정하는 규칙 |
| [0004-document-links.md](./0004-document-links.md) | Document Links: 문서가 무엇을 어느 방향으로 어떤 권위로 참조할 수 있는지 정하는 규칙 |
| [0005-documentation-protocol.md](./0005-documentation-protocol.md) | Documentation Protocol: 문서가 권위를 얻는 방법, 실행 증거를 두는 곳, Stage 99 계약의 적용 방법 |
| [0006-git-workflow.md](./0006-git-workflow.md) | Git Workflow Governance: 브랜치, 커밋, PR, 리뷰, 병합과 워크트리를 다루는 흐름 |
| [0007-github-repository-governance.md](./0007-github-repository-governance.md) | GitHub Repository Governance: GitHub에 두려는 통제와, 실제로 시행된다고 말하기 전에 필요한 증거 |
| [0008-project-initialization-intake.md](./0008-project-initialization-intake.md) | Project Initialization Intake: 파생 프로젝트를 만들거나 새 스택을 켜기 전에 정해야 하는 항목 |
| [0009-request-intake.md](./0009-request-intake.md) | Request Intake: 요청을 받고 첫 쓰기 전에 이해한 내용을 보이며 질문 한도를 지키는 방법 |
| [0010-sdlc.md](./0010-sdlc.md) | Autonomous SDLC Workflow: 의도에서 운영까지 이어지는 하나의 개발 흐름과 단계별 책임 |
| [0011-sdlc-gates.md](./0011-sdlc-gates.md) | SDLC Gates: Spec 범위, 실행, 통합을 사람이 승인하는 지점 |
| [0012-versioning.md](./0012-versioning.md) | Versioning: 버전을 갖는 대상마다 버전 칸, 소유자와 올리는 기준 |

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
