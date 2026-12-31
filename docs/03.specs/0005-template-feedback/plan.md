---
title: "Template Feedback Plan"
version: "1.2.0"
type: "sdlc/plan"
status: "approved"
owner: "Ops Manager"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0005-PLAN-0001"
parent_ids: ["SPEC-0005"]
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
---
# Template Feedback Plan

## Overview

### Outcome

[SPEC-0005](spec.md)의 기능을 만들고(WU1), 모든 저장소가 함께 쓰는 공통판으로 바꾸고(WU2), 공통판의 새 판을 받습니다(WU3). 각각 PR 하나입니다.

#### Scope

- `.agents/skills/template-feedback/**`, `.agents/skills/README.md`, `.claude/skills/template-feedback/SKILL.md`
- `.agents/config/template-feedback.json`
- `.claude/hooks/session-start.sh`, `.codex/hooks.json`, `.codex/README.md`
- `.github/workflows/project-ci.yml`: Skill의 시험을 돌리는 한 단계
- `tests/test_session_start.py`, `tests/test_secret_scan.py`, `tests/README.md`
- `.agents/governance/provider-support.md`, `docs/00.workspace/05.environment/0001-agent-environment.md`, `docs/00.workspace/06.maintenance/0001-workspace-maintenance.md`
- `docs/03.specs/**`, `docs/99.templates/registry.json`: 새 Spec과 그 번호

### Constraints

저장소가 공개이므로 비공개 템플릿의 이슈와 글을 옮겨 적지 않습니다.

#### Risks and Mitigations

| 위험 | 알아채는 신호 | 대응 | 담당 |
| --- | --- | --- | --- |
| 비공개 내용이 이슈로 나감 | 등록 전에 글을 다시 읽음 | 분명하지 않으면 등록하지 않고 사용자에게 넘깁니다 | Ops Manager |
| 세션 시작이 느려지거나 멈춤 | 훅의 시험, 5초 제한 | 알림을 건너뜁니다 | Platform Engineer |

#### Escalation

네트워크를 쓰는 프로그램이나 예약 작업이 필요해지면 멈추고 따로 승인받습니다.

## Dependencies

### Prerequisites

- 저장소 소유자가 승인한 이 Spec과 Plan
- `main`에 병합한 SPEC-0004

### Shared Resources

SPEC-0003의 작업과 `docs/03.specs/README.md`와 등록부를 함께 쓰므로 하나씩 병합합니다. 훅과 검사는 Platform Engineer, 제공자 안내와 Skill 목록은 Governance Architect, 등록부는 Docs Governance의 것이며 그 역할이 리뷰합니다.

## Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | 세션 시작이 등록할 때를 알리고 Skill이 등록을 맡습니다 | none | Ops Manager | 위의 Scope | AC-0001 ~ AC-0004 | V-0005-01 ~ V-0005-04 |
| WU2 | Skill이 공통판 1.0.0이 되고 켜진 상태와 등록일은 그대로입니다 | WU1 | Ops Manager | 위의 Scope에서 `tests/`와 등록부를 뺀 것 | AC-0001, AC-0004 | V-0005-01, V-0005-02, V-0005-04 |
| WU3 | Skill이 공통판 1.0.3이 되고 켜진 상태와 등록일은 그대로입니다 | WU2 | Ops Manager | `.agents/skills/template-feedback/**`, `docs/03.specs/0005-template-feedback/**` | AC-0001, AC-0004 | V-0005-01, V-0005-04 |

### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | SPEC-0005-TSK-0001 |
| WU2 | SPEC-0005-TSK-0002 |
| WU3 | SPEC-0005-TSK-0003 |

#### Reading and Handoff

| Work Unit | Read First | Done When | Hands Over | Over Limit |
| --- | --- | --- | --- | --- |
| WU1 | `.agents/skills/README.md`, `.claude/hooks/session-start.sh`, `docs/00.workspace/06.maintenance/0001-workspace-maintenance.md` | 리뷰와 검사를 통과하고 소유자가 받아들입니다 | 첫 등록 | none |
| WU2 | `.agents/skills/template-feedback/references/project.md`, `.claude/hooks/session-start.sh` | 리뷰와 검사를 통과하고 소유자가 바뀐 Spec을 받아들입니다 | 다음 등록 | none |
| WU3 | `.agents/skills/template-feedback/references/project.md`, `docs/03.specs/0005-template-feedback/spec.md` | 리뷰와 검사를 통과하고 소유자가 바뀐 Spec을 받아들입니다 | 다음 등록 | none |

### Dependency Edges

WU1, WU2, WU3의 차례로, 앞의 것이 병합된 뒤에 합니다.

#### Change and Rollback

`template-feedback.py off`로 바로 멈출 수 있습니다. 되돌릴 때는 PR을 되돌리는 커밋을 만듭니다. 이미 등록한 이슈는 남습니다.

## Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-0001 | 스크립트와 훅의 시험이 통과합니다 | Skill의 `scripts/`, `tests/` | 임시 저장소 | PR | 각 Work Unit의 Task의 Results |

### Selected Checks

시험을 먼저 쓰고 실패를 본 뒤 구현합니다. 제공자 연결은 생성기의 `--check`로 확인합니다.

### Evidence Plan

Review risk는 high입니다. 밖으로 글을 보내는 절차와 세션 시작 훅이 바뀌기 때문입니다. 결과는 각 Work Unit의 Task에 적습니다.

## Promotion Map

### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PRM-0001 | AC-0001, AC-0004 | Ops Manager | `.agents/skills/template-feedback/SKILL.md` | 유지보수 정책과 Skill 목록 | 독립 리뷰 | SPEC-0005-TSK-0001 |

#### Durable Meaning

켜고 끄는 규칙, 등록하는 절차와 밖으로 내보내지 않는 내용입니다.

### Consumer Updates

세션 시작 훅과 제공자 안내입니다. 리뷰어가 남은 소비자가 없는지 확인합니다.
