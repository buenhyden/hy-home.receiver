---
title: "Scripts & Utilities"
version: "4.0.0"
type: "common/readme"
status: "active"
owner: "Docs Governance"
updated: "2027-01-03"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
---
# Scripts & Utilities

> 100% 네이티브 Node 26 ESM(`.mjs`, 외부 의존성 0개) 기반 거버넌스·검증·CI·훅·평가 자동화 서페이스.

## Surface Responsibility

### Purpose and Readers

`scripts/`는 `hy-home.receiver`의 활성 자동화 서페이스입니다. 모든 스크립트는 프로젝트의 네이티브 스택(Node 26 ESM + Rust 1.100.1)만 사용하며, 외래 런타임 스크립트(`.py`, `.sh`)는 허용되지 않습니다(`npm run verify:fast`에서 `exit 2`로 차단).

#### Audience

저장소 자동화·검증·CI·에이전트 훅을 실행, 유지보수, 검증해야 하는 개발자와 AI 에이전트.

### Inputs and Outputs

#### In Scope

- `package.json` 및 GitHub Actions(`.github/workflows/{project-ci,nightly}.yml`)가 호출하는 네이티브 Node 26 ESM 검증·CI·보안·평가 스크립트.
- Antigravity(`.agents/hooks.json`), Claude Code(`.claude/settings.json`), Codex(`.codex/hooks.json`) 3사 공통 훅 러너(`scripts/hooks/`).
- 공유 정책·시크릿 스캔·디자인 격리 라이브러리(`scripts/lib/`).

#### Out of Scope

- 외래 런타임 스크립트(`.py`, `.sh`) 및 해당 린터 설정(`ruff.toml`, `ty.toml`, `.shellcheckrc`).
- 소유자나 단위 테스트가 없는 임시·일회성 래퍼.

## Contents

### Current Items

이 디렉터리는 아래 Documents에 나열된 직접 하위 경로로 구성됩니다.

#### Documents

| Path | Purpose |
| :-- | :-- |
| [AGENTS.md](./AGENTS.md) | AI 에이전트용 폴더 라우트 |
| [CLAUDE.md](./CLAUDE.md) | Claude가 같은 폴더의 `AGENTS.md`를 읽게 하는 import |
| [verify-fast.mjs](./verify-fast.mjs) | 단일 루트 빠른 검증 게이트(`npm run verify:fast`) — 레이아웃·루트 README/화이트리스트·외래 스크립트·라우터·모델·MCP 핀·크로스OS LF/스킬·샌드박스 셀프 테스트·링크·시크릿·디자인 격리·투영·영향 스택 검사 |
| [sandbox-runner.mjs](./sandbox-runner.mjs) | 4계층 AI Agent 샌드박스 및 주문형 `Sandbox-as-a-Tool` 러너(`npm run sandbox:check` / `exec -- <cmd>`) |
| [template-manifest-sync.mjs](./template-manifest-sync.mjs) | `Project-Template` 해시 매니페스트 3-Way 드리프트 검사 및 동기화(`npm run manifest:check` / `manifest:write`) |
| [ci-runner.mjs](./ci-runner.mjs) | 계층형 CI·커밋·PR 트리아지·영향 경로(`impact_paths`) 기반 검사 실행기 |
| [dependency-bot-pr.mjs](./dependency-bot-pr.mjs) | 의존성 봇 PR 검증기(`high`/`critical` 또는 CVSS `>= 7.0` 0일 우회, `security_automerge: false`) |
| [eval-diff-coverage.mjs](./eval-diff-coverage.mjs) | 리스크 가중 PR Diff Coverage 및 LCOV 무결성 검증기(Rust + Frontend) |
| [render-projections.mjs](./render-projections.mjs) | Antigravity·Claude·Codex 프로바이더 투영 렌더링 및 드리프트 검사 |
| [anti-tampering.mjs](./anti-tampering.mjs) | 테스트 무력화·린트 우회·외래 스크립트 주입 탐지기(`independent-evaluator`용) |
| [eval-harness.mjs](./eval-harness.mjs) | 22개 도메인 Golden Eval 지속 평가 러너 및 회귀 비교기 |
| [worktree-runner.mjs](./worktree-runner.mjs) | 크로스-OS `.worktrees/` 병렬 실행기(`max_parallel_agents` 한도 강제) |
| [clean-workspace-tmp.mjs](./clean-workspace-tmp.mjs) | `.workspace-tmp/` 세션 및 루트 디렉터리 완전 삭제 유틸리티 |
| [install-git-hooks.mjs](./install-git-hooks.mjs) | 네이티브 Node 26 Git 훅 설치 유틸리티 |
| [hooks/](./hooks/) | 3사 공통 세션·PreToolUse·PostToolUse·PreCompact·Stop 자가 치유 훅 러너 |
| [lib/](./lib/) | 공유 정책 상수(`policy-constants.mjs`), 최상위 루트 리졸버·원자적 쓰기(`runtime-root.mjs`), 시크릿 스캔(`secret-scan.mjs`), 디자인 격리(`design-isolation.mjs`) 모듈 |

### Classification

- `active-ci`: `package.json` 또는 `.github/workflows/*.yml`이 직접 호출하는 진입점(`verify-fast.mjs`, `ci-runner.mjs`, `dependency-bot-pr.mjs`, `eval-diff-coverage.mjs`, `render-projections.mjs`, `eval-harness.mjs`).
- `active-hook`: `.agents/hooks.json`, `.claude/settings.json`, `.codex/hooks.json`이 호출하는 훅(`hooks/*.mjs`).
- `active-direct`: 개발자·에이전트·리뷰어가 직접 호출하는 도구(`anti-tampering.mjs`, `worktree-runner.mjs`, `clean-workspace-tmp.mjs`, `install-git-hooks.mjs`).
- `shared-lib`: 진입점이 아닌 공유 모듈(`lib/*.mjs`).

## Workflow

### Create and Review

- 새 스크립트는 반드시 Node 26 ESM(`.mjs`)으로 작성하고 루트 외부 패키지 의존성 없이 `tests/` 단위 테스트와 함께 등록합니다.
- 모든 스크립트는 이 문서의 `Documents` 표에 유지합니다.
- 주요 실행 명령:
  - `npm run verify:fast` — 전체 빠른 게이트
  - `npm run test:harness` — 네이티브 하네스 및 3개 공통 스킬 단위 테스트
  - `npm run eval:run` — 22개 도메인 Golden Eval
  - `npm run docs:hygiene` — 7축 문서 위생 감사
  - `npm run codify:review` — 주간 요청 코드화 드라이런

### Change and Retirement

스크립트를 제거하거나 교체할 때는 `package.json`, `.github/workflows/`, `.pre-commit-config.yaml`, 3사 훅 설정, `tests/` 소비자를 같은 변경에서 갱신합니다.

## Related Documents

### Upstream and Downstream

- 상위 라우트: [Root AGENTS](../AGENTS.md), [Workspace Profile](../workspace-profile.yaml)
- 단위 테스트: [Project Test Surface](../tests/README.md)

### Policy and Templates

- [CI/CD Workflow](../docs/00.workspace/03.process/0001-ci-cd-workflow.md)
- [Quality Standards](../docs/00.workspace/04.quality/0006-quality-standards.md)
- [Approval Boundaries](../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- [Workspace Maintenance](../docs/00.workspace/06.maintenance/0001-workspace-maintenance.md)
