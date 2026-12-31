---
title: "워크스페이스 통제 평면"
version: "1.5.3"
type: "governance/workspace-architecture"
status: "active"
owner: "System Architect"
updated: "2026-12-31"
artifact_id: "WS-AD-0001"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-architecture-description"
created: "2026-11-20"
---
# 워크스페이스 통제 평면

## Context and Boundaries

### System Boundary

이 뷰는 현재 거버넌스 워크스페이스 전체의 원본, 7개 계층과 5개 서브시스템의 소유자 관계를 묶는 최상위 허브입니다. 정책, 문서 계약, 에이전트 표면과 공급자 바인딩, 검증·전달, 비공개 작업 상태, 배포·초기화가 만나는 경계를 보여 줍니다. 템플릿 유지보수 모드에서는 `dev` 작업환경의 검증·투영 도구가 함께 들어가며, 파생 워크스페이스는 자기의 브랜치, 설치된 환경과 런타임 증거를 스스로 확립합니다.

하네스는 새 프로젝트에 실리는 제품이기도 합니다. 재사용하는 동작, 공개 인터페이스와 지속 구조는 이 허브와 5개 서브시스템 기술서, [워크스페이스 결정](../02.decisions/README.md)과 Stage 00 정책이 구속합니다. 임시 설계나 Spec 패키지가 지속 규칙을 적은 유일한 곳이 되는 일은 없습니다.

유지 관리자, 아키텍트, QA와 에이전트는 이 허브로 관심사의 소유자와 세부 기술서를 찾습니다. 재사용하는 용어는 [공통 어휘집](../../../../.agents/knowledge/glossary.md)이 정의하고, `dev`·`main`·파생의 지역 의미는 [워크스페이스 용어집](../../01.project/0002-glossary.md)이 소유합니다. 이 프로젝트가 만드는 제품의 지금 구조는 [데스크톱 수신 앱](./0007-desktop-receiver.md)에, 아직 구현하지 않은 설계는 [제품 설계 허브](../../../02.architecture/README.md)에 둡니다.

### Constraints

템플릿 유지보수 모드에서 `dev`는 유지보수 표면이고 `main`은 배포 뼈대입니다. Spec 패키지, 보관 문서, 조사 기록, 평가 실행 기록, 워크스페이스 결정 원문과 템플릿 전용 검사는 `dev`에만 있습니다. 새 파일은 배포되는지 `dev` 전용인지를 명시해야 하며, 배포되는 파일은 `dev` 전용 파일을 불러오거나 의존하지 않습니다.

다른 저장소는 경계 밖입니다. 템플릿은 다른 저장소에 쓰지 않고, 그 저장소를 대신해 계약을 채택하지 않습니다. 디자인 시스템의 토큰, 컴포넌트와 가드는 디자인 시스템 저장소가 가집니다.

템플릿 유지보수 모드에는 선언된 애플리케이션 서비스나 배포 토폴로지가 없으므로 C4의 시스템 컨텍스트와 컨테이너 다이어그램 대신 계층 맵, 서브시스템 기술서 연결과 소유 표로 구조를 나타냅니다. 파생 프로젝트는 스택이 생기면 자기 제품의 기술서에 필요한 런타임과 배포 다이어그램을 더합니다.

이 문서는 정책의 권한 근거도, 두 번째 Requirement Disposition 표도 더하지 않습니다. 비공개 상태 값, 특정 컴퓨터의 경로, 실제 호스트의 측정값이나 Task의 진행 상황을 담지 않습니다.

## Structure

통제 평면은 일곱 계층으로 이루어지며, 각 계층의 상세 구조·인터페이스·실행 흐름은 다섯 개의 서브시스템 기술서가 소유합니다.

