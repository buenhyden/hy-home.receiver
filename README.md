---
title: "hy-home.receiver"
version: "3.3.1"
type: "common/readme"
status: "active"
owner: "Project Maintainers"
updated: "2027-01-03"
scope: {"subject": "hy-home.receiver", "layer": "product"}
---
# hy-home.receiver

> 대기열의 문서를 받아 Obsidian 노트로 저장하는 Windows 데스크톱 앱.

## Purpose

### Audience

- 이 프로젝트의 소유자
- SDLC 문서와 품질 검증을 운영하는 maintainer
- `AGENTS.md`, `CLAUDE.md`를 통해 작업하는 AI agents
- GitHub metadata, CI/CD, 보안 검증을 검토하는 운영자

### Outcome

`hy-home.receiver`는 Rust와 Tauri 2로 만드는 Windows 11 데스크톱 앱입니다. 대기열 보고서를 HTTPS로 받아 로컬 Obsidian Vault에 노트로 저장하고 수신을 확인하는 `vault-receiver` 모듈, 위키 검색·답변·근거·문서 읽기 및 PDF·웹 링크 보내기를 담당하는 `wiki` 모듈, 그리고 공통 `https-client`와 React/TypeScript UI(`frontend/`)를 포함합니다. 현재 구현 구조의 정본은 [WS-AD-0007](docs/00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md)에, 제품 요구사항은 Stage 01(`docs/01.requirements/`)에, 선택한 스택은 초기화 기록(`.agents/config/project-intake.json`)에 있습니다. 문서 생명주기, AI agent 진입점, 검증 명령, Git/CI 경계, 재사용 가능한 문서 양식은 템플릿 거버넌스 체계를 따릅니다.

#### Configuration

초기화할 때 고른 값입니다. 고르지 않은 언어와 목적의 안내 자료는 지웠고, 기계가 읽는
목록(`docs/99.templates/01.contracts/`)에는 남아 있습니다. 나중에 필요해지면 이 프로젝트가 시작한 템플릿 배포본에서 가져옵니다.

- 언어: rust, typescript
- 프레임워크: tauri
- 목적: desktop-app
- 화면: 있음 (`DESIGN.md`를 따름)
- 디자인 시스템: `hy.design-system`
- Git 전략: github-flow
- 배포 환경: none
- 검사: build, format, lint, test, typecheck, secret-scan
- 구현 역할: backend-engineer, frontend-engineer
- 시작한 템플릿: v0.8.2 다음의 배포본. 아직 버전이 없던 때

#### Boundaries

이 workspace는 다음을 제공합니다.

- `.agents/`의 governance, roles, skills와 provider adapter 경계
- Requirement → Architecture ↔ Spec → Plan → Task → 구현·검증 → Acceptance → Promotion → Retirement/Removal의 SDLC 흐름; SDLC 단계는 그것을 기록하는 문서 Stage와 별개의 축
- `docs/90.references/`의 stable-ID 비권위 참고 자료와 연구 증거
- `docs/98.archive/`의 disposition catalog와 현행에서 물러난 Stage 01·05 문서의 보관 본문; 그 밖의 이전 본문은 Git 이력으로 복구
- `docs/99.templates/`의 문서 contract, governance, reusable forms
- `.claude/`, `.codex/`와 Antigravity(`.agents/providers/antigravity/`, `.agents/agents/`, `.agents/rules/`, `.agents/hooks.json`)의 provider-native adapter와 `scripts/` validation automation

database, deployment platform, 사용자 전역 설정과 credential은 범위 밖입니다. `.workspace-tmp/`는 휘발성 임시 산출물을 격리하며 작업 종료 시 완전 삭제됩니다(공유 메모리는 `.workspace-memory/`, 세션 상태는 `.workspace-sessions/`).

## Getting Started

### Prerequisites

이 저장소의 초기화는 끝났으며 다시 실행하지 않습니다. 고른 값은 초기화 기록
(`.agents/config/project-intake.json`)에 있습니다. Stage 01 요구사항의 초안을 프로젝트의 사실로 채우고,
상위 문서가 승인될 때만 다음 단계의 문서를 만듭니다. 의존성 잠금 파일은 네이티브 도구(`cargo generate-lockfile`, `npm --prefix frontend ci`)로 관리합니다. 브랜치와 검사의 순서는 [CONTRIBUTING.md](CONTRIBUTING.md)를 따릅니다.

### First Use

처음 검증할 때는 Start에서 변경 절차를 확인하고, Verify의 명령으로 검사하며, 실패하면 Troubleshoot를 따릅니다.

#### Start

변경 작업은 [SDLC Gates](docs/00.workspace/03.process/0011-sdlc-gates.md)와
[Documentation Protocol](docs/00.workspace/03.process/0005-documentation-protocol.md)을 먼저 읽습니다.
[SDLC](docs/00.workspace/03.process/0010-sdlc.md)의 Proportional Records 표가 Spec을 요구하는 변경은 `docs/03.specs/####-*/` Spec Package와 해당 Stage 99 form에서 시작합니다.
작업 시작 전에 선택 검사와 필요한 도구를 확인합니다. 구현 변경의 최종 handoff에는
공통 전체 검증을 실행합니다.

#### Verify


프로젝트가 선택한 스택의 검사를 실행합니다. 루트 단일 빠른 검증 게이트는 `npm run verify:fast`(4계층 샌드박스 `npm run sandbox:check`, 레이아웃·루트 README·시크릿·프로젝션·영향 스택 검사 포함)이며, 전체 네이티브 하네스 테스트는 `npm run test:harness`, 지속 평가는 `npm run eval:run`으로 실행합니다.


