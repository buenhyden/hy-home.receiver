---
title: "검증·격리 환경과 전달"
version: "1.0.2"
type: "governance/workspace-architecture"
status: "active"
owner: "System Architect"
updated: "2026-12-30"
artifact_id: "WS-AD-0004"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-architecture-description"
created: "2026-12-30"
---
# 검증·격리 환경과 전달

## Context and Boundaries

### System Boundary

이 뷰는 워크스페이스의 단계별 검증 선택, 호출 범위 공유 컨텍스트, 격리된 로컬 검증 환경, 공유 자원 승인 풀, 그리고 GitHub Actions 기반 CI/CD 전달·보안 갱신 파이프라인의 구조와 신뢰 경계를 설명합니다. Platform Engineer, QA Inspector, Infra DevOps, Security Engineer와 릴리스 운영자가 읽습니다.

파생 프로젝트(`derived`)에서는 `ws.sh`가 프로젝트 초기화가 생성한 `scripts/project/checks.py`와 5단계 CI 워크플로(`project-ci.yml`)로 분기합니다.

### Constraints

- 검증 검사, 훅, CI 작업은 증거를 생산할 뿐이며 [SDLC Gates](../../03.process/0011-sdlc-gates.md)의 사람 승인을 대체하지 않습니다.
- 지속 캐시나 로컬 검사 영수증으로 PR 검사를 건너뛰지 않습니다. 실행 간 재사용은 [Validation Lifecycle](../../04.quality/0007-validation-lifecycle.md) R21이 허용한 `dev` 대상 Spec 전용 변경 1건뿐입니다.
- 신뢰하지 않는 PR 코드는 읽기 전용 권한의 격리 작업자에서만 실행하며, 발행·상태 쓰기 권한을 가진 작업과 엄격히 분리합니다([CI/CD Workflow](../../03.process/0001-ci-cd-workflow.md)).
- 로컬 환경 점검(`ws.sh setup`)은 보고 전용이며 도구를 자동 설치하지 않습니다. 검증 도구 모음 설치는 명시적 `--apply` 명령과 해시 잠금 파일로만 수행합니다([Environment Readiness](../../05.environment/0002-environment-readiness.md)).
- 검토된 보안 권고가 있는 의존성 수정은 심각도와 무관하게 대기 0일을 적용합니다([GitHub Repository Governance](../../03.process/0007-github-repository-governance.md)).

## Structure

검증·격리·전달 서브시스템은 네 개의 축으로 구성됩니다.

1. **모드 인식 명령 진입점 (`scripts/ws.sh`)**: `.project-template.json`의 `workspace_mode`를 읽어 템플릿 검증기와 파생 프로젝트 검사 스크립트를 분리 호출합니다.
2. **단계별·영향 기반 검증 엔진**: 작성·커밋·푸시·PR·병합·릴리스 단계마다 필요한 말단 검사만 선택하며, 단일 호출 안에서만 문서 색인과 Git 관측 컨텍스트를 공유합니다.
3. **격리 실행과 자원 승인 풀**: `scripts/lib/execution_resources.py`가 호스트 사용자 단위 승인 풀(최대 동시 실행 2, CPU 2, 메모리 8 GiB, 소유 디스크 4 GiB)과 `systemd` 사용자 스코프 한도를 집행합니다. 템플릿 `dev`의 격리 검증은 bubblewrap 샌드박스와 해시 잠금 가상 환경을 결합합니다.
4. **CI/CD 및 보안 전달 파이프라인**: PR 검사(읽기 전용), 통합 `dev` 푸시 시 보안 점검, 의존성 봇 PR 대기·권고 검사, 신뢰된 릴리스 준비·발행 워크플로와 CycloneDX 1.6 SBOM 생성.

### Building Blocks

| 구성 요소 | 위치 | 책임과 소유자 |
| --- | --- | --- |
| 워크스페이스 CLI 진입점 | `scripts/ws.sh` | `setup`, `verify-bootstrap`, `check`, `test`, `docs`, `tmp`, `lineage`, `design`, `intelligence`, `dispatch`, `bootstrap` 등의 정규 진입점 (Platform Engineer) |
| 공유 자원 승인 풀 | `scripts/lib/execution_resources.py` | 동시 실행 상한(2), CPU·메모리 cgroup 한도, 소유 디스크 감시와 고아 프로세스 복구 (Infra DevOps / Platform Engineer) |
| Git 커밋·푸시 훅 체인 | `.git/hooks/` (`pre-commit`, `commit-msg`, `pre-push`), `scripts/harness/protected-branch-push.py` | 스테이징 인덱스 검증, `.cz.toml` 커밋 문법 검사, 모든 ref 대상 보호 브랜치·강제 푸시·삭제 차단 (Platform Engineer) |

### Interfaces

