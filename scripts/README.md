---
title: "Scripts & Utilities"
version: "3.10.46"
type: "common/readme"
status: "active"
owner: "Docs Governance"
updated: "2027-01-02"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
---
# Scripts & Utilities

> 활성 최소 거버넌스 자동화, 검증 검사, 저장소 유틸리티.

## Surface Responsibility

### Purpose and Readers

`scripts/`는 이 프로젝트의 활성 자동화 서페이스입니다. 거버넌스, 문서, CI 검증, 보안 검사, 선택적 저장소 인텔리전스를 위해 스크립트를 재사용 가능하게 유지합니다. 스택별 스타터와 클라우드/배포 실험은 Stage 00 예제 수용(example-admission) 계약을 통해서만 `examples/`에 들어갈 수 있으며, 결코 활성 프로젝트 디스커버리 입력이 되지 않습니다.

부트스트랩과 릴리스 준비는 변경 전에 폐기된(retired) 런타임 네임스페이스를 거부합니다.
릴리스 준비는 자신의 생략 목록을 도출하는 동안 예제 수용을 한 번 검증하며,
배포(distribution) 검증은 결과 파일시스템을 별도로 검사합니다. 이 라이프사이클
검사들은 선택된 검사 프로파일을 대체하지도, 네이티브 프로바이더 실행을
증명하지도 않습니다.

#### Audience
이 색인은 어떤 스크립트가 활성 상태인지 추측하지 않고도 저장소 자동화를 실행, 검증,
갱신해야 하는 인간과 에이전트를 위한 것입니다.

### Inputs and Outputs

#### In Scope

- 활성 `ws` 명령과 그것이 호출하는 스크립트.
- 명시적 문서와 검증 커버리지를 갖춘 직접 헬퍼 명령.
- 활성 GitHub 워크플로가 사용하는 CI 전용 스크립트.
- 스크립트 인벤토리 규칙.

#### Out of Scope

- 파생 프로젝트를 위한 애플리케이션 스택 스캐폴딩(scaffolding).
- 소유자가 없는 호환성 래퍼(wrapper)나 투기적(speculative) 자동화.
- 설정 명령이 도구를 설치하거나 환경을 변경하는 것.

## Contents

### Current Items

이 디렉터리는 아래 Documents에 나열된 직접 하위 경로로 구성됩니다.

#### Documents
각 디렉터리는 그것을 호출하는 주체와 그것이 변경할 수 있는 대상에 따라 이름이
붙습니다. 스크립트는 자신이 다루는 주제가 아니라 자신을 받아들이는 계약을 가진
디렉터리에 속합니다.

| Path              | Purpose                                                                                      |
| :---------------- | :-------------------------------------------------------------------------------------------- |
| [AGENTS.md](./AGENTS.md) | AI 에이전트용 폴더 라우트 |
| [CLAUDE.md](./CLAUDE.md) | Claude가 같은 폴더의 `AGENTS.md`를 읽게 하는 import |
| [verify-fast.mjs](./verify-fast.mjs) | Node 26 ESM 루트 빠른 검증 게이트(`npm run verify:fast`) |
| [ci-runner.mjs](./ci-runner.mjs) | Node 26 ESM CI·커밋·PR 트리아지·영향 경로 기반 검사 실행기 |
| [dependency-bot-pr.mjs](./dependency-bot-pr.mjs) | 의존성 봇 PR 검증기(High/Critical 0일 우회, `automerge: false`) |
| [eval-diff-coverage.mjs](./eval-diff-coverage.mjs) | 리스크 가중 PR Diff Coverage 평가기(Rust LCOV + Vitest V8) |
| [render-projections.mjs](./render-projections.mjs) | Antigravity·Claude·Codex 프로바이더 투영 생성 및 드리프트 검사 |
| [anti-tampering.mjs](./anti-tampering.mjs) | 테스트 무력화·린트 우회·외부 런타임 스크립트 주입 탐지기 |
| [eval-harness.mjs](./eval-harness.mjs) | 16개 도메인 Golden Eval 지속 평가 러너 및 회귀 비교기 |
| [worktree-runner.mjs](./worktree-runner.mjs) | 크로스-OS `.worktrees/` 병렬 실행기(`max_parallel_agents` 강제) |
| [clean-workspace-tmp.mjs](./clean-workspace-tmp.mjs) | `.workspace-tmp/` 세션 및 루트 디렉터리 완전 삭제 유틸리티 |
| [install-git-hooks.mjs](./install-git-hooks.mjs) | 네이티브 Node 26 Git 훅 설치 유틸리티 |
| [hooks/](./hooks/) | Antigravity·Claude·Codex 공통 세션·가드레일·자가 치유 훅 러너 |
| [ws.sh](./ws.sh)           | 유일한 워크스페이스 진입점(entry point).                                                          |
| [lib/](./lib/)            | 공유 모듈. 진입점이 아니며, 직접 호출되지 않습니다.                                                  |
| [setup/](./setup/)          | 워크스페이스 라이프사이클: 환경 설정, 부트스트랩, 릴리스 준비.                                    |
| [docs/](./docs/)           | 문서 색인 유지 보수.                                                    |
| [harness/](./harness/)        | 에이전트 런타임 디스패치와 그것이 소비하는 아티팩트.                                              |
| [project/](./project/)        | 이 프로젝트가 선택한 스택 검사·비밀값 스캔·PR 트리아지 실행기(`checks.py`). |

### Classification



`scripts/**` 아래의 파이썬 파일은 800줄 미만을 유지합니다.
한도를 넘는 파일은 왜 여전히 하나의 파일이어야 하는지를 예외로 기록하고, 더는
한도를 넘지 않으면 그 예외를 제거합니다. 구조적 이유가 아니라 기록된 부채(debt)인 예외는
그렇게 명시하고, 소유자와 그것을 해소하는 조건을 함께 적습니다. 파일은 줄 수를
맞추기 위해서가 아니라 그 자체의 구조가 요구할 때 분리됩니다.

## Workflow

### Create and Review

- 대상 스크립트가 존재하고 여기에 활성 상태로 등록되어 있지 않으면 `ws` 명령을 추가하지 않습니다.
- 최종 인계(handoff)는 현재 변경에 적용되는 워크스페이스 계약과 고유한 보안 검사, 실행한 로컬 훅의 실제 결과를 보고합니다. 구현 수용에서 완료한 전체 시험을 같은 입력으로 다시 실행하지 않으며, 미실행 또는 `N/A`를 통과로 기록하지 않습니다.
- `ws dispatch`는 브랜치를 만들거나, Task 파일을 스캐폴딩하거나, 머신 특정 링크를 내보내서는 안 됩니다.
- 생성된 인텔리전스와 SBOM 부재-보고(absence-report) 아티팩트는 초기화된 메타데이터나 저장소 컨텍스트에서 프로젝트 아이덴티티를 도출해야 합니다. 개인 경로나 재사용 가능한 체크아웃 이름을 생성된 증거에 하드코딩하지 않습니다.
- `ws setup`으로 도구를 설치하거나 런타임 환경을 만들지 않습니다. 대신 `docs/00.workspace/05.environment/0002-environment-readiness.md`에서 핵심, 선택된 프로파일 검증, 명시적 워크플로, 선택적, 조건부 전제 조건 클래스를 보고합니다.
- Node.js/Express.js, Python/Django/FastAPI, React/Next.js, React Native, Flutter, 데이터 분석 파이썬, 테스트/QA, GitHub Actions 도구는 인테이크가 활성화할 때까지 조건부 스택 프로파일로 취급합니다.
- 스택별 스크립트는 조건부로 유지하거나 examples로 옮깁니다.
- 현재 소유자, 직접 명령, 검증기 커버리지가 없는 한 호환성 래퍼를 활성 `scripts/`에 유지하지 않습니다.

#### 명령 오류와 모드

알 수 없는 명령이나 지원되지 않는 인자는 어떤 대상도 실행하기 전에 종료 코드
2로 종료합니다. 포매팅은 검사 옵션을 받지 않고 파일을 수정합니다. 읽기 전용 검사는
선택된 스택의 검사를 사용합니다. `ws check`, `ws test`는 먼저
`.project-template.json`의 `workspace_mode`를 읽습니다. 모드가 없거나 알 수 없으면,
`derived`에서 `scripts/project/checks.py`가 없으면 통과로 넘기지 않고 오류 메시지와 함께 0이 아닌
코드로 종료합니다. `template` 분기는 `dev`에만 있어 `main`의 `ws.sh`는 그 경로를
부르지 않고, `main`에서 `template` 모드로 실행하면 종료 코드 2로 거부합니다.

```bash
bash scripts/ws.sh help
```




#### Active Workspace Commands

`scripts/ws.sh`는 다음 활성 명령만 노출합니다:

| Command            | Purpose                                                                        |
| :----------------- | :----------------------------------------------------------------------------- |
| `setup`            | 도구를 설치하거나 파일을 쓰지 않고, 이 프로젝트의 검사와 빌드에 필요한 도구가 있는지 보고합니다. |
| `check`            | 초기화한 프로젝트에서 생성된 `scripts/project/checks.py run`을 실행합니다. 기본은 `--stage pr`이고, 인자를 주면 그대로 전달합니다. |
| `test`             | 초기화한 프로젝트에서 `scripts/project/checks.py run --stage push`로 시험을 실행합니다. |
| `verify-bootstrap` | 초기화가 적은 파생 작업 공간의 정체성을 확인합니다. |
| `lineage`          | 프로젝트가 시작한 템플릿 판을 보여 주거나 다른 판과 비교합니다. 파일을 바꾸지 않습니다. |
| `design`           | 쓰는 디자인 시스템 판을 배포된 판과 비교하거나(`status`) 새 판으로 올립니다(`upgrade`). 올린 변경은 커밋하지 않고 검토하게 둡니다. |
| `tmp`              | 세션의 임시 폴더를 만들거나 정리합니다. 정리는 `--apply` 전에는 보여 주기만 합니다. |
| `intelligence`     | 저장소 인텔리전스 아티팩트를 생성합니다.                                          |
| `dispatch`         | 무시되는 일시적 서브에이전트 디스패치 패킷을 만듭니다.                            |
| `bootstrap`        | 새 프로젝트를 위해 템플릿을 개인화(personalize)합니다.                            |
| `help`             | 명령 목록을 표시합니다.                                                          |


#### Script Inventory

`Status` 열과 보유 근거(retention basis) 마커의 뜻은 아래와 같습니다.
인벤토리에 있다는 것은
스크립트가 소유되고 연결되어 있음을 의미하며, 그 자체로 그 스크립트가 베이스
템플릿에서 항상 활성 상태임을 증명하지는 않습니다.

