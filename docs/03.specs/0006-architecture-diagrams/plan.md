---
title: "Architecture Diagrams Plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0006-PLAN-0001"
parent_ids: ["SPEC-0006"]
initial_authorization: "SPEC-0006-TSK-0001"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
---
# Architecture Diagrams Plan

## Overview

### Outcome

[SPEC-0006](spec.md)를 PR 하나로 끝냅니다.

#### Scope

- `docs/00.workspace/03.process/0005-documentation-protocol.md`
- `docs/00.workspace/03.process/0002-document-language-and-naming.md`: 폴더 목록
- `docs/03.specs/**`, `docs/99.templates/registry.json`: 새 Spec과 그 번호

### Constraints

저장소가 공개이므로 비공개 저장소의 이름과 글을 옮겨 적지 않습니다.

#### Risks and Mitigations

| 위험 | 알아채는 신호 | 대응 | 담당 |
| --- | --- | --- | --- |
| 새 규칙이 있던 규칙이나 문서 양식과 어긋남 | 리뷰어의 검토 | 병합하지 않습니다 | Governance Architect |

#### Escalation

문서 양식이나 검사 도구를 바꿔야 하면 멈추고 따로 승인받습니다.

## Dependencies

### Prerequisites

- 저장소 소유자의 승인
- `main`에 병합한 SPEC-0004와 SPEC-0005

### Shared Resources

등록부는 Docs Governance, 아키텍처 폴더는 System Architect의 것입니다.

## Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | 정책이 그림의 자리와 관리를 정합니다 | none | Governance Architect | 위의 Scope | AC-0001 | V-0006-01 |

### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | SPEC-0006-TSK-0001 |

#### Reading and Handoff

| Work Unit | Read First | Done When | Hands Over | Over Limit |
| --- | --- | --- | --- | --- |
| WU1 | `docs/00.workspace/03.process/0005-documentation-protocol.md`, `docs/00.workspace/02.architecture/README.md` | 리뷰와 검사를 통과합니다 | 첫 그림을 넣을 때 따를 규칙. 그때 폴더의 등록과 System Architect의 쓰기 범위도 정합니다 | none |

### Dependency Edges

없습니다.

#### Change and Rollback

되돌릴 때는 PR을 되돌리는 커밋을 만듭니다.

## Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-0001 | 정책이 규칙을 한 번만, 다른 정책과 어긋나지 않게 적습니다 | 바뀐 문서 | none | PR | TSK-0001의 Results |

### Selected Checks

독립 리뷰와 저장소의 커밋, PR 검사입니다. 코드는 바뀌지 않습니다.

### Evidence Plan

Review risk는 high입니다. 정책에 의무를 더하기 때문입니다. 결과는 TSK-0001에 적습니다.

## Promotion Map

### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PRM-0001 | AC-0001 | Governance Architect | `docs/00.workspace/03.process/0005-documentation-protocol.md` | `docs/00.workspace/03.process/0002-document-language-and-naming.md`의 폴더 목록 | 독립 리뷰 | SPEC-0006-TSK-0001 |

#### Durable Meaning

그림의 폴더, 문서 안의 위치와 관리 방법입니다.

### Consumer Updates

폴더 목록 하나입니다. 아직 그림이 없어 고칠 문서는 없습니다.
