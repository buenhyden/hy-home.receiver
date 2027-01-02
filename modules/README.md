---
doc_id: "DIR-README-MODULES"
title: "modules 디렉토리 역할 및 목적"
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
# `modules/`

## 1. Purpose & Responsibility (역할 및 목적)

Tauri 런타임이나 환경변수에 의존하지 않는 순수 헤드리스(Headless) Rust 1.100.1 기능 크레이트 모음입니다. 도메인 로직·HTTPS 보안 클라이언트·Vault 골든 벡터 계약·Wiki HTTP 계약을 오프라인 테스트 가능한 경계로 분리합니다.

## 2. Scope & SSOT Boundaries (포함 대상 및 배제 경계)

- **포함 대상 (In Scope)**:
  - `https-client/`: 토큰 전달 HTTPS 전용 클라이언트, URL/토큰/경로 검증기 (리다이렉트 금지, 환경 프록시 금지, CA 검증, 응답 크기 상한)
  - `vault-receiver/`: 보고서 수신 큐·노트 포매팅·락/상태·시그널 및 불변 골든 테스트 벡터(`tests/data/*.vectors.json`)
  - `wiki/`: 위키 HTTP API 클라이언트, `Wiki-Contract` 검증, 파일·링크 검증
- **배제 경계 (Out of Scope)**:
  - 기능 크레이트 간 상호 의존 및 Tauri 의존 금지 (`https-client`만 유일한 내부 의존성, 각 크레이트의 `tests/borders.rs`로 강제).
  - 데스크톱 트레이·창·IPC·Windows Credential Manager는 `src-tauri/`가 소유합니다.
  - `modules/vault-receiver/tests/data/{item-id-v1,note-output-v1}.vectors.json`은 `SCAN_ACCEPTED` SHA-256 계약으로 보호되며 계약 개정 승인 없이 변경 불가합니다.

## 3. Key Entry Points & Structure (핵심 진입점 및 하위 구성)

| Path | Responsibility |
| :--- | :--- |
| [AGENTS.md](./AGENTS.md) | 순수 Rust 크레이트 영역 AI 에이전트 라우터 (`EXTENDS /AGENTS.md`) |
| `https-client/` | 공유 HTTPS 클라이언트 및 보안 입력 검증 크레이트 |
| `vault-receiver/` | Vault 보고서 수신·배치 엔진 및 불변 골든 벡터 테스트 |
| `wiki/` | 위키 검색·열람·전송 HTTP 클라이언트 크레이트 |

## 4. Verification & Governance Links (검증 명령 및 관련 거버넌스 문서)

- **로컬 검증 명령** (`src-tauri/` 워크스페이스 루트): `cargo fmt --check`, `cargo clippy --locked --all-targets -- -D warnings`, `cargo test --locked -q`
- **관련 거버넌스**: [modules/AGENTS.md](./AGENTS.md), [WS-ADR-0001](../docs/00.workspace/02.architecture/02.decisions/0001-feature-modules.md), [Vault Golden Vectors Rule](../.agents/local/rules/vault-golden-vectors.md)