| Interface | Producer | Consumer | Contract | Failure |
| --- | --- | --- | --- | --- |
| 변경 영향 계획 (파생) | `scripts/project/checks.py` | `pre-commit` 훅, `project-ci.yml`, 작성자 | 선택한 스택과 단계에 필요한 검사·이유 출력 | 필수 도구 부재·규칙 위반 시 실패 |
| 사전 조건 진단 | `ws.sh setup` | 사람, 에이전트, CI | 읽기 전용 보고; 도구 설치·파일 변경 금지 | 필수 도구 부재 시 누락 등급 명시 |
| PR 계획·결과 집계 | PR 워크플로 | PR 요약, 리뷰어, 병합 조건 | 항상 실행되는 요약이 모든 선택 결과와 유효 `N/A`를 실패·누락과 구분 | 미실행·실패·도구 부재는 완료 차단 |

## Runtime Behavior

### Normal Flow

1. **작성 단계**: 동작 변경은 영향받는 회귀 시험을 먼저 실패(RED)시키고 구현 후 통과(GREEN)를 확인합니다. 일반 문서 변경은 프로필·관계·링크·수명 주기 검사만 선택합니다.
2. **커밋·푸시 단계**: `pre-commit`은 스테이징된 인덱스 바이트에 대해 커밋 단계 선택 검사를 읽기 전용으로 실행하고, `commit-msg`는 `.cz.toml` 문법을 검사합니다. `pre-push`는 고유 래퍼를 통해 모든 푸시 ref와 삭제를 보호 규칙과 대조합니다.
3. **PR 단계**: 비공개 저장소는 자체 호스팅 일회용 러너, 공개 저장소는 GitHub 호스팅 러너에서 정확한 PR base-to-candidate diff를 기준으로 선택 검사를 실행합니다. 파생 프로젝트는 `project-ci.yml`의 `pr-triage`·`checks-<os>`를 실행하며, 워크플로 전체를 경로 필터로 건너뛰지 않고 워크플로 내부에서 선택합니다.
4. **통합·보안·평가 단계**: 통합 브랜치 병합 푸시는 PR 검사를 반복하지 않고 파생 프로젝트에서는 `merge-build` 등 통합 단계 검사를 수행합니다. 결정적 평가 검사(투영·스키마·무결성)는 PR·병합 단계에서 실행하고, 모델 호출 평가는 승인된 예산 규칙 아래에서만 실행합니다.

### Failure and Recovery

- 알 수 없는 영향이나 공유 계약 변경은 `changed` 선택이 보수적으로 전체 범위로 확장하며, 알려지지 않은 새 최상위 경로는 소유자 매핑이 추가될 때까지 실패합니다.
- 격리 실행이나 병렬 실행이 중단·강제 종료되면 `execution_resources.py`가 스코프 소유권과 프로세스 시작 정체성을 검증해 고아 프로세스와 임시 디렉터리를 회수하며, 정리가 불확실하면 용량 예약을 유지하고 블로커를 보고합니다.

## Quality Scenarios

### Scenarios

- **중복 없는 단계 커버리지**: 같은 입력에 대해 커밋·PR·통합 단계가 동일 회귀 시험을 불필요하게 반복하지 않으면서도, 건너뛸 수 있는 로컬 훅 결과를 PR이 신뢰하지 않습니다([Validation Lifecycle](../../04.quality/0007-validation-lifecycle.md)).
- **보안 수정 무대기**: 버전 업데이트는 대기 기간을 두되, 검토된 권고가 있는 보안 수정은 심각도와 무관하게 대기 0일로 통과합니다.
- **격리 경계 실측**: 격리 환경의 안전성은 설정 선언이 아니라 `selftest`의 긍정·부정 프로브 관측으로 증명합니다.

### Trade-offs

- **호스트 커널 공유와 OS 범위**: bubblewrap과 `systemd` 사용자 스코프는 호스트 커널을 공유하는 Linux 중심 구현이며, macOS·Windows 실호스트 격리와 병렬 풀은 미검증 상태입니다.
- **러너 격리 vs 저장소 선언**: 워크플로 파일과 러너 레이블은 실제 호스트·네트워크 격리를 증명하지 못하므로, 실격리 증거는 [운영 절차 허브](../../../05.operations/README.md)의 러너 운영 기록이 소유합니다.
- **비공개 요금제 제약**: 템플릿 저장소의 현재 GitHub 요금제에서는 서버 쪽 브랜치 보호와 필수 체크를 켤 수 없어 로컬 훅과 운영자 확인이 보완 통제로 남습니다.

## Decisions and Adoption

### Decisions

- [워크스페이스 결정 색인](../02.decisions/README.md)

### Adoption Boundaries

- [워크스페이스 통제 평면](./0001-workspace-control-plane.md)
- [Validation Lifecycle](../../04.quality/0007-validation-lifecycle.md)
- [Quality Standards](../../04.quality/0006-quality-standards.md)
- [Postflight](../../04.quality/0005-postflight.md)
- [CI/CD Workflow](../../03.process/0001-ci-cd-workflow.md)
- [Git Workflow](../../03.process/0006-git-workflow.md)
- [GitHub Repository Governance](../../03.process/0007-github-repository-governance.md)
- [Agent Environment](../../05.environment/0001-agent-environment.md)
- [Environment Readiness](../../05.environment/0002-environment-readiness.md)
- [운영 절차 허브](../../../05.operations/README.md)
