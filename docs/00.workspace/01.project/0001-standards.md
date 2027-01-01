---
title: "AI Agent Standards"
version: "7.0.1"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2027-01-01"
artifact_id: "WS-PRJ-0001"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-project-doc"
created: "2026-03-25"
---
# AI Agent Standards

## Purpose

이 워크스페이스에서 일하는 모든 사람과 AI 에이전트가 함께 쓰는 용어, 지침의 우선순위, 공유 계약을 채택하는 규칙을 정합니다.

## Scope

루트 라우터, Stage 00 거버넌스, 공급자 어댑터, 정규 역할과 Skill, 훅, 검증기, 그리고 거버넌스 대상인 모든 SDLC 산출물에 적용합니다.

### Exclusions

이 정책은 문서 프로필과 양식(Stage 99), 실행 상태(활성 Spec Package), 승인 분류([Approval Boundaries](../04.quality/0001-approval-boundaries.md))를 소유하지 않습니다. 이 소유자들은 1절에 적습니다. 공급자 런타임 표면, 역할 라우팅, 컨텍스트 처리와 경로 이식성은 3절, 4절, 5절이 연결하는 소유자에게 속합니다.

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | 모든 업무 | 1. Authority and precedence | 수동 검토 | 없음 |
| R2 | 현행 원본 둘이 충돌함 | 1. Authority and precedence | 수동 검토 | 없음 |
| R3 | 기존 구현을 재사용하기 전 | 1. Authority and precedence | 수동 검토 | 없음 |
| R4 | 활성 작성 표면 | 2. Canonical vocabulary | 수동 검토 | 폐기된 용어가 활성 표면에 남지 않았다는 확인(Verification) |
| R5 | Skill을 추가함 | 3. Instruction and runtime surfaces | 수동 검토 | 없음 |
| R6 | 호스팅된 워크플로, 저장소 설정, 사람의 승인, 배포에 관한 주장 | 4. Context and evidence | 수동 검토 | 해당 시스템에서 얻은 증거 |
| R7 | 공유 계약을 소비함 | 6. Shared-contract consumption | 수동 검토 | 없음 |
| R8 | 공유 계약의 채택을 주장하기 전 | 6. Shared-contract consumption | 수동 검토 | 소비하는 쪽의 Registry나 매니페스트 기록. 보류 항목은 소유 Task |
| R9 | 공동 승인된 판이 확인되지 않음 | 6. Shared-contract consumption | 수동 검토 | 승인되지 않은 후보와 이후 결정은 소유 Task가 추적함 |
| R10 | 역할 문서의 지역 채택 | Local role-document adoption | 수동 검토 | 소유 Spec Task의 기록 |
| R11 | 이 정책을 검증함 | Verification | 이름을 밝힌 명령 | 명령의 결과와 확인 |

본문이 정본입니다. `Where`는 각 규칙을 적은 항목이나 절의 이름입니다.

#### 1. Authority and precedence

가장 좁은 현행 권한 근거를 사용합니다. 사용자의 직접 지시와 적용되는 저장소 지침이 업무를 지배합니다. Stage 00은 재사용하는 워크스페이스 정책을, Stage 99는 문서 프로필과 양식을, 활성 Spec Package는 실행 상태를 소유합니다. 공급자 어댑터와 일시적인 컨텍스트는 그 권한 근거를 투영할 수 있지만 다시 정의할 수 없습니다.

현행 원본 둘이 충돌하면, 현재 지시가 명시한 시정 범위에 따라 소유 원본과 영향을 받는 소비자를 고칩니다. 권한 근거나 시정 범위가 정해지지 않았으면 영향을 받는 변경만 멈춥니다. 승인 분류는 [Approval Boundaries](../04.quality/0001-approval-boundaries.md)에 속합니다. 과거의 글, 생성된 출력, 공급자 메모리는 현행 거버넌스 문서보다 결코 우선하지 않습니다.

현행 요구사항과 확인된 사용자 결정은 기존 구현보다 우선합니다. 기존 구현을 재사용하기 전에 설계 적합성을 판단합니다. 현행 요구사항에서 끌어낸 목표 설계를 구현의 의미, 인터페이스, 보장과 비교하고 맞는 부분만 유지합니다. 과거의 완료나 일치하는 구조는 적합성이 아니며, 이미 있는 것에 맞추려고 목표를 낮추는 일은 결코 없습니다.

#### 2. Canonical vocabulary

[Repository Vocabulary](../../../.agents/knowledge/glossary.md)가 공통 정책·거버넌스 용어의 의미를 정합니다. 이 표는 산출물 계열마다 소유 단계를 적습니다. Task, Policy, Role, Skill의 의미는 그 어휘집을 따릅니다.

