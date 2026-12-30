---
title: "에이전트 표면과 공급자 런타임"
version: "1.0.2"
type: "governance/workspace-architecture"
status: "active"
owner: "System Architect"
updated: "2026-12-30"
artifact_id: "WS-AD-0003"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-architecture-description"
created: "2026-12-30"
---
# 에이전트 표면과 공급자 런타임

## Context and Boundaries

### System Boundary

이 뷰는 프로젝트 중립 공통 에이전트 표면(`.agents/`), 세 지원 공급자(Claude Code, Codex, Antigravity)의 독립된 네이티브 어댑터, 요청 접수·질문 예산·쓰기 허가 경계, 닫힌 훅 목록과 Git 전달 가드의 구조를 설명합니다. 에이전트 거버넌스, 역할·Skill·모델 정책, 공급자 설정과 훅을 유지하는 Governance Architect, Platform Engineer와 검토자가 읽습니다.

공통 의도(역할, Skill, A/I 거버넌스, 프롬프트 계약, 지식 색인)는 `.agents/`가 소유하고, 공급자 고유의 모델·effort·권한·훅 직렬화는 각 공급자 표면(`.claude/`, `.codex/`, `.agents/` 안의 Antigravity 네이티브 파일)이 독립적으로 소유합니다. `.github/`는 저장소 운영 표면이며 AI 지침 표면이 아닙니다.

### Constraints

- 정책과 승인의 권한 근거는 Stage 00뿐입니다([Bootstrap](../../../../.agents/governance/bootstrap.md), [Approval Boundaries](../../04.quality/0001-approval-boundaries.md)). 공급자 어댑터, 훅, Skill, 평가는 권한을 확대하거나 승인을 대체하지 않습니다.
- 에이전트 표면(`.agents/`)은 영어 우선이며 프로젝트 이름·특정 앱 경로에 묶이지 않는 중립 값을 유지합니다.
- 어떤 공급자 표면도 다른 공급자의 설정·스크립트·훅 수명 주기를 읽거나 의존하지 않습니다.
- 실행 가능한 통합(MCP 서버 포함)은 기본으로 추적하지 않으며 활성화 전 명시적 승인이 필요합니다.
- 모델 배정의 유일한 출처는 네 등급(추론·운영·구현·한정)과 세 공급자의 투영 원본이며, 별도 모델 사전 설정 파일을 두지 않습니다.

## Structure

에이전트 표면과 공급자 런타임은 네 개 영역으로 나뉩니다.

1. **공통 에이전트 표면 (`.agents/`)**: `governance/`(A·I 정책), `roles/`(공통 역할 원본과 투영 매니페스트; 파생 초기화 시 쓰지 않는 구현 역할은 `project_fit.py`가 정리), `skills/`(거버넌스 Skill), `prompts/`(요청 접수·인계·작업·커밋 계약), `knowledge/`(공통 어휘집과 프로젝트 지도), `config/`(상호작용 정책·정체성·계보 설정), `evaluations/`(권한 근거가 아닌 평가 자산; 개별 실행 기록은 `dev`에 유지).
2. **세 공급자 네이티브 어댑터**:
   - **Claude Code**: `.claude/settings.json`, `.claude/agents/*.md`, `.claude/skills/`, `.claude/hooks/`, `.claude/role-projections.json` 및 폴더별 `CLAUDE.md` import.
   - **Codex**: `.codex/hooks.json`, `.codex/agents/*.toml`, `.codex/role-projections.json` 및 `.codex/README.md`.
   - **Antigravity**: `.agents/` 안의 파일 단위 네이티브 소유 표면인 `.agents/hooks.json`, `.agents/rules/`, `.agents/agents/`와 `.agents/providers/antigravity/provider.md`.
3. **투영 렌더러와 라우팅 다리**: `scripts/harness/render-provider-projections.py`(공통 역할 매니페스트 + 공급자별 투영 원본 → 네이티브 역할 파일 생성)와 `scripts/harness/folder-router-context.py`(Codex용 폴더 `AGENTS.md` 컨텍스트 주입).
4. **공급자 중립 훅·가드 하네스**: `scripts/harness/native-request-brief.py`, `scripts/harness/workspace-admission.py`, `scripts/harness/git-delivery-guard.py`, `scripts/harness/post-edit-notice.py`, `scripts/harness/git-hooks/pre-push`와 `scripts/harness/protected-branch-push.py`.

