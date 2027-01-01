---
title: "워크스페이스 공통·네이티브 스택 확정 및 불필요 자산 제거 감사"
version: "0.1.0"
type: "reference/audit"
status: "draft"
owner: "Technical Writer"
updated: "2027-01-01"
layer: "references"
artifact_id: "AUD-0001-m0001"
scope: {"subject": "hy-home.receiver", "layer": "reference"}
---
# 워크스페이스 공통·네이티브 스택 확정 및 불필요 자산 제거 감사

## Scope

### Subject

`hy-home.receiver`의 실제 매니페스트 스캔을 통해 사용 언어·프레임워크·런타임·역할·목적을 확정하고, **워크스페이스 공통 1~3번** 항목과 **전 계층 네이티브 언어 일치 원칙** 및 **불필요 자산·외래 런타임 완전 정리(Zero-Bloat Pruning)** 대상을 정밀 감사합니다.

- **감사 리비전**: `main` `693b2d7` (2027-01-01)
- **확정된 실제 스택 및 역할 (매니페스트 실측 정정)**:
  - **역할/목적**: Windows 11 1인 운영자용 **Tauri 2 데스크톱 애플리케이션**. ① HTTPS Gateway 대기열 보고서를 수신해 로컬 Obsidian Vault에 노트로 저장하고 확인·OTLP 신호를 전송(`modules/vault-receiver`)하며, ② 위키 검색·답변·근거·문서 열람 및 PDF/웹 주소 보내기 UI를 제공(`modules/wiki` + `frontend/`). 헤드리스 웹훅 전용 수신기가 아니므로 **UI(`frontend/`, `DESIGN.md`, `@buenhyden/design-system`) 및 Vault 수신 계약 자산은 필수 유지 대상**입니다.
  - **네이티브 언어·프레임워크·런타임**:
    - 백엔드/모듈: **Rust 1.100.1** (`rust-toolchain.toml`, `src-tauri/Cargo.toml` Cargo workspace + `modules/{https-client,vault-receiver,wiki}/Cargo.toml`) + **Tauri 2** (`tauri-cli 2.13.1`, `src-tauri/tauri.conf.json`, WebView2)
    - 프런트엔드: **TypeScript ~7.1 / React 19.3.1 / Vite 8 / Tailwind CSS 4.3.5 / `@buenhyden/design-system` 3.19.1** (`frontend/package.json`, `frontend/tsconfig.json`, `frontend/vite.config.ts`) on **Node 26** (매니페스트·CI 핀 `26`)
    - 네이티브 정적·테스트 툴체인: `cargo fmt`, `cargo clippy`, `cargo test`, `oxlint 1.99`, `oxfmt 0.84`, `tsc`, `vitest 5.1.2`
  - **외래 런타임 현황 (정리·전환 대상)**: `scripts/`·`tests/`·`.claude/hooks/`·`.agents/skills/template-feedback/scripts/`에 템플릿에서 유입된 **Python 3.14(`ruff.toml`, `ty.toml`, `.py` 80+ 파일)** 및 **POSIX Bash(`.sh` 16 파일)**가 잔존하며, 하네스 훅·검증기·스킬 스크립트를 **Node 26 ESM(`.mjs`/`.ts`) + Rust 네이티브 러너**로 전환할 때 Windows 호환성과 단일 런타임 일관성을 동시에 확보할 수 있습니다.

### Read Coverage

