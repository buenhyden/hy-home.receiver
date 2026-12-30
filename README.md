---
title: "Project-Template"
version: "3.1.12"
type: "common/readme"
status: "active"
owner: "Project Maintainers"
updated: "2026-12-30"
scope: {"subject": "Project-Template", "layer": "product"}
---
# Project-Template

> 언어와 프레임워크를 강제하지 않는 AI-native 프로젝트 거버넌스 템플릿.

## Purpose

### Audience

- 이 템플릿에서 새 저장소를 시작하는 프로젝트 소유자
- SDLC 문서와 품질 검증을 운영하는 maintainer
- `AGENTS.md`, `CLAUDE.md`를 통해 작업하는 AI agents
- GitHub metadata, CI/CD, 보안 검증을 검토하는 운영자

### Outcome

이 저장소(`Project-Template`)는 새 프로젝트가 복제해 사용할 수 있는 language-agnostic,
governed autonomous SDLC workspace입니다. 애플리케이션 스택 대신 문서 생명주기, AI agent
진입점, 검증 명령, Git/CI 경계, 재사용 가능한 문서 양식을 제공합니다.

| 브랜치 | 역할 | 담는 것 |
| --- | --- | --- |
| `main` | 다른 프로젝트의 시작점 | 새 프로젝트에 필요한 것만 담고 버전을 붙여 발행합니다. 여기서 직접 개발하지 않습니다. |
| `dev` | `main`을 위한 개발과 유지보수 | 템플릿의 기능을 고도화하고 유지보수하며, 그 기록과 검사를 갖습니다. 검증한 배포본으로만 `main`에 갑니다. |

새 프로젝트는 `main`에서 시작합니다. product와 stack intake를 완료한 뒤 Stage 01 요구사항부터 씁니다.

#### hy-home.receiver

Windows에서 개인 지식 Wiki를 보고 검토하기 위한 데스크톱 앱입니다. 아직 구현은 없습니다.

##### 결정

- 배포된 웹을 여는 얇은 Tauri v2 앱으로 만듭니다. 화면은 웹이 소유하고, 이 저장소에는 화면의 코드를 두지 않습니다.
- 앱이 여는 주소는 빌드할 때 넣습니다. 저장소, 이슈, 기록에 적지 않습니다.
- 앱은 토큰이나 비밀번호를 저장하지 않습니다. 로그인은 웹의 것을 씁니다.
- 웹 페이지에는 Tauri의 명령을 허용하지 않고 시작합니다. 필요해지면 명령 하나씩, 정확한 주소 하나에만 허용합니다.

##### 시작 조건

웹이 배포되고, 트레이, 전역 단축키, 알림처럼 브라우저의 설치된 앱으로 할 수 없는 일이 하나 이상 정해졌을 때 시작합니다.

#### Boundaries

이 workspace는 다음을 제공합니다.

- `.agents/`의 governance, roles, skills와 provider adapter 경계
- Requirement → Architecture ↔ Spec → Plan → Task → 구현·검증 → Acceptance → Promotion → Retirement/Removal의 SDLC 흐름; SDLC 단계는 그것을 기록하는 문서 Stage와 별개의 축
- `docs/90.references/`의 stable-ID 비권위 참고 자료와 연구 증거
- `docs/98.archive/`의 disposition catalog와 현행에서 물러난 Stage 01·05 문서의 보관 본문; 그 밖의 이전 본문은 Git 이력으로 복구
- `docs/99.templates/`의 문서 contract, governance, reusable forms
- `.claude/`, `.codex/`와 Antigravity(`.agents/providers/antigravity/`, `.agents/agents/`, `.agents/rules/`, `.agents/hooks.json`)의 provider-native adapter와 `scripts/` validation automation

기본 application framework, database, deployment platform, production scaffold, 사용자
전역 설정과 credential은 범위 밖입니다. `.workspace/**`는 분석과 dry-run 같은
임시 산출물을 격리하며 log, token, auth file, shell history 저장소가 아닙니다.

## Getting Started

### Prerequisites

새 프로젝트에서는 [Project Initialization Intake](docs/00.workspace/03.process/0008-project-initialization-intake.md)를
완료하고 [Repo Bootstrap](.agents/skills/repo-bootstrap/SKILL.md)의 순서대로 초기화를 미리 실행해 검토한 뒤
실제로 실행합니다. 생성된 Stage 01 draft를 프로젝트 사실로 채우고, upstream 문서가 승인될 때만
다음 stage 문서를 만듭니다.