### Building Blocks

| 구성 요소 | 위치 | 책임과 소유자 |
| --- | --- | --- |
| 공통 역할·Skill·프롬프트 원본 | `.agents/roles/`, `.agents/skills/`, `.agents/prompts/` | 역할 책임, 재사용 절차, 요청·인계·커밋 프롬프트 계약의 단일 원본 (Governance Architect) |
| 공급자 투영 렌더러 | `scripts/harness/render-provider-projections.py` | `.agents/roles/role-projections.json`과 공급자별 투영 원본에서 네이티브 역할 파일 생성 및 드리프트 확인 (Platform Engineer) |
| 요청 접수 훅 | `scripts/harness/native-request-brief.py` | 세 공급자의 사용자 요청 도착 시 `.workspace-memory/runtime/native-brief/`에 `request_ref`·`request_digest` 기록 및 브리핑 안내 주입 (Platform Engineer) |
| 질문 예산·쓰기 허가 훅 | `scripts/harness/workspace-admission.py`, `scripts/lib/question_ledger.py`, `.agents/config/interaction-policy.json` | Task(또는 사전 요청)당 질문 예산 5개 원자적 예약 및 요청 기록 없는 첫 쓰기 차단 (Platform Engineer / Governance Architect) |
| Git 전달 가드와 pre-push 훅 | `scripts/harness/git-delivery-guard.py`, `scripts/harness/protected-branch-push.py`, `scripts/harness/git-hooks/pre-push` | 세 공급자 공통 금지(보호 브랜치 직접 푸시, 강제 병합, 강제 푸시·ref 삭제) 차단 및 태그·릴리스 보류; 사람 푸시는 고유 pre-push 훅이 이중 보호 (Platform Engineer) |
| 폴더 라우팅·편집 뒤 알림 | `scripts/harness/folder-router-context.py`, `scripts/harness/post-edit-notice.py` | Codex 폴더 `AGENTS.md` 전달, Claude·Codex 편집 뒤 비수정 점검 알림 (Platform Engineer) |

### Interfaces

| Interface | Producer | Consumer | Contract | Failure |
| --- | --- | --- | --- | --- |
| 역할 투영 생성 | `.agents/roles/role-projections.json` + 공급자별 투영 원본 | `.claude/agents/`, `.codex/agents/`, `.agents/agents/` | 공급자별 스키마 준수, `main` 릴리스 시 개인 모델 선택 제거(`intake` 투영) | 스키마 불일치·드리프트 시 검증 실패 |
| 요청 접수 레코드 | `native-request-brief.py` | `workspace-admission.py`, 에이전트 세션 | 4개 필드(`request_ref`, `request_revision`, `request_digest`, `state`); 원문 프롬프트 미저장 | 동일 키 내용 충돌 시 `unavailable` 보고 |
| 질문·쓰기 허가 | `workspace-admission.py` (`PreToolUse`/`PostToolUse`) | Claude·Codex·Antigravity 도구 호출 | Task/요청 원장 기준 질문 상한(5) 및 현재 요청 존재 확인 | 예산 소진·원장 장애·요청 부재 시 닫힌 쪽으로 거부 |
| Git 전달 가드 | `git-delivery-guard.py --provider <p>` | 세 공급자 `PreToolUse` 훅 | 공급자별 차단 직렬화(Claude `deny`/`onFailure: block`, Codex `deny`+`exit 2`, Antigravity `exit 0`+JSON `deny`) + 내부 10초 제한 | 미지 입력·내부 예외·파싱 불가 푸시/병합 시 거부 |

## Runtime Behavior

### Normal Flow

