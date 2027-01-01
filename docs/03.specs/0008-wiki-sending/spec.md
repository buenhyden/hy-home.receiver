---
title: "Wiki Sending"
version: "1.0.1"
type: "sdlc/spec"
status: "approved"
owner: "Backend Engineer"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0008"
initial_authorization: "SPEC-0008-TSK-0001"
scope: {"subject": "hy-home.receiver", "layer": "product"}
---
# Wiki Sending

## Overview

### Goal

앱에서 PDF 하나나 웹 주소 하나를 위키로 보내고, 찾을 수 있게 되었는지 봅니다. 지금은 파일을 위키의 폴더에 직접 넣어야 합니다.

#### Owning Requirements

[REQ-0003](../../01.requirements/0003-wiki-desktop.md)의 FR-0010(보내기 토큰), FR-0013 ~ FR-0015와 품질 요구사항을 다룹니다. 설계는 [PROD-AD-0001](../../02.architecture/01.descriptions/0001-desktop-receiver.md)이, 지금의 구조와 그 경계는 [WS-AD-0007](../../00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md)과 [WS-ADR-0001](../../00.workspace/02.architecture/02.decisions/0001-feature-modules.md)이 정합니다. 위키 모듈에 함수가, 앱에 토큰 하나와 명령이 늘어나고 모듈의 경계는 그대로입니다.

### Consumers

운영자 한 사람이 자기 PC에서 씁니다.

## Scope

### In Scope

- `modules/wiki`: 파일과 주소 보내기, 보낸 자료의 목록
- `modules/https-client`: JSON이 아닌 본문 보내기
- 보내기 토큰, 보내기 화면, PC 안의 모의 위키

#### Dependencies

[SPEC-0003](../0003-wiki-reading/spec.md)의 모듈, 설정, 화면 위에 만듭니다. 새 패키지는 없습니다. 파일을 고르는 창은 이미 쓰는 `tauri-plugin-dialog`가 엽니다.

이 Spec의 승인은 [SPEC-0002](../0002-desktop-app-core/spec.md)의 토큰의 종류와 명령의 허용 목록을 아래에 적은 만큼 넓힙니다.

실제로 쓰려면 위키로 가는 HTTPS 경로와 보내기 토큰이 있어야 합니다. 토큰은 운영자가 직접 앱에 넣습니다. 실제 연결은 이 Spec의 완료 조건이 아니며 따로 승인받습니다.

### Out of Scope

- 여러 파일을 한꺼번에 보내기, 끌어다 놓기, PDF가 아닌 파일
- 클립보드나 폴더를 앱이 스스로 살펴 보내기
- 보낸 자료를 고치거나 지우기
- 실제 위키 연결, 토큰 발급, 앱 설치

## Behavior Contract

### Inputs and Outputs

#### Module

모두 보내기 토큰을 씁니다. 위키는 `document:add` 권한만으로 목록도 읽게 해 줍니다.

| 요청 | 보내는 것 | 제한 시간 |
| --- | --- | --- |
| `GET /v1/auth/me` | 없음 | 60초 |
| `POST /v1/library/files?name=&project=` | PDF의 바이트, `application/pdf` | 75초 |
| `POST /v1/library/links` | `{"url", "project"}` | 100초 |
| `GET /v1/library?project=` | 없음 | 60초 |

- 파일은 20,000,000바이트까지이고 `%PDF-`로 시작해야 합니다. 이름은 1 ~ 500자이며 제어 문자가 없습니다. 모듈이 보내기 전에 봅니다. 앱은 고른 파일을 한계보다 1바이트 더까지만 읽습니다. 네트워크 경로와 링크의 파일은 거절합니다.
- 주소는 SPEC-0003의 `open_link`와 같은 검사를 받습니다. `https`만 되고, 사용자 이름이 든 주소와 2,048자를 넘는 주소는 거절합니다. `#` 뒤는 떼고 보내며, 확인 창에도 뗀 주소를 보입니다.
- 모든 요청은 한 번만 보냅니다.
- 자료를 보내기 바로 전에 `GET /v1/auth/me`를 읽어 규약의 앞자리와 프로젝트의 권한을 확인합니다. 하나라도 맞지 않으면 자료를 보내지 않습니다.
- 자료를 보내기 시작한 뒤에는, 규약이 맞고 읽을 수 있는 202만 보낸 것이고, 아래 표의 오류 코드가 든 답만 보관되지 않은 것입니다. 그 밖의 모든 일은 `SENT_UNKNOWN`입니다. 답이 없음, 끊김, 시간이 지남, 규약이 없거나 다름, 읽을 수 없거나 너무 큰 답, 모르는 상태나 코드가 그렇습니다.
- 연결이나 인증서에서 멈춰 자료를 보내지 않은 것이 확실한 일은 SPEC-0003의 오류입니다. 확실하지 않으면 `SENT_UNKNOWN`입니다.