실제 검사 구성과 사용법은 [Workspace commands](./scripts/README.md)가 안내합니다.
포맷 수정은 선택한 스택의 포매터를 명시적으로 실행하고 diff를 검토합니다.
전체 파일 hook 검사는 hook 자체나 설정을 변경했을 때 별도 입력으로 확인합니다.
같은 입력의 전체 검증을 commit·push·merge마다 반복하지 않습니다. 단계별 소유자는
[Validation Lifecycle](docs/00.workspace/04.quality/0007-validation-lifecycle.md)을 따릅니다.

실제 secret은 환경 또는 secret store에서 관리하고 repository에는 placeholder 이름만 둡니다.
외부 배포나 publish는 명시적 승인과 보호된 environment 승인 요건을 통과해야 합니다.

#### Troubleshoot

검증 결과가 실패하거나 경로·프로필을 판정할 수 없으면 변경 소유 Task(Task가 필요 없는 변경이면 PR 본문)에 실제 입력과 결과를 기록하고 해당 소유자에게 넘깁니다. 실패한 검사를 건너뛰거나 약화하지 않으며, 원인이 승인된 변경 범위 밖이면 [Approval Boundaries](docs/00.workspace/04.quality/0001-approval-boundaries.md)에 따라 작업을 멈추고 새 승인을 받습니다. 적용되는 검사와 사용법은 [Workspace commands](./scripts/README.md)에서 확인합니다.

## Repository Map

### Current Paths

최상위 디렉터리와 주요 파일의 책임은 아래 Documents 표가 소유합니다.

#### Documents

| Path | Purpose |
| --- | --- |
| `AGENTS.md`, `CLAUDE.md` | 지원 provider의 얇은 runtime adapter |
| 폴더별 `AGENTS.md` | 역할이 있는 폴더에서 README.md(사람용) 옆에 두는 AI 에이전트용 라우트 |
| `.claude/`, `.codex/`, `.agents/providers/antigravity/` | Claude, Codex, Antigravity의 provider-native runtime configuration |
| `.github/` | repository metadata, pull request 양식, CI workflow |
| `.agents/` | governance, roles, skills, local rules/skills(`.agents/local/`), provider routes를 소유하는 공통·로컬 에이전트 표면 |
| `frontend/` | React 19, TypeScript, Vite 8, Tailwind 4, `@buenhyden/design-system` 기반 데스크톱 UI와 마크다운 워커 |
| `src-tauri/` | Cargo workspace 루트, Tauri 2 셸·트레이·창, IPC 명령(`src/commands/`), 도메인 조율(`src/domain/`), 권한 매니페스트(`capabilities/`) |
| `modules/` | Tauri 비의존 격리 Rust crate(`https-client`, `vault-receiver`, `wiki`) 및 골든 벡터·경계 테스트 |
| `docs/00.workspace/` | 사람과 에이전트가 공유하는 워크스페이스(W) 정책, 현행 제품·워크스페이스 아키텍처(`02.architecture/`) 및 다이어그램(`03.diagrams/`) |
| `docs/01.requirements/` | 숫자 경로의 제품 Requirement Package |
| `docs/03.specs/` | Spec Package와 그 안의 Spec, Design(`design.md`), Plan, Task, 선택적 native contract 및 검증 증거 |
| `docs/05.operations/` | 숫자 경로의 guide, policy, runbook과 incident/postmortem |
| `docs/90.references/` | research, audit, data package의 비권위 증거 |
| `docs/98.archive/` | disposition catalog와 현행에서 물러난 Stage 01·05 문서의 보관 본문; 그 밖의 이전 본문은 Git 이력으로 복구 |
| `docs/99.templates/` | 문서 registry, contracts, template forms |
| `scripts/` | bootstrap, validation, security, maintenance automation |
| `.agents/evaluations/` | 템플릿과 파생 프로젝트의 평가 자료; 정책 권한 없음 |
| `.workspace-tmp/`, `.workspace-memory/`, `.workspace-sessions/` | 3대 런타임 폴더 (휘발성 임시 산출물·3사 공유 메모리·세션 수명/잠금; `.gitignore` 격리, `git-common-dir` 최상위 루트 단일 바인딩) |

#### Canonical Entry Points

정본 정책의 진입점은 루트 [AGENTS.md](./AGENTS.md) 라우터와 [`.agents/`](.agents/README.md) 아래 governance 문서이며, 문서 계약의 기계 판독 정본은 `docs/99.templates/registry.json`입니다. 시작 절차는 위 Getting Started가, 현행 문서는 Support의 Related Documentation이, 유지 책임은 Repository Map의 Owners가 안내합니다.

### Owners

각 디렉터리의 소유 역할은 그 폴더의 `AGENTS.md` Instruction Precedence가 정하며, 위 Documents 표는 그 정본을 복제하지 않습니다.

이 README의 유지 책임은 front matter의 `owner`인 Project Maintainers에 있습니다.

## Support

### Help

오류나 문의는 위 Troubleshoot에 따라 변경을 소유한 Spec Task에 실제 입력과 결과를 기록하고 해당 소유자에게 넘깁니다.

### Related Documentation

- [Workspace agent router](./AGENTS.md)
- [Documentation hub](./docs/README.md)
- [Common agent governance](.agents/README.md)
- Spec Packages (`docs/03.specs/README.md`)
- Supporting reference evidence (`docs/90.references/README.md`)
- Template Catalog (`docs/99.templates/README.md`)
- [Workspace commands](./scripts/README.md)
- [Evaluation surface](./.agents/evaluations/README.md)
