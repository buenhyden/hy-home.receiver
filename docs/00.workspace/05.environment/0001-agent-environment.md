---
title: "Agent Environment"
version: "2.0.0"
type: "governance/rule"
status: "active"
language: "ko"
owner: "Infra DevOps"
updated: "2027-01-03"
artifact_id: "WS-ENV-0001"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
created: "2026-12-01"
---
# Agent Environment (에이전트 실행 환경 및 훅 인벤토리)

## Purpose

`hy-home.receiver`에서 AI 에이전트(Antigravity · Claude Code · OpenAI Codex)와 로컬 검증이 동작하는 실행 경계, `.worktrees/` 병렬 자원 상한, 4계층 샌드박스, 3사 공통 네이티브 훅 인벤토리를 단일 정본으로 정의합니다.

## Scope

100% 네이티브 Node 26 ESM(`.mjs`) + Rust 1.100.1 실행 서페이스(`scripts/hooks/*.mjs`, `scripts/sandbox-runner.mjs`, `scripts/worktree-runner.mjs`, `scripts/verify-fast.mjs`, `scripts/install-git-hooks.mjs`)에 적용됩니다. 외래 런타임 스크립트(`.py`, `.sh`)는 전면 금지됩니다.

### Exclusions

도구 사전 준비는 [Environment Readiness](0002-environment-readiness.md), 검사 시점은 [Validation Lifecycle](../04.quality/0007-validation-lifecycle.md), 원격 GitHub Actions 격리는 [CI/CD Workflow](../03.process/0001-ci-cd-workflow.md), 3대 런타임 폴더 및 4계층 샌드박스 세부 규칙은 [3대 런타임 폴더 및 샌드박스 거버넌스](../workspace-runtime-and-sandbox.md)가 소유합니다.

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| :--- | :--- | :--- | :--- | :--- |
| R4 | 병렬 워크트리 생성 및 상한 검사 | Worktree admission | `scripts/worktree-runner.mjs` (`max_parallel_agents: 4`) | `worktree-runner.mjs status` |
| R5 | 4계층 샌드박스 경계 및 `Secret-Blind` 격리 | Sandbox execution | `scripts/sandbox-runner.mjs`, `scripts/hooks/pre-tool-use.mjs` | `npm run sandbox:check` |
| R6 | 세션 시작 크래시 복구 및 종료 시 `.workspace-tmp/` 완전 삭제 | Cleanup & recovery | `scripts/hooks/session-runtime.mjs`, `scripts/hooks/stop-self-heal.mjs`, `scripts/clean-workspace-tmp.mjs` | `npm run verify:fast` |
| R7 | `.worktrees/<id>` ↔ 최상위 공통 루트 단일 바인딩 | Canonical root binding | `scripts/lib/runtime-root.mjs` (`git rev-parse --git-common-dir`) | `npm run test:harness` |
| R11 | 3사 프로바이더 및 로컬 Git 훅 인벤토리 | Hook inventory | `.agents/hooks.json`, `.claude/settings.json`, `.codex/hooks.json`, `scripts/install-git-hooks.mjs` | `npm run eval:run` |

#### Worktree Admission & Canonical Root Binding

- 모든 독립 작업 단위는 `.worktrees/<slug>`에 생성하며 동시 연결 워크트리 수는 `.agents/config/harness-routing.json` 및 `.agents/config/runtime-limits.json`의 `max_parallel_agents` (`4`)를 초과할 수 없습니다.
- 어느 워크트리에서 실행되더라도 `scripts/lib/runtime-root.mjs`의 `resolveCanonicalRoot()`가 최상위 공통 루트의 단일 `.workspace-memory/` 및 `.workspace-sessions/`(잠금·브리지·체크포인트)에 바인딩합니다.

#### Sandbox Execution & Fail-Closed / Fail-Safe Policy

- 보안·경로·샌드박스 차단 훅(`PreToolUse`)은 예외·JSON 파싱 실패·타임아웃 시 **Fail-Closed (`deny` / `exit 2`)**로 동작합니다.
- 포매팅·메트릭 편의 훅(`PostToolUse`)은 3초 타임아웃(`hook_timeout_ms: 3000`) 및 **Fail-Safe**로 동작하며 최종 검증은 `Stop` 자가 치유 게이트가 재확인합니다.
- 주문형 격리 실행은 `node scripts/sandbox-runner.mjs exec -- <cmd>`를 사용하며, `npm run sandbox:check`가 `npm run verify:fast`의 필수 게이트로 매번 실행됩니다.

#### Hook Inventory (100% Native Node 26 ESM)

모든 3사 프로바이더 훅은 동일한 네이티브 Node 26 ESM 스크립트를 `--provider <antigravity|claude|codex>` 플래그로 공유합니다.

| Event | Script | Meaning | Failure Policy |
| :--- | :--- | :--- | :--- |
| `SessionStart` | `scripts/hooks/session-runtime.mjs hook` | 런타임 레이아웃 보장, 죽은 PID 잠금·고아 `.workspace-tmp` 크래시 복구, 스테일 메모리 GC | Fail-Safe (observes) |
| `PreInvocation` / `UserPromptSubmit` | `scripts/hooks/session-runtime.mjs brief` | 무제한 1:N `RB-{seq}.md` 요청 브리프 기록 및 OTel `plan` 스팬 로깅 | Fail-Safe (observes) |
| `PreToolUse` | `scripts/hooks/pre-tool-use.mjs` | 4계층 샌드박스 경계, 시크릿·레거시 경로·구문 우회(`#2`)·오염 격리(`#15`)·자율 병합 게이트(`#16`) 차단 | **Fail-Closed (`deny` / `exit 2`)** |
| `PostToolUse` | `scripts/hooks/post-tool-use.mjs` | OTel `execute_tool` 스팬, 4축 예산 점검, 32KB 초과 출력 `.workspace-tmp/` 오프로딩, 포매팅 안내 | Fail-Safe + Stop gate |
| `PreCompact` | `scripts/hooks/pre-compact.mjs` | ~80% 컨텍스트 도달 시 초기 제약·결정·버그·활성 `RB-*` 구조화 컴팩션 스냅샷 저장 | Fail-Safe (observes) |
| `Stop` / `SessionEnd` | `scripts/hooks/stop-self-heal.mjs` | 보상 해킹(`anti-tampering`) 차단, 최대 2회 유한 자가 치유·2회 동일 지문 진동 에스컬레이션, `.workspace-tmp/` 완전 삭제 | Bounded (max 2 retries) |

#### Native Git Hooks

- `npm run hooks:install` (`scripts/install-git-hooks.mjs`)이 `pre-commit`, `commit-msg`, `pre-push`를 `scripts/ci-runner.mjs`에 직접 연결합니다.
- `.pre-commit-config.yaml` 역시 `language: system`으로 `node scripts/ci-runner.mjs`만 호출합니다.

## Enforcement

### Verification

- `npm run verify:fast` (레이아웃·루트 README·외래 스크립트·샌드박스 셀프 테스트·링크·시크릿·프로젝션 통합 게이트)
- `npm run sandbox:check`, `npm run test:harness`, `npm run eval:run`

## Ownership

### Owner

Infra DevOps가 이 정책을 책임지고, Governance Architect가 개정합니다.

#### Related Documents

- [3대 런타임 폴더 및 샌드박스 거버넌스](../workspace-runtime-and-sandbox.md)
- [Environment Readiness](0002-environment-readiness.md)
- [Approval Boundaries](../04.quality/0001-approval-boundaries.md)
- [Provider Support](../../../.agents/governance/provider-support.md)
- [Scripts & Utilities](../../../scripts/README.md)
