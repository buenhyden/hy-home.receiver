---
title: "CI/CD · QA & TEST · SDLC · 정책 · 문서화(36개 개별 행) 4중 제로 트러스트 재검사"
version: "0.1.0"
type: "reference/audit"
status: "draft"
owner: "Technical Writer"
updated: "2027-01-02"
layer: "references"
artifact_id: "AUD-0002-m0003"
scope: {"subject": "hy-home.receiver", "layer": "reference"}
---
# CI/CD · QA & TEST · SDLC · 정책 · 문서화(36개 개별 행) 4중 제로 트러스트 재검사

## Scope

### Subject

`hy-home.receiver`(`main` `e5673b3`, 2027-01-02)에 대해 **CI/CD #1~#6**, **QA & TEST #1~#4**, **개발 및 SDLC #1~#5**, **정책 #1~#3**, **문서화 #1~#18** 전체 **36개 개별 항목**을 단 하나의 번호 묶음이나 축약 없이 4중 제로 트러스트 축(`L1 조사 무누락`, `L2 조사 무축약·무충돌`, `L3 구현 무누락`, `L4 구현 무축약·네이티브 언어 일치·실구동`)으로 재검사합니다.

### Read Coverage

| Criterion | In-scope surface |
| --- | --- |
| CI-01 ~ CI-06 & QA-01 ~ QA-04 | `.github/workflows/{project-ci,nightly}.yml`, `.pre-commit-config.yaml`, `.cz.toml`, `.nvmrc`, `frontend/{package.json,vite.config.ts,vitest.build.config.ts,tests/*}`, `src-tauri/tests/**`, `modules/*/tests/**`, `scripts/project/checks.py`, `.agents/config/stack-profile-bindings.json` |
| SDLC-01 ~ SDLC-05 & POL-01 ~ POL-03 | `docs/00.workspace/03.process/**`, `docs/00.workspace/04.quality/**`, `.github/{SECURITY.md,CODEOWNERS,dependabot.yml,dependency-policy.json}`, `.secrets.baseline`, `scripts/lib/dependency_bot_pr.py` |
| DOC-01 ~ DOC-18 | `docs/**`, `docs/00.workspace/**`, `docs/01.requirements/**`, `docs/03.specs/**`, `docs/05.operations/**`, `docs/90.references/**`, `docs/98.archive/**`, `docs/99.templates/**` |

## Findings

