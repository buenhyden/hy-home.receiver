---
title: "CI/CD 및 QA & TEST 심층 최적화·고도화 전수 감사"
version: "0.1.0"
type: "reference/audit"
status: "draft"
owner: "Technical Writer"
updated: "2027-01-01"
layer: "references"
artifact_id: "AUD-0001-m0003"
scope: {"subject": "hy-home.receiver", "layer": "reference"}
---
# CI/CD 및 QA & TEST 심층 최적화·고도화 전수 감사

## Scope

### Subject

`hy-home.receiver`의 로컬 훅, 스크립트 러너, GitHub Actions 워크플로, 프런트엔드/백엔드 테스트 스위트를 **CI/CD 1~6번(+7대 고도화)** 및 **QA & TEST 1~4번(+5대 시점별 차등 최적화)** 전 항목과 1:1 대조 감사합니다.

- **감사 리비전**: `main` `693b2d7` (2027-01-01)

### Read Coverage

| Criterion | In-scope surface |
| --- | --- |
| CI/CD #1~#6 (AI-Native 파이프라인·QA/스크립트/Commit 거버넌스·계층 실행·중복 방지·고도화) | `.github/workflows/project-ci.yml`, `.github/dependabot.yml`, `.github/dependency-policy.json`, `.pre-commit-config.yaml`, `.cz.toml`, `.agents/config/stack-profile-bindings.json`, `scripts/project/checks.py`, `scripts/ws.sh` |
| QA & TEST #1~#4 (커버리지 전략·중복 방지·5대 시점별 최적화·고도화) | `frontend/package.json`, `frontend/vite.config.ts`, `frontend/tests/worker.test.mjs`, `frontend/tests/*.test.*`, `src-tauri/tests/**`, `modules/*/tests/**`, `tests/*.py`, `docs/00.workspace/04.quality/0006-quality-standards.md`, `docs/00.workspace/04.quality/0007-validation-lifecycle.md`, `docs/00.workspace/03.process/0001-ci-cd-workflow.md` |

## Findings