| Criterion | In-scope surface |
| --- | --- |
| 네이티브 스택·역할 매니페스트 확정 | `src-tauri/Cargo.toml`, `src-tauri/tauri.conf.json`, `modules/*/Cargo.toml`, `rust-toolchain.toml`, `frontend/package.json`, `frontend/tsconfig.json`, `frontend/vite.config.ts`, `DESIGN.md`, `ruff.toml`, `ty.toml`, `.pre-commit-config.yaml`, `docs/00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md` |
| 공통 #1: `docs/00.workspace/` vs `.agents/` 책임·역할 분리 | `docs/00.workspace/**`, `.agents/**`, `.claude/**`, `.codex/**`, `AGENTS.md`, `CLAUDE.md`, `docs/00.workspace/03.process/0010-sdlc.md` |
| 공통 #2: 문서 중복·상충 전수 점검 및 `.gitattributes`/`.gitignore` | `docs/**`, `.agents/**`, `.claude/README.md`, `.codex/README.md`, `README.md`, `scripts/README.md`, `tests/README.md`, `.gitattributes`, `.gitignore` |
| 공통 #3: `.workspace-tmp`, `.workspace-memory`, `.workspace-sessions` 3대 폴더 재편 | `.gitignore`, `.agents/config/shared-memory-contract.json`, `.agents/config/workspace-runtime-profile.json`, `scripts/ws.sh`, `docs/00.workspace/06.maintenance/0001-workspace-maintenance.md`, 로컬 `.workspace/` 및 `.workspace-memory/` |
| Zero-Bloat 불필요 자산·외래 런타임 전수 식별 | `scripts/project/checks.py`, `scripts/lib/**`, `scripts/setup/**`, `scripts/harness/**`, `.agents/roles/**`, `.agents/skills/**`, `docs/99.templates/**`, `.claude/settings.json`, `docs/02.architecture/**` |

## Findings

