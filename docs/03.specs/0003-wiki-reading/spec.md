---
title: "Wiki Reading"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "Backend Engineer"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0003"
scope: {"subject": "hy-home.receiver", "layer": "product"}
---
# Wiki Reading

## Overview

### Goal

앱에서 위키를 찾고, 답을 받고, 근거와 문서를 읽습니다. 위키의 웹 화면을 옮기는 네 묶음 가운데 첫 번째이며, 이것만으로도 쓸 수 있습니다.

#### Owning Requirements

[REQ-0003](../../01.requirements/0003-wiki-desktop.md)의 FR-0001 ~ FR-0004, FR-0010(읽기 토큰까지), FR-0011, FR-0012와 품질 요구사항을 다룹니다. 구조는 [PROD-AD-0001](../../02.architecture/01.descriptions/0001-desktop-receiver.md), [PROD-ADR-0001](../../02.architecture/02.decisions/0001-feature-modules.md), [PROD-ADR-0002](../../02.architecture/02.decisions/0002-shared-https-client.md)를 따릅니다.

### Consumers

운영자 한 사람이 자기 PC에서 씁니다. 다음 묶음들이 같은 모듈과 화면을 이어 씁니다.

## Scope

### In Scope

- 모듈 `modules/wiki`와, 두 모듈이 함께 쓰는 `modules/https-client`
- 위키 스위치, 주소, CA 파일, 시작할 프로젝트, 읽기 토큰
- 검색, 답변, 근거, 문서 읽기 화면
- PC 안의 모의 위키

#### Dependencies

새 패키지는 없습니다. 문서를 안전한 HTML로 바꾸는 일은 이미 쓰는 디자인 시스템 3.19.1의 `renderMarkdown`이 합니다. 브라우저를 여는 일은 이미 쓰는 `windows-sys`의 기능을 하나 더 켜서 합니다.

실제 위키에 연결하려면 위키로 가는 HTTPS 경로와 읽기 토큰이 있어야 합니다. 둘 다 위키 쪽에서 운영자의 승인을 받아 만들며, 이 Spec의 완료 조건이 아닙니다.

#### Moved Code

웹 화면의 코드를 이 저장소로 옮깁니다. 옮길 파일의 목록은 운영자가 승인합니다. 글에 든 컴퓨터, 프로젝트, 저장소의 이름은 일반 이름이나 합성 이름으로 바꿉니다. 웹 서버에서만 쓰는 부분은 옮기지 않습니다.

### Out of Scope

- 지식 페이지 열기와 쓰기, 검토함, 출처, 작업, 점검, 운영, 하늘 보기: 다음 묶음의 Spec
- 관리 토큰: 그것을 처음 쓰는 다음 묶음
- 실제 위키 연결, 토큰 발급, 앱 설치, 웹 화면을 없애는 일: 각각 따로 승인받습니다
- 받은 자료의 저장, 화면의 언어 변경

## Behavior Contract

### Inputs and Outputs

#### Module

- 모듈은 주소, CA 파일, 토큰, 시간을 인자로 받고 Tauri와 다른 기능 모듈을 모릅니다.
- 요청의 경로는 모듈 안에 있습니다. 화면이 주는 값은 형식을 검사한 뒤 넣습니다. 식별자는 UUID, 근거는 UUID와 숫자, 질문은 1 ~ 200자, 문서 안의 경로는 1 ~ 4096자입니다.
- 모든 요청은 한 번만 보냅니다. 다시 하는 일은 사람이 정합니다.
- 제한 시간은 60초이고 답변만 180초입니다. 답변은 앱이 기다리기를 그만둬도 비용이 들 수 있기 때문입니다. 응답은 8 MiB까지 읽습니다.
- 성공한 응답의 `Wiki-Contract`가 `1.`로 시작하지 않거나 없으면 내용을 쓰지 않습니다. 실패한 응답에는 이 머리글이 없을 수 있습니다.
- 모르는 항목은 지나칩니다. 화면이 쓰는 항목이 없거나 형식이 다르면 잘못된 응답입니다.

#### Settings and Token