| Finding ID | Requirement | Evidence | Classification | Action | Owner | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| F-CI-01 | CI/CD #1: 네이티브 스택 맞춤 AI-Native CI/CD 파이프라인 아키텍처 | `.github/workflows/project-ci.yml`은 SHA 고정·Dependabot 검증이 우수하나 ① 문서 정합성·`tasks.md` 원자성·`harness-manifest.json` 드리프트·2027.01.01 최신 모델명·외래 런타임 무잔존·프로젝션 체크 0건 ② 순수 메타데이터 검사인 `pr-triage`까지 비싼 `windows-latest`에서 실행 ③ `workflow_dispatch`가 PR과 Merge 잡을 동시 실행 | gap | `pr-triage` 및 0토큰 정적 거버넌스·하네스 게이트를 `ubuntu-latest`로 이전, `windows-latest`는 Rust/Tauri/React 네이티브 빌드·테스트에 집중, `workflow_dispatch` 입력 분리 | Infra DevOps | `actionlint`·`zizmor`·`yamllint` 통과 및 PR 0토큰 하네스 게이트 CI 실실행 PASS |
| F-CI-02 | CI/CD #2: 통일된 QA·TEST·스크립트 거버넌스 | `project-ci.yml:105-110`이 `unittest`를 `stack-profile-bindings.json` 밖에서 직접 호출(`0006` R21 위반). `frontend/package.json`에 `"scripts"`(`verify:fast`, `test:unit`, `test:build`, `test:coverage`, `lint`, `format`, `typecheck`, `build`)가 완전히 비어 있음. `scripts/ws.sh`가 Bash 전용이며 Windows PowerShell에서 WSL 충돌 | conflict | `frontend/package.json` 표준 스크립트 + 루트 네이티브 러너(`verify:fast`, `test:unit`, `test:contract`, `build`)로 단일 카탈로그 통일 및 `scripts/ws.sh` 외래 Bash 의존 제거 | Platform Engineer | 로컬·훅·CI 전 구간이 단일 네이티브 러너 명령만 호출하고 중복 정의 0건 |
| F-CI-03 | CI/CD #3: Commit 통일 거버넌스 | `.cz.toml`(13종 타입·유니코드) + `commit-msg` 훅 + `.gitmessage` 완비. 단 ① CI `pr-triage`에 PR 제목 Conventional Commit 검증 부재 ② 로컬 `commit-msg` 훅이 `python3` Store 스텁에 의존 ③ 스펙/태스크 추적 메타 연결 규칙 미강제 | gap | CI `pr-triage`에 `.cz.toml` 기반 PR 제목 검증 추가, 로컬 `commit-msg` 훅을 Node 26 네이티브로 전환 | Platform Engineer | 잘못된 PR 제목/커밋 메시지 시드 테스트 차단 확인 |
| F-CI-04 | CI/CD #4: 계층별 실행(Tiered Execution) 및 변경 영향 그래프(Affected DAG) 필터링 | **치명 버그 2건**: ① `scripts/project/checks.py`가 `stack-profile-bindings.json`의 `impact_paths`를 전혀 읽지 않아 문서 파일만 수정해도 Rust+Frontend 전체 린트·테스트를 실행 ② `.pre-commit-config.yaml`에 `--installed` 누락으로 매 커밋/푸시마다 `npm ci` + `cargo fetch --locked` 강제 실행. `0007-validation-lifecycle.md`(push 전체 테스트 금지)와 `0001-ci-cd-workflow.md` R46(push 전체 테스트 강제) 직접 상충 | conflict | 네이티브 러너에 `impact_paths` glob(`**`) + `docs-only`/`harness-only`/`frontend`/`rust` Affected DAG 분기 구현, `.pre-commit-config.yaml`에 `--installed` 복구(로컬 훅 install 금지), `0007` vs `0001` R46 정합화 | Platform Engineer | 문서만 변경 시 Rust/Frontend 테스트 0회 실행, 로컬 커밋 `<=5s` 실측 |
| F-CI-05 | CI/CD #5: 다계층 해시 캐싱 및 중복 실행 원천 차단 | ① `checks.py:78` `SECRET_SCAN_STAGES`에 `"push"`가 포함되어 `push` 1회에 전체 트리 `secret_scan()` + 커밋별 `pushed_secret_scan()`(L511–512) 이중 실행 ② `project-ci.yml`에 Cargo(`~/.cargo/registry`, `src-tauri/target`), `uv`, 안전 npm 캐시 전무(`package-manager-cache: false`로 매 PR 7~9분 소요) ③ `frontend/tests/worker.test.mjs`가 Vitest 실행 중 매번 `vite.build({ write: false })`(60초 타임아웃) 호출 | conflict | `push` 단계에서 전체 트리 `secret_scan()` 제거(`pushed_secret_scan()` 단일화, `SCAN_ACCEPTED` 골든 벡터 SHA-256 면제 유지), `worker.test.mjs` 단위/빌드 테스트 분리, `project-ci.yml`에 SHA 고정 `actions/cache` Cargo/`target`/안전 캐시 적용(비공개 패키지 토큰 격리 유지) | Infra DevOps | `push` 이중 스캔 0건, 단위 Vitest `vite.build()` 호출 0건, PR CI 캐시 히트 시간 단축 실측 |
| F-CI-06 | CI/CD #6: CI/CD 속도·비용·보안 고도화 | `concurrency` `cancel-in-progress` 및 SHA 고정은 양호하나 `.python-version`/`.nvmrc` 버전 핀 파일 누락, 120분 단일 직렬 `windows-latest` 잡, `pr-triage` `windows-latest` 낭비, 0토큰 PR 게이트와 야간 LLM Eval 분리 부재 | gap | `.nvmrc`(`26`) 추가, `ubuntu-latest` 고속 정적/하네스 잡과 `windows-latest` Rust/Frontend 병렬 분할, PR 0토큰 게이트 vs Nightly LLM/보안/커버리지 배치 분리 | Infra DevOps | `pr-triage` `ubuntu-latest` 이전 완료, CI 총 소요시간 및 비용 절감 확인 |
| F-QA-01 | QA #1: 네이티브 테스트 프레임워크 기반 테스트 커버리지 전략 조사·반영 | `0006` §2가 opt-in XML/LCOV 무결성 규칙만 정의하고 실제 저장소에 `cargo-llvm-cov` 및 `@vitest/coverage-v8`, 위험 가중 기준치, PR Diff 커버리지 측정이 전무(`0001` R22 미적용 사유 요약도 누락) | gap | 외부 참고 자료 기반으로 `modules/{https-client,vault-receiver,wiki}` + `src-tauri/src/domain/`(`cargo-llvm-cov --lcov`) 및 `frontend/src/`(`@vitest/coverage-v8` LCOV) 핵심 도메인 위험 가중 + PR Diff 커버리지 전략 도입(`SCAN_ACCEPTED` 골든 벡터 테스트 유지) | QA Inspector | PR/Nightly에서 유효 LCOV(`LF`/`LH` > 0) 생성 및 기준치 검증 통과 |
| F-QA-02 | QA #2: QA·TEST 중복 실행 방지 | `post-edit` → `commit` → `push`(`ws.sh test`) → `pr` → `merge` 전 구간에서 동일 린트·포맷·테스트·시크릿 스캔 2~6회 반복 실행. 스위트 태그(`fast/unit/contract` vs `build/integration/e2e`) 미분리 | conflict | 역의존성 기반 변경 영향 테스트 선택(crate 단위 `cargo test -p` + Vitest `--changed` 또는 경로 매칭)과 스위트 분리(`worker.test.mjs` vs `worker.build.test.mjs`)로 중복 제거 | QA Inspector | `unit` 스위트에 빌드/느린 테스트 0건, 변경 무관 crate 재실행 0건 |
| F-QA-03 | QA #3: 5대 시점별(commit / push / PR / Main 병합·릴리스 / Nightly Cron) 차등 최적화 | ① 로컬 `commit`: `impact_paths` 미사용 및 `--installed` 누락으로 과부하 ② 로컬 `push`: 이중 시크릿 스캔·전체 테스트 강제 및 정책 상충 ③ 원격 PR: 경로 필터·캐시·커버리지·하네스 게이트·제목 검증 부재 ④ Main 병합: `merge-build`가 `--debug` 빌드만 수행하고 병합 빌드 산출물 스모크(`worker.build.test.mjs`) 미실행 ⑤ **Nightly Cron: 완전 부재** | gap | 5대 시점별 비상호중복 매트릭스 정립 + `.github/workflows/nightly.yml`(매일 UTC 스케줄 + `workflow_dispatch`: `cargo-llvm-cov`, Vitest `--coverage`, `detect-secrets`, `cargo audit`/`npm audit`, 문서 위생 및 회귀 Eval 스캔) 신설 | QA Inspector | 5대 시점 각각 고유 검증 역할 배정, `nightly.yml` `actionlint`/`zizmor` 통과 및 수동 실행 검증 |
| F-QA-04 | QA #4: 도메인 특화 QA·결정론적 픽스처·플레이키 격리·저소음 클린업 | Rust 골든 벡터(`item-id-v1`, `note-output-v1`), 신뢰 경계(`borders.rs`), 오프라인 모의 HTTP/TLS 서버, 시드 메타 테스트(`test_secret_scan.py`)는 매우 우수. 갭: ① `worker.test.mjs` 분리 ② 저소음 출력 플래그(`-q`, `--reporter=dot`) 미기본화 ③ 플레이키 격리 정책·JUnit 요약 미비 ④ WebView2 E2E 자동화 미비(현재 개발 빌드 수동 검증) ⑤ 실패 임시 아티팩트 자동 클린업 미연결 | gap | 저소음 출력 기본화, `worker.build.test.mjs` 분리, `cargo-nextest`/플레이키 격리 가이드 및 실패 임시물 자동 삭제 정리, 도메인 특화 검증(Vault 골든 벡터·TLS/경로 경계·`SENT_UNKNOWN`·WCAG 2.2 AA) 유지·강화 | QA Inspector | `modules/*/tests/`, `src-tauri/tests/`, `frontend/tests/` 전량 저소음 실행 PASS 및 임시 파일 0잔존 |