- `active-ws`: `scripts/ws.sh`를 통해 연결되어 있으므로 **Basis: ws consumer**로 보유됩니다.
- `active-ci`: 검사 명령 밖에서 활성 GitHub 워크플로가 호출하므로 **Basis: CI consumer**로 보유됩니다.
- `active-direct`: 인간이나 에이전트가 문서화된 직접 명령을 의도적으로 호출하므로 **Basis: documented direct governance use**로 보유됩니다.
- `reserved-direct`: 로컬 훅이나 향후 직접 사용 조건에 명시적 소유자와 검증 경로가 있을 때만 **Basis: reserved direct use**로 보유됩니다.
- `optional-example`: 활성 `scripts/` 밖에 보유되며, 활성 워크플로나 `ws.sh`가 이를 요구해서는 안 됩니다.
- **Basis: derived-project conditional value**는 이 베이스 템플릿에서는 깔끔하게 건너뛸 수 있지만, 파생 프로젝트가 문서, 의존성, 컨테이너, 스택 매니페스트를 추가한 뒤 활성화되는 스크립트를 표시합니다.

현재 감사 결과: `scripts/` 안에 소유자가 없거나 연결되지 않은 추적 `.sh`/`.py`
파일은 없습니다. 조건부 무동작(no-op) 동작은 삭제 신호가 아니라 받아들여진 템플릿
준비도 오버헤드입니다.
`scripts/**/__pycache__/**`, `*.pyc`, `*.pyo`와 같이 추적되는 생성된 캐시
아티팩트는 로컬에 무시되는 캐시 파일이 존재하더라도 무효입니다.