1. 계약과 양식(`docs/99.templates/`): Registry, 공통 문서 계약, 초기화와 스택 계약, 양식.
2. 정책(`docs/00.workspace/`): 사람과 에이전트가 함께 따르는 규칙과 지속되는 구조 기술.
3. 에이전트 표면(`.agents/`): 역할, Skill, 통치 규칙, 프롬프트 계약, 지식 색인, 평가 자료. 영어이고 프로젝트 중립입니다.
4. 공급자 투영(`.claude/`, `.codex/`와 `.agents/` 안의 Antigravity 파일): 역할과 훅은 공통 원본과 독립된 네이티브 설정에서 유지합니다.
5. 하네스와 명령 진입점(`scripts/harness/`, `scripts/lib/`, `scripts/ws.sh`): 가드, 접수, 세션 기록, 병렬 실행, 정리.
6. 초기화와 계보(`scripts/setup/`, `.agents/config/`): 식별 파일, 조건부 디자인 결속, 계보 기록.
7. 검증과 전달: 검사 코드와 워크플로. 새 프로젝트는 자기의 CI를 생성해 가집니다.

### Building Blocks

| 서브시스템 | 세부 기술서 | 주요 경로와 원본 | 소유 관심사 |
| --- | --- | --- | --- |
| 문서 계약과 거버넌스 평면 | [문서 계약과 거버넌스 평면](./0002-document-contract-and-governance-plane.md) | `docs/99.templates/`, `docs/00.workspace/` | Registry 단일 정의, 양식 세대, 독자별 언어, Stage 경계와 보존 규칙 |
| 에이전트 표면과 공급자 런타임 | [에이전트 표면과 공급자 런타임](./0003-agent-surface-and-provider-runtime.md) | `.agents/`, `.claude/`, `.codex/`, `scripts/harness/` | 프로젝트 중립 에이전트 표면, 3개 공급자 어댑터, 요청 접수, 훅과 Git 가드 |
| 검증·격리 환경과 전달 | [검증·격리 환경과 전달](./0004-validation-environment-and-delivery.md) | `scripts/ws.sh`, `scripts/lib/execution_resources.py`, CI 워크플로 | 단계별 검증 배정, 격리 검증 환경, CI/CD 신뢰 경계와 보안 갱신 |
| 메모리·세션과 런타임 상태 | [메모리·세션과 런타임 상태](./0005-memory-session-and-runtime-state.md) | `.workspace-memory/`, `.workspace/**`, `scripts/harness/` | 공유 메모리, 세션 캡처·예약 분석, 임시 영역과 병렬 워크트리 임대 |
| 템플릿 배포·계보와 초기화 | [템플릿 배포·계보와 초기화](./0006-template-distribution-and-bootstrap.md) | `scripts/setup/`, `.agents/config/`, `.project-template.json` | `dev`/`main` 표면 분리, 릴리스 정체성·계보, 파생 초기화와 조건부 디자인 결속 |

핵심 정책 소유자 연결:

- 사람과 에이전트의 워크스페이스 정책(W): [Workspace Policies](../../README.md) (`01.project`, `03.process`, `04.quality`, `05.environment`, `06.maintenance`). [SDLC](../../03.process/0010-sdlc.md)의 Responsibility Layers가 정책별 계층을 정하고, [Data Handling](../../04.quality/0002-data-handling.md)은 Security Engineer가, [Workspace Maintenance](../../06.maintenance/0001-workspace-maintenance.md)는 Ops Manager가 소유합니다.
- 공통 에이전트 실행·강제 정책(A/I): [Agent Governance](../../../../.agents/governance/README.md), [Roles](../../../../.agents/roles/README.md), [Skills](../../../../.agents/skills/README.md), [Prompts](../../../../.agents/prompts/README.md).
- 공급자 네이티브 표면: [Claude 표면](../../../../.claude/README.md), [Codex 표면](../../../../.codex/README.md), [Antigravity 어댑터 메모](../../../../.agents/providers/antigravity/provider.md).

### Interfaces

루트 라우터(`AGENTS.md`)는 Stage 00 정책과 정규 역할 하나로 이끕니다. 선택한 절차는 공유 도구를 부르기 전에 [Stage 99 Registry](../../../99.templates/README.md)와 현재의 소유 문서를 확인합니다.