1. **세션 진입과 요청 분류**: 루트 `AGENTS.md`와 공급자 라우터가 진입을 안내하고, `native-request-brief.py`가 요청 참조를 기록합니다. 에이전트는 요청을 명확·가정 가능·중대한 모호함으로 분류해 첫 쓰기 전 브리핑을 출력하며, 중대한 모호함만 구조화 질문(Task당 최대 5개)으로 해소합니다.
2. **폴더 라우팅 전달**: Claude는 폴더 `CLAUDE.md` import로, Codex는 `folder-router-context.py` `PreToolUse` 훅과 압축 후 재주입으로 가장 가까운 폴더 `AGENTS.md`를 받습니다. Antigravity는 `.agents/rules/antigravity-workspace.md` 상시 규칙이 에이전트에게 가장 가까운 폴더 `AGENTS.md` 읽기를 안내합니다.
3. **도구 실행·편집·전달**: 쓰기 전 `workspace-admission.py`가 현재 요청 기록을 확인하고, 명령 실행 전 `git-delivery-guard.py`가 금지된 Git 명령과 태그·릴리스 명령을 판정합니다. 편집 뒤 Claude와 Codex에서는 `post-edit-notice.py`가 파일 변경 없이 점검 알림만 제공합니다.
4. **병렬 위임**: 병렬 모델 작업은 외부 CLI를 띄우지 않고 주도 세션의 네이티브 하위 에이전트로만 실행하며, 교정·리뷰의 반복 지적은 지적 열쇠를 통해 세션 분석 후보로 환류됩니다.

### Failure and Recovery

- **차단 훅 대 관찰 훅**: 닫힌 훅 목록 가운데 `git-delivery-guard.py`와 `workspace-admission.py`만 차단(`deny`)하고, 나머지(폴더 라우터, 세션 캡처, 시작 알림, 요청 브리프, 편집 뒤 알림)는 세션을 막지 않습니다.
- **공급자별 실패 경계**: Claude는 `onFailure: "block"`으로 크래시·시간 초과를 차단합니다. Codex는 `|| exit 2`로 크래시를 차단하지만 시간 초과는 통과시키므로 가드가 자체 10초 제한을 둡니다. Antigravity는 훅 크래시·시간 초과를 통과시키므로 두 가드가 모든 예외 경로에서 종료 코드 0과 JSON 거부를 직접 출력합니다.
- **훅 신뢰 재확인**: 훅 파일이 바뀌면 Codex는 `/hooks` 재신뢰가, Antigravity는 폴더 신뢰 확인이 필요합니다.

## Quality Scenarios

### Scenarios

- **공급자 독립성**: 한 공급자의 모델·권한·훅 변경이 다른 공급자의 설정을 깨뜨리거나 교차 참조를 만들지 않습니다([Provider Support](../../../../.agents/governance/provider-support.md)).
- **금지 Git 명령 이중 방어**: 에이전트 경로는 `git-delivery-guard.py`가, 사람 운영자 푸시는 고유 `pre-push` 훅이 예외 없이 보호 브랜치 직접 푸시·강제 푸시·참조 삭제를 차단합니다.
- **자동 포맷·종료 시험 부재**: 편집 뒤 자동 포맷과 종료 시점 장기 시험을 두지 않아 후보 오염과 응답 지연 병목을 방지합니다.

### Trade-offs

- **공급자별 격차 명시**: Antigravity의 폴더 `AGENTS.md` 자동 로딩 미지원과 `PostToolUse` 컨텍스트 주입 미지원, Codex의 질문 도구 미관측 및 역할 읽기 전용의 지침 의존성(비샌드박스)은 흉내 내지 않고 알려진 격차로 명시합니다.
- **텍스트 가드의 한계**: 명령 문자열 파싱 가드는 스크립트 내부 호출·변수 치환·훅 우회 클라이언트까지 완전히 막지 못하므로, 최종 경계는 [Approval Boundaries](../../04.quality/0001-approval-boundaries.md)의 운영자 확인과(가능한 저장소에서) 서버 쪽 보호입니다.
- **평문 질문 미차단**: 훅은 도구 호출만 볼 수 있으므로 평문 질문은 [Request Intake](../../03.process/0009-request-intake.md)의 행동 규칙과 리뷰로 통제합니다.

## Decisions and Adoption

### Decisions

- [워크스페이스 결정 색인](../02.decisions/README.md)

### Adoption Boundaries

- [워크스페이스 통제 평면](./0001-workspace-control-plane.md)
- [Bootstrap](../../../../.agents/governance/bootstrap.md)
- [Provider Support](../../../../.agents/governance/provider-support.md)
- [Role Activation](../../../../.agents/governance/role-activation.md)
- [Role Routing](../../../../.agents/governance/role-routing.md)
- [Model Policy](../../../../.agents/governance/model-policy.md)
- [Request Intake](../../03.process/0009-request-intake.md)
- [Approval Boundaries](../../04.quality/0001-approval-boundaries.md)
- [Agent Environment](../../05.environment/0001-agent-environment.md)
- [Independent Review](../../04.quality/0004-independent-review.md)