| Finding ID | Requirement | Evidence | Classification | Action | Owner | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| CI-01 | CI/CD #1: 네이티브 AI-Native CI/CD 파이프라인 아키텍처 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] PR #48로 `pr-triage` `ubuntu-latest` 이전 완료. 단 `project-ci.yml`이 여전히 Python `scripts/project/checks.py`·`uv`를 실행하고, 0토큰 하네스/문서/비허용 경로/모델명/외래 스크립트 0건 게이트 미포함 [공통+특이] | conflict | `project-ci.yml`을 Node 26 ESM 네이티브 러너(`verify-fast.mjs` + `scripts/ci-runner.mjs`)로 전환하고 `ubuntu-latest` 0토큰 하네스·문서 게이트 잡 추가 | Infra DevOps | `project-ci.yml`에서 Python/uv 의존 제거, `actionlint`/`zizmor` PASS |
| CI-02 | CI/CD #2: QA·TEST·스크립트 통일 거버넌스 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] PR #48로 `frontend/package.json` 8개 표준 스크립트 및 `stack-profile-bindings.json` `scripts-test` 편입 완료. 단 `scripts` 프로필이 여전히 Python(`ruff`/`ty`/`shellcheck`/`unittest`)이며 `scripts/ws.sh` Bash 잔존 [공통+특이] | conflict | `scripts` Python 프로필과 `scripts/ws.sh`를 제거하고 루트 `package.json` + Node 26 ESM 단일 네이티브 러너로 통일 | Platform Engineer | 로컬·훅·CI 전 구간 단일 Node 26+Rust 명령 카탈로그 사용 |
| CI-03 | CI/CD #3: Commit 통일 거버넌스 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] PR #48로 `pr-triage` 엄격 `.cz.toml` 검증 도입(PASS). 단 로컬 `commit-msg` 훅이 Python `commitizen`/`pre-commit`에 의존 [공통] | conflict | `.cz.toml` 규칙을 소비하는 무의존성 Node 26 네이티브 `commit-msg` 훅과 PR 제목 검증기로 통일 | Platform Engineer | 잘못된 커밋·PR 제목 시드 차단(exit 2) 테스트 PASS |
| CI-04 | CI/CD #4: 계층별 실행(Tiered Execution) 및 변경 영향 경로 필터링 | [L1:PASS/L2:PASS/L3:PASS/L4:PARTIAL] PR #48로 `impact_paths` POSIX glob + `--no-renames` + `RUNNER_CONTROL_PATHS` + `.pre-commit-config.yaml` `--installed` 구현 완료(PASS). 단 Python `checks.py` 기반이므로 Node 26 네이티브 러너로 무손실 이관 필요 [특이] | gap | `checks.py`의 검증된 `impact_paths` DAG 로직을 Node 26 ESM 네이티브 러너로 이관 및 단위 테스트 이식 | Platform Engineer | 문서 전용 변경 시 Rust/Frontend 스킵, 제어 파일 변경 시 전체 실행 테스트 PASS |
| CI-05 | CI/CD #5: 다계층 해시 캐싱 및 중복 실행 방지 | [L1:PASS/L2:PASS/L3:PASS/L4:PASS] PR #48로 `push` 이중 시크릿 스캔 제거(`SCAN_ACCEPTED` 유지), `worker.test.mjs`/`worker.build.test.mjs` 분리, SHA 고정 `actions/cache@v6.1.0`(`uv`·안전 Cargo registry/git만 캐시, `src-tauri/target` 미캐시로 비공개 `@buenhyden/design-system` 보호) 완료·호스팅 CI 검증 PASS [특이] | confirmed | Node 26 전환 시 `uv` 캐시 제거 및 안전 Cargo/npm 캐시·중복 차단 규칙 유지 | Infra DevOps | `push` 이중 스캔 0건, 비공개 패키지 캐시 격리 유지 |
| CI-06 | CI/CD #6: CI/CD 속도·비용·보안 고도화 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:PARTIAL] `.nvmrc`(`26`), `pr-triage` `ubuntu-latest`(14s), `concurrency`, SHA 고정 완료(PR #48). 잔여: Python/uv 설치 제거로 `windows-latest` 부트 시간 단축 + PR 0토큰 게이트와 야간 Eval 분리 [공통+특이] | gap | `ubuntu-latest` 0토큰 거버넌스/하네스 잡 신설 및 `windows-latest`에서 Python/uv 단계 제거 | Infra DevOps | PR CI 총 소요시간 추가 단축 및 `zizmor` 0건 유지 |
| QA-01 | QA #1: 외부 조사 기반 테스트 커버리지 전략(위험 가중 + PR Diff 커버리지) | [L1:PASS/L2:PASS/L3:PARTIAL/L4:GAP] PR #48로 `cargo-llvm-cov@0.6.16` + `@vitest/coverage-v8@5.1.2`(98.79% Lines) `nightly.yml` 구축 완료. 단 외부 조사 기반 위험 가중치 매트릭스(신뢰 경계·보안 크레이트 `>=90%`, UI 컴포넌트 `>=70%`) 및 PR Diff 커버리지 계산기 미구현 [공통+특이] | gap | Node 26 ESM LCOV 위험 가중 Diff 커버리지 평가기(`scripts/eval-diff-coverage.mjs`) 추가 및 `0006-quality-standards.md` 반영 | QA Inspector | LCOV 샘플 기반 위험 가중 Diff 커버리지 계산 단위 테스트 PASS |
| QA-02 | QA #2: QA·TEST 중복 실행 방지 | [L1:PASS/L2:PASS/L3:PASS/L4:PARTIAL] PR #48로 `worker.test.mjs` 분리 및 `impact_paths` 적용 완료. Node 26 이관 시 crate별(`cargo test -p`)·Vitest 관련 파일 타깃팅 유지·강화 필요 [특이] | gap | Node 26 러너에 변경 crate별 `cargo test -p` + Vitest 경로 필터 유지 | QA Inspector | 무관 crate 재실행 0건 확인 |
| QA-03 | QA #3: 5대 시점별(`commit`/`push`/`PR`/`Main·릴리스`/`Nightly Cron`) 차등 최적화 | [L1:PASS/L2:PASS/L3:PASS/L4:PARTIAL] PR #48로 `.github/workflows/nightly.yml` 신설 및 5대 시점 역할 분리 완료. 잔여: `nightly.yml`에 주간 `request-codification-review` 및 회귀 Eval·`doc-hygiene-auditor` 연결 [공통+특이] | gap | `nightly.yml`에 Node 26 `doc-hygiene-auditor`·회귀 Eval·주간 요청 전환 점검 추가 | QA Inspector | `nightly.yml` `actionlint`/`zizmor` PASS |
| QA-04 | QA #4: QA·TEST 고도화(저소음·플레이키 격리·임시물 클린업) | [L1:PASS/L2:PASS/L3:PARTIAL/L4:PARTIAL] Vault 골든 벡터·`borders.rs`·오프라인 모의 TLS·`worker.build.test.mjs` 우수. 잔여: `-q`/`--reporter=dot` 저소음 기본화 및 플레이키 격리 정책 명문화 [특이] | gap | 저소음 플래그 기본화 및 `0006-quality-standards.md` 플레이키 격리 규칙 보완 | QA Inspector | 전 테스트 스위트 저소음 실행 PASS 및 임시 파일 0잔존 |
| SDLC-01 | SDLC #1: 브랜치·워크트리 통일 거버넌스 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:PARTIAL] PR #50으로 `.claude/settings.json` `:dev` 10줄 정리 및 고아 워크트리 4개 정리 완료. 잔여: `0006-git-workflow.md` 등 Stage 00 정책 내 `dev` 잔여 문구 정리 및 `github-flow` 단일화 [공통+특이] | conflict | `0006-git-workflow.md`·`git-delivery-guard`를 `github-flow`(`main` 단일 보호)로 정합화 | Governance Architect | 활성 정책/가드 내 미사용 `dev` 보호 충돌 0건 |
| SDLC-02 | SDLC #2: 외부 조사 기반 SDD + 네이티브 TDD + 코드 리뷰 거버넌스 통일 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:GAP] `0010-sdlc.md`·`0011-sdlc-gates.md` 존재하나 `design.md` 단계 및 Rust+TS 네이티브 TDD(RED→GREEN→REFACTOR) 자동 검사 미완 [공통] | gap | `spec`→`design`→`plan`→원자 `tasks` SDD 파이프라인 + 네이티브 TDD 가이드를 Stage 00/99에 반영 | Governance Architect | `spec`/`design`/`plan`/`tasks` 추적성 린터 PASS |
| SDLC-03 | SDLC #3: 문서·코드·테스트 통합 리뷰 거버넌스 통일 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:GAP] `0004-independent-review.md`·`change-review` 스킬 운용 중이나 `independent-evaluator` Anti-Tampering 및 문서 위생 자동 전처리 미결합 [공통] | gap | `independent-evaluator`와 `doc-hygiene-auditor`를 통합 리뷰 게이트에 결합 | QA Inspector | 통합 리뷰 체크리스트 및 Anti-Tampering 테스트 PASS |
| SDLC-04 | SDLC #4: SDLC 구현 지연·병목 제거(2-Track 고자율) | [L1:PASS/L2:PASS/L3:PARTIAL/L4:PARTIAL] PR #48로 `--installed`·`impact_paths`·`worker` 분리 완료. 잔여: Python/uv 제거 + Guarded Autonomous Merge + `Tier 0~2` Fast-track으로 병목 완전 해소 [공통+특이] | gap | Node 26 `verify:fast`(`<=15s`) + `NEW-02` 고자율 워크플로 적용 | Platform Engineer | 경량 변경 로컬 검증 `<=15s` 실측 |
| SDLC-05 | SDLC #5: `docs/` 내 SDLC 구조·체계·가이드 완비 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:PARTIAL] PR #49~#50으로 `SPEC-0001`~`0007` 은퇴, `docs/02.architecture/` 제거, `03.diagrams/` 추가 완료. 잔여: `docs/03.specs/*/design.md` 등록 및 `WS-ADR-0002` `active` 전환, `SPEC-0009` `PRM-0002` 갱신 [공통+특이] | gap | Stage 99 `design.md` 등록·`WS-ADR-0002` 활성화·`SPEC-0009` 갱신 완료 | Docs Governance | `docs/` SDLC 가이드·링크 모순 0건 |
| POL-01 | 정책 #1: Secret 등 보안 통일 거버넌스 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:PARTIAL] PR #46 `R02` 정렬 및 `SCAN_ACCEPTED` 유지 완료. 잔여: `.secrets.baseline` 템플릿 유래 해시 14건 정화, 3사 `.env.*` deny 통일, Node 26 시크릿 스캔 래퍼 이관 [공통+특이] | gap | 3사 시크릿 deny 통일·`.secrets.baseline` 정화·Node 26 시크릿 가드 적용(`SCAN_ACCEPTED` SHA-256 보존) | Security Engineer | 시드 시크릿 탐지 및 `SCAN_ACCEPTED` 허용 테스트 PASS |
| POL-02 | 정책 #2: 버전 업데이트 거버넌스 + 보안 등급 `High` 이상 0일 즉시 예외 | [L1:PASS/L2:PASS/L3:GAP/L4:CONFLICT] `.github/dependency-policy.json`에 `"security_days": 0`만 있고 `severity in {"high","critical"}`(`CVSS >= 7.0`) 필터·`security_automerge: false`가 미반영되어 `low`/`moderate`까지 0일 우회 [공통] | conflict | `.github/dependency-policy.json`, `0007-github-repository-governance.md`, Node 26 의존성 PR 검증기에 `high`/`critical` 전용 0일 예외(`automerge: false`) + `low`/`moderate` 7일/14일 쿨다운 적용 | Security Engineer | `low`/`moderate` 거부 및 `high`/`critical` 0일 허용 단위 테스트 PASS |
| POL-03 | 정책 #3: 파일 생성 시 파일명 규칙 통일 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:GAP] `0002-document-language-and-naming.md` 존재하나 `0002`(최대 999) vs `registry.json`(`0000`~`9999`) 불일치 및 임시 파일명 자동 차단 부재 [공통] | conflict | `0002`와 `registry.json` 번호 범위 통일 및 `verify-fast.mjs`에 lower-kebab-case·임시 파일명 차단 추가 | Platform Engineer | 임시/비규격 파일명 시드 검출 테스트 PASS |
| DOC-01 | 문서화 #1: `docs/99.templates` 통일 거버넌스 | [L1:PASS/L2:PASS/L3:GAP/L4:CONFLICT] `registry.json` 26,477줄(`schema_version: "11.0.0"`)에 Stage 02 프로필·미사용 템플릿 잔존, 파생 모드 검증기 Python 의존 [공통] | conflict | Phase 2B 차세대 `registry.json` 동기화 및 Node 26 문서 계약 검증기 상시 실행 | Docs Governance | Node 26 문서 계약 검증기 CI 0진단 PASS |
| DOC-02 | 문서화 #2: `docs/99.templates` 통일 형식 | [L1:PASS/L2:PASS/L3:GAP/L4:CONFLICT] 8개 템플릿에 85건 혼합 언어 주석 및 중복 표 잔존 [공통] | conflict | 전 템플릿 표준 공통 형식 통일(중복 섹션·혼합 주석 0건) | Docs Governance | 템플릿 형식 린트 0건 |
| DOC-03 | 문서화 #3: 문서 Lifecycle 통일 거버넌스 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] `docs/00.workspace/` 31건에 `status`+`lifecycle` 이중 선언, `0003-document-lifecycle.md` 영문 본문·`Stage 02` 문구 잔존 [공통] | conflict | 단일 표준 라이프사이클(`draft->review->approved->active->deprecated->archived`) 및 `0003` 한글화·`Stage 02` 제거 | Docs Governance | 이중 `lifecycle` 키 및 라이프사이클 위반 0건 |
| DOC-04 | 문서화 #4: 문서 Status 통일 거버넌스 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] `status`+`lifecycle` 이중 선언 및 완료 Task의 `status: completed`+`lifecycle: draft` 혼동 잔존 [공통] | conflict | 단일 `status` 상태 머신 정렬 및 기존 활성 문서 일괄 갱신 | Docs Governance | 상태 머신 검증 0위반 |
| DOC-05 | 문서화 #5: Task 원자적 구동 설정(8대 필수 필드) | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] `task.template.md`에 8대 원자성 필드(`Status`, `Risk Tier`, `Depends On`, `Design Ref`, `Context Inputs`, `Allowed Touch Paths`, `Deterministic Verify Command`, `Done Criteria`) 및 `**/*` 차단 린터 부재 [공통] | gap | 표준 8필드 `task.template.md` 갱신 및 Node 26 원자 Task 린터 구현 | Platform Engineer | 필수 필드 누락·`**/*` 시드 차단(exit 2) 테스트 PASS |
| DOC-06 | 문서화 #6: `docs/00.workspace/` 필수 내용·문서 보완 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:GAP] PR #49~#50으로 `03.diagrams/` 신설·`0001..0006` 제거 완료. 잔여: 영문 Stage 00 정책 한글화 및 신규 `2027.01.3` 정책(고자율·주기적 전환·3대 폴더·네이티브) 반영 [공통+특이] | gap | `docs/00.workspace/` 전 하위 폴더 최신화 및 한글화 | Docs Governance | `docs/00.workspace/` 전 문서 최신 구현·언어 기준 100% 충족 |
| DOC-07 | 문서화 #7: 문서 Archive 통일 거버넌스 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:GAP] `docs/98.archive/README.md` 존재하나 `registry.json`에 폐지된 Stage 02 archive 타깃 및 `layer` 이중 정의 잔존 [공통] | gap | `registry.json` Stage 02 archive 타깃 제거 및 동결 감사 보관 규칙(4필드+시크릿 스캔만) 일원화 | Docs Governance | `98.archive` 계약 모순 0건 |
| DOC-08 | 문서화 #8: 문서 작성 언어 통일(사람=한글, AI Agent=영어) | [L1:PASS/L2:PASS/L3:PARTIAL/L4:CONFLICT] `docs/00.workspace/` 정책 20여 건 영문 유지, `.agents/` 일부 README 한글 잔존 여부 정비 필요 [공통+특이] | conflict | 사람 대상 문서 한글 기본(기술 용어·명령어·ID 영어 허용), AI 소비 표면 순수 영어 일괄 정렬 | Docs Governance | 언어 경계 자동 검사 0위반 |
| DOC-09 | 문서화 #9: 문서 작성 규칙 통일 | [L1:PASS/L2:PASS/L3:GAP/L4:GAP] Markdown 린트 자동 검사 미연동(`oxfmt` `.md` 미지원) [공통] | gap | Node 26 네이티브 Markdown 위생·구조 검사기를 `doc-hygiene-auditor` 및 `verify:fast`에 통합 | Docs Governance | 활성 `.md` 전수 구조·작성 규칙 0위반 |
| DOC-10 | 문서화 #10: 문서 공통 Header(YAML Frontmatter) 및 본문 Header별 필수 항목 통일 | [L1:PASS/L2:PASS/L3:GAP/L4:CONFLICT] `docs/00.workspace/` 헤더 4키 불일치·`type`/`kind`·`status`/`lifecycle` 이중 키 잔존(`REQ-0001:127` 시크릿 pragma 예외 보존 필수) [공통] | conflict | 공통 YAML Header(8키 별칭 정합) 및 본문 섹션별 필수 항목을 `registry.json`과 기존 활성 문서에 일괄 정렬 | Docs Governance | 전 활성 문서 YAML Frontmatter·섹션 검사 0위반 |
| DOC-11 | 문서화 #11: 임시·일회성 파일/스크립트/폴더 거버넌스 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:GAP] 5개 정책 분산 정의, `ws.sh tmp` Windows 불가, 종료 시 `.workspace-tmp/` 폴더 자체 자동 삭제 미구현 [공통] | gap | 단일 정책 통합 + Node 26 종료 훅 자동 삭제 + `verify:fast` 잔존 시 `exit 2` 구현 | Platform Engineer | 임시 파일·폴더 0잔존 자동 검증 PASS |
| DOC-12 | 문서화 #12: 템플릿 기반 파일 생성 시 파일명 규칙 통일 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:GAP] `WS-*` 접두사 등록 불완전 및 `0002` vs `registry.json` 자릿수 불일치 [공통] | gap | `registry.json`과 `0002` 파일명·접두사 규칙 100% 일치 및 자동 검사 연동 | Docs Governance | 파일명·접두사 검사 0위반 |
| DOC-13 | 문서화 #13: 템플릿 사용 문서 참조·링크 규칙 통일 및 기존 문서 수정 | [L1:PASS/L2:PASS/L3:PASS/L4:PARTIAL] PR #49~#50으로 전체 상대 링크 `BROKEN_LINKS=0` 및 README 색인 복구 완료. 단 링크 검사기가 파생 CI/`verify:fast`에 미연동 [공통+특이] | gap | Node 26 상대 링크 + README 직속 색인 검사기를 `verify-fast.mjs` 및 `doc-hygiene-auditor`에 편입 | Docs Governance | `BROKEN_LINKS=0` 및 색인 누락 0건 CI 상시 PASS |
| DOC-14 | 문서화 #14: `docs/00.workspace/` 하위 폴더별 필수 내용 거버넌스 반영·작성 | [L1:PASS/L2:PASS/L3:PASS/L4:PARTIAL] `01.project`, `02.architecture/{01.descriptions,02.decisions,03.diagrams}`, `03.process`, `04.quality`, `05.environment`, `06.maintenance` 완비(PR #49~#50). `00.workspace/README.md` 내 `Stage 02` 잔여 문구 정리 필요 [특이] | gap | `docs/00.workspace/README.md` 등 잔여 `Stage 02` 정리 및 각 하위 폴더 역할 동기화 | Docs Governance | `00.workspace/` 하위 폴더 색인·내용 100% 일치 |
| DOC-15 | 문서화 #15: SDLC(`docs/99.templates`) 템플릿 표준 공통 형식 | [L1:PASS/L2:PASS/L3:GAP/L4:CONFLICT] `DOC-02`와 연동 — `spec`/`plan`/`task` 중복 표 및 `design.md` 템플릿 누락 [공통] | conflict | `spec`/`design`/`plan`/`task` 4대 표준 템플릿을 중복 0건·8필드 원자 Task 포함 형식으로 동기화 | Docs Governance | SDLC 4대 템플릿 스키마 검증 PASS |
| DOC-16 | 문서화 #16: `docs/` 전체 구조 점검(누락·미흡·중복·충돌·불필요 폴더) | [L1:PASS/L2:PASS/L3:PASS/L4:PARTIAL] PR #49~#50으로 `docs/02.architecture/` 제거, `SPEC-0001`~`0007` 은퇴, `03.diagrams/` 추가 완료. 잔여: `docs/99.templates/02.templates/02.architecture/` 제거 및 `SPEC-0009` 갱신 [공통+특이] | gap | Stage 99 `02.architecture/` 템플릿 제거 및 `doc-hygiene-auditor` 전체 `docs/` 검증 | Docs Governance | `docs/` 불필요·중복 폴더 0건 |
| DOC-17 | 문서화 #17: `docs/02.architecture` 완전 폐지 및 `docs/03.specs/*/design.md` 이관 | [L1:PASS/L2:PASS/L3:PARTIAL/L4:PARTIAL] PR #49~#50으로 `PROD-ADR-0002`→`WS-ADR-0001` 승격, 미구현 위키 설계 보존, `docs/02.architecture/**` 삭제 완료. 잔여: Stage 99 `docs/03.specs/*/design.md` 프로필·템플릿 등록, `WS-ADR-0002` `active` 전환, `02.templates/02.architecture/` 제거 [공통+특이] | gap | Phase 2B Stage 99 등록부 갱신으로 `docs/03.specs/*/design.md` 정식 활성화 및 `WS-ADR-0002` `active` 전환 | System Architect | `design.md` 프로필 검증 PASS, `WS-ADR-0002` `active`, `02.architecture` 잔재 0건 |
| DOC-18 | 문서화 #18: 다이어그램 원본 경로 및 문서 내 섹션 위치 통일 | [L1:PASS/L2:PASS/L3:PASS/L4:PASS] PR #49로 `docs/00.workspace/02.architecture/03.diagrams/`(3종 lower-kebab-case `.mmd` + `README.md`) 신설 및 `WS-AD-0007` 표준 섹션 연결 완료 [특이] | confirmed | 현행 `03.diagrams/` 경로·명명 규칙 유지 및 `doc-hygiene-auditor` Mermaid 구문 기본 검증 추가 | System Architect | `.mmd` 구문·링크 0오류 유지 |