| 종류 | 값 |
| --- | --- |
| 상태 | `WAITING`, `SEARCHABLE`, `REFUSED` |
| 거절한 까닭 | `NO_TEXT`, `PAGES_WITHOUT_TEXT`, `ENCRYPTED`, `UNREADABLE`, `TOO_COMPLEX`, `TOO_LARGE`, `SENSITIVE_CONTENT` |
| 멈춘 까닭(`stopped`) | `FOLDER_SHRANK`, `FOLDER_WAS_MISSING`, `SOURCE_TOO_LARGE` |
| 둘 다의 오류 | `DENIED`, `NO_FOLDER`, `LIBRARY_FULL`, `INTAKE_OFF`, `BUSY` |
| 파일의 오류 | `NOT_A_PDF`, `TOO_LARGE`, `TOO_SLOW`, `NAME_NOT_ALLOWED` |
| 주소의 오류 | `LINK_NOT_ALLOWED`, `LINK_IS_PDF`, `PAGE_NEEDS_LOGIN`, `PAGE_BLOCKED`, `PAGE_EMPTY`, `PAGE_UNREADABLE`, `PAGE_NOT_FOUND`, `PAGE_BUSY`, `READER_UNAVAILABLE` |

목록의 모르는 상태와 까닭은 저마다 일반 코드 하나로 바꿉니다. 앱에는 이미 "서버의 답이 너무 크다"는 뜻의 `TOO_LARGE`가 있으므로, 보내기의 오류와 까닭은 그것과 섞이지 않는 이름으로 화면에 넘깁니다.

#### Token and Projects

보내기 토큰은 읽기 토큰과 따로 둡니다. 앱은 보내는 요청과 그 목록에 읽기 토큰을 쓰지 않고, 검색, 답변, 근거, 문서에 보내기 토큰을 쓰지 않습니다. 둘 가운데 하나만 있어도 그 토큰의 화면은 됩니다. 서버를 묻는 창은 이 토큰도 그 서버로 간다고 알립니다. 보관하고 보이는 방법은 다른 토큰과 같습니다.

보낼 수 있는 프로젝트는 `GET /v1/auth/me`가 `document:add` 권한이 있다고 알려 주는 것뿐입니다. `전체`는 없습니다. 목록을 읽지 못하면 보내지 않습니다. 화면이 준 프로젝트가 그 안에 있는지 앱이 묻기 전에 확인합니다. 설정의 시작할 프로젝트가 그 안에 있으면 먼저 골라 둡니다.

#### Sending

1. 사람이 프로젝트를 고릅니다.
2. 파일이면 단추를 누르고, 앱이 Windows의 파일 창을 엽니다. 화면은 경로를 받거나 주지 않습니다. 주소이면 사람이 적습니다.
3. 앱이 위의 검사를 하고 Windows 창으로 묻습니다. 파일은 이름, 크기, 프로젝트를, 주소는 전체와 서버와 프로젝트를 보입니다. 보이지 않는 글자는 `[U+200B]`처럼 적습니다. 파일의 창은 고친 판을 보내도 위키에 옛 판이 함께 남는다고 알립니다. 주소의 창은 위키가 그 주소를 열어 읽으며, 앞서 보낸 같은 주소의 글을 바꿀 수 있다고 알립니다. 주소에 `?` 뒤의 값이 있으면 열쇠나 서명일 수 있다고 알립니다. 경로에 든 비밀 값은 앱이 알아보지 못합니다. 기본 버튼은 취소입니다.
4. 확인하면 보냅니다. 확인하는 동안 파일이 바뀌어도 읽어 둔 바이트를 보냅니다.

이 창도 SPEC-0003의 규칙을 따라, 다른 확인 창과 합쳐 한 번에 하나만 뜹니다. 한 번에 하나만 보냅니다. 앞의 것을 보내는 동안의 다른 요청은 거절합니다. 그동안 검색과 보고서 수신은 됩니다.

#### Result and List

