---
title: "Project Test Surface"
version: "1.7.0"
type: "common/readme"
status: "active"
owner: "QA Inspector"
updated: "2027-01-02"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
---
# Project Test Surface

## Surface Responsibility

### Purpose and Readers

이 디렉터리는 파생 애플리케이션의 선언된 스택이 소유하는 테스트를 담습니다. 베이스 템플릿은
애플리케이션 동작을 선언하지 않으므로 애플리케이션 테스트에 대해서는 README 경계만 함께 배포합니다.


#### Audience
테스트를 배치하는 파생 프로젝트의 관리자, 그리고 실패한 검사가 어느 트리에 속하는지
판단하는 에이전트.

### Inputs and Outputs

여기서 소유하는 것:

- `application/`: 스택이 선언된 뒤 파생 프로젝트의 단위, 통합, 컴포넌트, 엔드투엔드
  테스트.
- `native-harness.test.mjs`: Node 26 ESM 네이티브 하네스(레이아웃 게이트, PreToolUse 3계층 보안, Stop 자가 치유, 세션/메모리/OTel/오프로드, 16개 Golden Eval, Anti-Tampering) 검증 시험. `npm run test:harness`로 실행합니다.
- `native-ci-and-security.test.mjs`: `ci-runner.mjs`, `dependency-bot-pr.mjs`(High/Critical 0일 우회), `eval-diff-coverage.mjs`, 네이티브 시크릿 스캔 및 `secret-scan-allowlist.json` fail-closed 검증 시험. `npm run test:harness`로 실행합니다.

프로덕션 코드는 어느 테스트 트리도 임포트해서는 안 됩니다.


## Contents

### Current Items

이 디렉터리는 아래 Documents에 나열된 직접 하위 경로로 구성됩니다.

#### Documents

| Path | Purpose |
| --- | --- |
| [AGENTS.md](./AGENTS.md) | AI 에이전트용 폴더 라우트 |
| [CLAUDE.md](./CLAUDE.md) | Claude가 같은 폴더의 `AGENTS.md`를 읽게 하는 import |
| [application](./application/) | reserved |
| [native-harness.test.mjs](./native-harness.test.mjs) | Node 26 ESM 네이티브 하네스·훅·세션·메모리·Eval 단위 시험 |
| [native-ci-and-security.test.mjs](./native-ci-and-security.test.mjs) | Node 26 ESM CI 러너·보안 봇 PR·커버리지·시크릿 스캔 단위 시험 |

### Classification

`application/`(예약)은 파생 프로젝트 테스트 트리이며, 그 정본 경계는 위 Inputs and Outputs와 아래 Authority Boundary가 기록합니다.

## Workflow

### Create and Review

애플리케이션 테스트를 실행 가능하게 만드는 스택 매니페스트와 함께 `application/`
아래에 추가하고, 선택된 스택이 제공하는 검사 명령으로 실행합니다.
AI 에이전트의 검사 선택과 기록 절차는 [AGENTS.md](./AGENTS.md)가 안내합니다.



#### Authority Boundary

[Quality Standards](../docs/00.workspace/04.quality/0006-quality-standards.md)가
커버리지 임계값, 필요한 테스트 유형, 건너뛰었거나 사용할 수 없는 검사는 통과가 아니라는
규칙을 소유합니다.
[Project Initialization Intake](../docs/00.workspace/03.process/0008-project-initialization-intake.md)가
그 요건들이 언제부터 적용되는지를 소유합니다.

커버리지 강제는 활성 스택이 있고 프로젝트가 커버리지 검사를 쓰기로 했을 때만
적용됩니다. 그 전까지 커버리지 검사는 통과했다고 보고하는 대신 적용되지
않았다고 보고합니다.

### Change and Retirement

`application/`은 파생 프로젝트가 스택 매니페스트를 선언하면 예약 상태에서 활성 상태로 전환됩니다. 그 전까지는 이 디렉터리에서 전이할 항목이 없습니다.

## Related Documents

### Upstream and Downstream

실패한 검사가 어느 트리에 속하는지는 이 색인이 안내하며, 실행 절차는 아래 Policy and Templates의 문서와 [Scripts and Utilities](../scripts/README.md)가 이어받습니다.

### Policy and Templates

- [Quality Standards](../docs/00.workspace/04.quality/0006-quality-standards.md)
- [Project Initialization Intake](../docs/00.workspace/03.process/0008-project-initialization-intake.md)
- [CI/CD Workflow](../docs/00.workspace/03.process/0001-ci-cd-workflow.md)
- [Scripts and Utilities](../scripts/README.md)
