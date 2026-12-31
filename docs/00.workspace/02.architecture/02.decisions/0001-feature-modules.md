---
title: "기능마다 나눈 Cargo crate"
version: "0.2.0"
type: "governance/workspace-decision"
status: "in-review"
owner: "System Architect"
updated: "2026-12-31"
artifact_id: "WS-ADR-0001"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "in-review"
kind: "ws-architecture-decision"
created: "2026-12-31"
---
# 기능마다 나눈 Cargo crate

## Context

### Problem and Drivers

앱의 기능은 따로 켜고 끌 수 있어야 하고, 창이 없어도 시험할 수 있어야 합니다. CI의 설정은 `src-tauri/Cargo.lock`과 `src-tauri/target/`을 이름으로 적어 둡니다.

### Decision Scope

앱과 모듈의 Rust 코드에 적용합니다. 화면은 `frontend/`에 있습니다.

## Options

### Considered Options

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| `src-tauri/src/` 안의 폴더 | 설정이 가장 적습니다 | 기능끼리, 또는 기능이 Tauri를 불러와도 막는 것이 없습니다 | 거절: 경계가 습관에만 기댑니다 |
| 저장소의 맨 위에 둔 Cargo workspace | 흔한 배치입니다 | 잠금 파일과 빌드 폴더가 옮겨져 CI와 스택 설정의 경로를 모두 고쳐야 합니다 | 거절: 얻는 것 없이 비용만 듭니다 |
| `src-tauri/`의 workspace와 `modules/`의 crate | 선언하지 않은 의존은 컴파일되지 않고, 지금의 경로가 그대로입니다 | 모듈마다 workspace를 적어야 하고, 검사가 모든 crate에 닿아야 합니다 | 선택 |

### Trade-offs

workspace 폴더 밖에 crate를 두는 일은 덜 흔해서, 각 `Cargo.toml`에 `workspace` 항목이 있습니다.

## Decision

### Chosen Option

`src-tauri/Cargo.toml`이 workspace의 뿌리이고, 기능마다 `modules/<이름>`에 crate가 하나씩 있습니다. 기능 모듈은 Tauri와 다른 기능 모듈에 의존하지 않습니다. 모두 기본 구성원이라 린트와 시험 명령이 함께 닿습니다. 린트 규칙은 workspace에 한 번만 적습니다.

예외는 하나입니다. 기능이 아닌 `modules/https-client`는 기능 모듈이 의존할 수 있습니다. `modules/`에 있는 각 crate의 `tests/borders.rs`가 이 경계를 지킵니다.

### Authority and Effect

저장소 소유자가 2026-12-30에 모듈로 나누라고 요청하고 이 배치를 받아들였습니다. PR 4가 그 승인을 인용합니다. 지금의 코드가 이 결정을 따릅니다.

## Consequences

### Impacts

모듈은 토큰, 경로, 시각을 인자로 받습니다. 그래서 시험에 자격 증명 저장소도 실제 Vault도 필요하지 않습니다. 새 crate는 workspace의 `members`와 `default-members`에 적어야 검사가 닿습니다. `.agents/config/stack-profile-bindings.json`에도 그 경로를 적습니다.

### Follow-up

모듈 하나를 따로 배포해야 하면 배치를 다시 봅니다.