### Evidence

- **원격 PR CI 소요시간 실측**: GitHub Actions PR #45 `Checks (windows)` run `52987290395` **7분 19초**, run `52989116667` **8분 24초**, PR #46 run `53124596759` **8분 33초** (문서 전용 커밋임에도 전체 설치·컴파일·테스트 실행).
- **코드 근거**:
  - `scripts/project/checks.py:78`: `SECRET_SCAN_STAGES = ("commit", "push", "pr", "merge")` + L511–512 `if args.stage == "push": pushed_secret_scan()`.
  - `.pre-commit-config.yaml:16,32`: `--installed` 플래그 부재.
  - `frontend/tests/worker.test.mjs:9-13`: Vitest `test()` 내부 `await build({ write: false })` 호출.
  - `.github/workflows/project-ci.yml:30`: `pr-triage` `runs-on: windows-latest`; line 81: `package-manager-cache: false`; `nightly.yml` 파일 부재.

### Conflicts and Gaps

- **상충 (`0007-validation-lifecycle.md` vs `0001-ci-cd-workflow.md` R46)**: `0007`은 로컬 `push`의 전체 테스트 실행을 금지하지만 `0001` R46과 `.pre-commit-config.yaml`은 `push`에서 전체 테스트를 강제합니다. 변경 영향 고속 단위·계약 테스트로 단일 정합화해야 합니다.
- **보안 경계 제약**: 비공개 `@buenhyden/design-system` 3.19.1 패키지 때문에 `project-ci.yml`에서 `NODE_AUTH_TOKEN`은 설치 단계에만 제한 주입되어야 하며, npm 캐시 추가 시 토큰·인증 파일이 캐시 아티팩트에 절대 저장되지 않도록 격리해야 합니다.

