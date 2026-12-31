---
title: "Desktop App Core"
version: "1.1.2"
type: "sdlc/spec"
status: "approved"
owner: "Backend Engineer"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0002"
scope: {"subject": "hy-home.receiver", "layer": "product"}
---
# Desktop App Core

## Overview

### Goal

앱이 트레이에서 돌며 15분마다 `vault-receiver`를 부릅니다. 사람은 화면에서 상태를 보고, 모든 설정과 토큰을 넣습니다. 지금은 모듈만 있고 부르는 곳이 없습니다.

#### Owning Requirements

[REQ-0002](../../01.requirements/0002-desktop-receiver.md) 가운데 [SPEC-0001](../0001-vault-receiver-module/spec.md)이 남긴 설정, 토큰, 트레이, 스위치, 접근성을 다룹니다. 구조는 [WS-AD-0007](../../00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md)과 [WS-ADR-0001](../../00.workspace/02.architecture/02.decisions/0001-feature-modules.md)을 따릅니다.

### Consumers

운영자 한 사람이 자기 PC에서 씁니다. 나중에 위키 모듈이 같은 화면 틀, 설정, 토큰 보관을 씁니다.

## Scope

### In Scope

- 트레이, 창, 로그인할 때 시작, 앱 하나만 띄우기
- 설정 파일, Windows 자격 증명 저장소의 토큰, 이전 설정 파일 가져오기
- 15분 일정, 모듈과 대기열 읽기와 신호의 스위치
- 상태 화면과 설정 화면
- 설치된 앱과 섞이지 않는 개발용 앱, 그 앱과 함께 쓰는 PC 안의 모의 Gateway

#### Dependencies

모두 잠금 파일로 고정합니다. 이 Spec의 승인에 포함합니다.

| 패키지 | 쓰는 이유 |
| --- | --- |
| `tauri-plugin-single-instance` 2 | 앱을 하나만 띄우고, 다시 실행하면 창을 엽니다 |
| `tauri-plugin-autostart` 2 | 로그인할 때 시작 |
| `tauri-plugin-dialog` 2 | 폴더와 파일을 고르는 Windows 창. Rust에서만 부릅니다 |
| `tauri`의 `tray-icon` 기능 | 트레이 |
| `serde`, `serde_json`, `windows-sys` | 이미 모듈이 씁니다. 토큰을 저장하고 새 서버를 묻는 창을 `windows-sys`로 만들어 새 패키지가 없습니다 |
| `react`, `react-dom`, `lucide-react`, `tailwindcss`, `@tailwindcss/vite`, `@vitejs/plugin-react`와 React 타입 | 디자인 시스템이 요구합니다 |
| `@buenhyden/design-system`, `@buenhyden/design-tokens` | 화면의 컴포넌트와 토큰 |
| `@testing-library/react`, `jsdom` (시험 전용) | 화면의 동작 시험 |
| `rcgen`, `rustls` (시험 전용) | 모의 Gateway의 TLS. 이미 모듈이 씁니다 |

#### Hosted Checks

디자인 시스템 패키지는 비공개입니다. `.github/workflows/project-ci.yml`에 `packages: read`를 더하고, 토큰은 패키지를 설치하는 단계에만 줍니다. 시험과 빌드는 토큰을 받지 않습니다. 두 패키지는 `ws design upgrade`로만 올리므로 Dependabot에서 뺍니다. 패키지 설정에서 이 저장소의 읽기를 허용하는 일은 운영자가 합니다.

이 허용은 포크에서 온 PR의 검사에도 미칩니다. 그 PR은 워크플로를 바꿔 비공개 패키지를 읽어 갈 수 있습니다. 그래서 저장소의 Actions 설정에서 외부 기여자의 PR은 모두 운영자가 승인해야 검사가 돌게 했습니다(운영자 승인, 2026-12-31). 운영자는 승인하기 전에 워크플로, 검사 스크립트, 패키지 설정의 변경을 봅니다. 살펴보지 않고 승인하는 위험은 남습니다. 공개 저장소의 검사 로그도 공개이므로, 실패한 시험이나 빌드가 비공개 패키지의 코드 몇 줄을 로그에 남길 위험도 남습니다.

