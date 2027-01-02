---
title: "AI Agent #1~#67 전 항목(67개 개별 행) 4중 제로 트러스트 재검사"
version: "0.1.0"
type: "reference/audit"
status: "draft"
owner: "Technical Writer"
updated: "2027-01-02"
layer: "references"
artifact_id: "AUD-0002-m0002"
scope: {"subject": "hy-home.receiver", "layer": "reference"}
---
# AI Agent #1~#67 전 항목(67개 개별 행) 4중 제로 트러스트 재검사

## Scope

### Subject

`hy-home.receiver`(`main` `e5673b3`, 2027-01-02)의 AI Agent 하네스 전 표면(`.agents/**`, `.claude/**`, `.codex/**`, `AGENTS.md`, `CLAUDE.md`, `scripts/harness/**`, `scripts/lib/**`, `.workspace-memory/`, `.workspace-sessions/`)에 대해 **원본 AI Agent #1부터 #67까지 67개 전 항목을 단 하나의 번호 묶음이나 축약 없이 1:1 개별 행**으로 4중 제로 트러스트 재검사(`L1 조사 무누락`, `L2 조사 무축약·무충돌`, `L3 구현 무누락`, `L4 구현 무축약·네이티브 언어 일치·실구동`)를 수행합니다.

### Read Coverage

| Criterion | In-scope surface |
| --- | --- |
| AI-01 ~ AI-25 (메모리·세션·`request-brief`·샌드박스·스킬·SDLC 거버넌스·훅·컨텍스트·모델·워크트리·질문 구체화) | `.agents/config/**`, `.agents/hooks.json`, `.agents/skills/**`, `.agents/roles/**`, `.agents/governance/**`, `.claude/settings.json`, `.codex/{config.toml,hooks.json}`, `scripts/harness/**`, `docs/00.workspace/**` |
| AI-26 ~ AI-47 (공통 거버넌스·종속 분리·자율성·3사 네이티브·3대 필수 스킬·질문 제한 철폐·모델 라우팅·Eval·트레이싱·예산·`Draft-Commit`) | `.agents/**`, `.claude/**`, `.codex/**`, `.agents/evaluations/**`, `.agents/providers/**`, `.agents/local/**`, `AGENTS.md`, `CLAUDE.md` |
| AI-48 ~ AI-67 (코드 가드레일·검증 루프·도구 축소·교정 에러·컴팩션·MCP 지연 로딩·출력 오프로딩·라우터·`verify:fast`·반복 스킬화·원자 워크트리·`independent-evaluator`·OTel·패치 코드화) | `AGENTS.md`, `CLAUDE.md`, `{frontend,src-tauri,modules}/AGENTS.md`, `frontend/package.json`, `.agents/hooks.json`, `.claude/settings.json`, `.codex/hooks.json`, `.agents/config/stack-profile-bindings.json` |

## Findings

