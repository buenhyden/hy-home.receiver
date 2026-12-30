---
title: "문서 계약과 거버넌스 평면"
version: "1.0.1"
type: "governance/workspace-architecture"
status: "active"
owner: "System Architect"
updated: "2026-12-30"
artifact_id: "WS-AD-0002"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-architecture-description"
created: "2026-12-30"
---
# 문서 계약과 거버넌스 평면

## Context and Boundaries

### System Boundary

이 뷰는 워크스페이스 전체의 문서 계약, 정책 평면(`docs/00.workspace/`), Stage 경계(Stage 01~99), 기계 계약 등록부(`docs/99.templates/registry.json`)와 거버넌스 소유 등록부의 구조와 경계를 설명합니다. 문서를 작성·검토·이관하는 사람, Docs Governance, Governance Architect와 검증기 유지 관리자가 읽습니다.

지속되는 정책은 Stage 00(`docs/00.workspace/`의 W 계층과 `.agents/governance/`의 A·I 계층)이 소유하고, 문서의 기계적 모양·프로필·식별자·수명 주기 그래프·보존 모드는 Stage 99 Registry가 소유합니다. Stage 01~03, 05, 90, 98은 프로젝트 산출물과 처분 단계이며, 템플릿 유지보수 모드에서는 템플릿 자신의 거버넌스 산출물이 `dev`에만 존재합니다.

### Constraints

- 사실마다 현행 소유자는 하나입니다([AI Agent Standards](../../01.project/0001-standards.md)). 안내용 README, 템플릿 주석, 픽스처, Skill은 두 번째 정책이나 문서 계약 원본이 되지 않습니다.
- 지속 문서는 임시 설계(`docs/02.architecture/`)나 완료된 Spec 패키지(`docs/03.specs/`), Archive 본문(`docs/98.archive/`), 과거 Git 이력을 권한 근거로 삼지 않고 스스로 의미를 완결합니다.
- 모든 거버넌스 대상 경로는 Registry 프로필 정확히 하나로 해석되어야 하며, 모호하거나 미등록인 경로와 알 수 없는 키는 닫힌 쪽으로 실패합니다.
- 독자별 언어 규칙은 [Document Language and Naming](../../03.process/0002-document-language-and-naming.md)과 각 프로필의 `prose_language`가 소유합니다. 사람용 문서는 한글 우선(`ko-first`), 에이전트용 규칙·Task·표면 문서는 영어 우선(`en-first`)입니다.
- 채택된 계약 판은 제자리에서 덮어쓰지 않으며, 내용 변경은 새 판과 다이제스트 핀 갱신으로 진행합니다([Versioning](../../03.process/0012-versioning.md)).

## Structure

문서 계약과 거버넌스 평면은 네 개의 상호 보완 층으로 구성됩니다.

1. **정책 평면 (`docs/00.workspace/`)**: 사람과 에이전트가 함께 따르는 W 계층 정책(`01.project`, `03.process`, `04.quality`, `05.environment`, `06.maintenance`)과 지속 구조 기술(`02.architecture`).
2. **기계 계약과 양식 (`docs/99.templates/`)**: 단일 `registry.json`, 공통 문서 계약(`common-document-contract*.json`), 역할 설계 계약(`workspace-document-role-design-*.json`), 거버넌스 소유 등록부(`governance-ownership.json`), 참조 방향 정책(`workspace-reference-policy.json`)과 복사 전용 템플릿(`02.templates/`).
3. **공유 문서 판독기 (`scripts/lib/`)**: 공통 문서 파서, 역할 핵심 결속, 양식 세대 해석, 유효 Task 상태 판독과 수명 주기 전이 엔진.
4. **단계 산출물과 처분 (Stage 01~98)**: 현재 활성 단계와 `move-frozen-body` / `git-history-only` / `retain-in-place` / `sealed-record` 보존 모드에 따른 종료 경로.

### Building Blocks

| 구성 요소 | 위치 | 책임과 소유자 |
| --- | --- | --- |
| Document Contract Registry | `docs/99.templates/registry.json` | 모든 프로필의 경로 바인딩, 키·형식·섹션 순서·언어·수명 주기 그래프·보존 모드·`issued_high_water`·`contract_adoptions`의 단일 기계 원본 (Docs Governance) |
| 공통 문서·역할 계약 | `docs/99.templates/01.contracts/` | 외곽 없는 공통 문서 2.0.0 구조, 역할별 필수 절, 어휘 4.0.1, 거버넌스 소유 등록부와 참조 정책의 다이제스트 고정 계약 (Docs Governance) |
| 복사 전용 템플릿 | `docs/99.templates/02.templates/` | Stage별 및 공통·에이전트·런타임 양식. 정책과 Gate를 담지 않음 (Docs Governance) |
| 워크스페이스 정책 평면 | `docs/00.workspace/` | 표준, 용어집, 아키텍처, 프로세스 12건, 품질 7건, 환경 2건, 유지보수 1건 (Governance Architect / 각 정책 소유자) |
| 공유 판독·해석 라이브러리 | `scripts/lib/common_document.py`, `role_core.py`, `form_generations.py`, `task_effective.py`, `spec_plan_authority.py`, `task_promotion.py`, `workspace_documents.py` | 논리적 역할 뷰, 세대별 Spec/Plan/Task 판독, 승격 영수증 검증과 폴더·ID 바인딩 (Platform Engineer) |

### Interfaces

