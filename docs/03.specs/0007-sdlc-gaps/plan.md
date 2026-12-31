---
title: "Gaps of the Development Procedure Plan"
version: "1.0.3"
type: "sdlc/plan"
status: "approved"
initial_authorization: "SPEC-0007-TSK-0001"
owner: "Governance Architect"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0007-PLAN-0001"
parent_ids: ["SPEC-0007"]
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
---
# Gaps of the Development Procedure Plan

## Overview

### Outcome

[SPEC-0007](spec.md)의 서른 항목을 PR 셋으로 고치고, 마지막에 여섯 가지 일을 다시 따라가 봅니다.

#### Scope

- WU1: `AGENTS.md`, `CONTRIBUTING.md`, `README.md`, `.github/PULL_REQUEST_TEMPLATE.md`, `.github/repository-surface.md`, `tests/README.md`, `.agents/prompts/request-intake.md`, `scripts/AGENTS.md`, `docs/01.requirements/AGENTS.md`, `docs/00.workspace/03.process/{0006,0009,0010}-*.md`, `docs/00.workspace/04.quality/{0001,0004,0005,0006}-*.md`, `.agents/skills/{spec-driven-sdlc,change-review,research-brief}/SKILL.md`
- WU2: `docs/00.workspace/03.process/{0003,0011}-*.md`, `docs/05.operations/04.incidents/README.md`, `docs/99.templates/README.md`, `docs/99.templates/registry.json`의 설명 한 줄, `docs/99.templates/02.templates/05.operations/postmortem.template.md`, `.agents/skills/risk-report/SKILL.md`
- WU3: `docs/00.workspace/03.process/{0003,0005,0008,0010}-*.md`, `docs/02.architecture/AGENTS.md`, `docs/99.templates/AGENTS.md`, `docs/99.templates/README.md`, `docs/99.templates/02.templates/03.specs/{spec,task}.template.md`, `docs/05.operations/{AGENTS,README}.md`, `docs/05.operations/04.incidents/README.md`, `docs/90.references/AGENTS.md`, `.agents/skills/repo-bootstrap/SKILL.md`
- 모두: `docs/03.specs/**`, 바뀐 양식과 새 Spec의 번호를 적는 `docs/99.templates/registry.json`, 생성기가 만드는 제공자 파일

### Constraints

저장소가 공개이므로 비공개 저장소의 이름과 글을 옮겨 적지 않습니다. 규칙을 더하기보다 어긋난 문장을 지웁니다.

#### Risks and Mitigations

| 위험 | 알아채는 신호 | 대응 | 담당 |
| --- | --- | --- | --- |
| 고친 규칙이 안전장치를 약하게 함 | 리뷰어가 G02, G07, G08, G10, G12를 따로 봄 | 병합하지 않고 문장을 좁힙니다 | Governance Architect |
| 양식이 바뀌어 있던 문서가 검사에 걸림 | 저장소의 문서 검사 | 있던 문서를 바꾸지 않고 양식의 변경을 되돌립니다 | Docs Governance |

#### Escalation

검사 코드를 바꿔야 하면 멈추고 따로 승인받습니다.

## Dependencies

### Prerequisites

- 저장소 소유자의 승인

### Shared Resources

SPEC-0003과 SPEC-0005의 작업과 `docs/03.specs/README.md`, 등록부를 함께 쓰므로 하나씩 병합합니다. 등록부, 양식과 문서의 보관은 Docs Governance, 장애 문서는 SRE Ops, 번호를 매기는 요구사항은 Product Manager의 것이며 그 역할의 눈으로 리뷰합니다.

## Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | 변경 하나를 요청부터 병합까지 막힘 없이 따라갑니다 (G01 ~ G13) | none | Governance Architect | 위의 WU1 | AC-0001 | V-0007-01 |
| WU2 | 장애, 참고 자료, 끝난 작업의 마지막이 정해집니다 (G14 ~ G20) | WU1 | Governance Architect | 위의 WU2 | AC-0001 | V-0007-01 |
| WU3 | 번호와 양식을 문서만으로 찾습니다 (G21 ~ G30) | WU2 | Docs Governance | 위의 WU3 | AC-0001, AC-0002 | V-0007-01, V-0007-02 |

### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | SPEC-0007-TSK-0001 |
| WU2 | SPEC-0007-TSK-0002 |
| WU3 | SPEC-0007-TSK-0003 |

#### Reading and Handoff

| Work Unit | Read First | Done When | Hands Over | Over Limit |
| --- | --- | --- | --- | --- |
| WU1 | `docs/03.specs/0007-sdlc-gaps/spec.md`, `docs/00.workspace/03.process/0010-sdlc.md` | 리뷰와 검사를 통과합니다 | 고친 흐름 | none |
| WU2 | `docs/03.specs/0007-sdlc-gaps/spec.md`, `docs/00.workspace/03.process/0003-document-lifecycle.md` | 리뷰와 검사를 통과합니다 | 고친 마무리 규칙 | none |
| WU3 | `docs/03.specs/0007-sdlc-gaps/spec.md`, `docs/99.templates/README.md` | 리뷰와 검사를 통과하고 여섯 가지 일에서 막음이 없습니다 | 점검 결과 | none |

### Dependency Edges

WU1, WU2, WU3의 차례로 이어집니다.

#### Change and Rollback

되돌릴 때는 해당 PR을 되돌리는 커밋을 만듭니다.

## Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-0001 | 표의 항목이 고쳐지고 문서끼리 답이 같습니다 | 바뀐 문서 | none | PR | 각 Task의 Results |

### Selected Checks

독립 리뷰와 저장소의 커밋, PR 검사입니다. 제공자 파일은 생성기의 `--check`로 확인합니다.

### Evidence Plan

Review risk는 셋 다 high입니다. 승인, 리뷰, 완료의 절차를 바꾸기 때문입니다. 결과는 각 Task에 적습니다.

## Promotion Map

### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PRM-0001 | AC-0001, AC-0002 | Governance Architect | `docs/00.workspace/03.process/0010-sdlc.md` | 표의 다른 문서 | 독립 리뷰 | SPEC-0007-TSK-0003 |

#### Durable Meaning

규칙은 처음부터 소유 문서에 적으므로 옮길 내용이 따로 없습니다.

### Consumer Updates

Spec의 표에 있는 문서가 전부입니다. 리뷰어가 남은 소비자가 없는지 확인합니다.
