---
title: "GitHub Repository Surface"
version: "1.5.4"
type: "common/readme"
status: "active"
owner: "Infra DevOps"
updated: "2026-12-29"
scope: {"subject": "Project-Template", "layer": "workspace"}
---
# GitHub Repository Surface

## Surface Responsibility

### Purpose and Readers

이 디렉터리는 최소 구성의 언어 중립 governance template을 위한 GitHub 전용
metadata를 보관합니다. 기본 application stack을 전제하지 않고 저장소
governance를 설명하고 검증합니다.

루트에 README가 없으면 GitHub가 `.github/`에서 저장소 README를 찾기 때문에 이
파일의 이름은 `README.md`가 아니라 `repository-surface.md`입니다. 이곳에 README
이름의 파일을 하나 더 두면 그 역할을 두고 루트 index와 경쟁하게 됩니다.

#### Audience
workflow, check, GitHub metadata를 변경하는 infra 담당자와, 이 저장소가 선언한
GitHub 동작을 evidence로 인용하기 전에 확인해야 하는 agent를 대상으로 합니다.

### Inputs and Outputs

이곳이 소유하는 대상은 workflow, check helper, issue 및 pull request form, `CODEOWNERS`, security policy, workflow scanner 설정입니다.

AI instruction layer는 이곳이 소유하지 않습니다. 공통 authority는 `.agents/`에
있고, Claude와 Codex는 각자의 디렉터리에, Antigravity는 `.agents/` 안에
provider-native adapter를 둡니다.

## Contents

### Current Items

`workflows/`는 실행 topology를, `checks/`는 native helper를,
issue 및 PR form은 협업 입력을 제공합니다. 아래 Documents 표는 직접 구성 요소로
안내하고 Workflow Inventory는 실제 workflow consumer와 연결됩니다.

#### Documents

| Path | Purpose |
| --- | --- |
| `ISSUE_TEMPLATE/` | 구조화된 bug 및 feature request form |
| [PULL_REQUEST_TEMPLATE.md](./PULL_REQUEST_TEMPLATE.md) | PR 추적성, validation evidence, `Review Risk` 분류 및 의미 리뷰 체크리스트(자동화 검증 항목은 훅·CI에 위임) |
| [CODEOWNERS](./CODEOWNERS) | placeholder ownership map(CI·보안·전달 가드·계약 테스트 표면 포함)이며, `@your-org/*`가 교체될 때까지 비활성입니다 |
| [SECURITY.md](./SECURITY.md) | 취약점 보고 정책 |
| `dependabot.yml` | dependency update 일정, 그룹, native cooldown 구성 |
| `dependency-policy.json` | dependency cooldown 일수, 비어 있는 trusted allowlist, 봇 PR의 계정·branch·base·경로 범위 |

### Classification


하위 구분: issue·PR form은 협업 입력, `CODEOWNERS`·`SECURITY.md`·scanner 설정은 저장소
정책 파일입니다. 정본은 이 파일들 자체이며, 이 문서와 Workflow Inventory는 그 위치를
안내하는 비권위 기록입니다. 디렉터리 항목은 생성된 site index가 아니라 원본 저장소
위치를 가리킵니다.

## Workflow

### Create and Review


#### Authority Boundary
[GitHub Repository Governance](../docs/00.workspace/03.process/0007-github-repository-governance.md)는
branch protection, code owner, Actions 보안, token, secret 및 code scanning,
required check, AI instruction layer에 대한 Stage 00 authority입니다. 이 surface는
그 authority를 반영합니다.

이 안내서는 native file과 그 소비자를 설명할 뿐, 별도의 병렬 규칙 집합을 소유하지
않습니다. [CI/CD Workflow](../docs/00.workspace/03.process/0001-ci-cd-workflow.md)는 실행과
release 경계를,
[Environment Readiness](../docs/00.workspace/05.environment/0002-environment-readiness.md)는
전제 조건 분류를,
[Quality Standards](../docs/00.workspace/04.quality/0006-quality-standards.md)는
evidence와 조건부 application coverage를 소유합니다. validation profile은
명시적 pre-commit workflow와 별개로 각자의 전제 조건을 선택합니다.