| Finding ID | Requirement | Evidence | Classification | Action | Owner | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| F-COM-01 | 네이티브 스택 및 역할 확정 (§0.1~0.2) | `src-tauri/Cargo.toml`, `modules/*/Cargo.toml`, `frontend/package.json` 실측: Rust 1.100.1 + Tauri 2 + React 19/TS 7.1 데스크톱 앱(UI+Vault+Wiki). 반면 하네스/검증 스크립트 90+ 파일이 외래 Python 3.14 + POSIX Bash로 구현되어 Windows에서 6종 런타임 오류 발생 | conflict | 저장소 역할을 `desktop-app (Rust/Tauri 2 + React/TS)`로 고정하고 UI·Vault·Wiki 자산은 유지하며, 하네스 훅·`verify:fast`·스킬 스크립트를 Node 26 ESM(`.mjs`) + Rust 네이티브 러너로 전환하고 외래 Python/Bash 스크립트 제거 | System Architect | 전 훅·`verify:fast`·스킬 스크립트가 Python/Bash 없이 Windows+Linux에서 exit 0 실행 |
| F-COM-02 | 공통 #1: `docs/00.workspace/` vs `.agents/` 책임 분리 | `0001-agent-environment.md`(W)와 `provider-support.md`(A)가 Hook 인벤토리 중복 소유; `0001-standards.md`("AI Agent Standards")가 `docs/00.workspace/01.project/`에 위치; `0001-approval-boundaries.md`에 저장소 고유 위임이 본문 하드코딩; `docs/00.workspace/02.architecture/01.descriptions/`에 템플릿 제어평면 6건(`0001`~`0006`)과 제품 구조 1건(`0007`) 혼재; Antigravity 네이티브 파일(`.agents/hooks.json`, `rules/`, `agents/`)이 공통 `.agents/` 루트에 혼재 | conflict | `docs/00.workspace/`는 사람 대상(한글 기본) 프로젝트 거버넌스·시스템 설명·전역 ADR·다이어그램 SSOT로 한정하고, `.agents/`(+공급자 폴더)는 AI 실행 규칙·역할·스킬·네이티브 훅 SSOT(영어 기본)로 완전 분리. 템플릿 내부 제어평면 문서(`0001`~`0006`) 정리 및 저장소 고유 위임의 설정 분리 | Governance Architect | 책임 중첩 0건, 2개 표면 경계가 루트 `AGENTS.md` 및 폴더 README에 단일 명시 |
| F-COM-03 | 공통 #2: 문서 중복·상충 및 `.gitattributes`/`.gitignore` 점검 | ① `0002` vs `registry.json` 에이전트 README 9건 언어 상충 ② Hook 표 3중 불일치 ③ `docs/00.workspace/` 31건의 `status`+`lifecycle`, `type`+`kind` 이중 선언 ④ `README.md`(초기 골격만 있고 수신 기능 없음 오기·`00.workspace/` 누락), `01.project/README.md`(템플릿 명칭 잔존), `scripts/README.md`(`scripts/project/` 누락), `tests/README.md`(`test_*.py` 5건 누락) ⑤ `.gitattributes`에 `*.rs`, `*.ts`, `*.tsx`, `*.mjs`, `*.css`, `*.html`, `*.lock` 및 바이너리 확장자 누락 ⑥ `.gitignore`에 `/.workspace-tmp/`, `/.workspace-sessions/`, `.env.*`(예외 `!.env.example`) 누락 | conflict | 중복·상충 9건 SSOT 해소, README 4종 색인·내용 최신화, `.gitattributes`에 Rust/TS/Node/바이너리 규칙 보강, `.gitignore`에 3대 폴더 및 `.env.*` 패턴 반영 | Docs Governance | 상대 링크·색인·중복 검사 0건 위반, `git check-attr` LF 일관성 검증 통과 |
| F-COM-04 | 공통 #3: `.workspace-tmp`, `.workspace-memory`, `.workspace-sessions` 3대 폴더 재편 | `shared-memory-contract.json`은 `temporary_root: ".workspace"`, `canonical_root: ".workspace-memory"`를 사용하고 `.workspace-sessions`를 `legacy_paths_migration_only`로 분류함. `.gitignore`는 `/.workspace/`, `/.workspace-memory/`만 제외하고 `/.workspace-tmp/`, `/.workspace-sessions/` 미등록. 작업 종료 시 임시 폴더 자체 삭제 강제 메커니즘 부재 | gap | 레거시 `.workspace/**` 참조를 `.workspace-tmp/`(종료 시 폴더 포함 완전 삭제), `.workspace-memory/`(`facts/`, `shared/`, `handoffs/`, 로컬 `captures/`, `diagnostics/`), `.workspace-sessions/`(대화 로그·상태·`briefs/`·`locks/` 물리 분리) 3대 폴더 계약으로 재편하고 네이티브 훅으로 레거시 `.workspace/` 재생성 및 잔존 `.workspace-tmp/` 차단 | Platform Engineer | 3대 폴더 스키마·`.gitignore`·종료 시 `.workspace-tmp/` 0잔존 검증 통과 |
| F-COM-05 | Zero-Bloat: 불필요 거버넌스·`rule`·`role`·`skill` 및 외래/죽은 코드 전수 식별 | 파생 데스크톱 앱 저장소에 ① 템플릿 부트스트랩/유지보수 전용 `scripts/setup/**`(19파일), 미호출 템플릿 문서 검증기 `scripts/lib/**`(~40모듈), `checks.py` 내 죽은 Gradle/JDK/Plugin 코드(L53–56, L63–72, L336–415, L480–498) ② 미사용 `dev` 브랜치 규칙(7파일) ③ 18개 역할·14개 스킬 중 템플릿 유지보수 전용(`repo-bootstrap`, `skill-package-conformance`, `ops-sop`, `sre-ops`, `ops-manager`, `agent-instruction-surface` 등) 과잉 적재 ④ `docs/00.workspace/02.architecture/01.descriptions/0001~0006` 템플릿 제어평면 문서 6건 ⑤ `docs/99.templates/registry.json`(26,474줄·65개 프로필) 및 61개 템플릿 중 미사용 도메인 템플릿 잔존 | conflict | 상위 템플릿의 선택형 프로파일(`desktop-app` + `rust` + `ts-node`) 합의에 따라 불필요 거버넌스·역할·스킬·죽은 스크립트·외래 Python/Bash 런타임을 단계적 완전 제거하고 필수 자산만 네이티브 구현체로 유지 | Governance Architect | 제거 대상 소비자 0건(`git grep`), 잔존 외래 런타임 스크립트 0건, 네이티브 `verify:fast` 통과 |

### Evidence