| Status        | Script                              | Purpose                                                                                                                                                                                                                   |
| :------------ | :---------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| active-ws | `lib/release_inventory.py` | Basis: ws consumer. 파생 skeleton이 남기는 README·라우터와 bootstrap reset·release preview가 비우는 폴더 목록의 유일한 정본이며 검증·QA 코드를 import하지 않습니다. |
| active-ws | `lib/retired_roots.py` | Basis: ws consumer. 워크스페이스에 남으면 안 되는 퇴역 루트 목록의 유일한 정본이며, bootstrap은 변경 전에 이를 확인합니다. |
| active-ws | `lib/json_layout.py` | Basis: ws consumer. 패키지를 설치하기 전에 JSON을 쓰는 bootstrap과 역할 투영 스크립트가 import하는 direct helper. 포매터를 부를 수 없는 때에 같은 모양으로 쓰게 하는 유일한 함수입니다. |
| active-direct | `lib/runtime_json.py` | Basis: documented direct governance use. memory_lifecycle.py(memory-store.py)가 import하는 direct helper. 배포 runtime이 쓰는 엄격한 JSON 읽기(UTF-8, 중복 키·비유한 상수 거절)이며 검증·QA 코드를 import하지 않습니다. |
| active-direct | `lib/workspace_platform.py` | Basis: documented direct governance use. 기억·capture·brief·identity가 import하는 direct helper. 운영체제 차이(디렉터리 기준 열기, 잠금, SQLite 고정, 프로세스 tree 종료)를 하나로 모으고, POSIX에서는 기존 호출 그대로, Windows에서는 검증된 경로로 동작하며 보장할 수 없는 작업은 거절합니다. |
| active-direct | `lib/platform_scheduler.py` | Basis: documented direct governance use. `session-analysis.py install-timer`가 import하는 direct helper. systemd user timer, macOS LaunchAgent, Windows Task Scheduler에 같은 설치·상태·1회 실행·중지·제거를 제공하고 자기 작업만 다룹니다. |
| active-direct | `lib/runtime_task_context.py` | Basis: documented direct governance use. session-analysis가 import하는 direct helper. 현재 Task의 ID·상위·scope·선언 status만 front matter에서 읽는 runtime projection이며 증거·인수 판정은 하지 않습니다. |
| active-direct | `lib/providers.py` | Basis: documented direct governance use. native-request-brief.py와 request_brief.py가 import하는 direct helper. codex, claude, antigravity provider 등록부이며 Gemini CLI와 모델명을 Antigravity로 받지 않습니다. |
| active-direct | `lib/question_ledger.py` | Basis: documented direct governance use. workspace-admission.py가 import하는 direct helper. Task 하나의 질문 예산 원장(worktree를 Task에 결속, Task 이전 질문은 현재 요청에 기록하고 결속 때 옮김, 질문 항목별 예약·발화·답변·unknown 상태, 잠금 아래 원자적 예약)을 관리합니다. |
| active-direct | `lib/request_brief.py` | Basis: documented direct governance use. native-request-brief.py와 validate-handoff.py가 import하는 direct helper. 현재 요청 판본, Task 범위와 입력 해시를 대조하는 인계 공용 모듈입니다. |
| active-ws | `lib/document_index_validation.py` | Basis: ws consumer. 등록된 역할별 H3 탐색 표의 경계와 열을 검증합니다. |
| active-ws | `lib/document_scalar_validation.py` | Basis: ws consumer. 기존 frontmatter scalar 형식 검증을 공유합니다. |
| active-ws | `lib/registry_role_graphs.py` | Basis: ws consumer. 선택한 세대의 역할별 상태와 직접 전이를 검증합니다. |
| active-ws | `lib/role_core.py` | Basis: ws consumer. 채택한 공통 문서 역할 core 스냅숏을 고정 digest로 읽고, core에 바인딩된 프로파일의 절·표가 core 역할과 같은지 검사합니다. |
| active-ws | `lib/registry_initial_status.py` | Basis: ws consumer. 명시한 초기 상태가 실제 등록 양식의 시작값과 같은지 확인합니다. |
| active-ws | `lib/task_cancellation.py` | Basis: ws consumer. 기존 취소 사유·승인·기준 인계의 닫힌 증거를 검증합니다. |
| active-ws | `lib/task_generation7.py` | Basis: ws consumer. generation 7 Task의 실제 증거·수용·완료를 해석합니다. |
| active-ws | `lib/task_generation7_applicability.py` | Basis: ws consumer. 정확한 기준에 결속된 적용성·범위 처분을 확인합니다. |
| active-ws | `lib/task_generation7_contributions.py` | Basis: ws consumer. 단일 수용 owner가 인용한 다른 Task의 실제 RED·GREEN과 보존 이력을 확인합니다. |
| active-ws | `lib/task_generation7_items.py` | Basis: ws consumer. 완료 item의 수용과 보존 증거를 검증합니다. |
| active-ws | `lib/task_generation7_rows.py` | Basis: ws consumer. 새 Task 표의 닫힌 열과 escaped pipe를 파싱합니다. |
| active-ws | `lib/task_generation7_locations.py` | Basis: ws consumer. 현행·선택 리비전의 증거 링크와 실제 anchor를 확인합니다. |
| active-ws | `lib/task_promotion.py` | Basis: ws consumer. 선택한 세대의 단일 통합 Task 승격 기록을 현재·역사 입력에서 확인합니다. |
| active-ws | `lib/workspace_documents.py` | Basis: ws consumer. 문서 폴더의 식별자 접두사와 종류 표, 그리고 경로와 type으로 profile을 고르는 함수를 검증기가 공유합니다. |
| active-ws | `lib/policy_paths.py` | Basis: ws consumer. 워크스페이스 정책 평면으로 옮긴 정책의 이전 경로를 현재 경로로 대응시켜, 역사 기록을 읽는 수명주기 승인·승격·경로 검사가 그대로 해석하게 합니다. |
| active-ws | `lib/task_rebase_v7.py` | Basis: ws consumer. 소유자가 검토한 Generation 7 재기준 행으로 완료 Task의 증명 commit을 옮깁니다. |
| active-ws     | `setup/bootstrap-project.sh`              | Basis: ws consumer. `ws bootstrap`의 얇은 호출자로, `setup/bootstrap-project.py`를 실행합니다. |
| active-ws     | `setup/bootstrap-project.py`              | Basis: ws consumer. 단일 부트스트랩 coordinator입니다. `--intake-file` JSON 또는 플래그를 인테이크 계약과 스택 recipe 카탈로그로 검증하고 변경 전에 거부하며, `--help`는 아무것도 바꾸지 않습니다. 같은 인테이크 재실행은 변경 없이 종료하고, 트랜잭션(`setup/lib/bootstrap-transaction.sh`)을 실행합니다. 검증·QA 코드는 호출하지 않습니다. |
| active-ws     | `setup/verify-bootstrap.sh`               | Basis: ws consumer. `ws verify-bootstrap`으로 부트스트랩이 쓴 workspace identity가 `derived`인지만 확인하는 runtime 자체 검사입니다. 프로젝트의 전체 검사는 맡지 않습니다. |
| active-ws     | `setup/lib/bootstrap-common.sh`           | Basis: ws consumer. source 전용 부트스트랩 파일시스템 안전성, 원자적 게시, 공유 변환 헬퍼를 제공합니다. 직접 실행은 거부됩니다. |
| active-ws     | `setup/lib/bootstrap-documents.sh`        | Basis: ws consumer. source 전용 부트스트랩 문서 선택, 플레이스홀더 변환, 스테이지 초기화, 등록된 Requirement Package 생성을 담당합니다. 직접 실행은 거부됩니다. |
| active-ws     | `setup/lib/bootstrap-identity.sh`         | Basis: ws consumer. setup이 소유하는 아이덴티티 CLI를 위한 source 전용 부트스트랩 아이덴티티 검증 및 전환 어댑터입니다. 직접 실행은 거부됩니다. |
| active-ws     | `setup/lib/bootstrap-rollback.sh`         | Basis: ws consumer. source 전용 부트스트랩 잠금, 트랜잭션 스냅숏, 롤백, 정리 라이프사이클을 담당합니다. 직접 실행은 거부됩니다. |
| active-ws     | `setup/lib/bootstrap-transaction.sh`      | Basis: ws consumer. source 전용 부트스트랩 트랜잭션입니다. 템플릿 워크스페이스를 개인화하고 아이덴티티를 원자적으로 `derived`로 전환하며, 실패 시 부트스트랩 이전 트리를 복원합니다. 직접 실행은 거부됩니다. |
| active-ws     | `setup/lib/project_intake.py`             | Basis: ws consumer. 인테이크 계약 검증과 생성: 공개 범위별 LICENSE·보안 채널, 선택 스택의 파일·binding·`scripts/project/checks.py`·`project-ci.yml`, 질문 예산 시드, 인테이크 기록을 트랜잭션 안에서 씁니다. |
| active-ws     | `setup/lib/project_ci.py`                 | Basis: ws consumer. 파생 프로젝트의 OS별 CI workflow를 생성합니다. JVM 프로파일의 JDK 설정(공개 프로젝트는 고정된 setup-java, 비공개 self-hosted runner는 JDK 요구 확인), 디자인 시스템 패키지의 설치 단계, 플러그인의 태그 기반 릴리스 workflow를 포함합니다. |
| active-ws     | `setup/lib/project_runner.py`             | Basis: ws consumer. 파생 프로젝트의 검사 실행기(`scripts/project/checks.py`) 템플릿을 생성합니다. 호스트 한정 검사, 선택한 detect-secrets 검사, 디자인 파일 검사와 디자인 시스템 가드, Gradle wrapper 생성, 플러그인의 버전 일치 검사를 포함하며 건너뛰기 옵션은 없습니다. |
| active-ws     | `setup/lib/design_local.py`               | Basis: ws consumer. 디자인 시스템으로 `none`을 고른 프로젝트에 디자인 값 파일 하나를 쓰고 첫 화면이 읽게 하며, `other`를 고른 프로젝트의 패키지를 `package.json`에 더합니다. |
| active-ws     | `setup/lib/design_starter.py`             | Basis: ws consumer. 화면이 있는 Next.js·Electron·Expo 프로젝트에 디자인 시스템의 시작 예제를 고정된 커밋에서 받아 테마와 레시피에 맞춥니다. 받지 못하면 초기화는 끝나고, `add` 명령이 나중에 같은 일을 하며 초기화 뒤에 바뀐 파일은 덮어쓰지 않습니다. |
| active-ws     | `setup/lib/design_version.py`             | Basis: ws consumer. `ws.sh design`이 부릅니다. 쓰는 디자인 시스템 판을 배포된 판과 비교하고, 패키지 두 개·소비자 설정·잠금 파일을 함께 올립니다. 단계 하나라도 실패하면 모두 되돌리며, 확인하지 못한 것을 최신이라고 하지 않습니다. |
| active-ws     | `setup/lib/project_design.py`             | Basis: ws consumer. 인테이크가 화면 유무(`project.has_ui`)를 적지 않았거나 서로 어긋나면 변경 전에 거절하고, 화면이 있는 프로젝트에만 위임형 `DESIGN.md`와 디자인 시스템 소비자 설정을 만듭니다. `check` 명령은 생성 실행기가 불러, 화면이 없는 프로젝트나 폴더에 디자인 파일이 있으면 실패합니다. |
| active-ws     | `setup/lib/project_fit.py`                | Basis: ws consumer. 초기화가 스택을 만든 뒤 부르며, 문서의 `only:이름` 표시를 읽어 고르지 않은 언어, 화면, Git 전략의 규칙을 지우고, 필요 없는 역할과 Skill 자료를 어댑터, 색인과 함께 빼고, README에 고른 값을 적습니다. 표시가 틀리거나 문장 안의 링크가 끊기면 실패하고 초기화가 되돌립니다. |
| active-ws     | `setup/lib/project_plugin.py`             | Basis: ws consumer. `plugin` 목적의 닫힌 플러그인 종류(`project.plugin.kind`)와 호스트 변형을 목적 카탈로그에서 골라, 종류에 필요한 호스트 필드 누락·지원하지 않는 레시피·프레임워크 조합을 변경 전에 거절하고, 종류의 검사·툴체인을 바인딩에 더하며 생성 실행기의 버전 일치 검사·릴리스 빌드 설정을 만듭니다. |
| active-ws     | `setup/lib/project_purpose.py`            | Basis: ws consumer. 인테이크의 `project.purpose_id`를 목적 카탈로그(`project-purpose-catalog.json`)와 대조해 알 수 없는 목적·스택 없는 목적·지원하지 않는 스택 조합·생태계 중복 monorepo를 변경 전에 거절하고, 선택 레시피에 목적의 계층 폴더를 더하거나 `apps/<recipe_id>/` 아래로 파일과 binding 경로를 옮깁니다. |
| active-ws     | `setup/lib/project_security.py`           | Basis: ws consumer. 인테이크의 공개 범위와 보안 채널에 맞춰 파생 프로젝트의 `.github/SECURITY.md`에 취약점 신고 절을 씁니다. |
| active-ws     | `setup/lib/project_updates.py`            | Basis: ws consumer. 인테이크가 고른 스택의 패키지 관리자마다 `.github/dependabot.yml`의 갱신 항목을 만들고, 봇이 바꿀 수 있는 파일을 `.github/dependency-policy.json`에 적습니다. 사용자가 이미 고친 파일은 그대로 둡니다. |
| active-ws     | `setup/lib/project_strategy.py`           | Basis: ws consumer. 파생 프로젝트(`workspace_mode: derived`)의 Git 전략(`git-flow-lite` 기본·`github-flow`·`trunk-based`), 배포 승격 모드(`deploy_environment`), 비중복 pre-commit 훅 설정, 전략별 PR 템플릿, `CODEOWNERS` 경로, `CONTRIBUTING.md` 브랜치·리뷰 섹션, 그리고 5단계 비중복 `project-ci.yml` 잡 구성을 생성합니다. |
| active-ws     | `setup/project-template-identity.py`      | Basis: ws consumer. 워크스페이스 아이덴티티 조회, 이름 검증, 원자적 전환을 위해 setup이 소유하는 공개 인자 파서입니다. |
| active-direct | `lib/diagnostic_secrets.py`             | Basis: documented direct governance use. capture_events.py(session capture)가 import하는 direct helper. 워크스페이스 검증과 로컬 진단 편집이 공유하는 정규 자격 증명 패턴 레지스트리입니다. |
| active-direct | `harness/validate-handoff.py` | Basis: documented direct governance use. direct command(직접 명령)로 현재 Spec Task의 명시적 assignment 및 승인 영수증과 Git·파일 해시를 비교하여 일시적 handoff 생성·수락을 검사합니다. 수신자의 현재 인간 승인 비교는 별도 확인입니다. |
| active-direct | `harness/native-request-brief.py` | Basis: documented direct governance use and provider hook consumer. UserPromptSubmit이 호출하는 direct command(직접 명령)로 두 공급자 입력을 기존 4필드 현재 요청에 매핑하고 private 파일과 공용 브리핑 절차를 context로 전달합니다. 원문 저장·표시 완료·승인 판정은 하지 않습니다. |
| active-direct | `harness/workspace-admission.py` | Basis: documented direct governance use and provider hook consumer. A direct command. Claude·Antigravity PreToolUse/PostToolUse 후크가 실행하는 direct command로, Task 질문 예산과 첫 쓰기 admission을 집행합니다. 실패하면 거절을 출력하며 결코 예외로 끝나지 않습니다. |
| active-ws     | `harness/dispatch-subagent.sh`              | Basis: ws consumer. `ws dispatch`로 무시되는 일시적 서브에이전트 디스패치 패킷을 만듭니다. |
| active-direct | `harness/parallel-dispatch.py`              | Basis: documented direct governance use. 병렬 작업용 direct command: Task 작업 단위의 Git 변경을 worktree로 분리하고, 검증 환경과 공유하는 합산 자원 예약·강제 CPU/메모리 한도, 경로 lease·fencing, 취소·소유 자원 복구와 통합 검사를 수행합니다. worktree 자체는 접근 sandbox가 아닙니다. |
| active-ws     | `harness/generate-repo-intelligence.py`     | Basis: ws consumer. 하드코딩된 템플릿 체크아웃 이름이 아니라 `.project-template.json`에 기록된 프로젝트 이름이나 저장소 루트 이름을 사용해 `ws intelligence`로 저장소 인텔리전스 아티팩트를 생성합니다. |
| active-direct | `harness/render-provider-projections.py`     | Basis: documented direct governance use and release-prep consumer. 공통 역할 의도, 양쪽 provider 매니페스트와 등록된 Stage 99 폼으로부터 결정적인 역할·Skill 어댑터를 확인하거나 명시적으로 쓰는 direct command(직접 명령)입니다. 복사된 릴리스 미리보기 안에서만 `--derive-intake`가 provider 모델 선택을 비우고 어댑터를 다시 생성합니다. |
| active-direct | `harness/correction-loop.py`                 | Basis: documented direct governance use. 자신이 실행하는 반복에 명시된 보정 루프(correction-loop) 중단 조건을 적용하는 direct command(직접 명령)를 제공합니다. 이름이 지정된 검사에 대해 계속 또는 중단을 결정하며, 스케줄링하거나 추적 파일을 변경하지 않고, 자신이 실행하지 않는 루프는 제한하지 않습니다. |
| active-direct | `harness/memory-store.py` | Basis: documented direct governance use. [Memory and Context](../.agents/governance/memory-and-context.md) Requirements item 10이 지정한 두 provider 공용 기억 저장소의 direct command(직접 명령)입니다. 의도한 linked worktree는 메인 worktree의 무시되는 `.workspace-memory/memory.sqlite3` 하나를 공유하고 독립 clone은 분리합니다. 원자적 개정·멱등성·할당량, 실제 Task 범위의 현재 조회와 명시적 삭제를 제공하며 Task 상태·승인을 만들지 않습니다. native 자동 기억은 비활성 상태를 유지합니다. |
| active-direct | `lib/memory_store_support.py` | Basis: documented direct governance use. memory-store.py가 import하는 direct helper. 같은 SQLite DB의 재생성 가능한 검색 투영, cursor와 응답 제한, 명시적 schema 이관·재색인, 협력 잠금과 전체 저장 공간 예약을 지원합니다. 기억 본문이나 Task 상태의 별도 정본을 만들지 않습니다. |
| active-direct | `lib/memory_lifecycle.py` | Basis: documented direct governance use. memory-store.py와 memory_store_support.py가 소비하는 import용 direct helper. canonical 요청·원자 결과, schema 3 이관, 내용 없는 tombstone과 명시 삭제 후 pending 승격/고정 백업 정리를 담당합니다. 별도 DB나 복원 명령을 만들지 않습니다. |
| active-direct | `harness/session-capture.py` | Basis: documented direct governance use and provider hook consumer. [Memory and Context](../.agents/governance/memory-and-context.md) Requirements item 11의 수집 direct command(직접 명령)입니다. 두 provider 수집 hook은 보이는 요청·최종 응답을 정제해 무시되는 `.workspace-capture/` spool에 추가하고 stdout 없이 항상 0으로 끝납니다. 기존 collect/withdraw 동작과 별개로 import용 읽기 전용 `source_snapshot(cwd, event_id)`이 본문 없이 사건 출처·digest와 명시적 `content_expired` 표식을 반환합니다. 이 API가 새 TTL·cursor·scheduler 동작을 구현하지는 않습니다. 원문 복제·외부 전송·자동 기억 승격은 없습니다. |
| active-direct | `lib/capture_events.py` | Basis: documented direct governance use. session-capture.py가 import하는 direct helper. hook 입력의 본문 필드 선택·자격 증명 가림·UTF-8 상한과 Codex `PostToolUse` 종료 코드 분류만 담당하며 spool·저장소는 다루지 않습니다. |
| active-direct | `lib/antigravity_capture.py` | Basis: documented direct governance use. session-capture.py가 import하는 direct helper. 관찰된 Antigravity hook 입력(`hookEventName`·`conversationId`·`cwd`·`toolCall.id`)을 같은 수집 record로 옮기고 `cwd`의 Git 루트가 현재 worktree와 다르면 수집하지 않습니다. 사건 identity는 native ID를 먼저 쓰며 transcript는 해독하지 않습니다(형식 미관찰). |
| active-direct | `lib/store_purpose.py` | Basis: documented direct governance use. memory-store.py, session-capture.py, session-analysis.py가 import하는 direct helper. 기존 SQLite 파일을 쓰기 전에 읽기 전용으로 목적·schema·호출 workspace를 확인하고, 알 수 없는 hot journal·WAL은 파일을 바꾸지 않은 채 거절하며, 명시적 init·recover 경로만 생성·복구합니다. |
| active-direct | `lib/workspace_state.py` | Basis: documented direct governance use. store_purpose.py가 import하는 direct helper. `.workspace-memory/identity.json`의 다섯 상태와 허용 전이, commit 직전 쓰기 gate(STATE_DISALLOWED·WRITE_FENCED·VERIFY_TOKEN_INVALID)를 제공하며 identity가 없으면 legacy로 보고합니다. |
| active-direct | `lib/workspace_binding.py` | Basis: documented direct governance use. parallel-dispatch.py와 handoff_binding.py가 import하는 direct helper. 실행이 시작될 때 읽은 workspace identity·generation에 묶이는지 매번 다시 읽어 확인하고, active가 아니거나 달라졌으면 내용 없는 코드로 거부합니다. |
| active-direct | `lib/payload_cwd.py` | Basis: documented direct governance use. workspace-admission.py와 session-capture.py가 import하는 direct helper. hook payload의 cwd를 Git root 안으로 제한해 해석하고, 없으면 프로세스 cwd를 쓰며, 밖이면 거부합니다. |
| active-direct | `lib/handoff_binding.py` | Basis: documented direct governance use. validate-handoff.py가 import하는 direct helper. handoff packet의 token·identity·generation·소유 경로·권한 상한 묶음과 linked worktree 전환 기록, verify_only token 거부를 제공합니다. |
| active-direct | `lib/dispatch_plan.py` | Basis: documented direct governance use. parallel-dispatch.py가 import하는 direct helper. 병렬 실행 계획의 파싱과 한도 검증을 제공합니다. |
| active-direct | `lib/workspace_layout.py` | Basis: documented direct governance use. memory-store.py, session-capture.py, session-analysis.py, run_events.py와 memory-migrate.py가 import하는 direct helper. 정본 root W(Git common dir의 부모, 결정할 수 없으면 `WORKSPACE_ROOT_UNRESOLVED`)와 `identity.json`이 있으면 새 경로, 없으면 legacy 경로를 하나만 선택하는 단일 경로 resolver이며 두 배치에 동시에 쓰지 않습니다. |
| active-direct | `harness/memory-migrate.py` | Basis: documented direct governance use. [Memory and Context](../.agents/governance/memory-and-context.md)의 공유 기억 저장소를 옛 배치에서 새 배치로 옮기는 소유자용 direct command(직접 명령)입니다. `plan`·`candidate`·`verify`·`install`·`verify-only`·`activate`·`status`로 읽기 전용 목록, 후보 생성, 의미별 대조, fenced 설치, 제한 token 검증, active 재개를 수행하며 옛 store를 수정하거나 삭제하지 않습니다(같은 경로의 memory는 복구 사본을 두고 교체). |
| active-direct | `lib/migration_copies.py` | Basis: documented direct governance use. memory-store.py, session-capture.py, session-analysis.py와 memory-migrate.py가 import하는 direct helper. 배치 이전이 남긴 후보 폴더와 memory 사전 백업의 요청 id만 내용 없이 찾아, 그 사본이 있는 동안 erase·withdraw·만료 정리가 사본을 놓치지 않도록 `MIGRATION_COPIES_PRESENT`로 거절하게 합니다. |
| active-direct | `lib/migration_support.py` | Basis: documented direct governance use. memory-migrate.py가 import하는 direct helper. 거절 코드, 의미별 행수·key·정규화 digest snapshot, 별칭 없는 파일 확인, 동결한 JSONL 기록, 제한 token과 격리 key 검증 쓰기를 담당하며 store를 직접 만들거나 바꾸지 않습니다. |
| active-direct | `harness/session-analysis.py` | Basis: documented direct governance use and provider hook consumer. [Memory and Context](../.agents/governance/memory-and-context.md) Requirements item 12가 지정한 예약 세션 분석의 direct command(직접 명령)입니다. systemd user timer(매일 03:00 Asia/Seoul, 놓친 실행 따라잡기)가 `run --trigger scheduled`로 호출하면 수집본을 결정론적으로 집계하고, 승인된 단일 모델 경로(도구 없는 headless Claude Code, 시도당 0.50 USD, 입력 호출당 64 KiB)로 개선 후보를 만들어 `.workspace-capture/analysis.sqlite3`에 `capture:<event_id>` 근거와 함께 저장합니다. 한 번에 한 실행만 lease를 잡고, 재시도는 3회까지이며, 취소·중단된 실행을 기록합니다. Claude `session-start.sh`와 Codex SessionStart hook이 `notice`로 실패·정체·지연을 한 줄 알립니다. 기존 schema 1의 일반 접근은 `ANALYSIS_MIGRATION_REQUIRED`로 중단하며 명시적 `migrate`만 schema 2로 이관합니다. timer 이름·작업/데이터 root는 Git common root에 묶고, `ExecStart`는 설치를 수행한 현재 실행 파일을 가리킵니다. 규칙·Skill·검사를 자동 수정하지 않으며 후보·기억은 정책·승인·사용자 인수가 아닙니다. |
| active-direct | `harness/pr-latency.py` | Basis: documented direct governance use. [Workspace Maintenance](../docs/00.workspace/06.maintenance/0001-workspace-maintenance.md) 5단계의 사후 PR 시간 수집 direct command(직접 명령)입니다. PR head의 workflow run·job을 `gh api` GET으로만 읽어 job별 앞선 job 대기·runner queue·setup·install·cache·check·post·미귀속·벽시간으로 나누며, 관측한 step이 없는 단계는 null입니다. `--baseline-pr`와 `--job-name`을 함께 주면 같은 이름의 job을 기준 PR의 job과 비교하고, 주지 않으면 분해만 보고합니다. n은 workflow run 수이며, 네트워크가 필요한 명시 명령으로 hook·CI는 실행하지 않고 한 실행을 p95로 쓰지 않습니다. |
| active-direct | `lib/session_analysis_support.py` | Basis: documented direct governance use. session-analysis.py가 import하는 direct helper. 수집본의 반복 프롬프트·수집 누락·실패 turn·깨진 줄을 집계하고, 모델 입력을 제한하며, 승인된 모델 명령을 만들고, 입력 사건을 인용하지 않은 모델 제안을 버립니다. |
| active-direct | `lib/run_events.py` | Basis: documented direct governance use. 변경 검사·병렬 dispatcher·단위 범위 검사가 쓰는 direct helper. resolver가 고른 배치의 run-events JSONL(legacy는 `.workspace-capture/`, 새 배치는 `.workspace-memory/runtime/`)의 디렉터리가 이미 있고 상태 gate가 허용(legacy 또는 active)할 때만 한 줄을 추가하며, maintenance·fenced·verify_only에서는 쓰지 않습니다. 측정하지 않은 값은 null로 두고 90일을 넘은 줄을 정리하며 실패해도 막지 않습니다. 2판 이벤트는 세대·결속된 Task·브랜치·staged tree 범위·관측된 공급자 표면·세션 digest·대기/설치/cache 시간을 더하고, 읽을 때 1판 줄은 빠진 필드를 미측정으로 두며 다른 세대·현재 세대 이전의 무표지 줄·알 수 없는 판은 거절 수로만 셉니다. 완료 실행만으로 active/wait 중앙값을 내는 요약도 소유합니다. |
| active-direct | `lib/session_analysis_promotion.py` | Basis: documented direct governance use. session-analysis.py가 import하는 direct helper. 검토한 candidate revision·불변 출처·고정 멱등 요청을 pending outbox와 연결하고 기억 결과 revision을 기록하며, 명시 삭제 시 해당 pending payload를 정리합니다. memory→analysis 협력 잠금 순서를 유지하고 DB 쓰기 잠금 중 외부 호출을 하지 않습니다. 기존 analysis DB의 명시적 이관·검증된 고정 복구 사본과 삭제 시 그 사본의 안전한 정리도 지원하며, 별도 CLI·논리 저장소나 복원 명령을 만들지 않습니다. |
| active-direct | `lib/session_analysis_effects.py` | Basis: documented direct governance use. session-analysis.py `status --effects`가 import하는 읽기 전용 direct helper. 기존 run·candidate 기록과 Task 상태만으로 run 상태별 수, 모델 호출이 있었던 성공 run의 소요 시간 분포, CLI 보고 비용과 상태별 비용 미상 수, 후보의 source→가설→검토→Task→Task 상태→효과 체인을 보고합니다. 효과는 미검토·Task 아님·Task 미완료나 확인 불가·기존 기록으로 측정 불가 등 사유가 붙은 미관측이며 성공이나 실패 0으로 세지 않습니다. 새 저장소를 만들지 않습니다. |
| active-ws     | `lib/template_manifest.py`            | Basis: ws consumer. 배포본 준비가 해시 목록을 만들고 검사하며, 초기화가 계보 기록을 쓰고, `ws.sh lineage`가 시작한 판과 다른 판의 차이를 계약의 판과 통제 파일의 경로로 보여 줍니다. 비교는 아무 파일도 바꾸지 않습니다. |
| active-ws     | `lib/session_folder.py`                    | Basis: ws consumer. `ws.sh tmp`가 부릅니다. 세션의 임시 폴더를 소유 표시와 기한과 함께 만들고, 자기 것과 기한이 지난 것만 지웁니다. 표시가 없거나 잠긴 폴더, 링크와 마운트는 남깁니다. |
| active-direct | `lib/session_analysis_findings.py` | Basis: documented direct governance use. session_analysis_support.py가 import하는 읽기 전용 direct helper. Task의 리뷰 행에 적힌 `[finding: key]`를 세어 두 번 이상 나온 열쇠를 후보로 넘기며, 열쇠와 Task·증거 ID만 남기고 행의 글은 남기지 않습니다. |
| active-direct | `lib/validation_env_support.py` | Basis: documented direct governance use. `lib/session_folder.py`와 `lib/execution_resources.py`가 import하는 direct helper. 최소 읽기 전용 root(`/usr`, 필요한 `/etc` 항목)와 크기 제한 tmpfs로 bubblewrap 명령을 만들고, 실행 디렉터리를 이 사용자 소유의 비공개 디렉터리로만 만들고 잠그며, 표식을 마지막에 지우는 소유자 한정 제거와 selftest의 경계 probe·판정을 제공합니다. |
| active-direct | `lib/execution_resources.py` | Basis: documented direct governance use. parallel-dispatch.py가 import하고 `--gate` 실행기로 직접 띄우는 direct helper. 호스트 사용자 단위의 원자적 자원 예약, 시작 전 소유 의도와 gate, 필수 systemd CPU/메모리 한도, 유한 시간·소유 디스크 감시, 검증된 소유 자원 복구를 담당합니다. 별도 공개 실행기는 만들지 않습니다. |
| active-direct | `lib/work_units.py` | Basis: documented direct governance use. parallel-dispatch.py가 import하는 작업 단위 계약 direct helper. 단위의 자원 budget 축소·자체 argv 검사 목록을 확인하고 retired `provider` 단위를 거절하며, 자격 증명 없는 허용 목록 환경에서 검사를 실행합니다. 모델 작업은 세션의 native 하위 작업자가 맡습니다. |
| active-direct | `lib/memory_retrieval.py` | Basis: documented direct governance use. memory_store_support.py가 import하는 direct helper. 실제 Task 범위, 기준선·유효 기간·자격·출처 상태와 미해결 충돌에 따른 기본 조회·검색 제외, 재생성 가능한 검색 투영, 한글·혼합 문자 검색어, cursor와 응답 제한을 담당합니다. 출처 current/changed/unavailable/content_expired를 구분하며 기억 본문의 별도 정본을 만들지 않습니다. |
| active-direct | `harness/folder-router-context.py`            | Basis: documented direct governance use and provider hook consumer. Codex `.codex/hooks.json`의 `PreToolUse`·`PostCompact`·`SubagentStart` hook이 호출하는 direct command(직접 명령)로, 도구가 건드리는 경로의 가장 가까운 폴더 `AGENTS.md`를 같은 내용은 세션에서 중복을 억제하고 변경된 내용은 `additionalContext`로 다시 전달합니다. `PostCompact`와 `SubagentStart`에서는 그 세션의 전달 기록을 지웁니다. 도구를 막거나 추적 파일을 바꾸지 않고 전달 기록만 무시되는 `.workspace/diagnostics/hooks/folder-routers/`에 둡니다. |
| active-direct | `harness/post-edit-notice.py` | Basis: documented direct governance use and provider hook consumer. Claude와 Codex의 `PostToolUse` hook이 편집 뒤에 호출하는 direct command(직접 명령)로, 고친 파일의 구문, 형식과 린트(화면은 `frontend/`의 Oxfmt와 Oxlint, Python은 검사 목록이 정한 판본의 Ruff와 ty, Rust는 rustfmt, 셸은 ShellCheck, YAML은 yamllint, 워크플로는 actionlint와 zizmor, 모든 파일은 시크릿 검사)를 읽기 전용으로 검사해 문제가 있을 때만 `additionalContext`로 알립니다. 파일을 바꾸거나 도구를 막지 않습니다. |
| active-ws     | `lib/document_contracts.py`                  | Basis: ws consumer. type, binding, registry, frontmatter, repository, flow, validation 모듈을 재노출하는 공개 문서 계약 서페이스입니다. |
| active-ws     | `lib/document_contract_types.py`             | Basis: ws consumer. 공유되는 불변 문서, Registry, 라이프사이클, 진단 타입과 폐쇄된 계약 값입니다. |
| active-ws     | `lib/spec_plan_authority.py`                | Basis: ws consumer. 현재 Registry 계약을 확인하고 Task 소유 실행 상태를 읽기 전용으로 투영합니다. |
| active-ws     | `lib/task_proof.py`                         | Basis: ws consumer. Task AC 의미와 Plan 작업 단위의 완료 증명 입력을 비교합니다. |
| active-ws     | `lib/task_history.py`                       | Basis: ws consumer. 보존된 Git Task 이력에서 실행 시작의 실제 관측을 읽습니다. |
| active-ws     | `lib/document_path_binding.py`               | Basis: ws consumer. 저장소 경로를 정규화하고 Registry 대상 패턴을 안정적인 패키지 번호에 바인딩합니다. |
| active-ws     | `lib/registry_parsing.py`                    | Basis: ws consumer. 폐쇄된 Registry JSON 형태를 타입이 지정된 프로파일 및 라이프사이클 계약으로 파싱합니다. |
| active-ws     | `lib/registry_form_parsing.py`               | Basis: ws consumer. 프로파일의 공통 문서 양식(H2·H3 절)과 TemplateDefinition을 바인딩하고 절 digest를 계산하거나, 실패한 필드를 지목하는 거부 결과로 반환합니다. |
| active-ws     | `lib/registry_profile_parsing.py`            | Basis: ws consumer. Registry 프로파일 객체 하나를 타입이 지정된 프로파일로 파싱하거나, 실패한 필드를 지목하는 거부 결과로 반환합니다. |
| active-ws     | `lib/registry_validation.py`                 | Basis: ws consumer. Registry 아이덴티티, 라이프사이클, 대상, 폼, 저장소 참조 불변량을 검증합니다. |
| active-ws     | `lib/registry_loading.py`                    | Basis: ws consumer. Registry 파싱과 검증을 조합하고, 경로와 메타데이터로부터 프로파일 아이덴티티를 해석합니다. |
| active-ws     | `lib/frontmatter_parsing.py`                 | Basis: ws consumer. 결정적 진단과 함께 엄격한 평면 스칼라 Frontmatter를 파싱합니다. |
| active-ws     | `lib/git_lineage.py`                         | Basis: ws consumer. 현재 Baseline Namespace 경계 안의 삭제된 Task 이력을 조회하며, 번호 세대가 선언되면 변환 이전 Git 이력을 현재 ID·경로로 읽고 증거와 승인 기록은 원문대로 둡니다. |
| active-ws     | `lib/document_diagnostics.py`                | Basis: ws consumer. 문서, 아이덴티티, 저장소 진단을 만들고 공유 아이덴티티 리졸버를 해석합니다. |
| active-ws     | `lib/identity_history.py`                    | Basis: ws consumer. 커밋된 Registry의 현재 Baseline Namespace를 기준으로 발급된 아티팩트 아이덴티티와 최고 수위(high-water mark)를 검증합니다. |
| active-ws     | `lib/archive_history.py`                     | Basis: ws consumer. 정확한 Git revision에서 일반 파일과 하위 경로를 읽고 과거 Plan의 Promotion 유효성을 판정합니다. |
| active-ws     | `lib/archive_invocation.py`                  | Basis: ws consumer. 정확한 Git revision의 일반 blob을 읽고 프로세스 안에서 재사용합니다. |
| active-ws     | `lib/document_projection.py`                 | Basis: ws consumer. 작성된 Markdown을 보이는 본문으로 투영하고 정책 잔여물을 읽습니다. |
| active-ws | `lib/common_document.py` | Basis: ws consumer. 채택된 공통 계약과 실제 profile/target 바인딩에서 문서 외피·메타데이터·논리 payload를 읽고 검증하며, native 정의에서는 별도 출력 payload만 추출합니다. 원문 줄 위치와 기존 역할 의미를 보존하고 잘못된 변환·알 수 없는 kind/state를 거부합니다. |
| active-ws | `lib/common_document_shape.py` | Basis: ws consumer. 공통 계약 2.0.0의 외곽 없는 모양을 읽습니다. 한글 우선 이중 표기 절 제목을 영어 제목으로 바꿔 모든 절 읽기가 두 표기를 찾게 하고, 외곽 제목의 재등장과 같은 역할의 절 중복을 찾습니다. |
| active-ws     | `lib/repository_contracts.py`                | Basis: ws consumer. 아티팩트 식별자를 그것을 소유하는 저장소 경로에 바인딩합니다. |
| active-ws     | `lib/document_validation.py`                 | Basis: ws consumer. 프로파일로 선택된 문서 하나를 검증합니다. |
| active-ws     | `lib/document_content.py`                    | Basis: ws consumer. 두 검증기가 함께 쓰는 섹션, 날짜, 네이티브 헤더 기본 요소를 공유합니다. |
| active-ws     | `lib/semver_rules.py`                        | Basis: ws consumer. Frontmatter schema에서 문서·계약의 숫자 판본 문법을 읽습니다. 제품과 과거 판본의 SemVer 우선순위 비교에서는 빌드 메타데이터를 제외합니다. |
| active-ws     | `lib/template_assets.py`                     | Basis: ws consumer. 등록된 템플릿 애셋 하나를 그 프로파일 계약에 대해 검증합니다. |
| active-ws     | `lib/lifecycle_types.py`                       | Basis: ws consumer. 공유 라이프사이클 문서 및 진단 값 타입입니다. |
| active-ws | `lib/task_effective.py` | Basis: ws consumer. 공통 Task 상태와 수용 증거를 폐쇄 실패로 읽고, 유효한 Task에서 Spec/Plan 부모 상태 요약을 계산합니다. |
| active-ws | `lib/prospective_authority.py` | Basis: ws consumer. `lib/task_effective.py`가 소비하는 비교기로, Task 증명 이후 Spec 또는 Plan 권한이 바뀌었는지 판정합니다. |
| active-ws | `lib/task_evidence.py` | Basis: ws consumer. Task 검증·수용 증거 표, 실패 해결 귀속, 다른 Task의 Check 참조, 보존된 시작 상태를 읽는 공유 증거 파서입니다. |
| active-ws | `lib/task_resolution.py` | Basis: ws consumer. 6세대 Task의 구조화된 동일 Task 해소 영수증에서 원래 관측과 이후 PASS·검토 증거의 범위, 순서, Git 보존 여부를 검증합니다. |
| active-ws | `lib/pending_merge_parent.py` | Basis: ws consumer. 실제 단일 `MERGE_HEAD`를 보존하고, `HEAD`에 없으면서 들어오는 부모와 바이트·모드가 같은 일반 문서에만 기존 이력과 상태를 연결합니다. |
| active-direct | `lib/approval_text.py`                         | Basis: documented direct governance use. validate-handoff.py가 import하는 direct helper. 승인 지시 칸에 들어간 검사 결과나 역할 문자열을 사용자 지시가 아닌 것으로 거부합니다. 동의를 인증하지는 않습니다. |
| active-ws     | `lib/form_generations.py`                      | Basis: ws consumer. Spec·Plan·Task 양식 세대의 단일 제목 대응표와 세대 상수를 소유하며, generation-8 문서를 generation-7 판독기 시야로 투영합니다. |
| active-ws     | `lib/form_generation_nine.py`                  | Basis: ws consumer. generation 9에서 열이 바뀌는 Task·Plan 표를 소유하며, generation-9 문서를 generation-8 표 시야로 투영합니다. |
| active-ws     | `lib/form_generation_eleven.py`                | Basis: ws consumer. generation 11의 공통 역할 core Spec·Plan·Task 양식, 동결된 generation-10 양식 사본과 그 digest를 소유하며, generation-11 문서를 generation-10 제목·표 시야로 투영합니다. |
| active-ws     | `lib/task_generation9.py`                      | Basis: ws consumer. generation-9 Task의 Results를 실제 실행 후보 커밋·명령·exit에 묶고, 수용 판정자와 열린 FAIL 옆의 수용, 취소·not-required 기준의 재배정 소유자를 검사합니다. |
| active-ws     | `lib/plan_promotion.py`                        | Basis: ws consumer. generation-9 Plan의 승격 행(출처·대상 문서·검증)을 승격 계획의 작성 원본으로 읽고, 통합 Task 영수증 행이 같은 승격 ID·대상·존재하는 대상 커밋·검증 결과·판정자를 갖는지 대조합니다. |
| active-ws     | `lib/registry_transition_events.py`            | Basis: ws consumer. 프로필 `transition_events`의 간선이 `transitions`와 같고 각 사건이 행위자·선행 조건·변경 키·증거를 갖는지 읽으며, 행위자가 `.agents/roles/`의 역할인지 확인합니다. |
| active-ws     | `lib/document_identity.py`                     | Basis: ws consumer. 문서 계약 검증과 라이프사이클 검증이 소비하는, 레지스트리 기반의 공유 문서 아이덴티티 리졸버와 결정적 아이덴티티 진단입니다. |
| active-ws     | `lib/project-template-identity.sh`             | Basis: ws consumer. 체크아웃 디렉터리 이름에 의존하지 않고 재사용 가능한 베이스 템플릿과 파생 프로젝트를 구분하는 매니페스트 기반 셸 어댑터입니다. |
| active-ws     | `lib/project_template_identity.py`             | Basis: ws consumer. setup, 릴리스, 검증 호출자가 사용하는 import 전용의 엄격한 schema-v1 워크스페이스 아이덴티티 로더이자 원자적 비교 후 교체(compare-and-swap) 전환 API입니다. |
| active-ws     | `lib/markdown_links.py`                        | Basis: ws consumer. cross-link와 라이프사이클 검사가 공유하는, 괄호 짝을 인식하는 인라인 및 참조 스타일 Markdown 링크 추출용 공유 파이썬 헬퍼입니다. |
| active-ws     | `lib/stack-discovery.sh`                       | Basis: ws consumer; CI consumer; derived-project conditional value. 활성 스택 매니페스트, 의존성 매니페스트, Dockerfile, JavaScript 패키지 매니저를 탐색하는 공유 셸 헬퍼입니다. |
| active-direct | `lib/antigravity_models.py` | Basis: documented direct governance use. `harness/render-provider-projections.py`가 import하는 direct helper. Antigravity manifest의 등급별 모델 이름과 도구 이름을 검사하고, 배포본에서 모델 이름을 비웁니다. |
| active-direct | `lib/task_agents.py`                           | Basis: documented direct governance use. `harness/render-provider-projections.py`가 import하는 direct helper. 공통 projection manifest의 `task_agents`(정규 역할의 작업 전용 projection, 예: `project-initializer`)를 소유 역할의 모델 class와 함께 펼치고, 범위와 먼저 읽을 Skill 문서 줄을 만듭니다. |
| active-ws     | `setup/setup-environment.sh`              | Basis: ws consumer; derived-project conditional value. `ws setup`으로 도구를 설치하거나 파일을 쓰지 않고, 핵심 거버넌스 런타임, 선택된 프로파일 검증 런타임, 명시적 워크플로, 리뷰/게시, docs/lint, 보안, 스택 조건부 전제 조건 상태와 `.env` 키 커버리지를 보고합니다. |
| active-ws     | `lib/readme_index.py`                  | Basis: ws consumer. README Documents 표의 직접 구성원 선택, 행 렌더링, 빈 상태 행을 생성기·기록 초기화·색인 검사가 함께 쓰도록 제공합니다. |
| active-direct | `docs/update-doc-readme-index.sh`        | Basis: documented direct governance use. 문서 인벤토리가 바뀐 뒤 docs 상대 경로 README 색인을 갱신하는 direct command(직접 명령)입니다. |
| active-direct | `harness/git-delivery-guard.py` | Basis: documented direct governance use and provider hook consumer. Claude·Codex·Antigravity의 PreToolUse 훅이 `--provider <공급자>`(claude, codex, antigravity)로 부르는 direct command(직접 명령)인 Git 전달 가드입니다(Approval Boundaries R10·R11·R24). 태그와 릴리스를 바꾸는 명령은 사람 승인을 기다립니다. Claude는 묻고 Antigravity는 `force_ask`로 물으며 Codex는 거부합니다. 판단은 하나이고 입력 해석과 답의 출력만 공급자별입니다. Antigravity는 `toolCall`을 읽고 종료 코드 0과 `{"decision": "deny"}`로만 거부하며 알 수 없는 형태는 거부합니다. 시간 제한은 신호 없이 스레드로 걸어 Windows에서도 동작하고 훅 시간 제한보다 짧습니다. |
| active-direct | `lib/protected_branches.py` | Basis: documented direct governance use. direct helper(직접 도움 모듈)로, 에이전트 가드와 pre-push 훅이 함께 읽는 보호 브랜치 함수입니다. 이 템플릿은 `main`·`dev`이고 읽을 수 없으면 항상 `main`·`dev`로 돌아갑니다. 에이전트 가드는 이 함수와 무관하게 `main`·`dev`를 바닥으로 두고 더 보호할 뿐이며, 좁히는 쪽은 파생 프로젝트의 pre-push 훅뿐입니다. |
| active-direct | `lib/delivery_commands.py` | Basis: documented direct governance use. direct helper(직접 도움 모듈)로, 에이전트 가드가 `git`과 `gh` 명령의 뜻을 읽는 함수입니다. 강제 병합·강제 푸시·삭제는 거부할 이유로, 태그와 릴리스를 만들거나 바꾸거나 지우는 일은 사람 승인을 기다릴 이유로 답합니다. 가드가 이 파일을 읽지 못하면 모든 전달 명령을 거부합니다. |
| active-direct | `harness/protected-branch-push.py`            | Basis: documented direct governance use. pre-push 훅이 호출하는 direct command(직접 명령)입니다. 원격 ref가 `refs/heads/main` 또는 `refs/heads/dev`인 push, fast-forward가 아닌 갱신(force)과 모든 ref 삭제를 거부합니다. `main`과 `dev`는 병합된 PR로만 바뀝니다. |
| active-direct | `harness/install-push-guard.sh`               | Basis: documented direct governance use. 운영자가 한 번 실행하는 direct command(직접 명령)로, `pre-commit install`을 실행한 뒤 추적되는 `harness/git-hooks/pre-push`를 pre-commit의 `pre-push.legacy`로 연결합니다. pre-commit이 첫 ref만 넘기는 한계를 넘어 모든 push ref를 검사합니다. |
| active-ci     | `lib/dependency_bot_pr.py`              | Basis: ci consumer. 템플릿과 파생 프로젝트의 PR workflow가 신뢰된 base에서 실행해 봇 PR의 계정 ID·`Bot` 유형·fork 아님·base·변경 경로 범위를 확인하고, 의존성 봇의 Action pin 갱신마다 등록소 게시 시각·pin commit 날짜(불변 release가 아니면 PR 최종 갱신 시각도) 중 가장 늦은 쪽으로 major 14일·minor·patch 7일·trusted 1~3일·보안 수정 0일 대기를 판정합니다. 후보 코드 실행 전 별도 신뢰 base 사본에서 실행하며, 전체 SHA pin이 아닌 변경 줄·게시 시각 누락·tag가 다른 commit을 가리키는 경우를 거절합니다. |
| active-ws     | `lib/commonmark_state.py` | Basis: ws consumer. 블록, 참조, 인라인, 프로젝션 단계가 공유하는 CommonMark 문법 상수와 파서 상태 레코드를 보관합니다. |
| active-ws     | `lib/commonmark_containers.py` | Basis: ws consumer. CommonMark 블록 단계를 위해 컨테이너 블록(목록 항목, 인용 블록, 펜스, HTML 블록)을 스캔합니다. |
| active-ws     | `lib/commonmark_references.py` | Basis: ws consumer. 여러 줄 레이블, 대상, 제목을 포함해 CommonMark 블록 단계 전반의 링크 참조 정의를 스캔합니다. |
| active-ws     | `lib/commonmark_blocks.py` | Basis: ws consumer. CommonMark 블록 단계를 실행하고, 이후 단계가 소비하는 블록 프로젝션과 인라인 세그먼트 레코드를 만듭니다. |
| active-ws     | `ws.sh`                             | Basis: ws consumer. 통합 워크스페이스 명령 진입점입니다. |
| active-ws     | `project/checks.py`                 | Basis: ws consumer; CI consumer. `.agents/config/stack-profile-bindings.json`의 영향 경로(`impact_paths`) 기반 계층별 검사, `SCAN_ACCEPTED` 골든 벡터 보존 비밀값 스캔, PR 제목·트리아지 검증 실행기입니다. |

