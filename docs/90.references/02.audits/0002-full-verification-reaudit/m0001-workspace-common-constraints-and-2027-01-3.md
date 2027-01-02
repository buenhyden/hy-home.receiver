---
title: "2027.01.3 5대 불변 제약 · 워크스페이스 공통 #1~#3 · 제약 조건 18개 4중 감사"
version: "0.1.0"
type: "reference/audit"
status: "draft"
owner: "Technical Writer"
updated: "2027-01-02"
layer: "references"
artifact_id: "AUD-0002-m0001"
scope: {"subject": "hy-home.receiver", "layer": "reference"}
---
# 2027.01.3 5대 불변 제약 · 워크스페이스 공통 #1~#3 · 제약 조건 18개 4중 감사

## Scope

### Subject

`hy-home.receiver`(`main` `e5673b3`, 2027-01-02)에 대해 **2027.01.3 후속 추가 5대 불변 제약(`NEW-01`~`NEW-05`)**, **워크스페이스 공통 #1~#3(`COM-01`~`COM-03`)**, **원본 필수 제약 조건 18개(`CON-01`~`CON-18`)** 전체 26개 항목을 4중 제로 트러스트 축(`L1 조사 무누락`, `L2 조사 무축약·무충돌`, `L3 구현 무누락`, `L4 구현 무축약·네이티브 언어 일치·실구동`)으로 개별 대조하고, 외부 표준(OWASP Agentic Top 10 `ASI01`–`ASI10`, NIST AI RMF)에 근거한 **3분류 고자율 권한·보안·삭제 매트릭스**를 명세합니다.

### Read Coverage

