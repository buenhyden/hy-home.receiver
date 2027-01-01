---
title: "워크스페이스 거버넌스 및 AI Agent 하네스 전수 감사 (2027.01)"
version: "0.1.0"
type: "reference/audit-pack"
status: "draft"
owner: "Technical Writer"
updated: "2027-01-01"
layer: "references"
artifact_id: "AUD-0001"
scope: {"subject": "hy-home.receiver", "layer": "reference"}
---
# 워크스페이스 거버넌스 및 AI Agent 하네스 전수 감사 (2027.01)

## Overview

### Question and Sources

이 감사 패키지는 `hy-home.receiver` 저장소의 실제 사용 언어·프레임워크·역할·목적을 매니페스트 전수 스캔으로 확정한 뒤, 7개 영역(워크스페이스 공통 1~3, AI Agent 1~67 및 누적 확장, CI/CD 1~6, QA & TEST 1~4, 개발 및 SDLC 1~5, 정책 1~3 및 임시 폴더 삭제, 문서화 1~18)과 14개 핵심 제약 조건을 단 하나의 축약·누락 없이 대조 점검한 증거 묶음입니다.

- **감사 기준 리비전**: `main` `693b2d7` (PR #45 `SPEC-0008` 및 PR #46 `SPEC-0009` 초안·시크릿 노출 이력 재작성 정렬 병합 완료 시점, 2027-01-01 기준)
- **수집 방법**: 저장소 전체 매니페스트(`Cargo.toml`, `package.json`, `tsconfig.json`, `tauri.conf.json`, `rust-toolchain.toml`, `ruff.toml`, `ty.toml`, `.pre-commit-config.yaml`), `.agents/`, `.claude/`, `.codex/`, `.github/`, `docs/`, `scripts/`, `tests/`, `frontend/`, `src-tauri/`, `modules/` 파일 직접 읽기 및 정적 검증기(`document_validation.py`), `git`, 테스트 러너 실측 관찰

## Scope

- **감사 대상**: `hy-home.receiver` 저장소 전 표면(애플리케이션 Rust/Tauri 2 + React/TypeScript 코드 및 테스트, 에이전트 거버넌스·역할·스킬·훅·설정, CI/CD 워크플로, 문서 체계 Stage 00~99, 로컬 런타임 저장소 및 워크트리 상태)
- **핵심 전제 확정**: 매니페스트 실측 결과 `hy-home.receiver`는 헤드리스 웹훅 수신기가 아니라 **Windows 11용 Tauri 2 데스크톱 앱(Rust 1.100.1 + React 19 / TypeScript ~7.1 / Vite 8 / Tailwind CSS 4 / `@buenhyden/design-system` 3.19.1)**이며, 로컬 Obsidian Vault 보고서 수신(`modules/vault-receiver`)과 데스크톱 위키 검색·열람·자료 보내기(`modules/wiki`)를 함께 수행합니다.
- **제외 및 한계**: 외부 원격 호스트 설정, 실제 위키/Gateway 엔드포인트, 실 토큰, 미실행 외부 벤더 서버 동작은 본 정적·로컬 감사의 관찰 범위에 포함되지 않으며 별도 확인 항목으로 분리 기록합니다.

## Findings

### Facts and Interpretation

관찰 사실(실측 명령·파일 라인 근거)과 설계·정리 권고를 구분해 4개 세부 감사 문서에 전 항목 1:1로 수록했습니다.

1. **네이티브 스택 vs 외래 런타임 괴리**: 애플리케이션 본체는 100% **Rust 1.100.1 + TypeScript/Node 26 ESM**이나, 템플릿에서 유입된 하네스·훅·검증기·테스트 약 80여 파일이 **외래 Python 3.14 + POSIX Bash**로 작성되어 Windows 환경에서 `python3` Store 스텁(`os error 1920`), `bash`→WSL 충돌, `os.link` 샌드박스 거부(`WinError 5`), `tzdata` 누락(`Asia/Seoul`), Linux 전용 `/proc`/`systemd-run` 의존 등 치명적 런타임 장애를 일으킵니다.
2. **핵심 구조 결함**: ① 3사 `role-projections.json`이 모두 `model_selection: "intake"`(빈 모델 매핑)이며 2027.01.01 최신 모델 라인업 미반영 ② `checks.py`가 `impact_paths`를 전혀 소비하지 않고 `.pre-commit-config.yaml`이 `--installed`를 누락해 매 커밋/푸시마다 `npm ci`+`cargo fetch`+이중 시크릿 스캔 실행 ③ `worker.test.mjs`의 Vitest 내부 `vite.build()`, 무캐시 120분 Windows CI, 커버리지 전략 및 Nightly Cron 부재 ④ 파생 모드에서 ~40개 문서 검증기 및 프로젝션 드리프트 검사 미실행 ⑤ `docs/02.architecture/` 미폐지, `.workspace-tmp`/`.workspace-memory`/`.workspace-sessions` 3분리 미적용, `doc-hygiene-auditor` 스킬 미구축, `template-feedback`의 Python 외래 런타임 의존, 과잉 템플릿 자산(`registry.json` 26,474줄, Gradle/Java/plugin 죽은 코드, `dev` 브랜치 잔존 등) 미정리.

#### Documents

| Path | Purpose |
| --- | --- |
| [m0001-workspace-common-and-native-stack.md](./m0001-workspace-common-and-native-stack.md) | 실제 스택·역할 확정, 워크스페이스 공통 1~3번 전수 감사 및 불필요 자산·외래 런타임 제거(Zero-Bloat) 목록 |
| [m0002-ai-agent-harness.md](./m0002-ai-agent-harness.md) | AI Agent 1~67번 및 2027.01.01 최신 모델 라인업·3대 공급자·3대 필수 스킬·원자 Task 8대 필드·훅·Eval 전 항목 1:1 감사 |
| [m0003-cicd-and-qa-test.md](./m0003-cicd-and-qa-test.md) | CI/CD 1~6번(+7대 고도화) 및 QA & TEST 1~4번(+5대 시점별 차등 최적화) 전 항목 1:1 감사 |
| [m0004-sdlc-policy-docs-and-constraints.md](./m0004-sdlc-policy-docs-and-constraints.md) | 개발·SDLC 1~5번, 정책 1~3번(+임시 폴더 삭제), 문서화 1~18번(`02.architecture` 폐지 확정 포함) 및 필수 제약 조건 전 항목 1:1 감사 |

## Verification

### Limitations

- 본 감사는 `main` `693b2d7` 기준 로컬 읽기·실행 관찰에 근거합니다. 원격 GitHub 저장소 설정(Rulesets, Branch Protection, Private Vulnerability Reporting 활성화 여부)은 GitHub API 권한 조회 없이 추정하지 않고 미관측으로 표기합니다.
- PR #46(`docs/document-standards`)은 `693b2d7`에 이미 병합되어 `.github/SECURITY.md` 및 `docs/00.workspace/04.quality/0002-data-handling.md`의 시크릿 노출 이력 재작성 모순은 해소된 상태입니다.

### Consumers

- 상위 템플릿과의 공통 표준·저장소 특이 구현·불필요 자산 정리 범위 합의 및 후속 원자적 구현 계획(`Implementation Plan` / `tasks.md`) 수립의 직접 근거로 사용됩니다.

## Related Documents

| Relation | Target | Purpose |
| --- | --- | --- |
| cites | [Audits Index](../README.md) | Stage 90 Audit 패키지 색인 |
| cites | [Desktop Receiver Architecture](../../../00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md) | 현재 구현된 데스크톱 앱 구조 정본 |
| cites | [Feature Modules ADR](../../../00.workspace/02.architecture/02.decisions/0001-feature-modules.md) | Rust Cargo workspace 및 기능 모듈 경계 결정 |
| cites | [Document Registry](../../../99.templates/registry.json) | Stage 99 문서 프로필 및 식별자 계약 |