| Finding ID | Requirement | Evidence | Classification | Action | Owner | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| AI-01 | 공통 `workspace-memory` 구현·통일(9대 범위·승격 게이트) | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] `.workspace-memory/` SQLite 3종 초기화·`workspace_key: hy-home.receiver` 완료(PR #48). 단 9대 하위 디렉터리(`shared/`, `captures/`, `diagnostics/`, `handoffs/`, `facts/`) 미분리, `memory-store.py` Python 외래 구현 + Windows `os.link` 결함 [공통] | conflict | Node 26 ESM 9대 범위 메모리 어댑터·승격 게이트로 전환 및 Python 제거 | Platform Engineer | 3사 공통 읽기/쓰기/승격 및 Windows 무오류 테스트 PASS |
| AI-02 | 공통 `workspace-sessions` 구현·통일(6대 메커니즘) | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] `.workspace-sessions/` `.gitignore` 등록·로컬 `briefs/` 생성. 단 `shared-memory-contract.json`이 여전히 `.workspace-sessions`를 레거시로 분류하고 RBAC·CWD 가드·컴팩션·잠금·재개가 Python에 묶이거나 미구현 [공통] | conflict | `.workspace-sessions/{session-id}/` 6대 메커니즘을 Node 26 ESM으로 완결 구현 | Platform Engineer | RBAC·CWD 탈출 차단·컴팩션·Stale 락 회수·재개 단위 테스트 PASS |
| AI-03 | 공통 `request-brief` 구현·통일(`RB-{seq}.md`) | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] `native-request-brief.py`가 Python 외래 구현이며 `RB-{seq}.md` 7섹션 + `Tier 0~3` + `budget` YAML 표준 미반영 [공통] | conflict | Node 26 ESM `request-brief` 생성/검증기 및 `.workspace-sessions/{session-id}/briefs/RB-{seq}.md` 스키마 구현 | Governance Architect | 매 요청 1:N `RB-{seq}.md` 생성·스키마 검증 PASS |
| AI-04 | `.env` 설정 및 AI Agent 샌드박스 설정 점검 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:GAP] `.gitignore`에 `.env.*` 추가(PR #48), `.claude/settings.json`에 `.env` deny 존재. 단 `.env.*` 3사 통일 deny·Windows 파괴 명령 deny·`os-credential-store` 명시·Sandbox-as-a-Tool 경계 미완 [공통+특이] | gap | 3사 `.env.*`/`secrets/**`/Windows 파괴 명령 deny 통일 및 `0002-environment-readiness.md` 보완 | Security Engineer | 시드 `.env.staging` 읽기·편집 차단 테스트 PASS |
| AI-05 | 저장소 특이 스킬 vs 전체 공통 스킬 구분 | [L1:PASS/L2:PASS/L3:PASS/L4:PARTIAL] PR #49에서 `.agents/local/`(규칙 3종 + `tauri-desktop-verify`)과 `.agents/skills/` 분리 완료. 단 `workspace-profile.yaml` 매니페스트 등록 및 3대 공통 필수 스킬 동기화 남음 [공통+특이] | gap | `workspace-profile.yaml`에 `common_skills` vs `local_specific_path` 고정 | Governance Architect | 공통/특이 스킬 출처 충돌 0건 |
| AI-06 | 공통 스킬 공통 특성·역할·기능 구현 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] `template-feedback` Python 의존, `doc-hygiene-auditor`·`request-codification-review` 부재 [공통] | conflict | 3대 공통 필수 스킬을 Node 26 ESM 네이티브 구현체로 통일 배치 | Docs Governance | 공통 스킬 전종 Node 26 실행 및 스키마 검증 PASS |
| AI-07 | `rule`, `role`, `agents`, `governance`, `knowledge`, `prompts` 미흡·누락·과도·충돌 정비 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:PARTIAL] PR #50으로 5스킬·2역할·`example-admissions.json`·57건 누출 제거 완료. 잔여: `independent-evaluator` 추가, 2027.01.01 모델 라우팅, 잔여 `Stage 02` 문구 정비 [공통+특이] | gap | Phase 2B 공통 동기화로 잔여 역할·규칙·지식·프롬프트 일괄 완결 | Governance Architect | 드리프트·충돌·미사용 역할 0건 |
| AI-08 | 시스템 설계(오케스트레이션·메모리·MCP/API 도구·스킬 설계) 거버넌스 정의 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:GAP] 오케스트레이션·메모리 문서는 있으나 MCP/API 도구 인증·Allowlist·읽기/쓰기 분류·지연 로딩 거버넌스 미완 [공통] | gap | `.agents/governance/`에 MCP/도구·오케스트레이션·메모리·스킬 설계 표준 보강 | System Architect | 설계 체크리스트에 4대 축 모두 포함 및 링크 검증 PASS |
| AI-09 | 구현(시스템 프롬프트·스킬 명세·도구 바인딩·컨텍스트 라우팅·가드레일 코드) 거버넌스 정의 | [L1:PASS/L2:PASS/L3:GAP/L4:CONFLICT] 가드레일이 Python 외래 코드(`scripts/harness/*.py`)에 머물러 Windows에서 미작동, 도구 바인딩·컨텍스트 라우팅 테스트 미구축 [공통+특이] | conflict | Node 26 ESM 가드레일·라우팅 코드 구현 및 자동 단위 테스트 편입 | Platform Engineer | Node 26 가드레일·라우팅 테스트 스위트 PASS |
| AI-10 | 테스트(Golden Dataset Eval·궤적 검증·탈옥/환각 레드티밍) 거버넌스 정의 | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] `.agents/evaluations/`에 `README.md`만 존재, Golden Dataset·Trajectory 검증기·레드티밍 케이스 0건 [공통+특이] | gap | `.agents/evaluations/`에 15~30개 고정 Golden/Trajectory/레드티밍 평가셋 및 Node 26 실행기 구축 | Agent Evaluator | 평가셋 스키마 검증 및 결정론적 채점기 exit 0 |
| AI-11 | 검증(`Stop` 훅 자가 치유 루프 가동) | [L1:PASS/L2:PASS/L3:GAP/L4:CONFLICT] 3사 `Stop` 훅이 `session-capture.py`만 실행하고 Bounded 자가 치유 루프(최대 2회·동일 실패 해시 중단·`stop_hook_active` 가드·`<=15s` 변경 범위 `verify:fast`) 미연동 [공통] | conflict | Node 26 ESM Bounded `Stop` 자가 치유 훅 구현 및 3사 훅 설정 연동 | Platform Engineer | 최대 2회·동일 실패 해시 중단·루프 가드 단위 테스트 PASS |
| AI-12 | 배포(코드+프롬프트+스킬+모델 버전 통합 배포·카나리·롤백) 거버넌스 정의 | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] 코드·프롬프트·스킬·모델 버전 통합 매니페스트 검증 CI 부재(`deploy_environment: none`이므로 카나리는 정책 참조로 경량화) [공통+특이] | gap | `workspace-profile.yaml`·`harness-routing.json`·프로젝션 통합 무결성 게이트를 `verify:fast` 및 CI에 연동 | Infra DevOps | 통합 버전·프로젝션 무결성 검사 CI PASS |
| AI-13 | 배포(1차 AI 보안·스타일 리뷰 후 프로덕션/외부 변경 훅 실행 보류 `Hold`) | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] 외부 비가역 변경(`Tier 3`)에 대한 `PreToolUse` `Hold` 훅 및 1차 AI 리뷰 통과 증적 확인 미구현 [공통] | gap | `NEW-02` `Tier 3` `Hold` 훅 및 1차 리뷰 증적 게이트 구현 | Security Engineer | `Tier 3` 외부 변경 시드 호출 보류(`Hold`) 테스트 PASS |
| AI-14 | 운영·유지보수(추론 추적 Tracing·토큰 비용/지연 관리·실패 로그 평가셋 편입 플라이휠) | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] `run_events.py`가 미연동이며 OTel `gen_ai.*` 트레이싱·비용 집계·실패 로그→평가셋 편입 플라이휠 미구현 [공통] | gap | Node 26 ESM OTel `gen_ai.*` JSONL 트레이서 및 실패 로그→Golden 후보 추출기 구현 | Agent Evaluator | `gen_ai.*` 스팬 출력 및 실패→후보 추출 단위 테스트 PASS |
| AI-15 | 4대 훅 사례(보안 가드레일·자동 포매팅/린팅·작업 완료 검증·컨텍스트/메모리 동기화) 활용 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] 3사 훅이 전부 Python/Bash 외래 명령이며 자동 포맷·완료 자가 치유·`PreCompact` 동기화 미구현 [공통] | conflict | 4대 훅 사례 전부를 Node 26 ESM 훅 스위트로 통합 구현 | Platform Engineer | 4대 훅 시나리오 Windows 실실행 테스트 PASS |
| AI-16 | 전역 지침(구조·빌드 명령·컨벤션 명시) + 반복 리뷰 실수 즉시 문서/린트 반영 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:GAP] 루트 `AGENTS.md`(60줄)에 앱 구조·`verify:fast`·컨벤션·금지 경로 부재, 리뷰 환류 체크 미자동화 [특이] | gap | 루트 `AGENTS.md`를 ~100줄 정적 목차(앱 구조·`verify:fast`·컨벤션·금지 경로)로 개편하고 리뷰 환류 규칙 명문화 | Docs Governance | `AGENTS.md` <=110줄, 핵심 명령·경계 포함 검증 PASS |
| AI-17 | 특정 작업 전문 지식 분리 모듈형 스킬 작성 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:GAP] `.agents/local/skills/tauri-desktop-verify/SKILL.md` 추가(PR #49). 단 `references/`/`scripts/` 보강 및 대형 공통 스킬 모듈화 미완 [공통+특이] | gap | `tauri-desktop-verify` 및 공통 대형 스킬에 `references/`·`scripts/` 분리 적용 | Docs Governance | 스킬 모듈 구조 감사 통과 |
| AI-18 | 절대 위반 금지 규칙의 결정론적 코드 강제 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] `git-delivery-guard.py`가 Python+POSIX 의존으로 Windows 미동작, 비허용 경로·시크릿·삭제 가드 불완전 [공통] | conflict | Node 26 ESM 결정론적 `PreToolUse` 가드(`exit 2`)로 전면 교체 | Security Engineer | 위반 시드 입력 100% `exit 2` 차단 확인 |
| AI-19 | 지속적 평가(Continuous Evals) 및 에이전트 설정 버전 관리·CI 회귀 채점 | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] CI에 에이전트 설정·스킬·라우팅 결정론적 회귀 게이트 및 Nightly Eval 실행기 부재 [공통] | gap | PR 0토큰 결정론적 하네스 회귀 게이트 + Nightly Eval 스위트 CI 연결 | Agent Evaluator | PR CI 및 `nightly.yml` 회귀 채점 게이트 PASS |
| AI-20 | 모델 라우팅 계층화(고성능 추론 vs 경량·저비용 작업) | [L1:PASS/L2:PASS/L3:GAP/L4:CONFLICT] 3사 `role-projections.json` 전부 `"model_selection": "intake"`(빈 매핑) [공통+특이] | conflict | 2027.01.01 4계층 `harness-routing.json` + 3사 `role-projections.json` 완성 | Platform Engineer | 17개 역할(신규 `independent-evaluator` 포함) 전량 4계층 라우팅 완료 |
| AI-21 | 최소 파일·명세 JIT 주입(전체 레포 주입 금지) | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] `tasks.md` `Context Inputs` JIT 로더·크기 상한(`<=200KB`) 검증기 미구현 [공통] | gap | Node 26 ESM `tasks.md` `Context Inputs` 크기·존재 검증기 구현 | Platform Engineer | 상한 초과 시드 `tasks.md` 차단 확인 |
| AI-22 | 독립 `tasks.md` 항목의 `git worktree` 병렬 격리 및 통합 테스트 훅 충돌 검증 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] `.worktrees/` 수동 운용 중이나 `parallel-dispatch.py`가 Linux `/proc`/`systemd-run` 전용 [공통] | conflict | Windows+Linux 호환 Node 26 ESM `.worktrees/` 격리·통합 검증 러너 구현 | Platform Engineer | `.worktrees/` 생성·검증·정리 크로스 OS 테스트 PASS |
| AI-23 | 최대 병렬 에이전트 개수 설정(`max_parallel_agents`) 자원 제어 | [L1:PASS/L2:PASS/L3:GAP/L4:CONFLICT] `parallel-dispatch.py`에 `MAX_RUNS = 2` 하드코딩 [공통+특이] | conflict | `.agents/config/runtime-limits.json` 및 `workspace-profile.yaml`에 `max_parallel_agents` 외부화 | Platform Engineer | 설정값 변경에 따른 동시성 상한 강제 단위 테스트 PASS |
| AI-24 | 전 저장소 공통 역할·목적 에이전트/스킬 이름 통일 및 기능 보완 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:GAP] `governance-audit`만 있고 공통 표준 명칭 `doc-hygiene-auditor`, `request-codification-review`, `independent-evaluator` 미정렬 [공통] | gap | 공통 표준 명칭으로 스킬·역할 통일 등록(기존 별칭 매핑 명시) | Governance Architect | 3사 어댑터·스킬 카탈로그 명칭 100% 통일 |
| AI-25 | 모호한 요구사항 분석 후 질문 구체화로 목적·기능·범위 확정 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] `0009-request-intake.md` 존재하나 `interaction-policy.json` 5질문 제한과 상충 [공통] | conflict | 무제한 질문 구체화 + `RB-{seq}.md` 기록 절차를 `0009` 및 네이티브 훅에 통합 | Governance Architect | 모호성 분기 → `RB-{seq}.md` 생성 플로우 검증 PASS |
| AI-26 | 외부 조사 기반 AI Agent 공통 거버넌스·체계·규칙 정리 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:GAP] 본 `AUD-0002`에서 OWASP/NIST/OTel 외부 조사 완료; `docs/00.workspace/`·`.agents/governance/` 문서 본문 반영 필요 [공통] | gap | 외부 표준 근거를 반영한 공통 거버넌스 최신화(상위 템플릿 동기화) | Governance Architect | 공통 거버넌스 외부 기준선 인용·충돌 0건 |
| AI-27 | 공통 요소의 워크스페이스 비종속성 보장 + 특이 요소 종속 허용 경계 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:PARTIAL] PR #49 `.agents/local/` 분리, PR #50 누출 제거 완료. 단 공통 스킬 `scripts/`의 Node 26 어댑터 분리 미완 [공통+특이] | gap | 공통 규격과 로컬 특이(`.agents/local/`, `workspace-profile.yaml`) 경계 정적 검증기 추가 | Governance Architect | 공통 파일 내 저장소 특이 하드코딩 0건 |
| AI-28 | 요구사항 분석 시 자율성 범위·허용/금지 행동·실패 시 HITL 기준 정의 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:GAP] `0001-approval-boundaries.md` 존재하나 `Tier 0~3` 고자율 3분류 매트릭스 및 실패 시 HITL 에스컬레이션 기준 미통합 [공통] | gap | `Tier 0~3` + OWASP/NIST 3분류 + 2회 동일 실패 시 HITL 에스컬레이션 명문화 | Security Engineer | `request-brief` 필수 `risk_tier`/`autonomy_mode` 검증 PASS |
| AI-29 | `.claude` 폴더 Claude Code 네이티브 최신 업데이트 반영 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] PR #50으로 `:dev` deny 10줄 정리. 단 `Fable 5.2`/`Opus 5.6`/`Sonnet 5.6`/`Haiku 5.5` 라우팅, `.claude/rules/*.md`, Node 26 훅(`session-start.sh` 제거), Guarded Merge 정책 미반영 [공통+특이] | conflict | `.claude/settings.json`·`.claude/role-projections.json`·`.claude/agents/`·`.claude/rules/` 2027.01.01 + Node 26 네이티브 전면 갱신 | Governance Architect | `.claude/` 내 Python/Bash 호출 0건, 최신 5.x 모델 투영 PASS |
| AI-30 | `.codex` 폴더 OpenAI(Codex) 네이티브 최신 업데이트 반영 | [L1:PASS/L2:PASS/L3:GAP/L4:CONFLICT] `.codex/config.toml` 5줄뿐, `.codex/hooks.json` 17개 POSIX Python 명령, `GPT-6.x` 프로필·`model_reasoning_effort`·`sandbox_mode`·`approval_policy` 전무 [공통+특이] | conflict | `.codex/config.toml`·`.codex/hooks.json`·`.codex/role-projections.json`·`.codex/agents/*.toml`을 `GPT-6.x` + Node 26 훅으로 전면 갱신 | Governance Architect | `.codex/` TOML/JSON 구문 및 Node 26 훅 실행 PASS |
| AI-31 | Antigravity(Gemini) 네이티브 최신 업데이트 반영(`.agent/` 금지, `.agents/` + `AGENTS.md` 통합) | [L1:PARTIAL/L2:CONFLICT/L3:GAP/L4:CONFLICT] `AUD-0001`이 `.agent/`·`GEMINI.md` 오권고(철회 완료). `.agents/hooks.json` 8개 POSIX Python 명령, `Carbon`/`Neon`/`Helium`/`Hydrogen` 라우팅 미적용, `researcher` `search_web` 누락 [공통+특이] | conflict | `.agent/`·`GEMINI.md` 없이 `.agents/{hooks.json,rules/,agents/,providers/antigravity/}` + `AGENTS.md`만으로 최신 4계층 모델·Node 26 훅·게이트 완결 | Governance Architect | `.agents/hooks.json` Windows Node 26 실실행 및 4계층 투영 PASS |
| AI-32 | 필요 시 `rule`·`agent`·`skill`로 작성해 활용 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:PARTIAL] PR #49 `.agents/local/` 규칙 3종·스킬 1종 작성 완료; 3대 필수 스킬 및 `independent-evaluator` 추가 필요 [공통+특이] | gap | 신규 3대 스킬·`independent-evaluator` 에이전트 추가 완료 | Governance Architect | 스킬/에이전트 카탈로그 및 프로젝션 일관성 100% |
| AI-33 | `/skill-creator` 기반 문서 위생 정비 스킬(`doc-hygiene-auditor`) 구축·전파·실행 | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] **완전 미구현** (7대 위생 기준: 비대화·미최신화·미흡·SSOT 위배·최신 구현 충돌·타 문서 충돌·최신 구현 미정리 + SDD 단절 점검) [공통] | gap | `.agents/skills/doc-hygiene-auditor/{SKILL.md,scripts/,references/,assets/,examples/}`를 Node 26 ESM으로 구축·등록하고 전 `docs/` 실행 | Docs Governance | `doc-hygiene-auditor` 실행 exit 0 및 적발 항목 0건 정리 |
| AI-34 | `/skill-creator` 기반 `template-feedback` 스킬(내부 폴더 전용, 루트 `scripts`/`tests` 비참조) | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] `.agents/skills/template-feedback/` 존재하나 Python 외래 스크립트(`template-feedback.py`) 사용 [공통] | conflict | Node 26 ESM으로 재작성해 내부 `scripts/`·`references/`·`assets/`·`examples/`만으로 완결(루트 `scripts/`/`tests/` 0참조) | Docs Governance | 단독 Node 26 단위 테스트 PASS 및 루트 비의존 정적 검사 PASS |
| AI-35 | 세션당 질문 횟수 제한 철폐(매 요청 질문 가능) | [L1:PASS/L2:PASS/L3:GAP/L4:CONFLICT] `.agents/config/interaction-policy.json:4` `"max_questions_per_task": 5` 직접 상충 [공통] | conflict | `max_questions_per_task` 상한 삭제 및 무제한 정책 반영 | Governance Architect | `max_questions_per_task` 문자열 0건, 연속 질문 테스트 PASS |
| AI-36 | 작업 난이도·성격별 모델×Effort 조합 라우팅 매니페스트 | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] `.agents/config/harness-routing.json` 부재 및 2회 동일 실패 루프 지문 동적 승격 미구현 [공통] | gap | 2027.01.01 4계층×Effort + 동적 승격 `harness-routing.json` 및 라우터 구현 | Platform Engineer | 4계층 라우팅 및 2회 동일 실패→상위 계층 승격 단위 테스트 PASS |
| AI-37 | 미사용·비대화 에이전트/스킬 정리 | [L1:PASS/L2:PASS/L3:PASS/L4:PARTIAL] PR #50으로 5스킬·2역할 제거 완료. 잔여: `scripts/setup/**` 및 미사용 Stage 02 템플릿 정리 [공통+특이] | gap | Phase 2B 최종 슬림화 후 `pruned_unused_packs_verified: true` 확정 | Governance Architect | 미사용 에이전트/스킬 0건 |
| AI-38 | 매 요청(신규/추가/수정) 불확실·모호 사항 질문 구체화 절차 강제 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] `0009-request-intake.md`에 있으나 5질문 제한·Python 훅 장애로 강제 미동작 [공통] | conflict | `PreInvocation`/Node 26 브리프 훅으로 매 요청 `RB-{seq}.md` 생성·구체화 기록 강제 | Governance Architect | 신규·후속 요청 각각 별도 `RB-{seq}.md` 생성 확인 |
| AI-39 | 신규 모델 도입 시 자유도·가드레일 재조정 절차 | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] 모델 업데이트 시 과도한 단계별 마이크로 지시 완화·Eval 기반 자유도 재조정 체크리스트 부재 [공통] | gap | `.agents/governance/model-policy.md`에 신모델 도입 시 자유도 재조정·회귀 Eval 절차 추가 | Agent Evaluator | `model-policy.md` 절차 명문화 및 링크 검증 PASS |
| AI-40 | 실패 트랜스크립트 수집 및 병목 분류 체계 | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] 실패 트랜스크립트 자동 수집·원인 태깅(도구/컨텍스트/명세/권한/모델) 미구축 [공통] | gap | `.workspace-sessions/` 실패 로그 수집기 + 5대 병목 분류 스키마를 Node 26으로 구현 | Agent Evaluator | 시드 실패 로그 분류 JSON 리포트 생성 PASS |
| AI-41 | 15~30개 고정 과제 회귀 평가 세트 구축 | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] `.agents/evaluations/` 고정 과제 0건 [공통+특이] | gap | 저장소 도메인(Vault·Wiki·Tauri IPC·거버넌스 가드·문서 계약) 기반 16개 고정 회귀 과제 세트 구축 | Agent Evaluator | 16개 고정 과제 스키마·결정론적 검증기 PASS |
| AI-42 | "1실수 = 1하네스 패치" 코드화 및 30일 미발동 규칙 가지치기 | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] 반복 실수의 0토큰 코드 패치 승격 및 `stale_rule_prune_days: 30` 가지치기 미구현 [공통] | gap | `request-codification-review` 분석기에 0토큰 코드 우선 승격 + 30일 미발동 규칙 경고·제거 로직 구현 | Governance Architect | 시드 31일 미발동 규칙 탐지 단위 테스트 PASS |
| AI-43 | 루프 단위 실행 트레이싱(요약 지표·토큰·지연·재시도) | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] 루프 단위 JSONL/OTel `gen_ai.*` 트레이스 미구현 [공통] | gap | Node 26 ESM 훅에서 루프별 스팬(`invoke_agent`/`execute_tool`/토큰/지연/종료코드) 기록 | Platform Engineer | 트레이스 스팬 스키마 검증 단위 테스트 PASS |
| AI-44 | 단일 변수 고정 벤치마킹 절차(모델/프롬프트/도구 1변수 비교) | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] Eval 비교 시 단일 변수 고정 실행 규약 미구현 [공통] | gap | `.agents/evaluations/README.md` 및 Eval 실행기에 `baseline` vs `candidate` 단일 변수 비교 리포트 추가 | Agent Evaluator | 단일 변수 비교 리포트 생성 단위 테스트 PASS |
| AI-45 | 세션 영속성(네트워크 단절 시 디스크 상태 기반 즉시 재개) + 비신뢰 입력 격리 | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] `.workspace-sessions/{session-id}/state.json` 체크포인트 재개 및 비신뢰 외부 입력 격리 규칙 미완 [공통+특이] | gap | Node 26 세션 상태 체크포인트 저장/복원 및 비신뢰 입력(Wiki 문서·외부 URL·Gateway 페이로드) 격리 규칙 구현 | Platform Engineer | 중단 후 상태 파일 기반 재개 단위 테스트 PASS |
| AI-46 | 다중 예산 상한(Step·Wall-clock·Token·USD) 초과 시 Git 체크포인트 보존 우아한 종료 | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] 다중 예산 설정 및 초과 시 안전 중단 훅 미구현 [공통] | gap | `request-brief` `budget` 4항목 판정기 및 초과 시 체크포인트 안내 우아한 종료 구현 | Platform Engineer | 4개 예산 상한 초과 시드 테스트 PASS |
| AI-47 | `Draft-Commit` 2단계 실행 모델과 `Tier 0~3` 통합 | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] `Tier 0~2` 자율 실행과 `Tier 3` `Draft` 후 `Hold` 통합 게이트 미구현 [공통] | gap | `NEW-02` 3분류 매트릭스와 `Tier 0~3 Draft-Commit`을 단일 거버넌스·훅으로 통합 | Security Engineer | `Tier 0~3` 전 구간 정책 판정 단위 테스트 PASS |
| AI-48 | 결정론적 가드레일(정적 검사·파서·정책 엔진 코드 강제) | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] 프런트/Rust 린터는 동작하나 하네스·문서·권한 가드레일이 Python 외래 스크립트이거나 미구현 [공통+특이] | conflict | 전 하네스·문서·권한 가드레일을 Node 26 ESM 결정론적 코드로 구현 | Platform Engineer | 결정론적 가드레일 테스트 스위트 100% PASS |
| AI-49 | `PostToolUse` 자동 포매팅·경량 검사 훅 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] `post-edit-notice.py`가 Python이며 Antigravity 누락 및 네이티브 `oxfmt`/`cargo fmt` 연동 미완 [공통+특이] | conflict | Node 26 ESM `PostToolUse` 훅 구현(변경 파일별 `oxfmt`/`cargo fmt` 안내 및 opt-in 자동 포맷) | Platform Engineer | `.ts`/`.rs` 수정 시드 이벤트 처리 테스트 PASS |
| AI-50 | 중복 도구 축소 및 도구 사용 경계(언제 쓰고 쓰지 말지) 명시 | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] 도구 중복 축소 가이드·사용 경계 표 미작성 [공통] | gap | `.agents/governance/harness-library.md`에 도구 선택 경계표 및 중복 배제 규칙 추가 | Governance Architect | 도구 경계표 작성 및 링크 검증 PASS |
| AI-51 | 교정 지향적 에러 메시지(`stderr` 원인+대안+수정 지침, `exit 2`) | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] 기존 Python 가드가 단순 거부 문자열만 반환하며 교정 지침 구조 미통일 [공통] | gap | 모든 Node 26 `PreToolUse`/검증기 차단에 `[BLOCKED] 원인 / 대안 / 수정 명령` 형식 `stderr` + `exit 2` 적용 | Platform Engineer | 차단 시드 테스트에서 `exit 2` + 교정 지침 출력 검증 PASS |
| AI-52 | ~80% 임계치 구조화 요약 압축(`Session Compaction`, 절단 금지) | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] `PreCompact` 훅이 `session-capture.py`만 호출하고 초기 제약·결정·미해결 버그·구현 세부·활성 `request-brief` 구조화 보존 미구현 [공통] | gap | Node 26 ESM `PreCompact` 구조화 스냅샷 생성기 구현(`.workspace-sessions/{session-id}/compactions/`) | Platform Engineer | 컴팩션 스냅샷 5대 필수 섹션 포함 단위 테스트 PASS |
| AI-53 | MCP 도구 스키마 지연 로딩(Deferred Tool Loading) 및 Allowlist | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] MCP 지연 로딩 및 Allowlist 설정 정책 부재 [공통] | gap | `.agents/config/mcp-policy.json` Allowlist·지연 로딩 규약 추가(`hy-home.receiver` 기본 MCP 0개 유지) | Security Engineer | 미허가 MCP 서버 시드 거부 테스트 PASS |
| AI-54 | 대용량 출력 `.workspace-tmp/{session-id}/` 오프로딩 및 서브에이전트 1,000~2,000 토큰 요약 반환 | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] 대용량 출력 오프로딩 래퍼 및 서브에이전트 요약 토큰 상한 규약 미구현 [공통] | gap | Node 26 출력 오프로딩 유틸리티(임계치 초과 시 `.workspace-tmp/{session-id}/` 저장 + 종료 시 삭제) 및 핸드오프 요약 규약 구현 | Platform Engineer | 대용량 출력 오프로딩·요약 및 종료 시 자동 삭제 테스트 PASS |
| AI-55 | `AGENTS.md`(벤더 중립 목차) · `CLAUDE.md`(`@AGENTS.md` 래퍼) 2종 전용 및 프롬프트 캐시 프리픽스 고정 | [L1:PARTIAL/L2:CONFLICT/L3:PARTIAL/L4:GAP] `AGENTS.md`/`CLAUDE.md` 2종 존재(`GEMINI.md` 없음)이나 `AUD-0001` 오권고 존재 및 루트 `AGENTS.md` 동적 카운터 배제·~100줄 목차 개편 미완 [공통+특이] | conflict | 루트 `AGENTS.md`(<=110줄 정적 목차) + `CLAUDE.md`(<=25줄 `@AGENTS.md` 래퍼) 정비 및 2종 제한 가드 적용 | Docs Governance | 2종 제한·줄 수·정적 프리픽스 검사 PASS |
| AI-56 | 하위 모듈 경계 Override 규칙 정합성 + 일회성 계획 분리 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:GAP] PR #49로 `frontend/`, `src-tauri/`, `modules/` `AGENTS.md`/`CLAUDE.md` 추가 완료. 단 루트 불변 규칙(시크릿·보호 브랜치·임시 폴더·`Tier 3`)의 하위 override 금지 정적 검사 미구현 [특이] | gap | 하위 `AGENTS.md`에 `MODE: EXTENDS /AGENTS.md` 명시 및 불변 규칙 override 차단 검사기를 `verify:fast`에 추가 | Docs Governance | 불변 규칙 override 시드 검출 실패(exit 2) 테스트 PASS |
| AI-57 | 수주간 미발동 훅·효과 없는 규칙 주기적 정리 | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] 훅·규칙 발동 로그 집계 및 30일 미발동 가지치기 자동화 미구현 [공통] | gap | `request-codification-review` 주간 분석기에 30일 미발동 훅/규칙 탐지 통합 | Governance Architect | 미발동 탐지 리포트 단위 테스트 PASS |
| AI-58 | 단일 초고속 검증기 `verify:fast`(네이티브 린트·포맷·증분 타입체크·비허용 경로·임시 폴더 차단) | [L1:PASS/L2:PASS/L3:PARTIAL/L4:GAP] `frontend/package.json` `verify:fast`(8.14s)만 존재하며, 저장소 루트 통합 `verify:fast`(Rust `cargo fmt` + 프런트엔드 + 비허용 경로 `exit 2` + `.workspace-tmp/` 차단 + 문서/원자 Task 린트) 부재 [특이] | gap | 루트 `package.json`(`"verify:fast": "node scripts/verify-fast.mjs"`) 구축 및 변경 영향 필터링 연동 | Platform Engineer | 루트 `npm run verify:fast` 변경 범위 `<=15s` 및 전체 exit 0 |
| AI-59 | 저소음(`--quiet`/`--tb=short`/`--reporter=dot`) 단위·계약 테스트와 빌드/통합 테스트 분리 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:PARTIAL] PR #48로 `worker.test.mjs` vs `worker.build.test.mjs` 분리 완료. 단 `cargo test -q` 및 `vitest --reporter=dot` 저소음 기본 플래그 미적용 [특이] | gap | `frontend/package.json` 및 루트 `verify-fast.mjs`에 저소음 테스트 출력 플래그 기본화 | QA Inspector | 저소음 단위 테스트 실행 PASS |
| AI-60 | 루트 `AGENTS.md` ~100줄 정적 목차 유지 및 하위 라우터 길이 상한(`<=90`줄) 강제 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:GAP] 하위 라우터 3종(83/85/83줄)은 준수 중이나 루트·하위 줄 수 상한 자동 검사가 `verify:fast`에 미연동 [공통+특이] | gap | `verify-fast.mjs`에 루트 `AGENTS.md <= 110줄`, 하위 `AGENTS.md <= 90줄` 자동 검사 추가 | Docs Governance | 줄 수 초과 시드 검출 테스트 PASS |
| AI-61 | 반복 안전 절차(커밋·마이그레이션·PR 패킷·검증) 독립 스킬 분리 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:GAP] `git-flow-pr-policy`, `tauri-desktop-verify` 존재; PR 요약 패킷·주기적 요청 전환·문서 위생 정비 스킬 보완 필요 [공통+특이] | gap | `doc-hygiene-auditor`, `request-codification-review` 신설 및 기존 스킬 내부 리소스 강화 | Docs Governance | 반복 절차 스킬 카탈로그 100% 커버 |
| AI-62 | `PreToolUse` 극위험 보안·삭제·범위 이탈 사전 차단 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] 기존 Python 훅 2종이 Windows 미작동 및 `Allowed Touch Paths`·비허용 경로·미추적 삭제·가드레일 자기 변경 차단 누락 [공통] | conflict | Node 26 ESM 통합 `PreToolUse` 가드(`exit 2` + 교정 `stderr`)로 전면 구현 | Security Engineer | 6대 위반 카테고리 시드 100% `exit 2` 차단 확인 |
| AI-63 | `Stop` 종료 전 자기 검증 게이트(Bounded 자가 치유 + `.workspace-tmp/` 삭제 확인) | [L1:PASS/L2:PASS/L3:GAP/L4:CONFLICT] `AI-11`과 연동 — 현재 `Stop` 훅에 자가 치유 및 `.workspace-tmp/` 정리 게이트 부재 [공통] | conflict | Node 26 ESM `Stop` 훅에 Bounded 자가 치유(최대 2회·동일 해시 중단·`stop_hook_active`) + `.workspace-tmp/` 자동 삭제 구현 | Platform Engineer | `Stop` 훅 자가 치유 및 임시 폴더 삭제 테스트 PASS |
| AI-64 | 격리 `git worktree`(파일·포트·DB·캐시 격리) 병렬 운용 및 통합 충돌 검증 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] `.worktrees/` 운용 중이나 `parallel-dispatch.py` Linux 전용 및 통합 충돌 테스트 훅 미연동 [공통+특이] | conflict | Node 26 ESM 워크트리·포트/캐시 격리·통합 충돌 검증 스크립트 구현 | Platform Engineer | 병렬 워크트리 격리 및 통합 검증 PASS |
| AI-65 | 변경 `git diff`와 명세만 검사하는 독립 검수 전용 에이전트(`independent-evaluator`, `Neon`) + Anti-Tampering | [L1:PASS/L2:PASS/L3:PARTIAL/L4:GAP] `code-reviewer` 역할로 독립 리뷰 수행 중이나 `independent-evaluator`(`Neon`, `thinking: high` / `Opus 5.6` / `GPT-6.2 Sol`) 표준 명칭 및 Anti-Tampering(`.skip`/단언 약화/무승인 린트 억제/외래 스크립트 유입 자동 탐지) 스크립트 미결합 [공통] | gap | `independent-evaluator` 역할·어댑터(3사) 및 Node 26 Anti-Tampering 검사기 구현 후 Guarded Autonomous Merge 2번 조건과 결합 | QA Inspector | `.skip`/단언 약화/외래 `.py` 유입 시드 탐지 및 `VERDICT: PASS` 스키마 검증 PASS |
| AI-66 | 루프 단위 OpenTelemetry(`gen_ai.*`) 트레이싱 구현 | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] `AI-14`/`AI-43`과 동일 — OTel `gen_ai.*` 트레이서 미구현 [공통] | gap | Node 26 ESM `gen_ai.*` JSONL 스팬 로거(`.workspace-sessions/{session-id}/traces.jsonl`) 구현 | Platform Engineer | OTel `gen_ai.operation.name`/`gen_ai.request.model`/`gen_ai.usage.*` 속성 검증 PASS |
| AI-67 | 실패 사례 → 네이티브 테스트·커스텀 린트 패치 코드화("1실수 = 1하네스 패치") | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] 실패 사례를 네이티브 테스트/린트 규칙으로 즉시 코드화하는 템플릿·워크플로 미구현 [공통] | gap | `request-codification-review` 및 `change-review`에 실패→네이티브 테스트/린트 패치 승격 체크리스트·스캐폴딩 연동 | Agent Evaluator | 실패 로그→네이티브 테스트 패치 생성 드라이런 PASS |

