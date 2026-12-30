---
title: "템플릿 배포·계보와 초기화"
version: "1.0.3"
type: "governance/workspace-architecture"
status: "active"
owner: "System Architect"
updated: "2026-12-30"
artifact_id: "WS-AD-0006"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-architecture-description"
created: "2026-12-30"
---
# 템플릿 배포·계보와 초기화

## Context and Boundaries

### System Boundary

이 뷰는 템플릿 유지보수 표면(`dev`)과 릴리스 배포 표면(`main`)의 분리, 읽기 전용 릴리스 투영, 버전·해시 목록·계보 추적, 파생 프로젝트 초기화(`repo-bootstrap`), 그리고 UI 프로젝트에만 적용되는 조건부 디자인 시스템 결속의 구조를 설명합니다. 릴리스 유지 관리자, Infra DevOps, Platform Engineer와 새 프로젝트를 시작하는 프로젝트 초기화 담당자가 읽습니다.

`dev`는 템플릿 자신의 거버넌스 인스턴스, QA·시험, 검증기, 릴리스 도구를 유지하며, `main`은 파생 프로젝트가 복사해 시작하는 깨끗한 골격과 `CHANGELOG.md`·`v<SemVer>` 태그·GitHub Release를 제공합니다. 이미 초기화된 파생 프로젝트(`workspace_mode: derived`)는 결코 다시 초기화하지 않습니다(`NO_REINIT`).

### Constraints

- 릴리스 투영은 별도의 출력 사본에만 기록하며 유지보수 `dev` 트리를 결코 변경하지 않습니다.
- 배포 표면의 허용 파일 집합과 `dev` 전용 제외 목록은 단일 원본(`scripts/lib/release_inventory.py`)이 소유하며, 배포되는 런타임 파일은 `dev` 전용 파일을 import하거나 실행하지 않습니다.
- `main`의 `v<SemVer>` 태그와 GitHub Release 생성은 매번 사람의 승인이 필요합니다([Approval Boundaries](../../04.quality/0001-approval-boundaries.md) R24).
- UI가 없는 프로젝트와 초기화 전 템플릿에는 디자인 문서·소비자 설정·UI 원본 파일이 0개여야 합니다([Design System Governance](../../04.quality/0003-design-system.md)).
- 템플릿은 다른 파생 저장소에 쓰지 않으며, 공유 계약의 새 판 채택은 각 저장소 소유자가 자체 검토 PR로 결정합니다.

## Structure

템플릿 배포·계보·초기화 서브시스템은 네 개 구성으로 이루어집니다.

1. **표면 분리와 릴리스 투영**: `scripts/lib/release_inventory.py`가 배포 유지 파일·제거할 단계 인스턴스·`dev` 전용 QA/결정 디렉터리를 선언합니다. 템플릿 유지보수 모드의 투영기와 텍스트 정제기가 `dev-only` 주석 블록과 템플릿 전용 참조를 걷어 내고 `main` 골격과 구성 요소 해시 목록(`.agents/config/`의 `template-manifest.json`)을 생성합니다.
2. **릴리스 정체성과 발행**: `main` 커밋과 `template-manifest.json`이 한 판의 정체성을 이루며, 발행 시 `CHANGELOG.md`, 불변 `v<SemVer>` 태그와 GitHub Release를 단일 생산자로 묶습니다(`external-release-evidence` 모드).
3. **파생 프로젝트 초기화 (`scripts/setup/bootstrap-project.py`)**: 닫힌 접수 계약(`project-intake-contract.json`), 목적 카탈로그(`project-purpose-catalog.json`), 스택 레시피(`stack-profile-recipes.json`)를 읽어 `.project-template.json`을 `template`에서 `derived`로 원자적 전환하고, 선택한 스택의 검사(`scripts/project/checks.py`), 5단계 CI 워크플로, Git·리뷰 전략, 조건부 정책·역할과 계보 기록(`.agents/config/`의 `template-lineage.json`)을 생성합니다.
4. **조건부 디자인 결속과 계보 비교**: UI 표면을 선택한 프로젝트만 디자인 시스템(`hy`, `other`, `none`)에 따라 `DESIGN.md`, 소비자 설정(`.agents/config/`의 `design-system-consumer.json`), 스타터 및 `ws design status`/`upgrade` 명령을 바인딩하며, 파생 프로젝트는 `ws lineage`로 원본 판과의 차이를 읽기 전용으로 비교합니다.