| Interface | Producer | Consumer | Contract | Failure |
| --- | --- | --- | --- | --- |
| 프로필·양식 해석 | `docs/99.templates/registry.json` | 작성자, 초기화기, 문서 검증기 | 경로당 1개 프로필, 정규 키 순서, 이중 인용 스칼라 | 미등록·다중 일치·금지 키·순서 어긋남 시 실패 |
| 식별자 발급 상한 | `registry.json` `identity_controls.issued_high_water` | 신규 문서 작성, 전이·계약 검증기 | `baseline_namespace` 안에서 `floor + 1` 순차 발급, 공백·감소 금지 | 재사용·건너뛰기·하락 시 실패 |
| 공통 문서 논리 뷰 | `scripts/lib/common_document.py`, `form_generations.py` | 준비 상태·수명 주기·전이 소비자 | 현행 2.0.0(외곽 없음)과 기존 1.1.1(동결 기록)을 단일 논리 뷰로 투영 | 반쪽 이관, 중복 역할 절, 누락 필수 절 시 실패 |
| 거버넌스 소유 등록부 | `docs/99.templates/01.contracts/governance-ownership.json` | 소유 검증기, 릴리스 텍스트 투영기 | 규칙당 규범 소유자 1개, 값 소유자 최대 1개, `active` 항목은 실존 소비자 필수 | 경로 탈출, 부존재 소비자·앵커·JSON Pointer 시 실패 |
| 참조 방향과 링크 클래스 | `docs/99.templates/01.contracts/workspace-reference-policy.json` | 교차 링크·참조 방향 검증기 | 지속 문서→임시 문서·보관 본문 링크 금지, 외부 런타임→개별 단계 문서 권한화 금지 | 금지 방향·깨진 상대 경로·하위 목록 나열 시 실패 |

## Runtime Behavior

### Normal Flow

1. **문서 생성과 수정**: 작성자는 경로에 대응하는 Registry 프로필과 템플릿을 확인하고, 새 소유자 문서라면 같은 변경에서 `issued_high_water`를 1 올립니다. 수정 시 `version`과 `updated`를 함께 올리고, 디렉터리 `README.md`의 직접 하위 `Documents` 표를 갱신합니다.
2. **Spec 패키지 실행과 승격**: Spec과 Plan은 승인 상태(`approved`)로 권한만 보유하고, Task만이 `Execution Log`, `Verification Evidence`, `Criterion Decisions`, `Promotion Receipt`를 기록합니다. 완료 시 지속 의미는 Stage 00/01/05 소유자에게 승격하고, 공유 읽기 전용 뷰(`spec_plan_authority.py`, `task_effective.py`)가 완료를 도출합니다.
3. **보존과 처분**: 더는 현행이 아닌 문서는 프로필의 `retention_mode`를 따릅니다. Stage 00은 제자리 개정(`retain-in-place`), Stage 01·05는 동결 본문 Stage 98 이관(`move-frozen-body`), Stage 02·03·90은 승격·소비자 확인 뒤 트리 제거와 Git 이력 복구(`git-history-only`)를 적용합니다.

### Failure and Recovery

- 문서 계약, 교차 링크, 수명 주기, 전이, 채택 장부 또는 소유 등록부 중 하나라도 위반되면 해당 단계 검증이 닫힌 쪽으로 실패하며, 진단은 소유 계약 경로와 위반 원인을 보고합니다.
- 이전 양식 세대로 완료된 기록은 절대 다시 쓰지 않고 기록된 세대 판독기로 읽습니다.
- 잘못된 문서 변경이나 번호 충돌은 강제 되감기 없이 새 커밋 또는 되돌리기 PR로 복구합니다.

## Quality Scenarios

### Scenarios

- **단일 프로필 결정성**: 거버넌스 대상 문서 추가·수정 시 정확히 하나의 Registry 프로필로 해석되고, 모호한 경로는 진단 오류로 차단됩니다([AI Agent Standards](../../01.project/0001-standards.md)).
- **지속 문서 자립성**: 임시 설계·완료 Spec·보관 본문이 트리를 떠나도 지속 문서의 모든 링크와 의미가 그대로 해석됩니다([Document Links](../../03.process/0004-document-links.md)).
- **채택 장부 단일화**: `contract_adoptions`와 `retention_mode`는 `registry.json`이 단일 기계 원본이며, Stage 99 README의 인간용 표는 파생 생성되어 불일치를 방지합니다.

### Trade-offs

- **엄격한 단일 정의 대 변경 범위**: 프로필이나 공통 계약을 바꿀 때 Registry·계약 파일·판독기·시험을 함께 갱신해야 하므로 초기 변경 폭은 크지만, 중복 원본 간 표류를 원천 차단합니다.
- **세대 공존 비용**: 완료된 구세대 기록의 불변성을 보존하기 위해 판독기가 세대를 분기해야 하지만, 감사 추적성과 과거 승인의 무결성이 유지됩니다.
- **정적 검증의 한계**: 구조·링크·언어·소유 검사는 형식과 경로를 검증할 뿐, 내용이 실제로 최신 동작과 일치하는지나 승인 의사의 진정성은 [Independent Review](../../04.quality/0004-independent-review.md)와 사람의 확인에 맡깁니다.

## Decisions and Adoption

### Decisions

- [워크스페이스 결정 색인](../02.decisions/README.md)

### Adoption Boundaries

- [워크스페이스 통제 평면](./0001-workspace-control-plane.md)
- [AI Agent Standards](../../01.project/0001-standards.md)
- [Documentation Protocol](../../03.process/0005-documentation-protocol.md)
- [Document Lifecycle](../../03.process/0003-document-lifecycle.md)
- [Document Links](../../03.process/0004-document-links.md)
- [Document Language and Naming](../../03.process/0002-document-language-and-naming.md)
- [Versioning](../../03.process/0012-versioning.md)
- [Stage 99 허브](../../../99.templates/README.md)
