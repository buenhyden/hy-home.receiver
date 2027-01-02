---
title: "워크스페이스 거버넌스·AI Agent 하네스 4중 전수 재검사 (2027.01.3)"
version: "0.1.0"
type: "reference/audit-pack"
status: "draft"
owner: "Technical Writer"
updated: "2027-01-02"
layer: "references"
artifact_id: "AUD-0002"
scope: {"subject": "hy-home.receiver", "layer": "reference"}
---
# 워크스페이스 거버넌스·AI Agent 하네스 4중 전수 재검사 (2027.01.3)

## Overview

### Question and Sources

이 감사 패키지는 1차 전수 감사([AUD-0001](../0001-workspace-harness-audit/README.md), `main` `693b2d7`) 및 저장소 특이·정리 병합(PR #45~#50, `main` `e5673b3`) 이후, **최초 원본 124개 전 항목**과 **후속 확정된 `2027.01.3` 5대 핵심 불변 제약**을 제로 트러스트(Zero-Trust) 기준의 4개 검증 축(`L1 조사 무누락`, `L2 조사 무축약·무충돌`, `L3 구현 무누락`, `L4 구현 무축약·네이티브 언어 일치·실구동`)으로 단 하나의 번호 묶음이나 축약 없이 **129개 개별 행**으로 전수 재검사한 증거 묶음입니다.

- **감사 기준 리비전**: `main` `e5673b3` (PR #45~#50 병합 완료 시점, 2027-01-02)
- **수집 방법**: `git rev-parse`/`status`/`branch -a`/`worktree list`/`log -n 10 --stat`, 레거시 디렉터리·파일 전수 스캔(`.agent/`, `.gemini/`, `.workspace/`, `docs/02.architecture/`, `GEMINI.md`, `AGENTS.override.md`, `CLAUDE.local.md`, `CODEX.md`), 확장자별 실행 스크립트 실측(`.py` 142건, `.sh` 15건, `.rs` 59건, `.ts/.tsx` 35건, `.mjs/.js` 3건), `.agents/`·`.claude/`·`.codex/`·`docs/`·`.github/` 직접 읽기 및 외부 보안·관측·커버리지 표준 조사
- **외부 공식 기준선 조사 출처**:
  1. **OWASP Top 10 for Agentic Applications (`ASI01`–`ASI10`, 2026) & OWASP LLM Top 10**: 최소 권한·최소 자율성(Least-Agency), 도구 파라미터 스키마 검증, 코드 실행 샌드박싱, 고영향 작업 HITL 승인, 메모리·컨텍스트 오염(`ASI06`) 차단 및 감사 궤적 기록
  2. **NIST AI RMF (`Govern` · `Map` · `Measure` · `Manage`) + GitOps Policy-as-Code**: 선언형 에이전트 레지스트리, 사전 병합 정책 검증, 위험 계층별 조건부 자율 병합(Guarded Autonomous Merge) 및 가드레일 자기 변경(Guardrail Self-Modification) 명시적 잠금
  3. **OpenTelemetry GenAI Semantic Conventions (`gen_ai.*`)**: `invoke_agent`/`plan`/`chat`/`execute_tool` 스팬 트리, 토큰·비용 속성, 궤적(Trajectory) 검증 및 운영 실패 트레이스의 골든 데이터셋 편입 플라이휠
  4. **Risk-Weighted PR Diff Coverage & Tiered CI (`cargo-llvm-cov` + Vitest V8)**: 고위험 도메인(신뢰 경계·보안·상태 머신) 고가중치 diff 커버리지와 빠른 피드백(Tier 1) / 심층 전수 커버리지(Tier 2 Nightly) 계층 분리

## Scope

- **감사 대상**: `hy-home.receiver` 저장소 전 표면(애플리케이션 Rust 1.100.1 / Tauri 2 + React 19 / TypeScript ~7.1 / Vite 8 / Node 26 ESM 코드·테스트, `.agents/`·`.claude/`·`.codex/`, `AGENTS.md`·`CLAUDE.md`, `scripts/`·`tests/`·`.github/`, `docs/00.workspace/`~`docs/99.templates/`, 로컬 `.workspace-memory/`·`.workspace-sessions/`)
- **핵심 제품 자산 불변 전제**: `hy-home.receiver`는 Windows 11 1인 운영자용 Tauri 2 데스크톱 앱(`desktop-app`)이며, `frontend/` UI(`@buenhyden/design-system` 3.19.1 `console` 테마), `modules/vault-receiver` 골든 벡터 계약, `modules/wiki` 검색·열람·보내기 계약, `SCAN_ACCEPTED` SHA-256 허용 목록은 100% 보존 대상입니다.
- **제외 및 한계**: 외부 원격 호스트의 비공개 런타임, 실 위키/Gateway 엔드포인트, 실 자격 증명은 본 공개 저장소 감사에서 제외하며, GitHub Branch Protection/Ruleset 세부 설정은 로컬 정적 감사 범위 밖의 미관측 항목으로 표기합니다.

## Findings

### Facts and Interpretation

1차 감사(`AUD-0001`) 및 PR #45~#50 이후 `main` `e5673b3`을 4중 제로 트러스트 기준으로 대조한 결과, **5가지 중대 적발 사항**이 확인되었습니다.

1. **`AUD-0001` 자체 축약 및 신규 제약 상충 적발 (`L2` 결함 정정)**:
   - `AUD-0001/m0002`가 AI Agent #1~#67을 15개 묶음(`F-AI-01`~`F-AI-15`)으로 압축했고 `AUD-0001/m0004`가 제약 18개를 5개 묶음으로 압축했습니다.
   - `AUD-0001/m0002`의 `F-AI-09`·`F-AI-12`에 `GEMINI.md` 래퍼 신설 및 `.agent/rules/`·`.agent/workflows/` 정비가 권고되어 있으나, 이는 확정된 **3대 디렉토리(`.agents`, `.claude`, `.codex`) · 2대 지침 파일(`AGENTS.md`, `CLAUDE.md`) 불변 제약**과 직접 상충하므로 본 `AUD-0002`에서 공식 철회·교정합니다.
2. **레거시 경로는 `0`건이나 강제 차단 코드(`exit 2`) 및 Stage 99 잔재 미정리 (`L3`/`L4` 결함)**:
   - 현재 작업 트리에 `.agent/`, `.gemini/`, `.workspace/`, `docs/02.architecture/`, `GEMINI.md`, `AGENTS.override.md`, `CLAUDE.local.md`, `CODEX.md`는 **`0`건**입니다.
   - 단, `docs/99.templates/02.templates/02.architecture/`와 `registry.json`(`schema_version: "11.0.0"`, 26,477줄)의 잔존 Stage 02 프로필, `.github/CODEOWNERS` L22–23의 `docs/02.architecture/**`가 남아 있고, `PreToolUse` 훅 및 루트 `verify:fast`에 비허용 폴더·파일 재생성 시 즉시 `exit 2`로 차단하는 네이티브 가드가 아직 없습니다.
3. **외래 런타임 스크립트 157건 잔존 (`L4` 최우선 전환 대상)**:
   - 제품 코드는 100% Rust(`.rs` 59건) + TypeScript/Node 26(`.ts/.tsx` 35건, `.mjs/.js` 3건)이나, 하네스·검증기·셋업·스킬·테스트에 **Python `.py` 142건**(`scripts/lib` 102, `scripts/harness` 16, `scripts/setup` 15, `scripts/project/checks.py` 1, `tests/` 6, `.agents/skills/template-feedback/scripts/` 2)과 **POSIX Shell `.sh` 15건**이 그대로 남아 있습니다.
   - `.agents/hooks.json`, `.claude/settings.json`, `.codex/hooks.json`, `.agents/config/workspace-runtime-profile.json` 모두 `python3`/`bash`를 호출하므로 공통 표준 동기화 단계에서 **100% Node 26 ESM(`.mjs`) + Rust(`cargo`) 네이티브 러너**로 전면 교체하고 외래 157건을 `0`건으로 제거해야 합니다.
4. **신규 `2027.01.3` 핵심 하네스·스킬·모델·정책 미구현 (`L3` 결함)**:
   - `workspace-profile.yaml`(`schema_version: "2027.01.3"`), `.agents/config/harness-routing.json`(2027.01.01 4계층 모델 라인업 + 2회 동일 실패 루프 지문 동적 승격), `independent-evaluator`(`Neon`) 역할·Anti-Tampering 게이트, `doc-hygiene-auditor` 스킬, Node 26 격리 `template-feedback` 스킬, 주기적(`weekly`) `request-codification-review` 스킬·배치, OWASP/NIST 기반 고자율 `PreToolUse`/`PostToolUse`/Bounded `Stop`/`PreCompact` 훅(Guarded Autonomous Merge 포함), `.workspace-tmp/` 온디맨드 자동 삭제 훅, 무제한 1:N `RB-*.md` 계약(`interaction-policy.json`의 `max_questions_per_task: 5` 제거), 원자적 8필드 `tasks.md` 린터, Continuous Evals 15~30개 골든 과제 + OTel `gen_ai.*` 트레이서, `POL-02` High/Critical 전용 0일 보안 예외가 미구현 상태입니다.
5. **129개 개별 항목 4중 판정 집계 (`main` `e5673b3`)**:
   - `confirmed`(4중 전량 충족): **3건** (`CON-18` 공개 저장소 위생·외부 스테이징 미복사, `CI-05` 이중 시크릿 스캔 제거·안전 캐시·`worker` 분리, `DOC-18` `03.diagrams/` 3종 다이어그램)
   - `gap`(미구현 또는 1차 조사 누락): **77건** (공통 표준 동기화 및 네이티브 Node 26 ESM 전환 대상)
   - `conflict`(현행 설정·문서·외래 런타임과 직접 상충): **49건** (157건 외래 `.py`/`.sh` 스크립트, `max_questions_per_task: 5`, `temporary_root: ".workspace"`, `language: "python3"`, `AUD-0001`의 `GEMINI.md`/`.agent/` 오권고, 빈 `"intake"` 모델 라우팅, `dependency_bot_pr` 등급 미필터, 20여 개 영어 Stage 00 문서, 이중 `status`/`lifecycle` 등)

#### Documents

| Path | Purpose |
| --- | --- |
| [m0001-workspace-common-constraints-and-2027-01-3.md](./m0001-workspace-common-constraints-and-2027-01-3.md) | 2027.01.3 5대 신규 불변 제약, 워크스페이스 공통 #1~#3, 필수 제약 조건 18개 1:1 4중 감사 및 OWASP/NIST 3분류 고자율 권한 매트릭스 |
| [m0002-ai-agent-1-to-67-four-layer.md](./m0002-ai-agent-1-to-67-four-layer.md) | AI Agent #1~#67 전 항목(67개 개별 행, 무축약·무묶음) 4중 제로 트러스트 감사 및 공통 vs 저장소 특이 경계 판정 |
| [m0003-cicd-qa-sdlc-policy-docs-four-layer.md](./m0003-cicd-qa-sdlc-policy-docs-four-layer.md) | CI/CD #1~#6, QA & TEST #1~#4, 개발·SDLC #1~#5, 정책 #1~#3, 문서화 #1~#18(36개 개별 행, 무축약) 4중 제로 트러스트 감사 |

## Verification

### Limitations

- 본 재검사는 `main` `e5673b3` 로컬 정적 스캔·명령 실측(`npm run verify:fast` 151/151 PASS, `load_registry` 0건, `BROKEN_LINKS=0`, `.py`=142/`.sh`=15 실측)과 외부 표준 문헌 조사에 근거합니다.
- 상위 템플릿의 공통 표준 최종 패킷이 도착하기 전이므로 공통 스키마 파일(Stage 99 차세대 등록부, 공통 훅·스킬 정본)은 본 `AUD-0002`에서 추측 구현하지 않고 공통 vs 저장소 특이 경계로 명확히 분류하여 동기화 입력으로 제공합니다.

### Consumers

- 상위 템플릿 허브와의 공통 표준·저장소 특이 보완 항목 대조 및 후속 원자적 구현 계획(`Implementation Plan` / 8필드 `tasks.md`)과 Node 26 ESM + Rust 네이티브 전면 전환의 직접 입력 근거로 사용됩니다.

## Related Documents

| Relation | Target | Purpose |
| --- | --- | --- |
| cites | [Audits Index](../README.md) | Stage 90 Audit 패키지 색인 |
| cites | [AUD-0001](../0001-workspace-harness-audit/README.md) | 1차 전수 감사 기준선(`693b2d7`) 및 본 재검사에서 정정된 항목 원천 |
| cites | [Desktop Receiver Architecture](../../../00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md) | 현재 구현된 데스크톱 앱 구조 정본 |
| cites | [Document Registry](../../../99.templates/registry.json) | Stage 99 문서 프로필 및 식별자 계약 |