| Criterion | In-scope surface |
| --- | --- |
| `NEW-01`~`NEW-05` (2027.01.3 불변 제약) | 저장소 루트·하위 전체 트리, `.agents/**`, `.claude/**`, `.codex/**`, `AGENTS.md`, `CLAUDE.md`, `docs/99.templates/**`, `.github/**`, `scripts/**`, `tests/**`, `frontend/package.json`, `src-tauri/Cargo.toml` |
| `COM-01`~`COM-03` (워크스페이스 공통 #1~#3) | `docs/00.workspace/**`, `.agents/**`, `.gitignore`, `.gitattributes`, `.agents/config/{shared-memory-contract,workspace-runtime-profile}.json`, 로컬 `.workspace-memory/`·`.workspace-sessions/` |
| `CON-01`~`CON-18` (필수 제약 조건 18개) | `AUD-0001/m0001..m0004`, `.agents/skills/**`, `.agents/local/**`, `docs/**`, `frontend/`, `src-tauri/`, `modules/`, `scripts/`, `tests/` |

## Findings

| Finding ID | Requirement | Evidence | Classification | Action | Owner | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| NEW-01 | 3대 설정 디렉토리(`.agents`,`.claude`,`.codex`)·2대 지침 파일(`AGENTS.md`,`CLAUDE.md`) 제한 및 레거시(`.agent`/`.gemini`/`.workspace`/`docs/02.architecture`/`GEMINI.md`/`AGENTS.override.md`/`CLAUDE.local.md`/`CODEX.md`) 철거·`exit 2` 차단 | [L1:GAP/L2:CONFLICT/L3:PARTIAL/L4:GAP] 실측 레거시 파일 0건이나 `AUD-0001/m0002`가 `GEMINI.md`/`.agent/` 생성을 오권고했고, `docs/99.templates/02.templates/02.architecture/`·`.github/CODEOWNERS` L22 잔존 및 `PreToolUse`·`verify:fast` `exit 2` 차단 코드 부재 [공통+특이] | conflict | `AUD-0001` 오권고 철회, Stage 99 `02.architecture/` 템플릿·`CODEOWNERS` 정리, 네이티브 Node 26 `PreToolUse` 및 `verify:fast`에 비허용 경로 감지 시 `exit 2` 반환 코드 구현 | Governance Architect | 비허용 경로 시드 생성 시 `PreToolUse` 및 `verify:fast` 모두 `exit 2` 반환 확인 |
| NEW-02 | 사용자 승인 최소화 고자율(`commit`/`push`/`pr`/`review`/`guarded-merge`) + OWASP/NIST 3분류(`Auto-Allow`/`Require Approval`/`Hard Deny`) 보안·삭제 통제 | [L1:GAP/L2:GAP/L3:PARTIAL/L4:GAP] `.claude/settings.json`에 일부 `allow`/`ask`/`deny`가 있으나 OWASP `ASI01`–`ASI10`·NIST AI RMF 3분류 정책, 4조건 Guarded Autonomous Merge(`verify:fast`+독립검수 `PASS`+원격 CI+충돌 0), 미추적/10개 초과 삭제 `Hold`, 가드레일 자기 변경 차단이 3사 네이티브 훅에 미통합 [공통+특이] | gap | 아래 `Evidence`의 OWASP/NIST 3분류 매트릭스를 `0001-approval-boundaries.md`·`workspace-profile.yaml`·3사 설정·네이티브 `PreToolUse` 가드(`exit 2` + 교정 `stderr`)에 일관 구현 | Security Engineer | 시드 `Hard Deny`(시크릿/`rm -rf`/`--force`/DB파기), `Hold`(미추적/11개 삭제/가드레일 변경), 조건 충족 `gh pr merge` 자동 허용 단위 테스트 PASS |
| NEW-03 | 워크스페이스 사용 언어·프레임워크 100% 네이티브 구현(외래 런타임 스크립트 0건 강제) | [L1:PASS/L2:PASS/L3:GAP/L4:CONFLICT] 앱은 Rust 1.100.1(`.rs` 59)+TS/Node 26(`.ts/.tsx` 35, `.mjs/.js` 3)이나 하네스·검증·셋업·스킬·테스트에 **Python `.py` 142건 + Shell `.sh` 15건 = 157건 외래 스크립트** 잔존(`ruff.toml`, `ty.toml`, `.shellcheckrc`, `.ruff_cache/` 포함) [공통+특이] | conflict | 훅·`verify:fast`·문서/링크/원자Task 린터·3대 필수 스킬 `scripts/`·테스트를 100% Node 26 ESM(`.mjs`) + Rust(`cargo`)로 재작성 후 `.py`/`.sh`/Python 설정 157건 전량 삭제 | Platform Engineer | 저장소 전체 `*.py` = 0건, `*.sh` = 0건, 루트 `npm run verify:fast` 및 `cargo test --locked` exit 0 |
| NEW-04 | 주기적(`daily` 또는 `weekly` 택일) 요청→거버넌스·체계·규칙·스킬 전환 파이프라인 | [L1:GAP/L2:GAP/L3:GAP/L4:GAP] 즉시 승격·주기적 배치 분석기·`request-codification-review` 스킬·30일 미발동 규칙 가지치기·회귀 Eval 게이트 모두 미구현 [공통+특이] | gap | 1인 데스크톱 앱 저장소 활동성에 맞춰 `cadence: "weekly"` 확정(`workspace-profile.yaml` 1줄 변경으로 `daily` 전환 가능), Node 26 ESM 분석기·스킬·주간 Cron 워크플로 구현 | Governance Architect | `request-codification-review` 드라이런(임계치 2, 유사 스킬 병합 우선, 30일 미사용 탐지) 및 주간 워크플로 `actionlint` PASS |
| NEW-05 | `workspace-profile.yaml`(`schema_version: "2027.01.3"`) 및 2027.01.01 4계층 모델 라인업·복원력 세션 간 전달 규약 | [L1:PARTIAL/L2:GAP/L3:GAP/L4:CONFLICT] `workspace-profile.yaml` 미존재; 3사 `role-projections.json`이 빈 `"intake"` 및 구 `model_class` 사용; `.agents/config/harness-routing.json` 부재 [공통+특이] | conflict | 루트 `workspace-profile.yaml`(`2027.01.3`)과 `.agents/config/harness-routing.json`(Antigravity `Carbon`/`Neon`/`Helium`/`Hydrogen`, Claude `Fable 5.2`/`Opus 5.6`/`Sonnet 5.6`/`Haiku 5.5`, Codex `GPT-6.3 Astra`/`6.2 Sol`/`6.1 Terra`/`6 Luna` + 2회 동일 실패 동적 승격) 생성 및 3사 어댑터 재생성 | Platform Engineer | 3사 어댑터 드리프트 0건, 2027.01.01 이전 구형 모델명 `git grep` 0건 |
| COM-01 | 공통 #1: `docs/00.workspace/`와 `.agents/` 책임·역할 명확 분리 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:PARTIAL] PR #50으로 제어평면 설명 `0001`~`0006` 제거·역할 정리 완료. 단 `docs/00.workspace/05.environment/0001-agent-environment.md`와 `.agents/governance/provider-support.md` 간 훅 목록 중복 및 `0001-standards.md` 영어 정책 잔존 [공통+특이] | gap | `docs/00.workspace/`는 사람 대상(한글 기본) 프로젝트 거버넌스·현행 구조·전역 ADR·다이어그램 SSOT로, `.agents/`(+`.claude`/`.codex`)는 AI 실행 하네스 SSOT(영어 기본)로 단일 분리 | Governance Architect | 훅·정책 이중 소유 0건, `AGENTS.md`·폴더 README 경계 일치 |
| COM-02 | 공통 #2: 전 문서 중복·상충 제거 및 크로스 OS Git 위생(`.gitattributes`/`.gitignore`) | [L1:PASS/L2:PASS/L3:PARTIAL/L4:PARTIAL] PR #48~#50으로 `.gitattributes`, `.gitignore`, README 색인, `BROKEN_LINKS=0` 개선. 단 Stage 00 잔여 `Stage 02` 문구(`0003`, `0005`, `0010`, `docs/00.workspace/README.md`, `01.requirements/AGENTS.md`) 및 `status`/`lifecycle` 이중 키 잔존 [공통+특이] | conflict | 잔여 `Stage 02` 참조 정리, `doc-hygiene-auditor` 전수 실행으로 중복·상충·이중 키 해소 | Docs Governance | `doc-hygiene-auditor` 위반 0건, `BROKEN_LINKS=0` |
| COM-03 | 공통 #3: `.workspace-tmp`, `.workspace-memory`, `.workspace-sessions` 3대 폴더 및 종료 시 임시 폴더 완전 삭제 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] `.gitignore`에 3대 폴더 등록 및 `.workspace/` 삭제 완료. 단 `shared-memory-contract.json`이 여전히 `"temporary_root": ".workspace"` 및 `.workspace-sessions`를 레거시로 규정하고, 종료 시 `.workspace-tmp/` 폴더 자체 자동 삭제 훅 미구현 [공통] | conflict | `shared-memory-contract.json` 및 네이티브 Node 26 세션/메모리 어댑터를 3대 폴더 규격으로 갱신하고 종료 훅 + `verify:fast`에 `.workspace-tmp/` 잔존 시 실패(`exit 2`) 강제 | Platform Engineer | 작업 종료 후 `.workspace-tmp/` 및 `.workspace/` 0잔존 자동 검증 PASS |
| CON-01 | 제약 #1: 스킬 내부 `references`, `assets`, `scripts`, `examples` 최대 활용 | [L1:PASS/L2:PARTIAL/L3:GAP/L4:GAP] 9개 잔존 공통 스킬 중 8개가 `references/`/`assets/`/`scripts/` 없는 단일 장문 `SKILL.md`이며 `template-feedback`은 Python 사용 [공통] | gap | `doc-hygiene-auditor`, `template-feedback`, `request-codification-review` 및 대형 공통 스킬을 내부 리소스 디렉터리 구조 + Node 26 `scripts/`로 모듈화 | Docs Governance | 3대 필수 스킬 모두 `scripts/`+`references/`+`assets/`+`examples/` 구비 및 Node 26 실행 PASS |
| CON-02 | 제약 #2: `template-feedback` 저장소 루트 `scripts`, `tests` 사용 절대 금지 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] `template-feedback`이 Python 스크립트이며 `stack-profile-bindings.json`이 루트 Python 테스트 스위트로 실행함 [공통] | conflict | `.agents/skills/template-feedback/` 내부 Node 26 ESM 스크립트·자체 단위 테스트로 전환하고 루트 `scripts/`/`tests/` 참조 `0`건 정적 검증 추가 | Docs Governance | `template-feedback` 내 루트 `scripts/`·`tests/` 참조 0건 및 단독 Node 26 테스트 PASS |
| CON-03 | 제약 #3: `.agents`, `.claude`, `.codex` 외 디렉토리 금지(`.agent` 레거시 삭제) | [L1:GAP/L2:CONFLICT/L3:PARTIAL/L4:GAP] 디스크상 `.agent/`·`.gemini/` 부재이나 `AUD-0001` 오권고 존재 및 자동 차단 가드(`exit 2`) 부재 [공통] | conflict | `NEW-01`과 연동해 3대 디렉토리 제한 가드(`exit 2`) 코드화 및 로컬 `.ruff_cache/` 제거 | Governance Architect | 허용 3대 디렉토리 외 AI 설정 디렉토리 0건 및 차단 테스트 PASS |
| CON-04 | 제약 #4: `AGENTS.md`, `CLAUDE.md` 외 에이전트 설정 마크다운 파일 금지(`GEMINI.md` 등 삭제) | [L1:GAP/L2:CONFLICT/L3:PARTIAL/L4:GAP] 현재 `AGENTS.md`·`CLAUDE.md` 2종만 존재하나 `AUD-0001`에 `GEMINI.md` 신설 오권고 존재 및 차단 가드 부재 [공통] | conflict | `NEW-01`과 연동해 `GEMINI.md`/`AGENTS.override.md`/`CLAUDE.local.md`/`CODEX.md` 차단 가드(`exit 2`) 코드화 | Governance Architect | 비허용 지침 파일 0건 및 시드 생성 차단 테스트 PASS |
| CON-05 | 제약 #5: 공통 표준과 각 AI Agent 특이 내용 명확 구분 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:PARTIAL] `.agents/local/` 분리 완료(PR #49). 단 `.agents/hooks.json`과 `.agents/agents/`의 Antigravity 전용 투영이 공통 스키마와 완전 정합화되지 않음 [공통+특이] | gap | 공통 정본(`.agents/`)과 공급자 투영(`.claude/`, `.codex/`, `.agents/providers/antigravity/`) 및 로컬 특이(`.agents/local/`) 경계를 `workspace-profile.yaml`에 단일 명시 | Governance Architect | 3사 프로젝션 검증기 드리프트 0건 |
| CON-06 | 제약 #6: 모든 코드·훅·`verify:fast`·스킬 스크립트·주기적 전환 도구·테스트 100% 네이티브 언어 구현 | [L1:PASS/L2:PASS/L3:GAP/L4:CONFLICT] `.py` 142건 + `.sh` 15건 잔존 [공통+특이] | conflict | `NEW-03` 전면 전환 실행으로 외래 런타임 0건 달성 | Platform Engineer | `PY_COUNT=0`, `SH_COUNT=0`, 모든 네이티브 검증 exit 0 |
| CON-07 | 제약 #7: 불필요 거버넌스·`rule`·`governance`·`role`·`skill` 완전 제거 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:PARTIAL] PR #50으로 5스킬·2역할·`0001..0006`·`02.architecture/`·Gradle 죽은 코드 제거. 잔여: `scripts/setup/**`(15 `.py`+8 `.sh`), `docs/99.templates/02.templates/02.architecture/`, 미사용 `scripts/lib/` 102 `.py`, `.github/CODEOWNERS` L22 [공통+특이] | gap | Phase 2B에서 템플릿 부트스트랩/외래 스크립트 및 미사용 Stage 02 템플릿·죽은 항목 잔여분 완전 제거 | Governance Architect | 제거 대상 소비자 0건, `pruned_unused_packs_verified: true` |
| CON-08 | 제약 #8: 기존 파일 수정 내용 반영 및 최신화 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:PARTIAL] PR #48~#50으로 핵심 README·`REQ-0001`·`WS-AD-0007`·`WS-ADR-0001` 갱신. 단 Stage 00 영문 정책 22건, `SPEC-0009` `PRM-0002`, `WS-ADR-0002` `active` 전환, 기존 문서 공통 YAML 헤더 정렬 미완 [공통+특이] | gap | `doc-hygiene-auditor` 실행 및 Stage 00 한글화·헤더·링크 전수 최신화 | Docs Governance | 활성 문서 전체 최신 구현·신규 헤더 형식 100% 일치 |
| CON-09 | 제약 #9: 사람 대상 문서 한글 기본(외국어 용어 허용) / AI Agent 대상 문서 영어 기본 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] 도메인 라우터·`REQ-0001` 정렬 완료. 단 `docs/00.workspace/` 정책 문서 20여 건이 영문 본문 유지, `.agents/` 일부 README 한글 잔존 여부 재검증 필요 [공통+특이] | conflict | 사람 대상 `docs/00.workspace/` 정책 한글화 및 AI 소비 표면(`.agents/**`, `.claude/**`, `.codex/**`, `AGENTS.md`, `tasks.md`) 순수 영어 강제 검증기 추가 | Docs Governance | 언어 경계 정적 검사 위반 0건 |
| CON-10 | 제약 #10: 템플릿 내 중복 역할·목적 섹션 금지(영어 제목 허용) | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] `spec.template.md`·`plan.template.md`의 6열 `Check ID` 중복 표 및 Stage 00/02 아키텍처 템플릿 이중화 미해소 [공통] | conflict | Stage 99 차세대 템플릿 동기화 시 중복 섹션 0건 정비 및 정적 검증기 추가 | Docs Governance | 전 템플릿 중복 섹션 0건 검증 PASS |
| CON-11 | 제약 #11: 일상 작업(`commit`/`pr`/`push`/`merge`/`review`) 사용자 승인 최소화 고자율 수행 + 극위험 보안·삭제만 승인/거부 | [L1:GAP/L2:GAP/L3:PARTIAL/L4:GAP] `NEW-02`와 동일 — Guarded Autonomous Merge 및 3분류 보안·삭제 가드 코드 미완 [공통+특이] | gap | `NEW-02` 매트릭스 및 네이티브 `PreToolUse` 가드 구현 | Security Engineer | 일상 작업 무승인 통과 + 극위험 시드 차단/보류 테스트 PASS |
| CON-12 | 제약 #12: 요청사항 주기적(`daily`/`weekly` 택일) 거버넌스·체계·규칙·스킬 전환 실제 동작 | [L1:GAP/L2:GAP/L3:GAP/L4:GAP] `NEW-04`와 동일 — 미구현 [공통+특이] | gap | `NEW-04` `weekly` 전환 분석기·스킬·Cron 구현 | Governance Architect | `request-codification-review` 실실행 PASS |
| CON-13 | 제약 #13: 외부 조사 기반 설계 및 표준화(누락·상충 0건) | [L1:PASS/L2:PARTIAL/L3:PARTIAL/L4:PARTIAL] 본 `AUD-0002`에서 OWASP Agentic Top 10, NIST AI RMF, OTel GenAI, Risk-Weighted PR Diff Coverage 4대 외부 기준선 확보. Stage 99 템플릿(arc42/MADR/Diátaxis) 동기화 시 근거 인용 유지 필요 [공통+특이] | gap | 모든 신규 정책·템플릿·가드 설계에 외부 공식 레퍼런스 출처와 채택 근거 명시 | System Architect | 신규/개정 설계 문서 외부 출처 누락 0건 |
| CON-14 | 제약 #14: 모호한 사항 질문 구체화(`request-brief` 작성, 제한 철폐) | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] `.workspace-sessions/.../briefs/RB-0001.md` 작성 완료. 단 `interaction-policy.json`에 `"max_questions_per_task": 5` 하드 제한 잔존 [공통] | conflict | `max_questions_per_task` 제거 및 무제한 1:N `RB-{seq}.md` 네이티브 훅/스키마 적용 | Governance Architect | `interaction-policy` 제한 제거 및 1:N `RB-{seq}.md` 검증 PASS |
| CON-15 | 제약 #15: 작업 종료 후 임시 파일·일회성 파일 및 임시 폴더 완전 삭제 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:GAP] 수동 정리로 현재 `.workspace/`·`.workspace-tmp/` 0건이나 자동 종료 훅·`verify:fast` 강제 차단 미구현 [공통] | gap | `Stop`/`SessionEnd` 네이티브 훅 자동 삭제 및 `verify:fast` 잔존 임시 파일/폴더 검출 시 `exit 2` 구현 | Platform Engineer | 임시 폴더 잔존 시 `verify:fast` 실패 및 정상 종료 시 0잔존 확인 |
| CON-16 | 제약 #16: AI Agent가 빈틈없이 거버넌스·규칙·체계로 구현 가능하도록 정비 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:GAP] `AGENTS.md`(60줄)에 앱 구조·`verify:fast` 명령·금지 경로 누락, 157건 외래 스크립트로 Windows 훅 실패 [공통+특이] | gap | 루트 `AGENTS.md` ~100줄 정적 목차 개편 + Node 26 네이티브 훅·`verify:fast` 완비 | Docs Governance | 신규 세션이 `AGENTS.md` 단일 진입점으로 전 검증 통과 |
| CON-17 | 제약 #17: 누락 0건 · 상충 0건 · 미흡 0건 달성 | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] 본 `AUD-0002`가 129개 전 항목을 무축약 식별함; Phase 2B 완결 구현 후 전 항목 `PASS` 마감 필요 [공통+특이] | gap | Phase 2B 구현 완료 시 129개 전 항목 `L1~L4` `PASS` 재검증 및 `Neon` 독립 검수 통과 | QA Inspector | 129개 항목 미해소 `gap`/`conflict` 0건 |
| CON-18 | 제약 #18: 외부 스테이징 파일 저장소 미복사 및 공개 저장소 위생 준수 | [L1:PASS/L2:PASS/L3:PASS/L4:PASS] 외부 스테이징 파일 복사 0건, 사설 IP·비공개 호스트·시크릿 유출 0건 (`GitGuardian` + `secret-scan` 전 PR PASS) [특이] | confirmed | 현행 공개 저장소 위생 기준 및 시크릿 스캔(`SCAN_ACCEPTED` 골든 벡터 보존) 지속 유지 | Security Engineer | 전 커밋/PR 시크릿·비공개 정보 스캔 0건 유지 |

### Evidence

- **레거시·외래 스크립트 실측(`main` `e5673b3`)**:
  - 비허용 디렉터리/파일(`.agent`, `.gemini`, `.workspace`, `docs/02.architecture`, `GEMINI.md`, `AGENTS.override.md`, `CLAUDE.local.md`, `CODEX.md`): **`0`건**.
  - 허용 지침 파일: `AGENTS.md` 11건 + `CLAUDE.md` 11건 = **22건(2종 제한 준수)**.
  - 실행 스크립트 분포: `.rs` 59건, `.ts/.tsx` 35건, `.mjs/.js` 3건 vs **외래 `.py` 142건(`scripts/lib` 102, `scripts/harness` 16, `scripts/setup` 15, `scripts/project/checks.py` 1, `tests/` 6, `.agents/skills/template-feedback/scripts/` 2) + 외래 `.sh` 15건**.
  - `frontend` `npm run verify:fast` 실측: **PASS** (`oxlint` 0건 486ms, `oxfmt --check` 43파일 26ms, `tsc --noEmit`, `vitest run` 9/9 파일 151/151 테스트 8.14s).
- **외부 조사(OWASP Agentic Top 10 `ASI01`–`ASI10` · NIST AI RMF) 기반 3분류 고자율 권한·보안·삭제 매트릭스**:
  - **`Auto-Allow` (무승인 자율 실행 — `Tier 0`~`Tier 2`)**: 파일 탐색·생성·수정, 네이티브 `verify:fast`·포매팅·린트·빌드·테스트, `.worktrees/` 워크트리 및 피처 브랜치 운용, `git commit`, 비강제 `git push`, `gh pr create`/`edit`/`review`, **4조건 충족 `gh pr merge`**(① 로컬 `verify:fast` PASS ② 독립 `independent-evaluator`(`Neon`/`Opus 5.6`) `VERDICT: PASS` ③ 원격 CI 필수 체크 전원 PASS ④ 병합 충돌 0건), 작업 종료 시 `.workspace-tmp/{session-id}/` 자동 삭제, 선언된 `Allowed Touch Paths` 내 Git 추적 파일 `git rm`(100% 이력 복구 가능).
  - **`Require Approval` (사용자 명시적 승인 필수 — 훅 `Hold`, `Tier 3`)**: Git 미추적 복구 불가 원본 파일 삭제, 선언 범위 외 파일 삭제 또는 단일 원자 Task 내 10개 초과 비임시 파일 일괄 삭제, 원격 공유 브랜치/릴리스 태그 삭제, 보안 정책·가드레일(`PreToolUse`/`deny`/인증·인가) 자기 수정·우회 시도, 실운영 프로덕션·외부 비가역 변경(실 위키/Gateway 전송·설치·외부 발행).
  - **`Hard Deny` (즉시 거부 — `exit 2` + 교정 `stderr`, 승인 없이도 절대 실행 불가)**: `.env`/`.env.*`(단 `.env.example`/`.env.template` 제외)·`secrets/**`·`*.pem`·`*.key`·`*credentials*`·`~/.ssh/**`·`~/.aws/**`·`~/.config/gh/hosts.yml` 읽기·출력·변조·커밋, 파괴적 재귀 삭제(`rm -rf /`, `rm -rf .`, `rm -rf *`, `Remove-Item -Recurse` 워크스페이스 외 경로, `.git/**` 삭제), 히스토리 파괴(`git push --force`, 보호 브랜치 `main` 직접 푸시·`--admin` 병합·`git reset --hard`), DB `DROP`/`TRUNCATE`, 비허용 디렉터리·파일(`.agent/`, `.gemini/`, `.workspace/`, `docs/02.architecture/`, `GEMINI.md`, `AGENTS.override.md`, `CLAUDE.local.md`, `CODEX.md`) 생성.

### Conflicts and Gaps

- **상충 1 (`AUD-0001` 오권고 vs `NEW-01`)**: `AUD-0001/m0002` `F-AI-09`·`F-AI-12`의 `GEMINI.md`/`.agent/` 생성 권고를 본 재검사에서 공식 폐기합니다.
- **상충 2 (157건 외래 스크립트 vs `NEW-03`)**: Windows 데스크톱 앱 저장소에서 Python/Bash 하네스는 런타임 장애와 중복 툴체인 비용의 근원이며, Phase 2B에서 100% Node 26 ESM + Rust로 일괄 교체해야 합니다.
- **상충 3 (`shared-memory-contract.json` & `interaction-policy.json` vs `COM-03` & `CON-14`)**: `temporary_root: ".workspace"` 및 `max_questions_per_task: 5`가 신규 표준과 직접 충돌합니다.

## Actions

### Owners

- **Governance Architect**: `NEW-01`·`NEW-04`·`COM-01`·`CON-03`~`CON-05`·`CON-07`·`CON-12`·`CON-14` 총괄 및 상위 템플릿 공통 표준 동기화.
- **Platform Engineer**: `NEW-03`·`NEW-05`·`COM-03`·`CON-06`·`CON-15` (157건 외래 스크립트 → Node 26 ESM + Rust 전면 전환, `workspace-profile.yaml`, `harness-routing.json`, 3대 폴더 훅).
- **Security Engineer**: `NEW-02`·`CON-11`·`CON-18` (OWASP/NIST 3분류 가드, Guarded Autonomous Merge 검증기, 시크릿 차단).
- **Docs Governance & QA Inspector**: `COM-02`·`CON-01`·`CON-02`·`CON-08`~`CON-10`·`CON-16`·`CON-17` (3대 필수 스킬 모듈화, Stage 00 한글화, 129항목 마감 검증).

### Acceptance Conditions

- [ ] `workspace-profile.yaml`(`2027.01.3`) 생성 및 3대 디렉토리·2대 파일 `exit 2` 가드 검증 PASS
- [ ] 외래 스크립트 `*.py` = 0건, `*.sh` = 0건 달성 및 루트 `npm run verify:fast` + `cargo test --locked` exit 0
- [ ] OWASP/NIST 3분류 권한 매트릭스 및 Guarded Autonomous Merge 단위 테스트 PASS
- [ ] 주기적(`weekly`) `request-codification-review` 및 `.workspace-tmp/` 자동 삭제 훅 실구동 PASS