#### Direct Commands

이 직접 명령들은 문서화된 범위의 작업에만 사용합니다. 포매터 실행과 포매터/수정 pre-commit
훅은 명시적 의도와 결과 diff 검토가 있을 때만 변경할 수 있습니다.


| Command                                                       | Use                                                                                                                                                                                |
| :------------------------------------------------------------ | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `python3 scripts/harness/git-delivery-guard.py --provider <claude\|codex\|antigravity>` | Claude·Codex·Antigravity의 PreToolUse 훅이 호출하는 direct command로, `main`·`dev`로 향하는 push, 강제 병합, `gh api`를 통한 병합, force push와 ref 삭제를 평이한 형태에서 거부하고, 태그와 릴리스를 바꾸는 명령은 사람 승인 뒤로 미룹니다. 입력이 읽히지 않거나 형태를 모르면 거부하며 종료 코드는 0입니다. |
| `python3 scripts/lib/protected_branches.py` | 에이전트 가드와 pre-push 훅이 import하는 보호 브랜치 함수의 로딩 가능성만 확인하며 아무것도 쓰지 않습니다. |
| `python3 scripts/lib/delivery_commands.py` | 에이전트 가드가 import하는 명령 판독 함수의 로딩 가능성만 확인하며 아무것도 쓰지 않습니다. |
| `python3 scripts/harness/protected-branch-push.py` | pre-push 훅이 호출하는 direct command로, `main`·`dev`로 향하는 직접 push, force 갱신과 모든 ref 삭제를 거부합니다. 실패하면 작업 브랜치로 push하고 PR을 통해 병합합니다. |
| `bash scripts/harness/install-push-guard.sh` | 추적되는 `scripts/harness/git-hooks/pre-push`를 pre-commit의 `pre-push.legacy`로 연결한 뒤 `pre-commit install`을 실행하는 direct command입니다. 모든 push ref를 검사합니다. |
| `python3 scripts/harness/validate-handoff.py` | `prepare-brief`는 검토용 브리핑 초안을 만들고, `create`·`accept`·`check-brief`는 현재 요청·브리핑과 Task 상태를 확인합니다. 수신자의 현재 사람 승인 비교는 별도입니다. 세부 입력은 [인계 계약](../.agents/prompts/agent-handoff.md)을 따릅니다. |
| `python3 scripts/harness/native-request-brief.py hook --provider codex` / `--provider claude` | 실제 UserPromptSubmit JSON을 stdin으로 받아 private 현재 요청과 공용 절차의 context를 반환합니다. 명시적 수동 intake는 기존 validate-handoff를 사용하며 context 반환을 사용자 표시로 간주하지 않습니다. |
| `python3 scripts/harness/parallel-dispatch.py run <run.json>` | Task의 명령 작업 단위를 각자의 worktree에서 병렬 실행하고 lease·fencing·취소를 적용한 뒤, 수락된 결과를 통합 worktree에서 한 번 검사합니다. 호출자 트리는 바꾸지 않고 통합 patch만 남깁니다. |
| `python3 scripts/harness/parallel-dispatch.py check <run.json> [--unit <id> --worktree <dir>]` | 계획의 의존 순서와 경로가 겹쳐 순차 실행될 단위 쌍을 보고하거나, native 하위 작업자 한 단위의 변경·신규 경로가 소유 경로를 벗어났는지 판정합니다. 실행하거나 쓰지 않습니다. |
| `bash scripts/docs/update-doc-readme-index.sh <docs-relative-dir>` | 선택된 docs-상대 경로 README의 기존 `## Documents` 절만 결정적으로 교체합니다. 다른 모든 바이트, 등록된 소유권/상태 행, 두 번째 실행이 무동작(no-op)이 되는 성질을 보존합니다. 숨김 및 복구 아티팩트는 제외됩니다. |
| `python3 scripts/harness/render-provider-projections.py --check` | 쓰기 없이 공통 역할 의도와 양쪽 provider 매니페스트로 렌더링된 모든 Claude와 Codex 역할·Skill 어댑터 바이트를 비교합니다. `--write`는 승인된 유지 보수 변경에서만 사용하고, 생성된 전체 diff를 검토합니다. `--derive-intake`는 `release-prep`이 복사한 미리보기 안에서만 사용합니다. |
| `python3 scripts/harness/correction-loop.py observe --check '<command>' --task <TSK-ID> [--guard PATH] [--max-corrections N]` | 이름이 지정된 검사에 대해 보정 루프(correction-loop) 반복을 한 번 실행하고 continue(종료 코드 1), stop(종료 코드 2), 또는 resolved(종료 코드 0)를 반환합니다. 자신이 실행하는 반복들에 명시된 반복 한도, 반복 실패 식별자, 정체(stagnation), 취소 중단을 적용합니다. `--guard`는 선언된 검사-정의 경로가 변경되면 루프를 종료시킵니다. 자신이 실행하지 않는 루프는 어떤 것도 제한하지 않으며, 그 상태는 기록이 아니라 일시적 지원(transient support)입니다. |
| `python3 scripts/harness/memory-store.py init --workspace-id <id>` / `put --memory-id <id> --tier <tier> --owner <role> --body-json <JSON> [--source <path>] --expected-revision <n> [--source-refs-json <JSON>]` / `read --task-ref <current-Task-ID> [--domain <id>] [--memory-id <id>]` / `read --history [--memory-id <id>]` / `backup` / `usage` | `init`만 공용 저장소를 생성합니다. 쓰기는 기대 개정·canonical 요청 digest·멱등성 결과·할당량을 원자적으로 검사하며 같은 key의 다른 의미는 거절합니다. 출처는 하나 이상 필요합니다. 일반 `--source`는 현재 파일을 해시하고, 선택적 `--source-refs-json` 전체 배열은 검토한 불변 출처 snapshot을 고정해 재시도하며 repo-file 경로와 `--source` 목록은 일치해야 합니다. 기본 조회는 실제 현재 Task ID를 요구하고 domain 기억은 명시적 domain도 요구하며, 이력 조회만 Task 인자를 면제합니다. 현재 출처 상태와 제외 이유를 보고하고 충돌·할당량 초과는 기존 본문을 보존합니다. `backup`은 검증한 고정 SQLite 백업 하나만 교체하며 restore CLI는 없습니다. journal·백업·임시 파일·인덱스를 포함한 4 GiB 예약은 동일 UID의 직접 쓰기나 OS quota가 아닙니다. |
| `python3 scripts/lib/memory_store_support.py` | 기억 CLI가 import하는 helper의 로딩 가능성만 확인하며 데이터는 읽거나 쓰지 않습니다. 검색·이관·용량 관리 작업은 위의 `memory-store.py` 명령을 사용합니다. |
| `python3 scripts/lib/memory_lifecycle.py` | 기존 기억 CLI가 import하는 수명 helper의 로딩만 확인합니다. 데이터 작업은 `memory-store.py`의 명시적 명령을 사용합니다. |
| `python3 scripts/lib/runtime_json.py` | 배포 runtime 도구가 import하는 helper의 로딩만 확인합니다. 데이터를 읽거나 쓰지 않습니다. |
| `python3 scripts/lib/antigravity_models.py` | `render-provider-projections.py`가 import하는 Antigravity 모델 helper의 로딩만 확인합니다. 데이터를 읽거나 쓰지 않습니다. |
| `python3 scripts/lib/task_agents.py` | `render-provider-projections.py`가 import하는 task agent projection helper의 로딩만 확인합니다. 데이터를 읽거나 쓰지 않습니다. |
| `python3 scripts/lib/workspace_platform.py` | 이 호스트가 제공하는 플랫폼 기능(디렉터리 기준 호출, descriptor 경로, 잠금, 소유자 확인, 프로세스 그룹)을 JSON으로 보고합니다. 아무것도 쓰지 않습니다. |
| `python3 scripts/lib/platform_scheduler.py` | `session-analysis.py install-timer`가 import하는 scheduler helper의 로딩만 확인합니다. 등록은 `install-timer --apply`로만 합니다. |
| `python3 scripts/lib/runtime_task_context.py` | 배포 runtime 도구가 import하는 helper의 로딩만 확인합니다. 데이터를 읽거나 쓰지 않습니다. |
| `python3 scripts/lib/providers.py` | provider 등록부 helper의 로딩만 확인합니다. 데이터를 읽거나 쓰지 않습니다. |
| `python3 scripts/lib/question_ledger.py` | Task 질문 예산 원장 helper의 로딩만 확인합니다. 결속과 사용량은 `workspace-admission.py`로 다룹니다. |
| `python3 scripts/harness/workspace-admission.py hook --provider <claude\|codex\|antigravity>` / `bind --task <Task ID> [--request <request_ref>]` / `usage` | PreToolUse에서 질문 도구의 항목을 Task 원장에, 결속되지 않은 worktree에서는 현재 요청의 기록에 예약하고 예산 초과·현재 요청 없음·원장 실패 시 거절하며, 현재 요청이 기록되지 않은 세션의 쓰기를 거절합니다. `bind`는 이 worktree를 Task에 결속하고, `--request`는 그 요청이 Task 이전에 한 질문을 옮기며, `usage`는 사용량을 보고합니다. |
| `python3 scripts/lib/request_brief.py` | 배포 runtime 도구가 import하는 helper의 로딩만 확인합니다. 데이터를 읽거나 쓰지 않습니다. |
| `python3 scripts/lib/diagnostic_secrets.py` | 배포 runtime 도구가 import하는 helper의 로딩만 확인합니다. 데이터를 읽거나 쓰지 않습니다. |
| `python3 scripts/lib/work_units.py` | 배포 runtime 도구가 import하는 helper의 로딩만 확인합니다. 데이터를 읽거나 쓰지 않습니다. |
| `python3 scripts/lib/approval_text.py` | 배포 runtime 도구가 import하는 helper의 로딩만 확인합니다. 데이터를 읽거나 쓰지 않습니다. |
| `python3 scripts/lib/execution_resources.py --gate <fd> <payload-json>` | `parallel-dispatch.py`가 자원 예약 뒤 띄우는 내부 gate 실행기입니다. 사람이 직접 실행하지 않습니다. |
| `python3 scripts/lib/memory_retrieval.py` | 기억 CLI가 import하는 조회·검색 helper의 로딩 가능성만 확인하며 데이터는 읽거나 쓰지 않습니다. 조회와 검색은 `memory-store.py` 명령을 사용합니다. |
| `python3 scripts/lib/validation_env_support.py` | 세션 폴더와 자원 예약 모듈이 import하는 helper의 로딩 가능성만 확인하며 데이터는 읽거나 쓰지 않습니다. |
| `python3 scripts/harness/session-capture.py collect` / `status` / `show --provider <p> --session <id>` / `withdraw --provider <p> --session <id> [--apply]` | 세션 수집 spool을 저장소에 한 번씩 반영하고, 세션별 완전성(`complete`·`partial`·`unavailable`)과 누락 구간을 보고하며, 한 세션의 정제된 기록을 `capture:<event_id>` 참조와 함께 보여 줍니다. `withdraw`는 기본이 미리보기이고 `--apply`에서만 그 세션 본문을 지우고 이후 수집을 거부합니다. 종료 hook 하나로 완전성을 판단하지 않습니다. |
| `python3 scripts/harness/session-analysis.py run` / `status [--effects]` / `candidates [--all]` / `cancel` / `decide --candidate <id> --to memory\|task\|rejected [--ref <r>] [--source <file>] [--expected-revision <n>] [--apply]` / `install-timer [--remove] [--apply]` | 기존 분석·상태·취소·timer 경로를 유지합니다. `decide` 미리보기는 현재 candidate revision을 보고하며, 모든 결정의 `--apply`는 검토한 `--expected-revision`을 요구합니다. memory 결정의 `--source`는 검토 기록이며 검토 revision·고정 요청/key·구조화한 출처 snapshot을 pending outbox에 기록한 뒤 DB 쓰기 잠금 밖에서 기억을 갱신하고 결과 revision을 기록합니다. 중단 후 같은 요청의 재시도는 기존 결과를 이어가고 수정된 후보의 옛 검토는 거절합니다. 후보·기억은 정책·승인·사용자 인수가 아닙니다. `install-timer` 미리보기는 capture 디렉터리를 생성하지 않고 현재 실행 파일의 `ExecStart`를 보여 줍니다. common root의 unit 이름·작업/데이터 경로, 기존 OnCalendar와 예산을 유지하며 `--apply`만 사용자 unit을 변경합니다. 설치 후 현재 실행 파일을 담은 worktree는 런타임 소비자이므로 후속 실행 경로 인계 없이 보관·삭제하지 않습니다. 별도 옛 checkout은 수정하지 않습니다. |
| `python3 scripts/harness/session-analysis.py migrate [--apply]` | 기존 analysis DB의 schema 1→2 명시적 이관입니다. 기본 미리보기는 DB를 읽기 전용으로 열고 바이트·schema를 바꾸지 않습니다. `--apply`는 memory→analysis 잠금 순서와 pending 삭제 gate를 확인하고, 기존 candidate를 검증한 고정 `analysis.schema1.backup.sqlite3` 복구 사본을 만든 뒤 revision/outbox/schema를 한 트랜잭션으로 바꿉니다. 실패하면 트랜잭션을 rollback하며 일반 접근은 자동 이관하지 않습니다. 복구 사본은 명시 기억 삭제의 fence·정리 대상이며 새 논리 DB나 restore CLI가 아닙니다. |
| `python3 scripts/harness/pr-latency.py <PR>... [--repo OWNER/NAME] [--baseline-pr <PR> --job-name <prefix>]` | PR의 CI 시간을 원인별로 사후 분해한 JSON을 출력하고, 기준 PR과 job 이름을 주면 그 job과 비교합니다. 읽기 전용 GitHub API만 사용합니다. |
| `python3 scripts/lib/capture_events.py` | 세션 수집 hook이 import하는 helper의 로딩 가능성만 확인하며 데이터는 읽거나 쓰지 않습니다. |
| `python3 scripts/lib/antigravity_capture.py` | Antigravity 수집 helper의 로딩 가능성만 확인하며 데이터는 읽거나 쓰지 않습니다. |
| `python3 scripts/lib/store_purpose.py` | 저장소 목적 확인 helper의 로딩 가능성만 확인하며 데이터는 읽거나 쓰지 않습니다. |
| `python3 scripts/lib/workspace_binding.py`, `python3 scripts/lib/payload_cwd.py`, `python3 scripts/lib/handoff_binding.py`, `python3 scripts/lib/dispatch_plan.py` | 각 helper의 로딩 가능성만 확인하며 데이터는 읽거나 쓰지 않습니다. |
| `python3 scripts/lib/workspace_state.py` | 상태 gate helper의 로딩 가능성만 확인하며 데이터는 읽거나 쓰지 않습니다. |
| `python3 scripts/lib/migration_copies.py` | 배치 이전 사본 탐지 helper의 로딩 가능성만 확인하며 데이터는 읽거나 쓰지 않습니다. |
| `python3 scripts/lib/migration_support.py` | 배치 이전 helper의 로딩 가능성만 확인하며 데이터는 읽거나 쓰지 않습니다. |
| `python3 scripts/lib/workspace_layout.py` | 경로 resolver helper의 로딩 가능성만 확인하며 데이터는 읽거나 쓰지 않습니다. |
| `python3 scripts/harness/memory-migrate.py plan` / `candidate\|verify\|install\|verify-only\|activate\|abort --request <id>` / `status` / `init` | 소유자용 배치 이전입니다. `plan`과 `status`는 읽기 전용이고 `candidate`는 `.workspace/**` 아래 요청 폴더에만 쓰며, `install`부터 identity가 maintenance→fenced→verify_only→active로 전이합니다. `abort`는 active 전까지 identity·marker·설치한 새 store와 후보를 지우고 memory를 검증한 복구 사본으로 되돌리며, `init`은 legacy store가 없는 새 workspace에 identity.json만 게시합니다. `activate`는 active 뒤 이 이전이 소유한 legacy 사본만 digest를 확인해 지웁니다. 거절 코드(CANDIDATE_CHANGED·BACKUP_MISMATCH·NOT_ABORTABLE·PURPOSE_MISMATCH·WORKSPACE_MISMATCH·RECOVERY_REQUIRED·PATH_ALIAS·TARGET_COLLISION·SOURCE_CHANGED·SPOOL_NOT_DRAINED·NOT_VERIFIED)는 원본을 바꾸지 않습니다. |
| `python3 scripts/lib/session_analysis_support.py` | 분석 CLI가 import하는 helper의 로딩 가능성만 확인하며 데이터는 읽거나 쓰지 않습니다. |
| `python3 scripts/lib/run_events.py` | 실행 이벤트 helper의 로딩 가능성만 확인하며 데이터는 읽거나 쓰지 않습니다. |
| `python3 scripts/lib/session_analysis_promotion.py` | 기존 분석 CLI가 import하는 승격 helper의 로딩만 확인합니다. 검토 결정과 재시도는 `session-analysis.py decide`를 사용합니다. |
| `python3 scripts/lib/session_analysis_effects.py` | 분석 CLI가 import하는 효과 보고 helper의 로딩만 확인하며 데이터는 읽거나 쓰지 않습니다. 보고는 `session-analysis.py status --effects`로 봅니다. |
| `python3 scripts/lib/session_analysis_findings.py` | 분석 CLI가 import하는 되풀이된 지적 helper의 로딩만 확인하며 출력은 없습니다. 후보는 `session-analysis.py candidates`로 봅니다. |
| `python3 scripts/harness/memory-store.py query --query <text> --task-ref <current-Task-ID> [--tier <tier>] [--domain <id>] [--limit <n>] [--cursor <token>]` | 실제 Task 범위에 맞는 현재 기억만 요약 검색하며 domain 기억은 명시적 domain을 요구합니다. 기본 10건·최대 50건이며 본문 확장도 `read --task-ref <current-Task-ID> --memory-id <id>`를 사용합니다. 질의·필터·인덱스 세대가 달라진 cursor는 재검색합니다. 한글은 공백을 뺀 정규화 본문의 부분 문자열과 뒤쪽 조사 하나를 처리하며 두 음절보다 짧으면 거절합니다. candidate·withdrawn/superseded·expired·미해결 충돌·삭제·다른 범위·current가 아닌 출처는 기본 결과에서 제외하고 이유를 구분합니다. |
| `python3 scripts/harness/memory-store.py migrate --to-schema 3 [--apply]` / `reindex [--apply]` | 기본은 쓰기 없는 미리보기입니다. schema 3은 canonical 요청 결과와 내용 없는 삭제 tombstone을 기존 DB에 이관합니다. 필요한 대상에서 검증한 기존 백업과 복구 경로를 확인한 후 `--apply`를 명시합니다. 일반 조회는 자동 이관하지 않으며 기존 유효 개정·충돌 본문은 이관 자체로 삭제하지 않습니다. |
| `python3 scripts/harness/memory-store.py erase --memory-id <id> --expected-revision <n> [--apply]` | 기본은 명시한 기억의 삭제 미리보기입니다. `--apply`에서 기대 개정을 확인하고 본문·모든 개정·충돌·검색 투영과 본문을 담은 관련 retry payload를 지운 뒤 내용 없는 tombstone을 남깁니다. 삭제 commit 전에 memory와 analysis의 소유한 고정 복구 사본을 모두 안전하게 fence합니다. 같은 기억의 pending 승격 payload를 scrub한 뒤 analysis 이관 사본은 제거하고, memory 고정 백업은 다른 기록과 tombstone을 담아 검증 후 재생성합니다. 정리가 끝나지 않으면 `MEMORY_ERASE_PENDING`을 명시하며 같은 삭제 요청으로 재개합니다. pending 삭제 중 analysis 이관은 거절해 과거 사본 재발행과 늦은 재시도·재기준선·허용된 복구를 통한 부활을 막습니다. 다른 기억이나 타 workspace 자료는 대상이 아닙니다. |
| `python3 scripts/harness/memory-store.py rebaseline --baseline-id <id> [--apply]` / `put ... [--valid-until <ISO time>]` | 기본은 기본 조회에서 빠질 기록 수만 보고합니다. `--apply`로 현재 기준선을 바꾸면 이전 기준선 기록은 기본 조회·검색에서 빠지고 이전 cursor는 무효가 되며, 삭제되는 기록은 없습니다. `--valid-until`은 오프셋이 있는 ISO 시각을 UTC로 저장하고, 그 시각이 지나면 기본 조회·검색에서 빠집니다. |
| `python3 scripts/harness/correction-loop.py claim --loop <name> --task <id> --candidate <token> --owner <owner>` | 완료된 관측의 현재 세대에 단일 인수 소유자를 원자적으로 배정합니다. 같은 소유자의 재요청은 멱등이며 다른 소유자·후보·Task 또는 진행 중 검사는 거부합니다. 취소·reset 이전의 늦은 결과는 현재 상태를 덮어쓰지 못하며, 취소가 실행 중인 외부 명령의 종료를 보장하지는 않습니다. |
| `python3 scripts/harness/folder-router-context.py < <hook-event.json>` | provider `PreToolUse` hook 이벤트 JSON을 stdin으로 받아, 건드린 경로의 가장 가까운 폴더 `AGENTS.md`를 `hookSpecificOutput.additionalContext`로 출력합니다. 이해하지 못한 입력은 출력 없이 0으로 종료합니다. |
| `python3 scripts/harness/post-edit-notice.py < <hook-event.json>` | provider `PostToolUse` hook 이벤트 JSON을 stdin으로 받아, 고친 파일의 빠른 검사 결과를 `hookSpecificOutput.additionalContext`로 출력합니다. 문제가 없거나 이해하지 못한 입력은 출력 없이 0으로 종료합니다. |
| `python3 scripts/project/checks.py run --stage <commit\|push\|pr\|merge> [--staged] [--installed] [--all]` | 선택 스택의 계층별 검사·비밀값 스캔·PR 트리아지(`triage`)·잠금 파일 생성(`lock`)·패키지 설치(`install --stage pr`)를 실행합니다. |