### Evidence

- `.github/workflows/project-ci.yml`, `.github/workflows/nightly.yml`: PR #48·PR #50 호스팅 CI 전량 PASS(`run 53159540531`: `PR Review Triage` 14s, `Checks (windows)` 9m5s, `GitGuardian` 2s).
- `.github/dependency-policy.json:5`: `"security_days": 0`만 존재하고 `severity` 필터·`security_automerge: false` 미명시 확인.
- `docs/99.templates/02.templates/02.architecture/`: `decision.template.md`, `description.template.md` 2건 잔존 확인.
- `docs/00.workspace/02.architecture/02.decisions/0002-design-in-the-spec-package.md`: `version: "0.1.1"`, `status: "draft"` 확인.
- `docs/00.workspace/02.architecture/03.diagrams/`: `desktop-receiver-system-context.mmd`, `desktop-receiver-crate-and-capability-structure.mmd`, `desktop-receiver-runtime-flows.mmd` 3건 존재 확인.

### Conflicts and Gaps

- **상충(High)**: `CI-01`~`CI-03`(Python/Bash CI·훅 의존), `POL-02`(보안 등급 미필터 0일 우회), `DOC-01`~`DOC-04`·`DOC-08`·`DOC-10`·`DOC-15`(26,477줄 현행 `schema_version 11.0.0` 레지스트리 내 Stage 02 잔재·이중 상태/헤더·영문 정책 20여 건·템플릿 중복 표)가 Phase 2B 공통 표준 동기화 및 네이티브 전환의 핵심 과제입니다.
- **완료 유지(PASS)**: `CI-05`(이중 시크릿 스캔 제거·안전 캐시·`worker` 분리), `DOC-18`(`03.diagrams/` 3종 다이어그램) 및 `CON-18`(공개 저장소 위생)은 4중 전량 충족 상태를 유지합니다.