이 저장소는 공개이므로 병합 빌드의 결과물도 다른 사람이 내려받을 수 있습니다. 비공개 디자인 시스템이 든 결과물이 나가지 않도록 결과물을 올리는 단계를 뺍니다. 빌드 확인은 그대로 합니다. 이는 병합 단계가 결과물을 올린다는 [CI/CD 규칙](../../00.workspace/03.process/0001-ci-cd-workflow.md)의 예외이며, 이 Spec의 승인에 포함하고 SPEC-0002-TSK-0004에 기록합니다.

### Out of Scope

- 위키, 학습 노트, 새 버전 알림, 코드 서명, 공개 배포
- 설치 파일의 형식과 설치한 앱에서만 볼 수 있는 확인: 앱을 설치하는 Spec에서 다룹니다
- 실제 토큰 입력, 앱 설치, 실제 대기열 연결, 전환: 각각 따로 승인받습니다
- 화면의 언어 변경. 화면은 한국어입니다

## Behavior Contract

### Inputs and Outputs

#### Window and Tray

- 로그인할 때는 창 없이 트레이에서 시작합니다. 사람이 실행하면 창을 엽니다.
- 창을 닫으면 창만 없애 메모리를 돌려주고 수신은 이어집니다. 다시 열면 새로 만듭니다.
- 트레이 메뉴는 `열기`, `지금 받기`, `종료`입니다. 왼쪽 클릭은 창을 엽니다. 트레이의 설명에는 상태만 적습니다.
- `종료`는 곧바로 끝냅니다. 수신 중이었으면 다음 실행이 SPEC-0001의 AC-0006대로 이어받습니다.
- 로그인할 때 시작은 설정 파일이 아직 없는 첫 실행에서 켭니다. 첫 실행은 기본값으로 `settings.json`을 먼저 만들고, 성공했을 때만 등록합니다. 그 뒤에는 설정 화면에서만 바꿉니다. 값은 Windows의 등록이 정하고 설정 파일에는 적지 않습니다. 깨진 설정 파일은 첫 실행으로 보지 않습니다.

#### Development Build

개발용 앱은 다른 앱 식별자를 써서 설정 폴더, 자격 증명의 이름, 하나만 띄우는 이름이 실제 앱과 나뉩니다. 로그인할 때 시작을 등록하지 않습니다. 운영자의 확인은 이 앱과 모의 Gateway로 합니다.

#### Schedule

- 모듈과 대기열 읽기가 모두 켜져 있고 설정이 검사를 통과하면 준비된 상태입니다. 준비된 상태로 시작하거나 준비된 상태가 되면 바로 한 번 받습니다. 그때 이미 도는 실행이 있으면 다음 시각을 기다립니다.
- 다음 시각은 마지막 실행의 시작에서 15분 뒤입니다. `지금 받기`도 마지막 실행으로 칩니다. 실행이 15분을 넘기면 끝난 뒤 바로 다음 실행을 합니다.
- PC가 절전에서 깨어났을 때 15분이 지났으면 바로 받습니다. 시계가 뒤로 가도 멈추지 않습니다.
- 수신은 한 번에 하나만 돕니다. 도는 중이거나 준비되지 않았을 때 `지금 받기`는 시작하지 않고 이유를 코드로 돌려줍니다.
- 스위치를 끄면 새 실행을 시작하지 않습니다. 이미 도는 실행은 끝까지 가며, 화면에 그 사실을 보입니다. 곧바로 멈추려면 `종료`를 누릅니다.
- 실행마다 그때의 설정을 읽어 `check_config`로 검사합니다. 도는 중에 바꾼 설정은 다음 실행부터 씁니다.
- 신호 스위치가 꺼져 있으면 신호 설정과 백업 파일을 모듈에 넘기지 않습니다.
- 모듈이 쓰는 HTTP 패키지는 DEBUG와 TRACE에서 주소와 토큰을 적을 수 있으므로 앱은 로그 수집기를 두지 않습니다.