#### Workflow Inventory

이 저장소의 workflow는 파생 프로젝트가 인테이크 뒤 선택한 스택에 맞춰 생성합니다.


#### Evidence Boundary
- inventory와 governance 문서는 의도한 GitHub 동작을 설명할 뿐이며, required check, branch protection, CODEOWNERS review 강제, environment, code scanning, secret scanning이 활성화되어 있음을 증명하지 않습니다.
- 로컬 검사 명령의 출력은 해당 checkout에서 저장소 로컬 명령이 어떻게 동작했는지만 증명합니다.
- hosted workflow evidence에는 GitHub Actions run/check 식별 정보가 있어야 합니다. server-side 강제를 주장하려면 저장소 설정 또는 API evidence가 있어야 합니다.
- derived project의 엄격한 검사는 placeholder가 교체되고 활성 stack manifest가 갖춰진 뒤에만 시작됩니다.
- 활성 stack의 coverage 기준은 프로젝트가 위험·baseline·측정 환경에 맞게 선언합니다. 기준을 강제하려면 자기 검사에 추가합니다.
- coverage 자동 탐색은 예제·템플릿·빌드 출력 경로를 제외합니다. 그 위치의 보고서를 의도적으로 사용할 때는 경로를 명시하며, producer가 이번 실행에서 생성한 보고서여야 합니다.

#### GitHub Governance Change Boundary
- workflow와 GitHub metadata 변경은 governed intake, 활성 stack manifest, template-extension task가 구체적인 stack을 선언하지 않는 한 stack 중립을 유지해야 합니다.
- 로컬 workflow validation은 저장소 파일의 동작만 증명하며, GitHub server-side branch protection, required check, environment protection, CODEOWNERS review 강제를 증명하지 않습니다.
- 승인으로 `.github/**` 편집을 허가할 수 있지만, 각 변경에는 여전히 소유 Spec Task evidence, 명시적인 risk note, 그리고 프로젝트가 선택한 스택의 검사를 통한 대응 검증이 필요합니다.
- 외부 skill의 CI/CD, Docker, deployment, secret 패턴은 adapter 입력입니다. 별도의 governed activation record 없이 clone 시점 secret, 기본 deployment 대상, stack 전용 job을 base template에 추가해서는 안 됩니다.

#### Working Agreement
서술형 inventory를 실제 workflow 파일과 일치하게 유지합니다.
빠진 행과 틀린 classification이 없는지 확인하며,
workflow topology와 실행은 YAML과 해당 script가 계속 소유합니다.


### Change and Retirement

이 안내서는 상태 전이나 승격 절차를 따로 두지 않습니다. workflow나 GitHub metadata 변경은 위 Working Agreement의 검증을 거쳐 담당 Task의 관측 증거로 닫히며, 더 이상 소비자가 없는 항목은 Workflow Inventory와 Documents 표에서 함께 제거합니다.

## Related Documents

### Upstream and Downstream

이 surface의 변경은 담당 Task가 소유하며, 실제 hosted 동작과 운영 의무는 각 프로젝트의 [Operations](../docs/05.operations/README.md)에서 정하고 관측으로 확인합니다.

### Policy and Templates

- CI/CD 및 infrastructure 소유권: [`.agents/roles/infra-devops.md`](../.agents/roles/infra-devops.md)
- 승인 경계: [`docs/00.workspace/04.quality/0001-approval-boundaries.md`](../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- Git workflow 및 PR 정책: [`docs/00.workspace/03.process/0006-git-workflow.md`](../docs/00.workspace/03.process/0006-git-workflow.md)
- GitHub 저장소 governance: [`docs/00.workspace/03.process/0007-github-repository-governance.md`](../docs/00.workspace/03.process/0007-github-repository-governance.md)