| Interface | Producer | Consumer | Contract | Failure |
| --- | --- | --- | --- | --- |
| 작업 진입 라우팅 | `AGENTS.md`, 공급자 라우터 | 모든 에이전트 세션 | [Bootstrap](../../../../.agents/governance/bootstrap.md), [Request Intake](../../03.process/0009-request-intake.md) | 현재 요청 기록 없음 시 쓰기 차단 |
| 워크스페이스 명령 진입점 | `scripts/ws.sh` | 유지 관리자, 에이전트, CI | `.project-template.json`의 `workspace_mode`에 따라 템플릿/파생 도구 분기 | 필수 입력·도구 부재 시 비영(non-zero) 실패 |
| 문서 계약 해석 | `docs/99.templates/registry.json` | 문서 작성자, 검증기, 초기화기 | [Documentation Protocol](../../03.process/0005-documentation-protocol.md) | 미등록·모호 경로는 닫힌 쪽으로 실패 |
| 공유 상태 경계 | Git 공통 디렉터리 기준 `.workspace-memory/` | 메모리·캡처·분석·접수 하네스 | [Memory and Context](../../../../.agents/governance/memory-and-context.md) | 미초기화(`uninitialized`)·손상·세대 불일치 시 쓰기 거부 |

연결된 워크트리는 Git 공통 디렉터리를 거쳐 메인 워크트리의 `.workspace-memory/`를 공유하며, 독립된 클론은 자기의 별도 바인딩을 가집니다. 공유 경로나 임대(lease)는 OS 샌드박스나 인증 경계의 증명이 아닙니다.

## Runtime Behavior

### Normal Flow

작업 하나는 다섯 서브시스템을 가로질러 흐릅니다.

1. **접수와 분류**: 공급자 접수 훅이 요청을 기록하고, 에이전트가 [Request Intake](../../03.process/0009-request-intake.md)에 따라 명확·가정 가능·중대한 모호함으로 분류해 첫 쓰기 전 브리핑을 출력합니다.
2. **명세와 분할**: 승인된 변경은 [SDLC](../../03.process/0010-sdlc.md)에 따라 Spec, Plan과 컨텍스트 한도 안의 원자적 Task로 나눕니다.
3. **구현과 격리**: 독립 단위는 워크트리와 임대 아래에서 구현하며, 동작 변경은 실패하는 시험(RED)을 먼저 기록합니다.
4. **단계별 검증과 검토**: 커밋·PR·통합 각 단계는 [Validation Lifecycle](../../04.quality/0007-validation-lifecycle.md)이 배정한 검사를 실행하고, [Independent Review](../../04.quality/0004-independent-review.md)의 위험 등급에 맞는 검토를 거칩니다.
5. **전달과 발행**: [Approval Boundaries](../../04.quality/0001-approval-boundaries.md)의 위임 조건을 충족한 PR을 `dev`에 병합하고, 태그·릴리스 발행은 매번 사람의 승인을 받아 신뢰된 생산자로 실행합니다.

세부 흐름은 각 서브시스템 기술서([WS-AD-0002](./0002-document-contract-and-governance-plane.md)부터 [WS-AD-0006](./0006-template-distribution-and-bootstrap.md))에 있습니다.

### Failure and Recovery

공개 인터페이스의 실패는 닫힌 쪽으로 동작합니다. 필수 입력이나 도구가 없는 `ws` 호출은 빈 성공이나 `N/A` 대신 오류를 돌려줍니다. 유효하지 않은 공급자 원본이나 투영 어긋남은 검증에서 실패하며, 정적 일치는 런타임 로딩이나 권한 집행을 증명하지 않습니다. 릴리스 입력이 유효하지 않으면 투영과 발행은 중단되고 원본 `dev` 트리는 바뀌지 않습니다.

모든 복구는 새 커밋이나 PR로 되돌리는 전진 복구를 기본으로 하며, 보호 브랜치 직접 푸시·강제 푸시·강제 병합·참조 삭제는 예외 없이 거부합니다.

## Quality Scenarios

### Scenarios