#### Settings

설정은 앱의 사용자 설정 폴더에 있는 `settings.json` 하나입니다. 임시 파일에 쓰고 디스크까지 저장한 뒤 바꿔 놓습니다.

| 묶음 | 항목 |
| --- | --- |
| 스위치 | 모듈, 대기열 읽기, 신호. 처음에는 모두 꺼져 있습니다 |
| 연결 | Gateway 주소, CA 파일, 제한 시간(30초) |
| 폴더 | Vault, 스테이징, 상태 |
| 묶음 | 폴더 이름, `research_id`, 제목. 더하고 지울 수 있습니다 |
| 신호 | 주소, 서비스 이름, 백업 신호 파일 |

- 규칙은 [SPEC-0001의 계약 문서](../0001-vault-receiver-module/02.contracts/data-model.md)가 정하고 `check_config`가 검사합니다. 화면은 규칙을 다시 만들지 않습니다.
- 다 채우지 못한 설정도 저장됩니다. 항목 옆에 이유를 보이고, 모두 맞을 때까지 받지 않습니다. 묶음은 모듈이 목록 전체에 이유 하나를 주므로 목록에 보입니다.
- 저장된 상태 폴더에 받은 기록(`rounds`)이 있을 때 Vault나 상태 폴더를 바꾸면 저장하기 전에 묻습니다. 기록이 없는 폴더로 바꾸면 사람이 지운 노트가 다시 생길 수 있기 때문입니다.
- Gateway나 신호 주소가 저장된 것과 다른 서버로 바뀌면, 앱이 새 서버를 Windows 창에 보이고 사람이 확인해야 저장합니다. 거절하면 아무것도 저장하지 않습니다. 서버는 호스트와 포트로 비교합니다. 처음 넣는 주소와, 저장된 설정을 읽을 수 없을 때의 주소도 묻습니다. 요청에 쓸 수 없는 주소는 묻지 않고 저장합니다. 서버 이름이 253자를 넘으면 묻지 않고 거절합니다. 한 번에 하나만 묻고, 그동안 온 다른 저장은 거절합니다. 창의 기본 버튼은 취소입니다.
- 앱은 환경 변수를 읽지 않습니다.

#### Tokens

- 대기열 읽기, 수신 확인, 신호 토큰 세 개를 Windows 자격 증명 저장소에 둡니다. 이 PC의 사용자 계정에 묶이고 다른 PC로 옮겨지지 않게 저장합니다.
- 화면에서 앱으로 한 번 들어가면 다시 나오지 않습니다. 화면은 `설정됨`이나 `없음`만 받고, 저장한 뒤 입력칸을 비웁니다.
- 앱은 수신과 검사를 할 때만 토큰을 읽고, 들고 있지 않으며, 화면에 보내지 않습니다.
- `없음`은 앱이 저장소를 보고 정하고, 형식은 `check_config`가 검사합니다. 신호 스위치가 꺼져 있으면 신호 토큰이 없어도 받습니다.

#### Import

사람이 고른 이전 설정 파일(`drive-receiver-config/1`)에서 아래 값을 화면에 채웁니다. 사람이 확인하고 저장해야 적용됩니다. 파일은 고치지 않습니다.

| 이전 필드 | 새 항목 |
| --- | --- |
| `base_url`, `ca_file`, `timeout_seconds` | 연결 |
| `vault_root`, `staging_dir`, `state_dir` | 폴더 |
| `destinations` | 묶음의 폴더 이름(글자의 목록). `research_id`와 제목은 파일에 없어 사람이 적습니다. 이미 있는 묶음은 그대로 두고 없는 이름만 더합니다 |
| `signal_url` | 신호 주소. 서비스 이름과 백업 파일은 사람이 적습니다 |