- **매니페스트 스캔(`Get-ChildItem`)**: `frontend/package.json`, `frontend/tsconfig.json`, `modules/{https-client,vault-receiver,wiki}/Cargo.toml`, `src-tauri/Cargo.toml`, `src-tauri/tauri.conf.json`, `rust-toolchain.toml`, `ruff.toml`, `ty.toml`, `.pre-commit-config.yaml` 확인.
- **실측 Windows 외래 런타임 장애 증거**:
  1. `python`/`python3`: WindowsApps 스토어 스텁이 선행해 `os error 1920` 발생.
  2. `bash`: PowerShell에서 WSL `C:\WINDOWS\system32\bash.exe`로 해석되며, MSYS2 Git Bash는 샌드박스에서 `NtCreateDirectoryObject 0xC0000022` 실패.
  3. `scripts/lib/store_purpose.py:481,483`: `os.link()` 호출이 Windows 샌드박스에서 `[WinError 5] 액세스가 거부되었습니다` 발생.
  4. `scripts/harness/session-analysis.py:174`: Windows Python 3.14에서 `ZoneInfo("Asia/Seoul")` 호출 시 `ModuleNotFoundError: No module named 'tzdata'`로 크래시.
  5. `scripts/harness/parallel-dispatch.py` 및 `scripts/lib/execution_resources.py`: Linux 전용 `/proc`, `os.getuid()`, `systemd-run` 의존.
  6. `scripts/project/checks.py:53-56, 63-72, 336-415, 480-498`: `desktop-app`에 무관한 `GRADLE_DISTRIBUTION_SHA256`, `WRAPPER_FILES`, `JDK_MINIMUM`, `PLUGIN` 죽은 코드 잔존.

### Conflicts and Gaps

- **핵심 상충(High)**: `docs/00.workspace/`와 `.agents/`의 언어·소유권 경계가 `0002-document-language-and-naming.md`, `registry.json`, `.claude/README.md`, `.codex/README.md` 사이에서 서로 모순됩니다.
- **핵심 상충(High)**: `shared-memory-contract.json` v2.0.0은 `.workspace/` + `.workspace-memory/` 2폴더 구조(세션은 `.workspace-memory/sessions.sqlite3` 통합)를 채택한 반면, 2027.01 목표 표준은 `.workspace-tmp/` + `.workspace-memory/` + `.workspace-sessions/` 물리적 3분리를 요구합니다. 상위 템플릿 허브와의 공통 계약 정합화가 필수입니다.
- **미흡(Medium)**: `.gitattributes`가 Rust/TypeScript/ESM/lock/Tauri 바이너리 확장자를 다루지 않아 Windows/Linux 협업 시 개행 드리프트 위험이 남아 있습니다.

## Actions

### Owners

- **Governance Architect**: `docs/00.workspace/` vs `.agents/` 책임 분리, Zero-Bloat 제거 목록 확정(공통 vs 로컬 오버레이 경계).
- **System Architect & Platform Engineer**: Rust + Node 26 ESM 네이티브 하네스/검증기 전환 설계, `.workspace-tmp`/`.workspace-memory`/`.workspace-sessions` 3대 폴더 계약 전환.
- **Docs Governance**: README 4종·`.gitattributes`·`.gitignore` 정비 및 중복·상충 해소.

### Acceptance Conditions

- [ ] 상위 템플릿 허브로부터 공통 표준 및 저장소 특이 지침 수신 후 `desktop-app (rust + ts-node)` 프로파일 매니페스트 확정
- [ ] `docs/00.workspace/` vs `.agents/` 책임·언어 상충 0건
- [ ] `.workspace-tmp/`, `.workspace-memory/`, `.workspace-sessions/` 3대 폴더 분리 및 종료 시 `.workspace-tmp/` 자동 완전 삭제 검증
- [ ] Zero-Bloat 대상(불필요 거버넌스·역할·스킬·죽은 코드·외래 Python/Bash 스크립트) 제거 후 `git grep` 잔존 소비자 0건 및 네이티브 `verify:fast` 통과