## Actions

### Owners

- **Platform Engineer**: `impact_paths` Affected DAG 필터링, `--installed` 복구, `push` 이중 시크릿 스캔 제거(`SCAN_ACCEPTED` 유지), `frontend/package.json` 표준 스크립트 및 네이티브 `verify:fast` 구축.
- **Infra DevOps**: `project-ci.yml` `pr-triage` `ubuntu-latest` 이전, 안전 Cargo/`target`/npm 캐싱, `.nvmrc`, `.github/workflows/nightly.yml` 신설.
- **QA Inspector**: `worker.test.mjs` 단위/빌드 분리, `cargo-llvm-cov` + `@vitest/coverage-v8` 커버리지 기준 및 5대 시점별 QA 매트릭스 정립.

### Acceptance Conditions

- [ ] 문서 전용 커밋 시 로컬 `pre-commit` `<=5s`, `pre-push` `<=15s` 및 원격 CI 불필요 빌드 스킵 실측 확인
- [ ] `push` 단계 이중 시크릿 스캔 0건, `SCAN_ACCEPTED` 골든 벡터 SHA-256 검증 테스트 PASS
- [ ] `worker.test.mjs`에서 `vite.build()` 호출 제거 및 `merge`/build 단계에서 `worker.build.test.mjs` 실행 확인
- [ ] `cargo-llvm-cov` + `@vitest/coverage-v8` LCOV 생성 및 `.github/workflows/nightly.yml` 정적 검증(`actionlint`, `zizmor`, `yamllint`) PASS
