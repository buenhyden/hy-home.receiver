---
doc_id: "AUD-20270103-DELTA"
title: "직전 Antigravity 작업 대비 신규 · 누락 · 미흡 전수 Delta 감사 보고서 (hy-home.receiver)"
version: "1.0.0"
type: "reference/audit"
status: "active"
language: "ko"
owner: "Technical Writer"
created_at: "2027-01-03"
updated_at: "2027-01-03"
layer: "references"
artifact_id: "AUD-0003"
scope: {"subject": "hy-home.receiver", "layer": "reference"}
---
# 직전 Antigravity 작업 대비 신규 · 누락 · 미흡 전수 Delta 감사 보고서 (`hy-home.receiver`)

## 1. 감사 기준선 및 워크스페이스 토폴로지

- **대상 저장소**: `hy-home.receiver` (Windows 11 로컬 워크스테이션, **SPOKE** 모드, Public GitHub Repository)
- **직전 작업 기준 리비전**: `main` `075bf3f` (PR #53 `chore/remove-foreign-python-bash-scripts` 병합 완료 시점, 2027-01-02)
- **네이티브 스택**: Rust `1.100.1` / Tauri 2 (`src-tauri/`, `modules/{https-client,vault-receiver,wiki}`) + React 19 / TypeScript `~7.1` / Vite 8 / Tailwind CSS 4 / Node 26 ESM (`frontend/`, `scripts/`, `tests/`)
- **절대 보존 제품 자산**: `frontend/` (`@buenhyden/design-system` `console` 스킨), `src-tauri/` IPC·Windows Credential Manager·`MessageBoxW` 보안 경계, `modules/vault-receiver` 골든 벡터 및 `SCAN_ACCEPTED` SHA-256 해시, `modules/wiki` 계약, `DESIGN.md`
- **직전 작업 달성 현황 (기준선 실측)**:
  - `npm run verify:fast` PASS (레거시 `.agent/`/`.gemini/`/`.workspace/`/`docs/02.architecture/` `0`건, 외래 `.py`/`.sh` `0`건, 2027.01.01 4계층 모델 라인업 통과, 62개 프로젝션 동기화)
  - `npm run test:harness` 19/19 PASS, `npm run eval:run` 16/16 PASS
  - `npm run docs:hygiene` errors=0, warnings=5 (`bloated` 3건, `ssot` 2건)

---

## 2. 4단계 Delta 감사 결과 (신규 · 누락 · 미흡 · 상충 전수 대조)

### 2.1 신규 추가 항목 식별 및 설계 격차 (직전 작업 미포함 / 미완결)

| 항목 ID | 요구 영역 | 직전 상태 (`075bf3f`) | Delta 판정 | 공통 vs 특이 | 시정 및 추가 구현 계획 |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **D-01** | **AI Agent 4계층 샌드박스 구축·거버넌스·검증 (`§2.5`, `#7`, `#12`, `#22`)** | `.claude/settings.json`에 `"sandbox": {"enabled": true}`, `.codex/config.toml`에 `sandbox_mode = "workspace-write"` 선언만 존재. 통합 거버넌스 문서, `workspace-profile.yaml` `sandbox:` 섹션, 주문형 `Sandbox-as-a-Tool` 네이티브 러너, `sandbox:check` 셀프 테스트, `PreToolUse` 워크스페이스 루트 외부 쓰기·네트워크 유출 차단 모두 부재 | **신규 / 누락** | 공통 표준 + Windows/Node26 네이티브 특이 구현 | `docs/00.workspace/workspace-runtime-and-sandbox.md` 신설, `workspace-profile.yaml` `2027.01.23` 스키마(`sandbox:`) 확장, `scripts/sandbox-runner.mjs` (`exec` / `--check`, `Secret-Blind` env 화이트리스트 + 경계 셀프 테스트) 구현 및 `npm run sandbox:check` + `verify:fast` 통합 |
| **D-02** | **3대 런타임 폴더 공통 정책·거버넌스·`git-common-dir` 루트 바인딩 (`§2.1~2.3`, `#13`, `#20`)** | 3대 폴더 훅이 존재하나 `path.resolve(__dirname, '../..')`로 현재 체크아웃에 바인딩되어 `.worktrees/<id>` 내부 실행 시 `.workspace-memory`/`.workspace-sessions/locks`가 분산됨. `SessionStart` 죽은 PID 잠금·고아 `.workspace-tmp`·손상 JSON 크래시 복구 부재. 구 Python `.workspace-memory/*.sqlite3` 잔존 | **누락 / 미흡** | 공통 표준 | `scripts/lib/runtime-root.mjs` 신설 (`git rev-parse --git-common-dir`로 최상위 공통 루트 단일 바인딩), `session-runtime.mjs`·`pre-tool-use.mjs`·`post-tool-use.mjs`·`pre-compact.mjs`·`stop-self-heal.mjs`·`worktree-runner.mjs` 전면 적용, `recoverRuntimeOnStart()` 크래시 복구 구현 |
| **D-03** | **루트 영구 폴더 템플릿 기반 `README.md` 표준화 및 AI 라우팅 드리프트 검사 (`§1.3`, `#5`, `§6.3`)** | `docs/99.templates/directory-readme.template.md` 부재. 루트 영구 폴더 중 `.github/`, `frontend/`, `modules/`, `src-tauri/` 4개 폴더에 `README.md` 누락. `verify:fast`에 루트 폴더 `README.md` 및 화이트리스트 감사(`#20`) 부재 | **신규 / 누락** | 공통 템플릿 + 저장소별 루트 README 작성 | `docs/99.templates/directory-readme.template.md` 생성, `.github/README.md`, `frontend/README.md`, `modules/README.md`, `src-tauri/README.md` 작성, `verify:fast`에 루트 폴더 화이트리스트 및 `README.md` 존재·필수 섹션 검증 추가, `doc-hygiene-auditor`가 루트 폴더 `README.md`까지 감사하도록 확장 |
| **D-04** | **`.worktrees/` 콜드 스타트 부트스트랩 · 워처 제외 · 병합 직렬화/트레일러 (`§1.2`, `#11`, `#16`, `#18`)** | `worktree-runner.mjs`에 `cleanup` 및 부트스트랩 없음. `frontend/vite.config.ts`에 `.worktrees`/3대 런타임 폴더 워처 제외(`server.watch.ignored`) 부재. `pre-tool-use.mjs` 자율 병합 시 `merge-queue.lock` 직렬화·최신 `main` 동기화·커밋 트레일러(`Brief-ID`/`Spec-Ref`/`Evaluator-Verdict`) 검증 부재 | **누락 / 미흡** | 공통 표준 + Vite 8 특이 설정 | `worktree-runner.mjs`에 `bootstrap`/`cleanup`/`merge-lock` 추가, `frontend/vite.config.ts` `server.watch.ignored` 및 `test.exclude` 보강, `pre-tool-use.mjs` 자율 `merge` 게이트 강화 |
| **D-05** | **Legacy/Deprecated 문서 · 템플릿 · 구 Python/Bash 참조 · `__pycache__` 정리 (`§4.3`, `§4.5`, `#4`)** | 폐지된 `docs/99.templates/02.templates/02.architecture/{decision,description}.template.md` 잔존. `docs/00.workspace/05.environment/0001-agent-environment.md`, `modules/AGENTS.md`, `.agents/governance/budget-and-context.md`, `docs/90.references/02.audits/README.md`, `docs/00.workspace/02.architecture/03.diagrams/README.md`, `docs/00.workspace/03.process/0004`·`0006`에 삭제된 `.py`/`.sh` 및 `docs/02.architecture/` 현행 참조 잔존. `docs:hygiene` 경고 5건. 로컬 `__pycache__/` 5개 잔존 | **미흡 / 상충** | 공통 정리 + 저장소 문서 갱신 | 폐지 템플릿 2종 삭제, 활성 문서의 구 `.py`/`.sh`/`docs/02.architecture` 참조 전수 최신화, `incident.template.md`·`tombstone.template.md` `status`/`lifecycle` 충돌 해소, `docs/99.templates/README.md` 정리, `__pycache__` 완전 삭제 |

---

### 2.2 22대 심층 반영 항목 (`#1 ~ #22`) 전수 Delta 점검표

| 번호 | 항목명 | 직전 상태 (`075bf3f`) | 판정 | 추가 구현 내용 |
| :---: | :--- | :--- | :---: | :--- |
| **#1** | 메모리 근거 바인딩·부패/모순 GC·원자적 쓰기 | `promoteToSharedMemory`에 `evidence_hashes`·스테일 GC·원자적 rename 부재 | **누락** | `session-runtime.mjs`에 `atomicWriteFileSync`(temp→rename), `evidence_paths` SHA-256 해시 기록, `gcStaleMemory()` 자동 무효화 추가 |
| **#2** | 구문 파싱 기반 위험 명령 분류기 & 원격 브랜치 보호 정합 | 정규식만 존재; `node -e`/`powershell -enc`/`curl \| sh`/인라인 우회 및 외부 쓰기 미차단 | **미흡** | `pre-tool-use.mjs`에 토크나이저/구문 분석형 명령 분류기(`detectShellBypass`) 및 네트워크 유출·인라인 스크립트 우회 차단 추가 |
| **#3** | MCP 서버·스킬 공급망 버전 핀 고정·최소 권한 격리 | `mcp-policy.json`에 `allowlist: []`만 존재; `@latest` 차단 검증 코드 부재 | **미흡** | `mcp-policy.json`에 `forbid_unpinned_latest: true`, `min_env_whitelist` 명시 및 `verify:fast`에 MCP 핀 검증 추가 |
| **#4** | 정적 도달성 기반 Legacy 정리 & 공개 계약(`contracts.json`) 보호 | `.workspace-memory/facts/contracts.json` 부재; 폐지 Stage 02 템플릿 잔존 | **누락** | `.workspace-memory/facts/contracts.json`(Vault 골든 벡터·Wiki-Contract·Tauri IPC·Design System 계약) 생성 및 Stage 02 템플릿 제거 |
| **#5** | 루트 폴더 `README.md` AI 라우팅 인덱스화 & 드리프트 검사 | 4개 루트 폴더 `README.md` 누락; `verify:fast` 검사 없음 | **누락** | 4개 루트 `README.md` 추가 + `verify:fast` `checkRootFolderReadmes()` + `AGENTS.md` 인덱스 연결 |
| **#6** | Provider 업데이트 카나리 회귀 Eval & `De-scaffolding` | 16개 골든 Eval 존재; CLI 호환성 프로브·카나리 승격 정책 미기록 | **미흡** | `workspace-runtime-and-sandbox.md` 및 `eval-harness.mjs`에 카나리 Eval 승격 기준·단일 변수 회귀 검증 보강 |
| **#7** | 테스트 결정론성 · 실패 경로 단언 · 가드레일 셀프 테스트 | 19개 단위 테스트 존재; 샌드박스·구문 우회·오염 격리 양성/음성 테스트 미포함 | **미흡** | `tests/native-sandbox-and-deep-items.test.mjs` 신설 + `golden-tasks.json` 22개 과제로 확장 |
| **#8** | 주기적 요청 전환 `Merge-First` & 토큰 예산 상한 | `codify-requests.mjs`에 유사 스킬 병합·30일 퇴출 구현 완료; 상시 지침 토큰 상한 체크 보강 필요 | **부분 충족** | `verify:fast`에 `AGENTS.md`·`CLAUDE.md` 줄/토큰 예산 상한 검증 유지 및 `codify-requests` 연동 확인 |
| **#9** | 영속 상태·스키마 하위 호환성 & 마이그레이션 Dry-Run | Vault 골든 벡터 SHA-256 고정 구현; `contracts.json` 기반 계약 해시 검증 연동 보강 | **부분 충족** | `contracts.json`에 `SCAN_ACCEPTED`·IPC·Design System 계약 등록 및 `verify:fast` 정합성 확인 |
| **#10** | 서브에이전트·독립 검수 구조화 출력 계약 | `anti-tampering.mjs`가 평문 `VERDICT: PASS|FAIL`만 출력; `VIOLATIONS[]`/`ACTIONABLE_FIXES[]` JSON 계약 부재 | **미흡** | `anti-tampering.mjs`에 `--json` 정형 스키마(`verdict`, `violations[]`, `actionable_fixes[]`) 및 `.agents/roles/independent-evaluator.md` 계약 갱신 |
| **#11** | 툴체인 버전 고정 & `.worktrees` 콜드 스타트 부트스트랩 | `.nvmrc`·`rust-toolchain.toml` 고정 완료; `worktree-runner.mjs` 부트스트랩·정리 부재 | **미흡** | `worktree-runner.mjs`에 `create` 후 자동 부트스트랩 및 `cleanup` 명령 추가 |
| **#12** | `Secret-Blind Execution` 패턴 | `PreToolUse` `.env` 읽기 차단 존재; 하위 프로세스 환경변수 시크릿 제거 러너 부재 | **미흡** | `scripts/sandbox-runner.mjs` `buildSecretBlindEnv()`로 하위 프로세스 환경변수 화이트리스트 강제 |
| **#13** | `.worktrees/<id>` ↔ 최상위 공통 루트 3대 런타임 바인딩 | `git-common-dir` 리졸버 미적용 | **누락** | `scripts/lib/runtime-root.mjs` 구현 및 전 훅·러너 적용 |
| **#14** | 크로스 OS `.gitattributes`(LF) · `longpaths` · 스킬 브리지 무결성 | `.gitattributes` LF 설정 존재; `.claude/skills` 미러 무결성 및 CRLF 드리프트 검증 보강 필요 | **부분 충족** | `verify:fast`에 `.gitattributes` LF 필수 규칙·스킬 브리지 무결성 검증 추가 |
| **#15** | 비신뢰 외부 데이터 간접 프롬프트 인젝션 방어 (`Taint Isolation`) | `mcp-policy.json` 선언만 존재; `PreToolUse` 강제 차단 코드 부재 | **누락** | `pre-tool-use.mjs`에 `UNTRUSTED_TAINT_MODE=1` 쓰기·실행·푸시·하네스 수정 강등 차단 추가 |
| **#16** | 자율 `merge` 직전 최신 기본 브랜치 동기화 · 직렬화 잠금 · 트레일러 | 4조건 게이트만 존재; `merge-queue.lock`·`main` 동기화·트레일러 검증 부재 | **누락** | `pre-tool-use.mjs` 및 `worktree-runner.mjs`에 `merge-queue.lock`·최신 `main` 확인·트레일러 계약 검증 추가 |
| **#17** | 자가 치유 루프 진동 조기 중단 & 보상 해킹 AST/Diff 차단 | 2회 동일 지문 중단 존재; `stop-self-heal.mjs`에 보상 해킹(`inspectDiffForTampering`) 미연동 | **미흡** | `stop-self-heal.mjs`에 `inspectDiffForTampering` 통합하여 린트 억제·테스트 스킵 추가 즉시 차단 |
| **#18** | `.worktrees/` 워처 폭주 방지 & 대용량 에셋 제외 | `frontend/vite.config.ts`에 워처 제외 미설정 | **누락** | `frontend/vite.config.ts`에 `server.watch.ignored` 및 `test.exclude` 추가 |
| **#19** | `Project-Template` 해시 매니페스트 3-Way 비파괴 동기화 | `.agents/config/template-manifest.json`이 PR #53 이전 구 해시·삭제 파일(`.sh`/`.py`/`ops-manager`) 보유 | **상충** | `scripts/template-manifest-sync.mjs` 신설 및 `.agents/config/template-manifest.json` 현행 SHA-256 갱신 |
| **#20** | 루트 비추적 폴더 화이트리스트 감사 & 3대 런타임 크래시 복구 | 둘 다 미구현 | **누락** | `verify:fast` 루트 폴더 화이트리스트 검사 + `session-runtime.mjs` `recoverRuntimeOnStart()` 구현 |
| **#21** | PKM 볼트·정적 블로그 역링크 보존 아카이빙 | `hy-home.receiver`는 PKM/블로그가 아닌 데스크톱 앱(`N/A` 도메인); 문서 아카이빙 시 `supersedes` 링크 규칙만 거버넌스에 반영 | **N/A (도메인)** | 문서 아카이빙 시 `supersedes`·역링크 검증(`checkMarkdownLinks`) 유지 |
| **#22** | 훅 장애 보안 `Fail-Closed` vs 편의 `Fail-Safe` 분리 & 타임아웃 | `harness-routing.json`에 `hook_policy`/`hook_timeout_ms` 부재; `post-tool-use.mjs` 포매팅 오류 시 예외 미포획 | **미흡** | `harness-routing.json` `2027.01.23` 스키마 확장 + `post-tool-use.mjs` `Fail-Safe` try/catch + `Stop` 재검증 연동 |

---

## 3. 공통 통일 체계 (`Project-Template` 허브 전달) vs `hy-home.receiver` 특이 체계 분리

### 3.1 `Project-Template` 허브로 전달할 공통 통일 항목 (`herdr` CLI 패킷 대상)
1. **4계층 AI Agent 샌드박스 표준 및 `workspace-runtime-and-sandbox.md` 정본**: 파일시스템 경계, `Secret-Blind` env 화이트리스트, 주문형 `Sandbox-as-a-Tool` 인터페이스, `sandbox:check` 셀프 테스트 계약.
2. **`.worktrees/<id>` ↔ 최상위 공통 루트(`git rev-parse --git-common-dir`) 3대 런타임 폴더 바인딩 + 크래시 복구(`#13`, `#20`)**: 모든 저장소 훅의 공통 리졸버 패턴.
3. **메모리 근거 해시 바인딩·부패 GC·원자적 쓰기(`#1`) 및 `contracts.json`(`#4`, `#9`) 스키마**.
4. **루트 영구 폴더 `directory-readme.template.md`(`§6.3`) 및 드리프트·화이트리스트 검사(`#5`, `#20`)**.
5. **구문 파싱형 위험 명령 차단(`#2`), `UNTRUSTED_TAINT_MODE` 오염 격리(`#15`), `merge-queue.lock`+트레일러(`#16`), 자가 치유 보상 해킹 차단(`#17`), `Fail-Closed` vs `Fail-Safe` 훅 정책(`#22`), `harness-routing.json`/`workspace-profile.yaml` `2027.01.23` 스키마**.
6. **`doc-hygiene-auditor` 루트 폴더 `README.md` 감사 확장 및 Stage 02(`02.architecture`) 폐지 템플릿 잔재 제거 표준**.

### 3.2 `hy-home.receiver` 저장소 특이 구현 항목 (로컬 완결)
1. **100% Node 26 ESM + Rust 1.100.1 네이티브 구현**: `scripts/sandbox-runner.mjs`, `scripts/lib/runtime-root.mjs`, `scripts/template-manifest-sync.mjs` 등 제로 외래 스크립트 유지.
2. **Windows 11 Tauri 2 데스크톱 앱 특이 경계**: `frontend/vite.config.ts` 워처 제외, `frontend/`·`src-tauri/`·`modules/`·`.github/` 루트 `README.md` 작성, `.workspace-memory/facts/contracts.json`에 `SCAN_ACCEPTED` Vault 골든 벡터·`Wiki-Contract`·Tauri IPC capability·`@buenhyden/design-system` `console` 스킨 계약 등록.
3. **활성 문서 현행화**: `0001-agent-environment.md`, `modules/AGENTS.md`, `.agents/governance/budget-and-context.md`, `03.diagrams/README.md`, `02.audits/README.md` 등의 삭제된 `.py`/`.sh`/`docs/02.architecture` 참조 제거.
