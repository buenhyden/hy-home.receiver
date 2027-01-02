---
doc_id: "DIR-README-GITHUB"
title: ".github 디렉토리 역할 및 목적"
doc_type: "directory-readme"
status: "active"
version: "1.0.0"
language: "ko"
owner: "hy-home.receiver"
created_at: "2027-01-03"
updated_at: "2027-01-03"
supersedes: []
related_specs: []
related_adrs: []
---
# `.github/`

## 1. Purpose & Responsibility (역할 및 목적)

GitHub Actions 계층형 CI/CD 워크플로우, 코드 소유권(`CODEOWNERS`), 보안 취약점 제보 정책(`SECURITY.md`), 의존성 봇 PR 정책(`dependency-policy.json`)을 관리하는 원격 협업·자동화 진입 디렉토리입니다.

## 2. Scope & SSOT Boundaries (포함 대상 및 배제 경계)

- **포함 대상 (In Scope)**:
  - `workflows/project-ci.yml` (PR 트리아지, 0토큰 하네스 게이트, 영향 경로 필터링 Windows 검사, Main 병합 Build Once)
  - `workflows/nightly.yml` (야간 거버넌스·문서 위생·Continuous Evals·주간 코드화 드라이런·LCOV 커버리지)
  - `CODEOWNERS`, `SECURITY.md`, `dependency-policy.json` (POL-02 High/Critical 전용 0일 보안 우회)
- **배제 경계 (Out of Scope)**:
  - 로컬 검증 로직 본체는 `scripts/ci-runner.mjs`·`scripts/verify-fast.mjs`가 소유하며 워크플로우는 이를 호출만 합니다.
  - 퍼블릭 저장소이므로 개인 디자인 시스템(`@buenhyden/design-system`) 번들 결과물(`src-tauri/target`, `frontend/dist`)은 캐시하거나 아티팩트로 업로드하지 않습니다.

## 3. Key Entry Points & Structure (핵심 진입점 및 하위 구성)

| Path | Responsibility |
| :--- | :--- |
| `workflows/project-ci.yml` | PR 트리아지·네이티브 하네스 게이트·영향 기반 Windows 검사·Main 병합 빌드 |
| `workflows/nightly.yml` | 매일 03:00 KST 거버넌스·Eval·커버리지·전체 회귀 검사 |
| `CODEOWNERS` | 거버넌스·보안·제품 경로별 소유자 지정 |
| `dependency-policy.json` | 봇 PR 식별 및 High/Critical 0일 보안 업데이트 정책 |
| `SECURITY.md` | 보안 취약점 보고 및 시크릿 유출 대응 지침 |

## 4. Verification & Governance Links (검증 명령 및 관련 거버넌스 문서)

- **로컬 검증 명령**: `npm run verify:fast`, `npm run test:harness`, `node scripts/dependency-bot-pr.mjs --classify`
- **관련 거버넌스**: [CI/CD Workflow](../docs/00.workspace/03.process/0001-ci-cd-workflow.md), [GitHub Repository Governance](../docs/00.workspace/03.process/0007-github-repository-governance.md), [Root AGENTS](../AGENTS.md)