| 항목 | 규칙 |
| --- | --- |
| 스위치 | 처음에는 꺼져 있습니다. 꺼져 있으면 위키 화면이 메뉴에 없고 앱이 요청을 보내지 않습니다 |
| 주소 | `https`이고 경로, 사용자 이름, 질의가 없습니다 |
| CA 파일 | 보고서 수신의 CA 파일과 같은 형식 규칙을 따릅니다. 비우면 공인 인증서만 믿습니다 |
| 시작할 프로젝트 | 비우면 전체입니다 |
| 읽기 토큰 | 다른 토큰과 같은 방식으로 자격 증명 저장소에만 두고, 화면에는 `설정됨`이나 `없음`만 보입니다 |

- 주소가 다른 서버로 바뀌면 [SPEC-0002](../0002-desktop-app-core/spec.md)의 Windows 창으로 먼저 묻습니다.
- 위키 설정이 틀려도 보고서 수신은 이어집니다. 그 반대도 같습니다.
- 새 항목이 없는 지금의 설정 파일은 그대로 읽힙니다. 앱을 이전 판으로 되돌리면 새 항목이 든 파일을 읽지 못하므로, 이전 판은 파일을 두고 수신을 멈춥니다.

#### Search

- 프로젝트 목록은 토큰으로 읽을 수 있는 프로젝트입니다. 목록을 읽지 못하면 시작할 프로젝트만 고를 수 있고 전체로 바꾸지 않습니다. 시작할 프로젝트가 목록에 없으면 찾지 않고 다시 고르게 합니다.
- 결과는 지식 페이지와 원본 문서로 나눠 보입니다. 페이지는 주장, 근거의 상태, 승인한 때를 보이며, 여는 일은 다음 묶음에서 더합니다.
- 약한 근거, 정하지 못한 시점, 의미 검색을 쓰지 못한 일, 빠진 자료와 그 이유를 글로 알립니다.

#### Answers

- 사람이 단추를 눌러야 묻습니다. 기다리는 동안 단추와 모델 고르기를 막고, 앱도 답변 요청을 한 번에 하나만 보냅니다.
- 모델은 질문마다 내 모델에서 시작합니다. 다른 회사의 모델을 고르면 무엇이 나가고 얼마나 보관되는지 먼저 보이고, 한 번 물으면 내 모델로 돌아갑니다. 이번 달 비용과 상한을 보입니다.
- 시점을 고른 질문에는 다른 회사의 모델을 보이지 않습니다. 앱도 그런 요청을 거절합니다.
- 답은 문서에서 고른 부분을 그대로 보이고, 부분마다 근거의 자리를 붙입니다. 확인하지 않은 답과 의심스러운 부분은 그렇다고 적습니다.
- 질문이나 프로젝트를 바꾼 뒤에 온 이전 답은 보이지 않습니다.

#### Evidence and Documents

- 근거는 화면 옆에 열리고, 닫으면 초점이 연 자리로 돌아갑니다. 옛 판본이면 알립니다. 근거에서 문서의 그 줄로 갈 수 있습니다.
- Markdown 문서는 읽기 좋게 보이고, 원문을 줄 번호와 함께 볼 수도 있습니다. 다른 문서는 원문으로 보입니다.
- 바꾸는 일은 따로 도는 작업자에서 5초까지만 합니다. 실패하면 원문을 보이고 그 사실을 알립니다. 문서의 HTML과 스크립트는 버리고, 그림은 이름만 보입니다.
- 원문, 근거, 답에서 눈에 보이지 않는 글자는 `[U+200B]`처럼 적습니다.

#### Links

| 링크 | 동작 |
| --- | --- |
| 같은 문서 안의 제목 | 그 자리로 갑니다 |
| 같은 저장소의 파일 | 위키에 물어, 있으면 앱에서 열고 없으면 저장소의 주소를 아래처럼 묻습니다 |
| `https` 주소 | 앱이 주소를 Windows 창에 보이고, 사람이 확인하면 기본 브라우저로 엽니다 |
| 그 밖의 주소 | 열리지 않고 글로만 보입니다 |

문서나 근거의 `GitHub에서 열기`는 화면이 주소를 주지 않습니다. 앱이 문서를 다시 읽어 주소를 만들므로 묻지 않고 엽니다.

#### Interfaces

[SPEC-0002](../0002-desktop-app-core/spec.md)의 허용 목록에 아래 명령만 더합니다. API의 주소나 경로를 받는 명령은 없습니다.

