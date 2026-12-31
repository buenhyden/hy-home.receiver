---
title: "Design and Present Structure Plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "System Architect"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0004-PLAN-0001"
parent_ids: ["SPEC-0004"]
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
---
# Design and Present Structure Plan

## Overview

### Outcome

[SPEC-0004](spec.md)를 PR 하나로 끝냅니다. 정책, 새 문서, 링크, 원본의 삭제가 함께 병합됩니다.

#### Scope

- `docs/00.workspace/**`, `docs/02.architecture/**`, `docs/03.specs/**`
- `docs/01.requirements/0002-desktop-receiver.md`: 링크
- `docs/90.references/README.md`, `docs/99.templates/README.md`, `docs/README.md`, `README.md`, `.agents/knowledge/project-map.md`: 두 폴더를 설명하는 문장
- `docs/99.templates/registry.json`: 새 Spec의 번호
- `modules/vault-receiver/tests/borders.rs`: 주석에 적힌 문서 번호

### Constraints

저장소가 공개이므로 비공개 저장소의 이름과 글을 옮겨 적지 않습니다.

#### Risks and Mitigations

| 위험 | 알아채는 신호 | 대응 | 담당 |
| --- | --- | --- | --- |
| 옮기다 효력 있는 의미가 빠짐 | 리뷰어의 대조 | 고친 뒤 다시 대조합니다 | System Architect |
| 새 규칙이 있던 규칙과 어긋남 | 리뷰어의 검토 | 병합하지 않습니다 | Governance Architect |

#### Escalation

Stage 99의 양식이나 검사 도구를 바꿔야 하면 멈추고 따로 승인받습니다.

## Dependencies

### Prerequisites

- 저장소 소유자가 승인한 이 Spec과 Plan

### Shared Resources

SPEC-0002와 SPEC-0003의 Plan을 함께 고칩니다. 정책은 Governance Architect, 두 아키텍처 폴더는 System Architect, 등록부와 Stage 90, 99의 안내문은 Docs Governance의 것입니다.

## Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | 모든 아키텍처 문서가 내용에 맞는 폴더에 있습니다 | none | System Architect | 위의 Scope | AC-0001 ~ AC-0003 | V-0004-01 ~ V-0004-03 |

### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | SPEC-0004-TSK-0001 |

작업을 나누지 않습니다. 규칙만 먼저 병합하면 저장소가 그 규칙을 어긴 채로 남기 때문입니다.

#### Reading and Handoff

| Work Unit | Read First | Done When | Hands Over | Over Limit |
| --- | --- | --- | --- | --- |
| WU1 | `docs/00.workspace/03.process/0003-document-lifecycle.md`, `docs/02.architecture/01.descriptions/0001-desktop-receiver.md`, `docs/02.architecture/02.decisions/0001-feature-modules.md` | 리뷰와 검사를 통과하고 소유자가 받아들입니다 | 다음 Spec이 완료할 때 따를 규칙 | none |

### Dependency Edges

없습니다.

#### Change and Rollback

지우는 파일은 `docs/02.architecture/02.decisions/0001-feature-modules.md` 하나입니다. 되돌릴 때는 PR을 되돌리는 커밋을 만듭니다. 원본은 `main`의 `9548d7f`에 있습니다.

## Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-0001 | 문서의 형식과 링크가 맞습니다 | 바뀐 문서 | none | PR | TSK-0001의 Results |

### Selected Checks

쓰지 않은 리뷰어의 대조, 모든 Markdown의 상대 링크 확인, 원본의 복원 비교, 저장소의 커밋과 PR 검사입니다. 코드는 주석 한 줄만 바뀌므로 있는 시험으로 충분합니다.

### Evidence Plan

Review risk는 high입니다. 정책의 뜻이 바뀌기 때문입니다. 결과는 TSK-0001에 적습니다.

## Promotion Map

### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PRM-0001 | AC-0001 | Governance Architect | `docs/00.workspace/03.process/0003-document-lifecycle.md` | 두 폴더를 설명하는 정책과 안내문 | 독립 리뷰 | SPEC-0004-TSK-0001 |
| PRM-0002 | AC-0002, `PROD-AD-0001`의 구현한 부분 | System Architect | `docs/00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md` | REQ-0002, SPEC-0002, SPEC-0003의 링크 | 독립 리뷰 | SPEC-0004-TSK-0001 |
| PRM-0003 | AC-0002, `PROD-ADR-0001` | System Architect | `docs/00.workspace/02.architecture/02.decisions/0001-feature-modules.md` | `PROD-ADR-0002`와 경계 시험의 번호. 원본은 지웁니다 | 독립 리뷰, 복원 비교 | SPEC-0004-TSK-0001 |

#### Durable Meaning

두 폴더의 구분과 옮기는 규칙, 앱의 지금 구조, 기능마다 crate를 나눈 결정입니다.

### Consumer Updates

위의 표에 적은 문서입니다. 리뷰어가 남은 소비자가 없는지 확인합니다.