`timeout_seconds`는 정수이고 나머지는 글자입니다. `schema`, `base_url`, `vault_root`, `staging_dir`, `state_dir`, `destinations`는 꼭 있어야 하고 나머지는 없을 수 있습니다. 토큰의 위치와 저장 방식을 적은 필드는 무시하고 토큰 파일은 읽지 않습니다. 토큰은 사람이 새로 넣습니다. 스위치는 바뀌지 않습니다. `study_areas`가 있으면 학습 노트를 받는 설정이므로 아직 전환할 수 없다는 안내를 보입니다.

#### Interfaces

화면이 부를 수 있는 앱의 명령은 아래뿐입니다. `build.rs`에 이름을 적고 `main` 창에 하나씩 허용합니다. 지금의 `core:default`는 지웁니다. Tauri의 명령은 알림을 듣는 `core:event:allow-listen`과 `core:event:allow-unlisten`, 창의 배경색을 테마에 맞추는 `core:window:allow-set-background-color`만 허용합니다.

| 명령 | 하는 일 |
| --- | --- |
| `read_state` | 설정, 토큰의 유무, 항목별 문제, 마지막 결과, 다음 시각, 도는 중인지 |
| `save_settings` | 설정 저장. 토큰을 받을 서버가 바뀌면 Windows 창에서 먼저 묻습니다 |
| `set_autostart` | 로그인할 때 시작을 켜거나 끔 |
| `save_token`, `delete_token` | 토큰 하나를 넣거나 지움 |
| `pick_path` | Windows 창에서 폴더나 파일을 고름 |
| `import_settings` | 이전 설정 파일을 골라 값을 돌려줌. 저장하지 않음 |
| `receive_now` | 바로 한 번 받기 |

결과가 바뀌면 앱이 내용 없는 알림을 보내고 화면이 `read_state`를 다시 부릅니다. 주소와 경로는 설정 화면에만 나오며, 마지막 결과에는 건수와 코드만 있습니다. 로그를 쓰지 못했으면 그 사실도 보입니다. 신호의 실패는 모듈이 로그에만 적으므로 상태 화면은 로그를 보라고 안내합니다. 앱을 다시 시작하면 마지막 결과는 비어 있습니다.

남는 위험: 창의 코드가 바뀌면 다른 서버의 주소를 저장하려고 할 수 있습니다. 창은 앱 안의 파일만 읽고 다른 주소로 이동하지 못하며, 새 서버는 창의 코드가 누를 수 없는 Windows 창에서 사람이 확인해야 합니다. 창의 코드가 묻기를 되풀이할 수 있으므로 사람이 읽지 않고 확인을 누르는 위험과, CA 파일을 바꾸고 네트워크까지 가로채는 위험은 남습니다.

#### Frontend Design Contract

| 항목 | 값 |
| --- | --- |
| 기준 | [DESIGN.md](../../../DESIGN.md) |
| 플랫폼, 테마, 움직임 | `desktop`, `console`, `none` |
| 디자인 시스템 | 3.19.1을 씁니다. 가장 새로운 버전이며(2026-12-31 확인) 운영자가 승인했습니다. 3.16.3을 설치한 뒤 `ws design upgrade`로 올렸습니다 |
| 토큰 | 디자인 시스템의 `console` 테마가 주는 색, 글자, 간격, 모서리, 초점 토큰 |
| 화면 틀 | `WorkspaceShell`, `DesktopThemeProvider`. 밝기는 Windows를 따릅니다 |
| 상태 화면 | `StatusBadge`, `FeedbackBanner`, `DataSpecTable`, `ActionButton`, `EmptyStatePanel` |
| 설정 화면 | `TextField`, `SwitchToggle`, `FieldErrorSummary`, `ModalDialogShell`(토큰과 묶음을 지우거나 쓰던 폴더를 바꾸기 전 확인), `ActionButton` |
| 벗어난 점 | 없음. 색, 글자, 간격을 직접 적지 않습니다 |
| 없는 컴포넌트 | 지금은 없음. 만들다 나오면 디자인 시스템에 요청합니다 |
| 전용 검사 | Tauri에는 연결되어 있지 않아 돌리지 않음으로 기록합니다 |