| 명령 | 하는 일 |
| --- | --- |
| `wiki_projects` | 읽을 수 있는 프로젝트 |
| `wiki_search` | 질문, 프로젝트, 시점으로 찾기 |
| `wiki_answer_models` | 고를 수 있는 모델과 이번 달 비용 |
| `wiki_answer` | 답 하나 |
| `wiki_evidence` | 근거 하나의 원문 |
| `wiki_document` | 문서 하나 |
| `wiki_beside` | 문서의 링크가 가리키는 문서 |
| `wiki_open_source` | 문서의 줄을 GitHub에서 열기 |
| `open_link` | 주소를 확인받고 브라우저에서 열기 |

`read_state`는 위키의 설정, 문제, 토큰의 유무를 더해 줍니다. `save_settings`, `save_token`, `delete_token`, `pick_path`는 위키의 값도 받습니다. 명령은 창과 수신을 멈추지 않는 곳에서 돕니다.

남는 위험: 창의 코드가 바뀌면 읽은 글을 주소에 담아 `open_link`로 내보내려 할 수 있습니다. 사람이 Windows 창에서 주소를 보고 확인해야 열리며, 긴 주소는 거절합니다(2,048자). 읽지 않고 확인하는 위험은 남습니다.

#### Frontend Design Contract

| 항목 | 값 |
| --- | --- |
| 기준 | [DESIGN.md](../../../DESIGN.md) |
| 플랫폼, 테마, 움직임 | `desktop`, `console`, `none` |
| 디자인 시스템 | 3.19.1. 설치된 판을 그대로 씁니다 |
| 검색과 답변 | `FieldInput`, `FieldSelect`, `ActionButton`, `StatusBadge`, `FeedbackBanner`, `EmptyStatePanel` |
| 문서 | `renderMarkdown`, `TextViewer` |
| 설정 | SPEC-0002의 설정 화면에 묶음 하나를 더합니다 |
| 벗어난 점 | 없음. 색, 글자, 간격을 직접 적지 않습니다 |

누르는 영역은 44단위 이상이고, 키보드만으로 모두 쓸 수 있으며, 상태를 색으로만 나타내지 않습니다. 근거의 자리가 좁은 창에서는 본문을 가리지 않게 아래에 놓입니다.

### Failure Behavior

| 상황 | 결과 |
| --- | --- |
| 위키가 답하지 않음, 인증서가 맞지 않음, 시간이 지남 | 다른 코드와 쉬운 설명을 보입니다. 적은 질문은 남습니다 |
| 토큰이 틀렸거나 권한이 없음 | 그렇다고 알리고 설정으로 안내합니다 |
| 자료가 없거나 읽을 권한이 없음 | 둘을 나누지 않고 함께 알립니다. 위키가 둘을 구분해 주지 않습니다 |
| 규약이 다름 | 결과를 보이지 않고 앱과 위키의 판이 맞지 않는다고 알립니다 |
| 응답이 너무 크거나 형식이 다름 | 내용을 쓰지 않고 코드를 보입니다 |
| 모델이 답하지 못함 | 검색 결과는 그대로 두고 답의 자리에 이유를 보입니다 |
| 브라우저를 열지 못함 | 코드를 보이고 화면은 그대로입니다 |

코드, 오류, 로그에는 주소, 토큰, 질문, 문서의 글이 없습니다. 앱은 위키의 일을 로그에 적지 않습니다.

## Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-0001 | 모듈, 앱, 화면의 모든 자동 시험이 통과합니다 | `modules`, `src-tauri`, `frontend` | 합성 자료, PC 안의 모의 위키 | 모든 PR | V-0003-01 ~ V-0003-10 |
| CHK-0002 | 운영자가 화면을 봅니다 | 개발용 앱 | 합성 자료, PC 안의 모의 위키 | 마지막 PR | V-0003-11 |

### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | 옮긴 HTTPS 부분으로도 보고서 수신의 모든 시험이 그대로 통과하고, 기능 모듈은 서로도 Tauri도 쓰지 않습니다 | REQ-0003-NFR-0001 |
| AC-0002 | 모의 위키에서 페이지와 문서를 찾고, 약한 근거와 빠진 자료가 글로 보입니다 | REQ-0003-FR-0001 |
| AC-0003 | 답은 사람이 물을 때만, 한 번에 하나만 요청합니다. 다른 회사의 모델은 안내를 보인 뒤에만 쓰이고, 한 번 물으면 내 모델로 돌아가며, 시점이 있으면 거절됩니다 | REQ-0003-FR-0002 |
| AC-0004 | 스크립트, HTML, 그림, 위험한 링크, 숨은 글자, 끝없는 인용이 든 문서를 열어도 실행과 요청이 없고, 읽을 수 있는 글이 보입니다 | REQ-0003-FR-0003 |
| AC-0005 | 링크는 표대로만 열립니다. Windows 창에서 거절하면 열리지 않고, 창의 코드로는 확인할 수 없습니다 | REQ-0003-FR-0004 |
| AC-0006 | 새 설정과 끈 뒤에는 위키로 가는 요청이 없습니다. 틀린 항목마다 이유가 나옵니다 | REQ-0003-FR-0010 |
| AC-0007 | 표식을 넣은 토큰과 질문과 문서가 설정 파일, 로그, 오류에 없고, 토큰은 명령의 응답에도 없습니다. 새 서버는 확인을 받아야 저장됩니다 | REQ-0003-NFR-0001, REQ-0003-NFR-0002 |
| AC-0008 | 목록을 읽지 못하거나 시작할 프로젝트가 없어져도 전체에서 찾는 요청이 나가지 않습니다 | REQ-0003-FR-0011 |
| AC-0009 | 규약이 `2.0`이거나 없는 성공 응답은 쓰이지 않습니다. 규약 `1.1`과 모르는 항목은 받아들입니다 | REQ-0003-FR-0012 |
| AC-0010 | 위키가 답하지 않는 동안에도 보고서 수신이 제때 돌고 화면이 눌립니다 | REQ-0003-NFR-0003 |
| AC-0011 | 위키 화면이 WCAG 2.2 AA를 만족합니다. 키보드, 화면 낭독기 이름, 초점, 대비, 200% 확대, 밝은 화면과 어두운 화면을 봅니다 | REQ-0003-NFR-0004 |

### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-0003-01 | AC-0001 | `cargo test` | behavior-test | `modules/vault-receiver/tests/`, `src-tauri/tests/borders.rs` |
| V-0003-02 | AC-0002 | `cargo test`, `vitest run` | behavior-test | `modules/wiki/tests/`, `frontend/tests/` |
| V-0003-03 | AC-0003 | `cargo test`, `vitest run` | behavior-test | `modules/wiki/tests/`, `src-tauri/tests/wiki.rs`, `frontend/tests/` |
| V-0003-04 | AC-0004 | `vitest run`과 개발용 앱에서 열어 봄, 보안 리뷰 | behavior-test | `frontend/tests/`, Task 증거 |
| V-0003-05 | AC-0005 | `cargo test`, `vitest run`, 개발용 앱에서 창을 눌러 봄, 보안 리뷰 | behavior-test | `src-tauri/tests/wiki.rs`, `frontend/tests/`, Task 증거 |
| V-0003-06 | AC-0006 | `cargo test`, `vitest run` | behavior-test | `src-tauri/tests/wiki.rs`, `frontend/tests/` |
| V-0003-07 | AC-0007 | `cargo test`와 보안 리뷰 | behavior-test | `src-tauri/tests/wiki.rs`, `src-tauri/tests/borders.rs` |
| V-0003-08 | AC-0008 | `cargo test`, `vitest run` | behavior-test | `src-tauri/tests/wiki.rs`, `frontend/tests/` |
| V-0003-09 | AC-0009 | `cargo test` | contract-test | `modules/wiki/tests/` |
| V-0003-10 | AC-0010 | `cargo test`와 개발용 앱에서 답을 늦춰 봄 | behavior-test | `src-tauri/tests/wiki.rs`, Task 증거 |
| V-0003-11 | AC-0011 | 화면 검토와 `vitest run` | manual-review | Task 증거, `frontend/tests/` |

자동 시험은 QA Inspector가, 화면은 운영자가 판정합니다. 시험은 브라우저를 실제로 열지 않도록 여는 함수를 인자로 받습니다.

#### Historical and Navigation

- [작업 계획](plan.md)