#### Remediation Workflow

스크립트 정리·통합·헬퍼 변경 절차는 AI 에이전트용
[AGENTS.md](./AGENTS.md)가 안내합니다.

#### Authority Boundary

[Environment Readiness](../docs/00.workspace/05.environment/0002-environment-readiness.md)가
전제 조건 클래스와 도구 누락이 무엇을 의미하는지를 소유합니다.
[Quality Standards](../docs/00.workspace/04.quality/0006-quality-standards.md)가
무엇이 통과인지를 소유합니다. [Formatting and Linting Ownership](../.agents/governance/formatting-and-linting.md)가
어떤 도구가 어떤 파일 유형을 담당하는지를 소유합니다. 이 서페이스는 그 규칙들을
반영할 뿐 어느 것도 결정하지 않습니다.

이 서페이스가 실제로 소유하는 것은 프로즈(prose)가 아니라 머신 계약인 아래
인벤토리입니다:

- `scripts/README.md`는 스크립트 인벤토리 소스입니다.
- 선택된 스택의 전체 로컬 검사가 표준적인 전체 검사입니다.
- 직접 명령은 인벤토리와 Direct Commands 표 양쪽에 나열된 상태를 유지해야 합니다.
- 추적되는 모든 파이썬 스크립트는 선언된 줄 수 한도를 지키거나, 기록되고 근거가 있는 예외를 가져야 합니다.
- 모든 활성 인벤토리 행은 그 스크립트가 왜 활성 `scripts/` 서페이스에 남아 있는지 설명하는 `Basis:` 마커를 가져야 합니다.

### Change and Retirement

이 README는 상태 전이나 승격 절차를 소유하지 않습니다. 새 `ws` 명령이나 스크립트는 위 Script Inventory와 Direct Commands에 등록될 때에만 활성 상태가 됩니다. 스크립트 제거는 [Scripts agent route](./AGENTS.md)의 제거 규칙(활성 참조를 검색한 뒤 승인된 Plan과 Governance Audit Skill로 수행)을 따릅니다.

## Related Documents

### Upstream and Downstream

- [Docs Home](../docs/README.md)
- Operations Index (`docs/05.operations/README.md`)

### Policy and Templates

- [Environment Readiness](../docs/00.workspace/05.environment/0002-environment-readiness.md)
- [Documentation Protocol](../docs/00.workspace/03.process/0005-documentation-protocol.md)