### Building Blocks

| 구성 요소 | 위치 | 책임과 소유자 |
| --- | --- | --- |
| 배포 목록 단일 원본 | `scripts/lib/release_inventory.py` | 릴리스 유지 파일, 제거할 단계·유지보수 디렉터리, `dev` 전용 `QA_PATHS`의 유일한 선언 (Platform Engineer) |
| 정체성·매니페스트·계보 | `.project-template.json`, `.agents/config/`(`template-manifest.json`, `template-lineage.json`), `scripts/lib/template_manifest.py` | `workspace_mode`(`template`/`derived`)·공개 범위 선언, 구성 요소 해시 정체성 재계산과 읽기 전용 계보 비교 (Platform Engineer) |
| 파생 초기화 코디네이터 | `scripts/setup/bootstrap-project.py`, `scripts/setup/lib/` (`project_ci.py`, `project_strategy.py` 등) | 접수 계약 검증, 깨끗한 트리 확인, `NO_REINIT` 강제, 스택·목적·CI·Git 전략·조건부 파일 생성 (Platform Engineer) |
| 접수·스택·디자인 계약 | `docs/99.templates/01.contracts/` (`project-intake-contract.json`, `project-purpose-catalog.json`, `stack-profile-contract.json`, `stack-profile-recipes.json`, `template-manifest-contract.json`, `design-system-consumer-contract.json`) | 초기화 입력, 스택 레시피, 매니페스트와 `hy.design-system` 소비자 설정의 닫힌 JSON 스키마 (Docs Governance / Platform Engineer) |

### Interfaces

| Interface | Producer | Consumer | Contract | Failure |
| --- | --- | --- | --- | --- |
| 배포 목록 선언 | `scripts/lib/release_inventory.py` | 초기화 리셋과 배포 경계 소비자 | 릴리스 유지 파일과 제거할 단계 디렉터리의 단일 선언 | 미등록·경계 위반 경로 시 실패 |
| 초기화 접수 입력 | `--intake-file` JSON 또는 CLI 플래그 | `scripts/setup/bootstrap-project.py` | `project-intake-contract.json` 준수, 깨끗한 작업 트리, `workspace_mode: template` 필수 | 미커밋 변경, `derived` 재실행(`NO_REINIT`), 미지 스택·UI 미선언 시 파일 변경 전 거부 |
| 계보 비교 | `bash scripts/ws.sh lineage` | 파생 프로젝트 유지 관리자 | 계약 식별자·판과 중립 통제 평면 기준 읽기 전용 차이 보고 | 쓰기 없음; 대상 판 미확인 시 알 수 없음 보고 |
| 디자인 시스템 상태·갱신 | `bash scripts/ws.sh design status` / `upgrade` | `hy` 디자인 시스템 채택 UI 프로젝트 | 같은 메이저 새 판 확인·사용자 확인 후 작업 브랜치에서 갱신; 다른 메이저는 명시 지정 시에만 | 접근 토큰·네트워크 부재 시 미확인 보고(최신 추정 금지) |

## Runtime Behavior

### Normal Flow

