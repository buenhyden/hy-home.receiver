---
title: "Architecture Hub"
version: "4.2.0"
type: "common/readme"
status: "active"
owner: "System Architect"
updated: "2026-12-31"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
---
# Architecture Hub

## Responsibility

### Purpose

Stage 02는 이 프로젝트가 만들 제품, 서비스나 인프라의 설계와 결정 가운데 아직 구현하지 않은 것만 담습니다. 남은 설계가 없으면 비어 있고, 채우려고 문서를 만들지 않습니다. 구조를 정하고 평가하는 아키텍트, Spec 작성자, 리뷰어와 agent가 대상입니다.

#### Inputs and Outputs

현재 승인된 [Requirements](../01.requirements/README.md)를 근거로 삼습니다. 구조적이거나 지속적인 선택일 때 Stage 02를 변경하며, [Spec Package](../03.specs/README.md)를 통해 경계가 정해진 작업을 실행합니다.

### Excluded Responsibilities

지금 있는 제품의 구조와, 작업 환경과 에이전트 하네스의 구조와 그것을 고른 이유는 [Workspace Architecture](../00.workspace/02.architecture/README.md)가, 유지 절차는 [Workspace Maintenance](../00.workspace/06.maintenance/README.md)가 소유합니다.

여기의 문서는 임시 설계입니다. 구현한 부분은 그 작업을 완료하기 전에 [Document Lifecycle](../00.workspace/03.process/0003-document-lifecycle.md) 7절의 기준과 순서로 옮기고 원본을 지웁니다. 지속 문서는 이 폴더의 설계 문서를 링크하지 않습니다.

## Current Contents

### Paths

현재 하위 컬렉션은 아래 Documents 표가 나열합니다. 하위 폴더는 첫 문서를 더하는 변경이 표의 행과 함께 만듭니다.

#### Documents

| Path | Purpose |
| --- | --- |
| [AGENTS.md](./AGENTS.md) | AI 에이전트용 폴더 라우트 |
| [01.descriptions/0001-desktop-receiver.md](./01.descriptions/0001-desktop-receiver.md) | Wiki Module of the Desktop App |
| [02.decisions/0002-shared-https-client.md](./02.decisions/0002-shared-https-client.md) | One HTTPS Client for All Modules |
| [CLAUDE.md](./CLAUDE.md) | Claude가 같은 폴더의 `AGENTS.md`를 읽게 하는 import |

### Owners

이 폴더의 소유 역할은 [System Architect](../../.agents/roles/system-architect.md)입니다.

#### Classification

`01.descriptions/`는 만들 구조와 요구사항 배분을, `02.decisions/`는 구조적인 선택을 담습니다. `AGENTS.md`는 이 폴더에서 작업하는 agent에게 소유 role, 절차, 양식과 검증을 안내합니다.

## Usage

### Entry Points

#### Upstream and Downstream

- [Requirements](../01.requirements/README.md)
- [Spec Packages](../03.specs/README.md)
- [Operations](../05.operations/README.md)
- [Workspace Architecture](../00.workspace/02.architecture/README.md)

#### Policy and Templates

개별 구조 설명과 결정은 위 Documents 표의 해당 컬렉션에서 찾습니다. 작성 절차와 양식은 다음 정본을 따릅니다.

Architecture Description이 있으면 그 문서의 Requirement Disposition 표가 아직 구현하지 않은 요구사항마다 어느 문서가 답하는지 적습니다. 구현한 요구사항은 지금 구조의 기술서가 번호로 적습니다. 둘 다 없으면 요구사항은 아키텍처 소유자를 적지 않고, Spec은 아키텍처를 `none`으로 추적합니다.

- [문서 작성 절차](../00.workspace/03.process/0005-documentation-protocol.md)
- [문서 양식 안내](../99.templates/README.md)

### Checks

#### Create and Review

`PROD-AD-####` 또는 `PROD-ADR-####`와 짝을 이루는 `####-slug.md`를 사용합니다. 번호는 Registry가 발급한 상한 다음부터이고, 새 프로젝트는 `0001`부터입니다. 양식은 [Stage 99 Registry](../99.templates/registry.json)의 `sdlc:architecture-description`과 `sdlc:architecture-decision` profile로 결정합니다. 하나의 architectural concern에는 하나의 current decision만 유지합니다. 작성 후 문서가 등록 양식과 상태 전이 규칙을 지키는지 확인하고, 전체 검증은 프로젝트가 선택한 스택의 검사로 실행합니다.

#### Transition and Exit

더는 현행이 아니거나 내용을 모두 옮긴 문서는 Git 이력으로 떠나며, 보관 폴더로 옮기지 않습니다. 결정을 대체할 때는 같은 변경에서 새 결정의 `supersedes`와 이전 결정의 `superseded_by`를 함께 적습니다.