| Term | Meaning or owning stage |
| --- | --- |
| Requirement | 측정할 수 있는 이해관계자의 성과나 제약. Stage 01 |
| Architecture Description | 시스템의 구조와 중요한 경계. 지금 있는 구조는 `docs/00.workspace/02.architecture/`, 구현 전 설계는 Stage 99 등록 후 해당 Spec Package `design.md`(초안 `WS-ADR-0002`)에 배치 예정 |
| Architecture Decision Record (ADR) | 중요한 아키텍처 선택과 그 맥락, 결과. 구현한 결정은 `docs/00.workspace/02.architecture/02.decisions/` |
| Spec | 승인된 변경 범위와 인수 계약. Stage 03 |
| Plan | 한 Spec의 순서를 정한 작업, 의존, 검증과 되돌리기. Stage 03 |
| Task | Stage 03이며 한 Plan 안에 있음. 의미는 Repository Vocabulary(TERM-TASK)에 있음 |
| Policy | 공통 거버넌스는 Stage 00, 운영은 Stage 05. 의미는 Repository Vocabulary(TERM-POLICY)에 있음 |
| Guide | 정해진 목적을 위해 독자에게 맞춘 설명이나 안내. Stage 05의 운영 안내를 포함해 해당 영역이 소유함 |
| Runbook | 반복할 수 있는 운영 단계, 점검, 실패 대응과 복구. Stage 05 |
| Hook | 참고용 컨텍스트나 이름을 밝힌 검사를 위한 공급자 고유의 이벤트 처리기. 실행은 공급자 연결 설정이 소유하며 승인의 의미는 소유하지 않음 |
| SDLC Gates | [SDLC Gates](../03.process/0011-sdlc-gates.md)가 정하는 사람의 권한 부여 전이. 실행 가능한 검사는 증거를 줄 뿐 승인을 주지 않음 |
| Fixture | 한 동작을 구별해 내는 한정된 시험 입력. 기대값은 그것을 직접 쓰는 시험이 소유함 |
| Role | Stage 00의 공급자 중립 역할. 의미는 Repository Vocabulary(LOCAL-ROLE)에 있음 |
| Agent | 배정된 책임의 런타임 실행. 네이티브 역할 어댑터는 라우팅을 선언하지만 호출이나 권한 집행을 증명하지 않음 |
| Skill | Stage 00의 Skill. 의미는 Repository Vocabulary(LOCAL-SKILL)에 있음 |
| Provider | 한 런타임의 작동 방식, 네이티브 스키마와 지원하는 연결. Stage 00의 공급자 계약과 네이티브 어댑터 |

`Spec Package`는 Spec 하나와 그에 딸린 Plan, Task, 네이티브 계약으로 이루어지며, 그 정체성은 [Documentation Protocol](../03.process/0005-documentation-protocol.md) 2절이 소유합니다. 각 프로필의 필드, 허용 상태, 전이 그래프와 보존 방식은 Stage 99가 소유하고 어휘는 그것을 다시 적지 않습니다. Scope Gate, Authorization Gate, Integration Gate가 SDLC의 권한 부여 전이입니다. 검사, 검증기와 CI 작업은 증거를 만듭니다.

대체된 이름, 접두사, 수명 주기 상태, 리다이렉트와 호환용 별칭을 활성 작성 표면에 다시 들여와서는 안 됩니다.

#### 3. Instruction and runtime surfaces

- [Provider Support](../../../.agents/governance/provider-support.md)는 루트와 공급자 라우터, `.claude/**`, `.codex/**`와 Antigravity 네이티브 표면(`.agents/agents/*.md`, `.agents/hooks.json`, `.agents/rules/antigravity-workspace.md`, `.agents/providers/antigravity/**`), 네이티브 훅, MCP와 그 밖의 실행 가능한 통합, 공급자별 어댑터 문법의 규칙을 소유합니다.
- [Role Routing](../../../.agents/governance/role-routing.md)은 정규 역할 원본과 그 런타임 투영, 폴더 `AGENTS.md` 라우터, 그리고 역할 선택·인계·병렬 작업의 변경 규율을 소유합니다.
- 거버넌스 대상 Skill은 `.agents/skills/<name>/SKILL.md`에 있습니다. 유지 중인 Skill이나 정책이 아직 다루지 않는 재사용 절차를 소유할 때에만 Skill을 추가합니다.

#### 4. Context and evidence

[Memory and Context](../../../.agents/governance/memory-and-context.md)는 어떤 권한 근거를 불러올지, 그리고 지속되는 진행 상황, 승인, 결정과 검증 증거를 어디에 둘지를 소유합니다.

로컬 검사는 실제로 실행한 체크아웃의 동작만 증명합니다. 호스팅된 워크플로, 저장소 설정, 사람의 승인, 배포에 관한 주장에는 해당 시스템에서 얻은 증거가 필요합니다.

#### 5. Path and document portability

추적하는 경로, 이름과 재사용 파일의 이식성은 [Documentation Protocol](../03.process/0005-documentation-protocol.md) 8절이, 링크의 형식은 [Document Links](../03.process/0004-document-links.md)가 소유합니다.

#### 6. Shared-contract consumption

공통 결정의 소유자는 이 저장소의 소유자입니다. Docs Governance, QA Inspector, Infra DevOps는 각자의 지역 문서, 품질, 운영 범위를 검토합니다. 정규 소유자 한 곳에서 승인된 판 하나를 소비하며, 같은 계약 ID와 판 번호로 다른 의미를 따로 발행하지 않습니다. 그 원본을 고르기 전에 기존의 이식 가능한 키트와 Stage 00·99의 소유자를 비교합니다.