`main`에서 새 프로젝트를 생성·초기화(`bootstrap`)할 때는 워크스페이스 목적(`purpose_id`)과 팀 환경에 맞춰 `delivery.git_strategy`(`git-flow-lite` 기본 / `github-flow` / `trunk-based`)를 선택할 수 있으며, 선택한 전략에 연동된 로컬 pre-commit 훅 설정, 전략별 PR 템플릿·`CODEOWNERS`, 5단계 비중복 CI/CD(`edit` → `commit --staged` → `push`/`pr` → `merge` Build-Once → `deploy` 승격)가 일관되게 생성됩니다. 선택 기준과 단계별 매트릭스는 [Git Workflow](docs/00.workspace/03.process/0006-git-workflow.md)와 [CI/CD Workflow](docs/00.workspace/03.process/0001-ci-cd-workflow.md)를 따릅니다.

### First Use

처음 검증할 때는 Start에서 변경 절차를 확인하고, Verify의 명령으로 검사하며, 실패하면 Troubleshoot를 따릅니다.

#### Start

변경 작업은 [SDLC Gates](docs/00.workspace/03.process/0011-sdlc-gates.md)와
[Documentation Protocol](docs/00.workspace/03.process/0005-documentation-protocol.md)을 먼저 읽습니다.
비사소한 변경은 `docs/03.specs/####-*/` Spec Package와 해당 Stage 99 form에서 시작합니다.
작업 시작 전에 선택 검사와 필요한 도구를 확인합니다. 구현 변경의 최종 handoff에는
공통 전체 검증을 실행합니다.

#### Verify


프로젝트가 선택한 스택의 검사를 실행합니다. `bash scripts/ws.sh check`와 `bash scripts/ws.sh test`는
`.project-template.json`의 workspace 모드에 맞는 검사를, `bash scripts/ws.sh docs build`는 문서 빌드를 실행합니다.
스택도 시크릿 스캔도 고르지 않은 프로젝트에는 `check`와 `test`가 실행할 검사가 없습니다.

`setup`은 사전 요건을 보고하며 도구를 설치하지 않습니다.


실제 검사 구성과 사용법은 [Workspace commands](./scripts/README.md)가 안내합니다.
포맷 수정은 선택한 스택의 포매터를 명시적으로 실행하고 diff를 검토합니다.
전체 파일 hook 검사는 hook 자체나 설정을 변경했을 때 별도 입력으로 확인합니다.
같은 입력의 전체 검증을 commit·push·merge마다 반복하지 않습니다. 단계별 소유자는
[Validation Lifecycle](docs/00.workspace/04.quality/0007-validation-lifecycle.md)을 따릅니다.

<!-- only:template:start -->
CI는 workspace identity와 대상 브랜치에 따라 유지보수 원본, 배포 skeleton,
초기화된 파생 프로젝트를 구분합니다. 적용 경계는
[CI/CD Workflow](docs/00.workspace/03.process/0001-ci-cd-workflow.md)를 따릅니다.
기본 템플릿의 application stack 부재는 측정된 application coverage를 의미하지 않습니다.
<!-- only:template:end -->

실제 secret은 환경 또는 secret store에서 관리하고 repository에는 placeholder 이름만 둡니다.
외부 배포나 publish는 명시적 승인과 보호된 environment 승인 요건을 통과해야 합니다.

#### Troubleshoot

검증 결과가 실패하거나 경로·프로필을 판정할 수 없으면 변경 소유 Task에 실제 입력과 결과를 기록하고 해당 소유자에게 넘깁니다. 실패한 검사를 건너뛰거나 약화하지 않으며, 원인이 승인된 변경 범위 밖이면 [Approval Boundaries](docs/00.workspace/04.quality/0001-approval-boundaries.md)에 따라 작업을 멈추고 새 승인을 받습니다. 적용되는 검사와 사용법은 [Workspace commands](./scripts/README.md)에서 확인합니다.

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
| `.agents/` | governance, roles, skills, provider routes를 소유하는 공통 governance 권위 |
| `docs/01.requirements/` | 숫자 경로의 단일 Requirement Package |
| `docs/02.architecture/` | 프로젝트가 만드는 제품의 architecture description과 decision record |
| `docs/03.specs/` | Spec Package와 그 안의 Spec, Plan, Task, 선택적 native contract 및 검증 증거 |
| `docs/05.operations/` | 숫자 경로의 guide, policy, runbook과 incident/postmortem |
| `docs/90.references/` | research, audit, data package의 비권위 증거 |
| `docs/98.archive/` | disposition catalog와 현행에서 물러난 Stage 01·05 문서의 보관 본문; 그 밖의 이전 본문은 Git 이력으로 복구 |
| `docs/99.templates/` | 문서 registry, contracts, template forms |
| `scripts/` | bootstrap, validation, security, maintenance automation |
| `.agents/evaluations/` | 템플릿과 파생 프로젝트의 평가 자료; 정책 권한 없음 |
| `.workspace/**` | 분석과 dry-run 같은 임시 산출물을 위한 무시되는 격리 작업 공간 (추적되는 색인 없음) |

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