창 제목 표시줄은 Windows 것을 그대로 씁니다. 누르는 영역은 44단위 이상이고, 키보드만으로 모두 쓸 수 있으며, 상태를 색으로만 나타내지 않습니다. 앞서 복사를 승인받은 위키 화면 조각은 `WorkspaceShell`이 같은 일을 하므로 이 Spec에서는 복사하지 않습니다.

### Failure Behavior

| 상황 | 결과 |
| --- | --- |
| 설정 파일이 없음 | 기본값으로 시작하며 스위치는 모두 꺼져 있습니다 |
| 설정 파일을 읽을 수 없거나 형식이 틀림 | 파일을 그대로 두고, 받지 않고, 화면에 알립니다. 사람이 새로 저장하면 먼저 옛 파일을 아직 없는 다른 이름으로 복사한 뒤 바꿔 놓습니다 |
| 새 서버를 거절함 | 이전 설정이 그대로 남고 화면에 코드를 보입니다 |
| 설정이나 토큰의 저장 실패 | 이전 값이 남고 화면에 코드를 보입니다 |
| 가져올 파일이 깨졌거나 다른 형식임 | 화면의 값이 바뀌지 않고 코드를 보입니다 |
| 토큰이 없거나 형식이 틀림 | 받지 않고 그 토큰에 이유를 보입니다 |
| 수신 실패 | 앱은 계속 돌고, 상태 화면에 코드와 쉬운 설명을 보이고, 다음 시각에 다시 받습니다 |
| 수신 중 예상하지 못한 오류 | 그 실행만 실패로 적고 일정은 이어집니다 |
| 트레이를 만들지 못함 | 창을 열어 둡니다. 이때는 창을 닫으면 앱이 끝납니다 |

## Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-0001 | 앱과 화면의 모든 자동 시험이 통과합니다 | `src-tauri`, `frontend` | 합성 자료, PC 안의 모의 서버, 시험용 이름의 자격 증명 | 모든 PR | V-0002-01 ~ V-0002-08, V-0002-11, V-0002-12 |
| CHK-0002 | 운영자가 앱의 동작을 봅니다 | 개발용 앱 | 합성 자료, PC 안의 모의 서버 | 마지막 PR | V-0002-09, V-0002-10 |

### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | 설정이 저장되고 다시 읽힙니다. 덜 채운 설정은 저장되지만 받지 않으며, 틀린 항목마다 이유가 나옵니다. 깨진 파일은 덮어쓰이지 않습니다. 쓰던 Vault나 상태 폴더를 바꿀 때 묻습니다 | REQ-0002-FR-0005 |
| AC-0002 | 이전 설정 파일에서 표의 값만 채워지고, 토큰 파일은 열리지 않으며, 저장하기 전에는 아무것도 바뀌지 않습니다. 이미 있는 묶음이 남고, 깨진 파일은 거부되며, 학습 노트를 받는 설정이면 안내가 나옵니다 | REQ-0002-FR-0005 |
| AC-0003 | 이전 설정과 프록시의 환경 변수를 넣어도 앱의 상태와 요청이 같습니다 | REQ-0002-FR-0005 |
| AC-0004 | 토큰을 넣고, 바꾸고, 지울 수 있습니다. 표식을 넣은 토큰이 설정 파일, 로그, 모든 명령의 응답과 오류에 나오지 않습니다 | REQ-0002-FR-0006, REQ-0002-NFR-0001 |
| AC-0005 | 새 설정에서는 네트워크 요청이 없습니다. 모듈, 대기열 읽기, 신호를 각각 끈 뒤 시작하는 실행이 없거나 그 기능의 요청이 없습니다 | REQ-0002-FR-0009 |
| AC-0006 | 켜면 바로, 그 뒤 15분마다 받습니다. 절전과 시계 변경 뒤에도 이어지고, 두 실행이 겹치지 않으며, 한 실행의 오류가 일정을 멈추지 않습니다 | REQ-0002-FR-0001, REQ-0002-FR-0008 |
| AC-0007 | 화면은 표의 명령과 위에 적은 Tauri 명령 세 개만 부를 수 있고, 창은 앱 밖의 주소로 이동하지 않으며, 마지막 결과에 주소, 경로, 제목, 본문이 없습니다 | REQ-0002-NFR-0001, REQ-0002-NFR-0002 |
| AC-0008 | 모의 Gateway의 보고서가 앱의 일정으로 임시 Vault의 노트가 되고, 건수가 상태 화면에 나옵니다 | REQ-0002-FR-0001 |
| AC-0009 | 창 없이 시작하고, 창을 닫아도 수신이 이어지고, 다시 실행하면 창이 열리며, `종료`에서만 끝납니다 | REQ-0002-FR-0008 |
| AC-0010 | 두 화면이 WCAG 2.2 AA를 만족합니다. 키보드, 화면 낭독기 이름, 대비, 200% 확대, 밝은 화면과 어두운 화면을 봅니다 | REQ-0002-NFR-0004 |
| AC-0011 | 설정 파일이 없는 첫 실행만 로그인할 때 시작을 등록하고, 끄면 등록이 지워지며, 다시 시작해도 켜지지 않습니다. 깨진 설정 파일과 개발용 앱은 등록하지 않습니다 | REQ-0002-FR-0008 |
| AC-0012 | 토큰을 받을 서버가 바뀌면 Windows 창에서 확인해야 저장됩니다. 거절하면 설정이 그대로이고, 주소를 비우거나 깨진 설정을 거쳐도 확인을 피할 수 없으며, 같은 서버 안의 변경은 묻지 않습니다 | REQ-0002-NFR-0001 |

### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-0002-01 | AC-0001 | `cargo test`, `vitest run` | behavior-test | `src-tauri/tests/settings.rs`, `frontend/tests/` |
| V-0002-02 | AC-0002 | `cargo test`, `vitest run` | contract-test | `src-tauri/tests/settings.rs`, `frontend/tests/` |
| V-0002-03 | AC-0003 | `cargo test` | behavior-test | `src-tauri/tests/receive.rs` |
| V-0002-04 | AC-0004 | `cargo test`, `vitest run`과 보안 리뷰 | behavior-test | `src-tauri/tests/tokens.rs`, `frontend/tests/` |
| V-0002-05 | AC-0005 | `cargo test` | behavior-test | `src-tauri/tests/receive.rs` |
| V-0002-06 | AC-0006 | `cargo test`. 시각과 기다림을 인자로 받아 실제로 기다리지 않습니다 | behavior-test | `src-tauri/tests/schedule.rs` |
| V-0002-07 | AC-0007 | `cargo test`와 보안 리뷰 | contract-test | `src-tauri/tests/borders.rs` |
| V-0002-08 | AC-0008 | `cargo test`, `vitest run` | behavior-test | `src-tauri/tests/receive.rs`, `frontend/tests/` |
| V-0002-09 | AC-0009 | 운영자가 개발용 앱을 써 봄 | manual-review | Task 증거 |
| V-0002-10 | AC-0010 | 화면 검토와 `vitest run` | manual-review | Task 증거, `frontend/tests/` |
| V-0002-11 | AC-0011 | `cargo test`. 등록하는 함수를 인자로 받아 PC의 등록을 바꾸지 않습니다 | behavior-test | `src-tauri/tests/settings.rs` |
| V-0002-12 | AC-0012 | `cargo test`와 개발용 앱에서 창을 눌러 봄, 보안 리뷰 | behavior-test | `src-tauri/tests/borders.rs`, Task 증거 |

자동 시험은 QA Inspector가, 화면과 트레이는 운영자가 판정합니다. 토큰 시험은 시험용 이름으로 자격 증명을 만들고 끝나면 지웁니다. 실제로 로그인하여 앱이 뜨는지는 앱을 설치하는 Spec이 확인합니다.

#### Historical and Navigation

- [작업 계획](plan.md)