## Actions

### Owners

- **Infra DevOps & Platform Engineer**: `CI-01`~`CI-06`, `SDLC-04`, `POL-03`, `DOC-05`, `DOC-11` (Node 26 ESM CI·`commit-msg`·`verify-fast.mjs`·원자 Task 린터 전환).
- **QA Inspector & Security Engineer**: `QA-01`~`QA-04`, `SDLC-03`, `POL-01`, `POL-02` (위험 가중 Diff 커버리지, `High`/`Critical` 0일 보안 예외, `.secrets.baseline` 정화).
- **Docs Governance & System Architect**: `SDLC-01`·`SDLC-02`·`SDLC-05`, `DOC-01`~`DOC-04`·`DOC-06`~`DOC-10`·`DOC-12`~`DOC-17` (Stage 99 차세대 등록부·`design.md` 활성화·`WS-ADR-0002` `active`·Stage 00 한글화·`doc-hygiene-auditor` 전수 실행).

### Acceptance Conditions

- [ ] CI/CD·QA·SDLC·정책·문서화 36개 개별 항목 전량 `L1~L4` `PASS` 달성
- [ ] `project-ci.yml`·`nightly.yml`에서 외래 Python/uv 의존 제거 및 `actionlint`/`zizmor`/`yamllint` PASS
- [ ] `POL-02` `high`/`critical` 전용 0일 보안 예외 단위 테스트 및 `QA-01` 위험 가중 Diff 커버리지 평가기 PASS
- [ ] `docs/03.specs/*/design.md` 등록, `WS-ADR-0002` `active`, `docs/99.templates/02.templates/02.architecture/` 제거 완료