- 보낸 결과는 "보냈습니다. 찾을 수 있게 되기까지 조금 걸립니다"입니다. 내용이 같은 자료가 이미 있으면 새로 보관하지 않았다고 알립니다.
- 목록은 고른 프로젝트의 최근 200개를 새것부터 보이고, 더 있으면 그렇다고 알립니다. 위키의 폴더에 사람이 직접 넣은 파일도 나옵니다. 읽기 토큰이 있으면 찾을 수 있는 자료를 문서 화면에서 엽니다. 이름의 보이지 않는 글자는 SPEC-0003처럼 적습니다. 프로젝트를 바꾼 뒤에 온 이전 답은 버립니다. 상태는 기다리는 중, 찾을 수 있음, 거절됨이고, 거절에는 까닭을 붙입니다.
- 기다리는 자료가 있고 화면이 보이는 동안 15초마다 다시 읽습니다. 10분이 지나면 멈추고 단추로 읽습니다. 어느 쪽이든 같은 프로젝트를 앞서 읽은 때부터 10초가 지나야 다시 읽습니다.
- `stopped`에 값이 있으면 "수집이 멈춰 있습니다. 위키 관리자가 확인해야 합니다"와 까닭을 보입니다. 모르는 값도 멈춘 것으로 봅니다.

#### Interfaces

| 명령 | 하는 일 |
| --- | --- |
| `wiki_library_projects` | 보낼 수 있는 프로젝트 |
| `wiki_send_file` | 프로젝트를 받아, 파일을 고르고 확인받고 보내기 |
| `wiki_send_link` | 프로젝트와 주소를 받아, 확인받고 보내기 |
| `wiki_library` | 보낸 자료의 목록 |

`read_state`, `save_token`, `delete_token`은 보내기 토큰도 다룹니다. 창의 코드가 바뀌어도 파일은 사람이 두 창을, 주소는 확인 창 하나를 지나야 나갑니다. 남는 위험: 바뀐 코드가 읽은 글을 주소에 담아 보내려 할 수 있고, 그 주소는 위키를 거쳐 거기 적힌 사이트에도 닿습니다. 사람이 읽지 않고 확인하는 위험도 남습니다.

#### Frontend Design Contract

| 항목 | 값 |
| --- | --- |
| 기준 | [DESIGN.md](../../../DESIGN.md) |
| 플랫폼, 테마, 움직임 | `desktop`, `console`, `none` |
| 디자인 시스템 | 3.19.1 |
| 화면 | 위키 화면 안의 `보내기`. `FieldInput`, `FieldSelect`, `ActionButton`, `StatusBadge`, `FeedbackBanner`, `EmptyStatePanel` |

누르는 영역은 44단위 이상이고, 키보드만으로 모두 쓸 수 있으며, 상태를 색으로만 나타내지 않습니다.

### Failure Behavior

| 상황 | 결과 |
| --- | --- |
| PDF가 아님, 너무 큼, 읽을 수 없음, 이름이나 주소가 틀림 | 묻기 전에 까닭을 보이고 아무것도 보내지 않습니다 |
| 사람이 취소함 | 아무것도 보내지 않고 화면은 그대로입니다 |
| 보내기 토큰이 없음 | 보내기 화면이 없습니다. 읽는 화면은 그대로입니다 |
| 보낼 수 있는 프로젝트가 없거나 그 목록을 읽지 못함 | 저마다 그렇다고 알리고 보내는 단추를 막습니다 |
| `SENT_UNKNOWN` | 보냈는지 알 수 없다고 알리고 목록을 보게 합니다. 다시 보내지 않습니다 |
| `TOO_SLOW` | 보내는 것이 너무 느려 보관되지 않았다고 알립니다 |
| 확인한 뒤에 위키가 이름, 주소, 형식, 크기를 거절함 | 보냈지만 위키가 보관하지 않았다고 까닭과 함께 알립니다 |
| 권한이 없음, 폴더가 없음, 폴더가 가득 참, 보내기가 꺼져 있음, 위키나 페이지를 읽는 곳이 바쁘거나 쓸 수 없음 | 저마다 다른 설명을 보입니다. 바쁜 것은 잠시 뒤에 사람이 다시 보내라고 안내합니다 |
| 페이지에 로그인이 필요함, 막힘, 비었음, 읽을 수 없음, 없음, PDF 주소임 | 저마다 다른 설명을 보입니다. PDF 주소이면 내려받아 파일로 보내라고 안내합니다 |
| 목록을 읽지 못함 | 앞의 목록을 두고 오래된 것이라고 알립니다 |

코드, 오류, 로그, 설정, 창의 저장소에는 파일의 이름과 경로, 주소, 토큰이 없습니다.

## Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-0001 | 모듈, 앱, 화면의 모든 자동 시험이 통과합니다 | `modules`, `src-tauri`, `frontend` | 합성 자료, PC 안의 모의 위키 | 모든 PR | V-0008-01 ~ V-0008-06, V-0008-08 |
| CHK-0002 | 운영자가 화면을 봅니다 | 개발용 앱 | 합성 자료, PC 안의 모의 위키 | 마지막 PR | V-0008-07 |

### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | 모의 위키가 받은 바이트가 고른 PDF와 같고, 보낸 주소와 프로젝트가 확인 창에 보인 것과 같습니다. 이름의 한글과 기호도 그대로 갑니다 | REQ-0003-FR-0013 |
| AC-0002 | 창에서 거절하거나 검사에 걸리면 자료를 보내는 요청이 없습니다. 규약이 `2.0`인 위키에도 그렇습니다. 두 확인 창에 위의 알림이 모두 있고, 값이 든 주소에는 알림이 더 있으며, `#` 뒤는 나가지 않습니다. 화면의 코드로는 파일을 고르거나 확인할 수 없고, 확인 창은 하나만 뜨며, 보내는 동안의 다른 보내기는 거절됩니다. 네트워크 경로와 링크의 파일도 거절됩니다 | REQ-0003-FR-0013 |
| AC-0003 | 답이 늦거나 끊기거나, 202에 규약이 없거나 다르거나, 답을 읽을 수 없거나 너무 크거나, 502나 모르는 코드가 오면 보내는 요청은 하나이고, 보냈는지 알 수 없다고 알립니다 | REQ-0003-FR-0013, REQ-0003-FR-0015 |
| AC-0004 | 표의 모든 상태와 까닭, 멈춘 까닭과 모르는 값이 글로 보입니다. 더 있는 목록은 그렇다고 알리고, 10초 안에 다시 읽지 않으며, 10분 뒤에 멈춥니다. 문서를 여는 단추는 읽기 토큰이 있고 찾을 수 있는 자료에만 있습니다 | REQ-0003-FR-0014 |
| AC-0005 | 보내기 토큰이 없으면 화면이 없고, `document:add`가 없는 프로젝트는 나오지 않고 앱도 거절합니다. 하나도 없으면 그렇다고 알립니다. 보내기의 네 요청에 읽기 토큰이, 검색, 답변, 근거, 문서에 보내기 토큰이 쓰이지 않습니다. 토큰이 하나만 있어도 그 화면은 되고, 서버를 묻는 창은 보내기 토큰도 말합니다 | REQ-0003-FR-0010, REQ-0003-NFR-0001 |
| AC-0006 | 표식을 넣은 이름, 주소, 토큰이 설정, 로그, 오류, 창의 저장소에 없습니다. 보내는 동안에도 수신과 다른 명령이 됩니다 | REQ-0003-NFR-0002, REQ-0003-NFR-0003 |
| AC-0007 | 보내기 화면이 WCAG 2.2 AA를 만족합니다 | REQ-0003-NFR-0004 |
| AC-0008 | 표의 모든 오류 코드와 실패 표의 상황마다 정한 설명이 나오고, 위키가 준 글이 코드로 보이지 않습니다 | REQ-0003-FR-0013, REQ-0003-FR-0015 |

### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-0008-01 | AC-0001 | `cargo test` | behavior-test | `modules/wiki/tests/`, `src-tauri/tests/wiki.rs` |
| V-0008-02 | AC-0002 | `cargo test`, 개발용 앱에서 창을 눌러 봄, 보안 리뷰 | behavior-test | `src-tauri/tests/wiki.rs`, Task 증거 |
| V-0008-03 | AC-0003 | `cargo test`, `vitest run` | behavior-test | `modules/wiki/tests/`, `frontend/tests/` |
| V-0008-04 | AC-0004 | `cargo test`, `vitest run` | contract-test | `modules/wiki/tests/`, `frontend/tests/` |
| V-0008-05 | AC-0005 | `cargo test`, `vitest run` | behavior-test | `src-tauri/tests/wiki.rs`, `frontend/tests/` |
| V-0008-06 | AC-0006 | `cargo test`, `vitest run` | behavior-test | `src-tauri/tests/wiki.rs`, `frontend/tests/` |
| V-0008-07 | AC-0007 | 화면 검토와 `vitest run` | manual-review | Task 증거, `frontend/tests/` |
| V-0008-08 | AC-0008 | `cargo test`, `vitest run` | contract-test | `modules/wiki/tests/`, `frontend/tests/` |

자동 시험은 QA Inspector가, 화면은 운영자가 판정합니다. 파일 창과 확인 창은 시험에서 함수로 받습니다.

#### Historical and Navigation

- [작업 계획](plan.md)