1. **릴리스 준비와 발행 (`dev` → `main`)**: 신뢰된 워크플로가 `dev`에서 별도 미리보기 사본으로 `main` 투영을 만들고 `release` 프로필과 배포 검증을 통과시킨 뒤 `main` 대상 PR을 엽니다. 사람이 릴리스 전문을 검토·승인하면 별도의 발행 단계가 `CHANGELOG.md`, `v<SemVer>` 태그와 GitHub Release를 병합된 정확한 `main` 커밋에 묶어 발행합니다.
2. **파생 프로젝트 초기화**: 새 저장소는 `main`에서 시작해 `bootstrap-project.py`로 접수를 검증하고, 단계 인스턴스를 비운 뒤 선택한 스택·목적·Git 전략(`git-flow-lite`/`github-flow`/`trunk-based`)·5단계 CI와 조건부 정책 구간을 반영해 `workspace_mode: derived`로 전환합니다. 동시에 `.agents/config/`의 `template-lineage.json`에 출발 버전과 트리 정체성을 기록합니다.
3. **조건부 디자인 결속**: UI가 없는 프로젝트는 디자인 관련 파일과 규칙이 제거되고 R17(UI 파일 0개)만 남습니다. UI 프로젝트는 선택한 시스템(`hy`, `other`, `none`)에 따라 위임형 `DESIGN.md`와(필요 시) 소비자 설정·스타터를 구성하며, 화면 구현 전 `ws design status`로 최신 판을 확인합니다.

### Failure and Recovery

- 초기화는 트랜잭션 경계로 동작해 입력 검증 실패나 작업 트리 오염 시 파일을 변경하지 않고 종료하며, 실행 중 실패 시 `.project-template.json`을 이전 상태로 복원합니다. 비공개 디자인 스타터 내려받기 실패는 초기화를 취소하지 않고 누락 항목과 후속 명령을 보고합니다.
- 릴리스 태그 발행 재시도는 동일한 `main` 대상 커밋만 허용하며, 충돌 시 기존 ref를 이동하거나 삭제하지 않고 즉시 실패합니다.
- 배포 후 결함은 새 패치 판과 저장소별 되돌리기 PR로 복구합니다.

## Quality Scenarios

### Scenarios

- **유지보수-릴리스 비간섭**: `main` 릴리스 준비를 반복 실행해도 `dev` 트리의 추적 파일과 거버넌스 인스턴스는 한 바이트도 바뀌지 않습니다.
- **UI 없음 0개 파일 불변식**: 초기화 전 템플릿과 UI 없음 파생 프로젝트에서 디자인 문서·소비자 설정·UI 원본 파일 개수가 항상 0으로 유지됩니다.
- **안전한 비재초기화**: 이미 `derived`로 전환된 프로젝트에서는 `bootstrap-project.py`가 즉시 거부해 운영 중인 제품 코드와 기록을 보호합니다.

### Trade-offs

- **읽기 전용 계보 비교**: 파생 저장소에 변경을 자동 적용하는 `--apply` 모드는 아직 구현하지 않았으므로, 템플릿 변경 채택은 `ws lineage` 결과를 바탕으로 각 저장소가 자체 PR로 반영합니다.
- **비공개 디자인 패키지 접근**: `hy.design-system` 스타터와 패키지는 비공개 저장소 읽기 토큰이 필요해 공개 프로젝트의 외부 포크 PR에서는 설치 단계가 실패할 수 있습니다.
- **보류된 디자인 자동화**: 정기 자동 갱신 PR 워크플로와 자동 시각·색 대비 검사는 아직 구현되지 않았으며, 새 판 확인은 `ws design status`로 수행합니다.

## Decisions and Adoption

### Decisions

- [워크스페이스 결정 색인](../02.decisions/README.md)

### Adoption Boundaries

- [워크스페이스 통제 평면](./0001-workspace-control-plane.md)
- [Project Initialization Intake](../../03.process/0008-project-initialization-intake.md)
- [Design System Governance](../../04.quality/0003-design-system.md)
- [CI/CD Workflow](../../03.process/0001-ci-cd-workflow.md)
- [Versioning](../../03.process/0012-versioning.md)
- [Git Workflow](../../03.process/0006-git-workflow.md)
- [Repo Bootstrap Skill](../../../../.agents/skills/repo-bootstrap/SKILL.md)
- [운영 절차 허브](../../../05.operations/README.md)