공유 계약은 후보(draft)에서 승인된 판(approved)으로, 다시 지역 채택(adopted)으로 옮겨 가며 각 단계를 따로 기록합니다. 채택을 주장하기 전에 소비하는 쪽의 Registry나 매니페스트는 실제 `contract_id`, `version`, `single_authoring_owner`, `approved_by`, `approved_at`, `state`(draft, approved 또는 adopted), `source_revision`, `content_digest`, `approval_ref`, `scope`, `exceptions`, `effective_from`, `migration`, `rollback`, `local_adapter`, `extensions`, `consumer_version`을 기록합니다. 제안이나 빠진 승인은 승인된 런타임 정책으로 설치하지 않고 소유 Task에 보류로 남깁니다. 공유 결정이 정해지지 않은 동안에도 지역의 시정 작업은 현재 지시에 따라 계속할 수 있습니다. 한 저장소의 로컬 검사는 다른 어댑터의 채택도, 저장소 사이의 합의도 입증하지 않습니다. 이미 고정한 판을 소비한다는 이유만으로 일상 작업에 네트워크 읽기나 저장소 간 QA가 필요하지는 않습니다. 비공개 실행 기록은 공개 전달에 넣지 않습니다.

공동 승인된 판이 확인되지 않으면, 접근한 원본과 확인한 범위를 기록하고 첫 판의 후보를 정확히 하나 지명합니다. 아직 없는 커밋, 다이제스트나 승인 참조는 시작의 선행 조건이 아닙니다. 후보의 내용이 바뀌면 같은 정규 본문의 후보 판을 올려 이전 입력과 구별합니다. 실제 원본 커밋이 생긴 뒤에 선언한 공유 입력의 다이제스트를 계산하고, 실제 승인 결정을 그 판, 리비전과 다이제스트에 연결합니다. 조사한 SHA, 파일 해시, 지역 구현이나 에이전트의 판정은 공동 승인의 근거가 아닙니다. 후보, 지역 구현, 최종 판의 승인, 개별 채택과 전체 공동 채택은 서로 구별합니다. 소비자마다 다른 경로, 도구, 내부 스키마, 네이티브 표현과 적용 여부는 같은 의미를 지키는 지역 어댑터입니다. 의미가 바뀌면 새로운 공유 변경 검토로 돌아갑니다. 유지보수하는 원본, 생성된 main 골격과 파생 초기화는 서로 다른 입력입니다. 아직 채택하지 않은 파생 인스턴스는 원본 저장소의 실행 이력, 승인 기록이나 초기화되지 않은 애플리케이션 의무를 자기 채택의 증거로 결코 복사하지 않습니다. 현재 Registry는 현행 승인 근거가 있는 채택만 선언하고, 승인되지 않은 후보와 이후 결정은 소유 Task가 추적합니다.

#### Local role-document adoption

지역 문서 계약의 의미는 Stage 00이, 형식은 Stage 99가 소유합니다. 채택 범위와 승인·검증·인수의 근거는 그 저장소의 소유 Spec Task에 기록하고, 존재하는 리비전과 입력 다이제스트에 연결합니다. 지역 구현은 공동 판의 발행도, 다른 저장소의 채택도 뜻하지 않습니다. 파생 프로젝트는 자기 접수와 채택 결정을 기록하며, 템플릿의 승인 이력을 자기 근거로 결코 쓰지 않습니다.

## Enforcement

### Mechanisms

#### Verification


폐기된 용어가 활성 표면에 남지 않았는지 확인합니다.

검증에서는 선택한 스택의 검사도 실행합니다.

### Limits

로컬 검사는 실제로 실행한 체크아웃의 동작만 증명합니다(4절). 로컬 검사의 통과는 호스팅된 워크플로, 저장소 설정, 사람의 승인, 배포에 관한 주장을 입증하지 않습니다. 한 저장소의 로컬 검사는 다른 어댑터의 채택도, 저장소 사이의 합의도 입증하지 않습니다(6절). 검사, 검증기와 CI 작업은 증거를 만들며, 2절이 이름을 밝힌 권한 부여 전이가 아닙니다.

## Ownership

### Owner

이 정책은 Governance Architect가 씁니다. 이 정책의 개정은 [Approval Boundaries](../04.quality/0001-approval-boundaries.md)에 따른 Stage 00 정책 변경입니다.

#### Related Documents

- [Agent Governance](../../../.agents/README.md)
- [SDLC](../03.process/0010-sdlc.md)
- [SDLC Gates](../03.process/0011-sdlc-gates.md)
- [Harness Governance](../../../.agents/governance/harness-library.md)
- [Documentation Protocol](../03.process/0005-documentation-protocol.md)
- [Memory and Context](../../../.agents/governance/memory-and-context.md)
- [Provider Support](../../../.agents/governance/provider-support.md)
- [Role Routing](../../../.agents/governance/role-routing.md)