아키텍처 검사는 소유자, 링크와 프로필의 일관성을 확립합니다. 실제 훅 전달, 예약 분석, 격리, CI 실행과 사용자 인수는 소유 Task에 따로 남는 관측입니다. 빠진 증거를 이 그림이나 설정 파일이 대신하지 않습니다. 능력과 선행 조건의 점검은 [Environment Readiness](../../05.environment/0002-environment-readiness.md)가 소유합니다.

지키려는 성질은 다섯입니다.

- **집행 가능성**: 어겨서는 안 되는 규칙은 훅, 검증기와 CI가 집행합니다. 텍스트 기반 가드는 완전한 경계가 아니며, 비공개 템플릿 저장소의 현재 요금제에서는 서버 쪽 보호를 쓸 수 없습니다. 파생 워크스페이스는 자기 저장소에서 쓸 수 있는지 직접 확인합니다.
- **무병목**: 명확한 작은 변경은 질문 없이 진행합니다. 종료 시점의 시험과 편집 뒤 자동 포맷은 두지 않습니다.
- **단일 출처**: 한 사실의 소유자는 하나이며, 중복 본문 대신 소유자 링크를 둡니다.
- **보존**: 운영 중인 파생 저장소를 다시 초기화하지 않고, 그 정체성을 바꾸지 않습니다.
- **정직한 증거**: 실행하지 않은 것은 실행하지 않음으로 적고, 미관측 동작을 완료로 주장하지 않습니다.

### Trade-offs

다음은 의도적으로 보류하거나 구현하지 않은 항목입니다. 필요해지면 사용자가 별도 작업으로 승인해 시작합니다.

- 동시 실행 수를 바꾸는 설정. 코드의 고정 상한(2)을 씁니다.
- macOS와 Windows의 실호스트 실행 검증. 일부 플랫폼 코드와 모의 시험은 있지만 실제 호스트 실행은 실행하지 않음으로 남습니다.
- Codex 질문 도구에 묶인 훅 동작. 해당 도구의 실제 런타임 동작을 관측하지 않았습니다.
- 파생 저장소에 새 템플릿 판을 적용하는 `--apply` 명령. 현재는 읽기 전용 비교(`ws lineage`)까지만 지원합니다.
- 자동 화면 시험·색 대비 검사, 디자인 시스템 새 판의 정기 자동 PR 워크플로.
- 모델 호출 기반 평가 실행기, GenAI 관측 속성 대응표와 실패 기록의 자동 평가 투입.
- 비율 카나리 배포. 시범 저장소 하나에 먼저 적용하는 방식을 씁니다.

실제 활성 상태의 삭제, 비공개 보관소의 복사나 공급자 자격 증명의 변경은 이 구조 설명이 승인하지 않습니다.

## Decisions and Adoption

### Decisions

- [워크스페이스 결정 색인](../02.decisions/README.md)
- 서브시스템별 기술서와 결정 매핑:
  - [문서 계약과 거버넌스 평면](./0002-document-contract-and-governance-plane.md)
  - [에이전트 표면과 공급자 런타임](./0003-agent-surface-and-provider-runtime.md)
  - [검증·격리 환경과 전달](./0004-validation-environment-and-delivery.md)
  - [메모리·세션과 런타임 상태](./0005-memory-session-and-runtime-state.md)
  - [템플릿 배포·계보와 초기화](./0006-template-distribution-and-bootstrap.md)

### Adoption Boundaries

- [SDLC 책임 지도](../../03.process/0010-sdlc.md)
- [Environment Readiness](../../05.environment/0002-environment-readiness.md)
- [Agent Environment](../../05.environment/0001-agent-environment.md)
- [Memory and Context](../../../../.agents/governance/memory-and-context.md)
- [Provider Support](../../../../.agents/governance/provider-support.md)
- [Workspace Maintenance](../../06.maintenance/0001-workspace-maintenance.md)
- [문서 양식 안내](../../../99.templates/README.md)
- [운영 절차 허브](../../../05.operations/README.md)