### Evidence

- `.agents/hooks.json:1-86`, `.claude/settings.json:102-274`, `.codex/hooks.json`: 3사 훅 전량이 `python3`/`bash` 호출 확인.
- `.agents/config/interaction-policy.json:4`: `"max_questions_per_task": 5` 확인.
- `.agents/config/workspace-runtime-profile.json:6`: `"language": "python3"` 확인.
- `.agents/roles/role-projections.json` 및 3사 `role-projections.json`: 2027.01.01 4계층 모델명 부재 확인.
- `.agents/skills/`: `doc-hygiene-auditor`, `request-codification-review` 부재; `template-feedback/scripts/`는 `template-feedback.py` + `test_template_feedback.py` 사용 확인.
- `.agents/evaluations/`: `README.md` 1건만 존재(Golden/Trajectory/레드티밍 0건).

### Conflicts and Gaps

- **핵심 상충(High)**: 67개 항목 중 **24개 항목(`conflict`)**이 현행 외래 Python/Bash 하네스, `max_questions_per_task: 5`, 빈 `"intake"` 모델 라우팅, `AUD-0001`의 `GEMINI.md`/`.agent/` 오권고와 직접 충돌합니다.
- **핵심 누락(High)**: **43개 항목(`gap`)**이 Phase 2B 공통 표준 동기화 및 Node 26 ESM 네이티브 구현으로 일괄 해소되어야 합니다.

