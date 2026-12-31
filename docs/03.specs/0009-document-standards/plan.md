---
title: "Document Standards Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "Governance Architect"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0009-PLAN-0001"
parent_ids: ["SPEC-0009"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
---
# Document Standards Plan

## Overview

### Outcome

[SPEC-0009](spec.md)를 PR 넷으로 만듭니다. 새 자리를 먼저 만들고, 옛 자리를 지우고, 언어와 형식을 맞춥니다. 끝난 묶음의 제거는 따로 합니다.

#### Scope

- WU1: `docs/99.templates/02.templates/03.specs/{spec,design}.template.md`, `docs/99.templates/{registry.json,README.md}`, `docs/99.templates/01.contracts/**`, `docs/00.workspace/03.process/{0002,0003,0005,0010,0011}-*.md`, `docs/00.workspace/02.architecture/**`, `docs/02.architecture/AGENTS.md`, `docs/03.specs/{AGENTS,README}.md`, `.agents/roles/system-architect.md`, `.agents/skills/{spec-driven-sdlc,risk-report}/SKILL.md`, `.agents/governance/provider-support.md`, `scripts/lib/**`, `scripts/README.md`, `tests/**`
- WU2: `docs/02.architecture/**`와 `docs/99.templates/02.templates/02.architecture/**`의 제거, 그 폴더를 말하는 `docs/00.workspace/**`, `docs/01.requirements/**`, `docs/05.operations/README.md`, `docs/90.references/README.md`, `docs/98.archive/README.md`, `docs/99.templates/**`, `docs/03.specs/{0003,0008}-*/**`의 링크, `.agents/**`, `README.md`, `.github/CODEOWNERS`, `scripts/{README.md,lib/**}`, `modules/*/tests/borders.rs`의 주석, `tests/**`
- WU3: `docs/00.workspace/03.process/**`, `docs/00.workspace/04.quality/**`, `docs/05.operations/README.md`, `docs/05.operations/04.incidents/README.md`, `.github/SECURITY.md`, `docs/99.templates/**`, `scripts/lib/**`, `tests/**`
- WU4: `docs/03.specs/0007-sdlc-gaps/**`의 제거와 그것을 가리키는 `docs/03.specs/README.md`
- 모두: `docs/03.specs/0009-document-standards/**`, 생성기가 만드는 제공자 파일

### Constraints

저장소가 공개이므로 비공개 저장소의 이름과 글을 옮겨 적지 않습니다. 새 프로그램은 만들지 않고 있는 검사를 고칩니다. 내용의 해시로 고정된 계약은 있던 판을 고치지 않고, 새 판과 채택 기록을 함께 만듭니다. 링크 정책의 계약이 여기에 듭니다. 공통 Stage 00 정책, Stage 99 양식, 등록부 스키마 및 공통 검증기를 바꾸는 `WU1`~`WU3`의 공통 항목은 로컬 독자 분기를 피하기 위해 상위 템플릿 동기화 전까지 초안으로 보류하며, `R02`(시크릿 노출 시 이력 재작성 정렬)만 즉시 반영합니다. `WU4`(`SPEC-0007` 은퇴)는 완료된 Spec 일괄 은퇴 작업에서 함께 처리합니다.

#### Risks and Mitigations

| 위험 | 알아채는 신호 | 대응 | 담당 |
| --- | --- | --- | --- |
| 옛 폴더에 만들지 않은 설계가 남은 채 지워짐 | WU2 전에 PROD-AD-0001을 REQ-0003과 한 줄씩 견줍니다 | 남은 것을 REQ-0003이나 그 묶음에 적기 전에는 지우지 않습니다 | System Architect |
| 양식이 바뀌어 있던 문서가 검사에 걸림 | 등록부의 문서 검사 함수를 부르는 새 시험 | 있던 문서는 옛 양식으로 읽게 하고, 끝난 기록은 고치지 않습니다 | Docs Governance |
| 경로 목록을 고치다가 초기화 스크립트가 깨짐 | 초기화의 시험 실행(`--dry-run`) | 병합하지 않고 고칩니다 | Platform Engineer |

#### Escalation

설계의 답을 요구하는 검사가 새 프로그램 없이는 되지 않으면 멈추고 묻습니다.

## Dependencies

### Prerequisites

- 저장소 소유자의 승인과 `active`인 WS-ADR-0002
- WU2 전에 SPEC-0003과 SPEC-0008의 완료. 그때 PROD-ADR-0002와 만든 설계가 옛 폴더를 떠납니다
- WU4 전에 SPEC-0007의 완료

### Shared Resources

등록부와 `docs/03.specs/README.md`를 다른 열린 Spec과 함께 쓰므로 하나씩 병합합니다. 구조 기술서와 역할의 설계 부분은 System Architect, 등록부와 양식은 Docs Governance, 프로그램은 Platform Engineer의 것이며, 그 역할의 눈으로 리뷰합니다.

## Work Breakdown

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WU1 | 새 Spec이 설계가 필요한지 답하고 `design.md`를 쓸 수 있습니다 (D01 ~ D09, D11) | none | Governance Architect | 위의 WU1 | AC-0002; AC-0004 | V-0009-01; V-0009-03 |
| WU2 | 옛 폴더와 양식이 없고 아무것도 그것을 읽지 않습니다 (D10) | WU1 | Governance Architect | 위의 WU2 | AC-0001; AC-0002 | V-0009-01 |
| WU3 | 언어, 형식, 상태의 기준과 남은 문장이 한 곳씩에 있습니다 (F01 ~ F06, R01, R03, R04; R02 선행 반영 완료) | WU2 | Docs Governance | 위의 WU3 | AC-0002; AC-0003 | V-0009-01; V-0009-02 |
| WU4 | 끝난 SPEC-0007 묶음이 Git 이력에만 있습니다 | none | Docs Governance | 위의 WU4 | AC-0001 | V-0009-01 |

### Work Units

| Work Unit | Task |
| --- | --- |
| WU1 | SPEC-0009-TSK-0001 |
| WU2 | SPEC-0009-TSK-0002 |
| WU3 | SPEC-0009-TSK-0003 |
| WU4 | SPEC-0009-TSK-0004 |

#### Reading and Handoff

| Work Unit | Read First | Done When | Hands Over | Over Limit |
| --- | --- | --- | --- | --- |
| WU1 | `docs/03.specs/0009-document-standards/spec.md`, `docs/99.templates/README.md` | 리뷰와 검사를 통과합니다 | 새 양식 | none |
| WU2 | `docs/03.specs/0009-document-standards/spec.md`, `docs/00.workspace/03.process/0003-document-lifecycle.md` | 리뷰와 검사를 통과하고 남은 언급이 없습니다 | 지운 문서의 기록 | none |
| WU3 | `docs/03.specs/0009-document-standards/spec.md`, `docs/00.workspace/03.process/0002-document-language-and-naming.md` | 리뷰와 검사를 통과합니다 | 맞춘 양식 | none |
| WU4 | `docs/00.workspace/03.process/0003-document-lifecycle.md` | 복구할 커밋을 적고 남은 링크가 없습니다 | 지운 묶음의 기록 | none |

### Dependency Edges

WU1, WU2, WU3의 차례로 이어집니다. WU4는 따로 합니다.

#### Change and Rollback

되돌릴 때는 해당 PR을 되돌리는 커밋을 만듭니다. WU2를 되돌리면 지운 문서도 돌아옵니다.

## Verification Plan

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-0001 | 표의 각 답이 정책 한 곳에 있고 검사가 새 자리를 읽습니다 | 바뀐 문서, 등록부, 프로그램 | none | PR | 각 Task의 Results |

### Selected Checks

독립 리뷰, 새 시험 둘, 저장소의 커밋과 PR 검사, 손으로 하는 링크 확인, 제공자 파일 생성기의 `--check`, 초기화의 `--dry-run`입니다.

### Evidence Plan

Review risk는 WU1, WU2, WU3이 high, WU4가 medium입니다. 앞의 셋은 승인의 절차, 문서의 제거와 비밀이 새었을 때의 답을 바꿉니다.

## Promotion Map

### Durable Owners

| Promotion ID | Origin | Target Owner | Target Document | Consumer Update | Verification | Receipt Task |
| --- | --- | --- | --- | --- | --- | --- |
| PRM-0001 | SPEC-0009 | Governance Architect | `docs/00.workspace/03.process/0003-document-lifecycle.md` | 표의 다른 문서 | 독립 리뷰 | SPEC-0009-TSK-0003 |
| PRM-0002 | SPEC-0009 | System Architect | `docs/00.workspace/02.architecture/01.descriptions/0002-document-contract-and-governance-plane.md` | 문서 단계의 구조와 설계의 자리 | 독립 리뷰 | SPEC-0009-TSK-0003 |

#### Durable Meaning

규칙은 처음부터 소유 정책에 적습니다. 결정의 이유는 WS-ADR-0002에 남습니다.

### Consumer Updates

옛 폴더를 말하는 파일은 저장소 전체의 검색으로 찾습니다. 찾는 말은 폴더의 경로, `PROD-AD`, `PROD-ADR`과, `Stage 02`, `Stage 01·02`, `Stage 01/02`, `Stages 01, 02`처럼 다르게 적은 모양입니다. 남아도 되는 곳은 AC-0001이 말합니다.
