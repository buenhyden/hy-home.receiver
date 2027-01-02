---
doc_id: "DIR-README-SRC-TAURI"
title: "src-tauri 디렉토리 역할 및 목적"
doc_type: "directory-readme"
status: "active"
version: "1.0.0"
language: "ko"
owner: "hy-home.receiver"
created_at: "2027-01-03"
updated_at: "2027-01-03"
supersedes: []
related_specs: []
related_adrs: ["WS-ADR-0001"]
---
# `src-tauri/`

## 1. Purpose & Responsibility (역할 및 목적)

`hy-home.receiver`의 Cargo 워크스페이스 루트이자 Tauri 2 Windows 11 데스크톱 호스트입니다. 시스템 트레이·창 수명주기, 좁은 IPC 명령 경계, Windows Credential Manager 토큰 저장, 네이티브 `MessageBoxW` 확인 다이얼로그를 소유합니다.

## 2. Scope & SSOT Boundaries (포함 대상 및 배제 경계)

- **포함 대상 (In Scope)**:
  - `Cargo.toml` / `Cargo.lock` (워크스페이스 `members` 및 `default-members` 관리)
  - `capabilities/default.json` (명시적으로 허용된 IPC 명령 화이트리스트)
  - `src/commands/`, `src/domain/`, `src/{lib,tray,window}.rs` (IPC 핸들러, 스케줄·오케스트레이션, Windows Credential Store, `MessageBoxW`)
- **배제 경계 (Out of Scope)**:
  - 프론트엔드 React 화면·스타일은 `frontend/`가, 헤드리스 도메인 크레이트는 `modules/`가 소유합니다.
  - 웹뷰로 토큰을 반환하거나 웹뷰로부터 임의 API URL/PDF 파일 경로를 수용하지 않습니다.
  - `src-tauri/target/`은 공개 CI에서 캐시하거나 업로드하지 않습니다.

## 3. Key Entry Points & Structure (핵심 진입점 및 하위 구성)

| Path | Responsibility |
| :--- | :--- |
| [AGENTS.md](./AGENTS.md) | Tauri 2 데스크톱 코어 영역 AI 에이전트 라우터 (`EXTENDS /AGENTS.md`) |
| `Cargo.toml` | Rust 1.100.1 Cargo 워크스페이스 정의 (`src-tauri` + `modules/*`) |
| `capabilities/default.json` | Tauri 2 최소 권한 IPC capability 매니페스트 |
| `src/` | Tauri 앱 진입점, 트레이/창 제어, IPC 명령 및 도메인 오케스트레이션 |

## 4. Verification & Governance Links (검증 명령 및 관련 거버넌스 문서)

- **로컬 검증 명령** (`src-tauri/` 내부): `cargo fmt --check`, `cargo clippy --locked --all-targets -- -D warnings`, `cargo test --locked -q`
- **관련 거버넌스**: [src-tauri/AGENTS.md](./AGENTS.md), [WS-AD-0007](../docs/00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md), [Tauri IPC Rule](../.agents/local/rules/tauri-capability-and-ipc.md)