## Actions

### Owners

- **Platform Engineer**: Node 26 ESM 통합 훅(`PreToolUse`/`PostToolUse`/`PreCompact`/`Stop`), 3대 폴더 어댑터, `harness-routing.json`, 루트 `verify-fast.mjs`, OTel `gen_ai.*` 트레이서, 워크트리/예산/오프로딩 구현.
- **Governance Architect**: 3사 네이티브 최신화(`.agents/`, `.claude/`, `.codex/`), `max_questions_per_task` 철폐, `workspace-profile.yaml`, `request-codification-review` 주간 파이프라인.
- **Docs Governance & Agent Evaluator & QA Inspector**: `doc-hygiene-auditor`·Node 26 `template-feedback` 구축, `independent-evaluator`+Anti-Tampering, 16개 고정 회귀 Eval 세트 구축.

### Acceptance Conditions

- [ ] AI Agent #1~#67 전 67개 항목이 Phase 2B 원자적 `tasks.md`에 1:1 매핑되고 구현 완료 시 `conflict` 0건·`gap` 0건 달성
- [ ] 3사 훅·어댑터·스킬·검증기에서 Python/Bash 호출 0건 및 Windows 실구동 테스트 PASS
- [ ] 2027.01.01 4계층 모델 라인업 전 3사 적용 및 구형 모델명 `git grep` 0건
