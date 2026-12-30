---
title: "Vault Receiver Module"
version: "1.3.3"
type: "sdlc/spec"
status: "approved"
owner: "Backend Engineer"
updated: "2026-12-30"
layer: "specs"
artifact_id: "SPEC-0001"
scope: {"subject": "hy-home.receiver", "layer": "product"}
---
# Vault Receiver Module

## Overview

### Goal

Rust 패키지 `modules/vault-receiver`가 수신 한 번을 처음부터 끝까지 수행합니다. 대기열의 보고서를 받아 Vault 노트로 쓰고, 수신을 확인하고, 신호를 보냅니다. 화면이나 Tauri 없이 합성 자료와 모의 Gateway로 시험합니다.

#### Owning Requirements

[REQ-0002](../../01.requirements/0002-desktop-receiver.md)의 수신 요구사항을 다룹니다. 구조는 [PROD-AD-0001](../../02.architecture/01.descriptions/0001-desktop-receiver.md)과 [PROD-ADR-0001](../../02.architecture/02.decisions/0001-feature-modules.md)을 따릅니다.

### Consumers

`src-tauri/` 공통부가 이 모듈을 부릅니다. 공통부와 화면은 다음 Spec에서 만듭니다.

## Scope

### In Scope

- 항목 ID, 노트 형식 1, 잠금과 상태 기록 계약 1, 대기열 API 1.1.0, 실행 신호와 백업 신호, 14일 로그
- 필요한 이름, 필드, 제한, 코드는 [계약 문서](02.contracts/data-model.md)에 있습니다
- 공유 시험 자료 두 파일의 복사. 운영자가 2026-12-30에 복사를 승인했습니다. 함께 승인된 형식 정의 파일은 시험에 쓰지 않고 비공개 저장소의 이름이 들어 있어 복사하지 않습니다

| 파일 | SHA-256 |
| --- | --- |
| `modules/vault-receiver/tests/data/item-id-v1.vectors.json` | `9929eb8a762f79ee53dff003a6ef2e2a6a4bd2f1aecb360af76380c7039d999f` |
| `modules/vault-receiver/tests/data/note-output-v1.vectors.json` | `70ce3c47b6c4e44d6618d8bda04f8583cb0a2d7305aa2016dbc5d0694cfaa06e` |

#### Secret Scan

두 벡터 파일은 합성 해시와 가짜 계정이 든 주소 때문에 비밀정보 검사에 걸립니다. `scripts/project/checks.py`에 경로와 전체 SHA-256이 모두 같은 파일만 통과시키는 목록을 둡니다. 현재 파일의 검사와 push할 커밋의 검사 모두 저장소의 원래 경로와 커밋된 바이트로 비교합니다. 내용이 바뀌면 다시 검사에 걸립니다.

#### Dependencies

모두 `Cargo.lock`으로 고정합니다. 운영자는 HTTPS, JSON, 해시, URL, 정규식 패키지의 사용을 승인했습니다. `unicode-normalization`, `time`, `uuid`, `windows-sys`, `rcgen`과 `rustls`는 이 Spec의 승인에 포함합니다.

| 패키지 | 쓰는 이유 |
| --- | --- |
| `serde`, `serde_json` | 대기열, 기록, 신호의 JSON |
| `sha2` | 본문과 블록의 해시 |
| `url` | 이전 수신기와 같은 WHATWG 규칙의 주소 해석 |
| `regex` | 줄의 형식 검사. 앞뒤 글자를 보는 규칙은 직접 구현해 `fancy-regex`가 필요 없습니다 |
| `ureq` (`rustls`와 `ring`) | 비동기 실행 환경이 필요 없는 HTTPS |
| `unicode-normalization` | 메일 항목 ID의 NFC 변환 |
| `time` | 한국 날짜, 시각 검사, 로그 이름 |
| `uuid` | 잠금의 `nonce`와 임시 파일 이름 |
| `windows-sys` | 프로세스와 부팅 시각, 파일과 볼륨의 식별 |
| `rustls` | `ureq`가 쓰는 TLS. 암호 패키지로 `ring`을 고르고 인증서 거부를 구별합니다. 시험에서는 TLS 서버입니다 |
| `rcgen` (시험 전용) | 모의 Gateway의 인증서 |

### Out of Scope

- 설정 화면, 토큰 보관, 일정, 트레이, 이전 설정 가져오기: 다음 Spec
- 학습 노트, 위키
- 실제 대기열, 실제 토큰, 실제 Vault, 실제 신호: 이 Spec의 승인에 들어 있지 않습니다

## Behavior Contract

### Inputs and Outputs

모듈은 환경 변수를 읽지 않습니다. 주소, 폴더, 묶음, 제한 시간, 인증서, 토큰, 신호의 서비스 이름, 현재 시각을 모두 인자로 받습니다. 실제 묶음의 이름과 제목은 코드에 적지 않습니다. 결과는 건수와 코드이며 주소, ID, 경로, 제목, 본문, 토큰을 담지 않습니다.

1. 잠금을 얻고, 이전 실행이 스테이징에 남긴 임시 파일을 지웁니다. 이름이 소문자 16진수와 `-`로 된 36자에 `.part`가 붙은 파일만 지웁니다. 스테이징 폴더가 Vault와 다른 볼륨이면 끝냅니다.
2. 목록을 20건씩 끝까지 읽으며 첫 회차를 처리합니다. 재실행분이 있으면 목록을 처음부터 다시 읽으며 재실행분을 처리합니다.
3. 보고서마다 형식과 해시를 확인하고, `pending`을 저장하고, 노트를 쓰고, `current`로 옮긴 뒤 수신을 확인합니다.
4. 잠금을 풀고, 로그를 쓰고, 실행 신호와 기다리는 백업 신호를 보냅니다.

새 노트는 이미 있는 이름을 덮어쓰지 않는 방식으로 놓고, 고친 노트는 한 번에 바꿔 놓습니다.

#### Interfaces

| 공개 함수 | 하는 일 |
| --- | --- |
| `check_config` | 값을 검사하고 항목별 코드를 돌려줍니다. 폴더는 Vault와 Git 저장소 밖이어야 하고 주소는 `https`여야 합니다 |
| `run` | 수신 한 번. 대기열 읽기가 꺼져 있으면 부르지 않으므로 신호도 나가지 않습니다 |

이전 스크립트의 쓰지 않고 세기만 하는 방식은 요구사항에 없어 옮기지 않습니다.

#### HTTPS

- 프록시를 쓰지 않고, 다른 주소로 넘기는 응답(redirect)을 따라가지 않습니다.
- CA 파일을 정하면 그 CA만 믿습니다. 정하지 않으면 지금처럼 패키지에 든 Mozilla 목록을 믿습니다.
- 제한 시간은 요청 전체에 겁니다. 지금 수신기는 응답이 멈춘 시간에 겁니다.

### Failure Behavior

| 상황 | 결과 |
| --- | --- |
| 다른 수신기가 잠금을 쥠 | `ALREADY_RUNNING`. 노트, 기록, 확인, 실행 신호가 없습니다. 로그와 백업 신호는 남습니다 |
| 연결 끊김, 시간 초과, 서버 오류 | 30초와 120초 뒤 다시 시도하고, 그래도 안 되면 실행을 끝냅니다 |
| 인증 실패, TLS 오류, 잘못된 응답, 복원 보류 | 다시 시도하지 않고 실행을 끝냅니다. TLS 검증을 끄는 설정은 없습니다 |
| 확인하는 사이 더 새 판으로 바뀜 | 오류가 아니라 `replaced`로 셉니다 |
| 안전하게 쓸 수 없는 보고서 | 파일을 그대로 두고 확인하지 않으며, 다음 보고서로 넘어갑니다 |
| 출처를 읽지 못한 보고서 | 노트에 적고 확인하지 않습니다 |
| 사람이 지운 노트나 재실행분 블록 | 다시 만들지 않고 확인합니다 |
| 로그나 신호 실패 | 수신 결과를 바꾸지 않습니다 |

## Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-0001 | 모듈의 모든 시험이 통과합니다 | `modules/vault-receiver` | 합성 자료, PC 안의 모의 서버 | 모든 PR | V-0001-01 ~ V-0001-14 |

### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | 항목 ID가 공유 벡터의 모든 경우와 같습니다 | REQ-0002-NFR-0003 |
| AC-0002 | 노트, 결과, 기록이 공유 벡터의 모든 단계에서 바이트까지 같습니다 | REQ-0002-NFR-0003, REQ-0002-FR-0002 |
| AC-0003 | 살아 있는 잠금 앞에서 멈추고, 묵은 잠금만 회수하며, 형식이 다른 잠금은 회수하지 않습니다. 회수 잠금이 있으면 멈추고, 자기가 만든 잠금만 지웁니다. 이전 수신기가 쓴 기록과 잠금을 읽고, 앱이 쓴 것을 이전 수신기가 읽습니다 | REQ-0002-FR-0004 |
| AC-0004 | 계약 문서에서 `Item stays in the queue`인 코드마다 그 상황을 만들면, `PARSE_FAILED` 말고는 노트를 놓기 전에 멈춰 노트가 그대로이고, 확인이 없고, 그 코드가 한 번 세어지며, 뒤의 정상 보고서는 처리됩니다. 경로 문자가 든 실행 번호와 형식이 틀린 항목도 포함합니다 | REQ-0002-FR-0010 |
| AC-0005 | 사람이 지운 노트와 재실행분 블록은 다시 생기지 않고 확인됩니다. 첫 회차 노트가 쓰인 적이 없는 재실행분은 기다립니다 | REQ-0002-FR-0001, REQ-0002-FR-0003 |
| AC-0006 | `pending` 저장, 노트 쓰기, `current` 저장, 확인의 각 단계 뒤에 멈췄다가 다시 돌리면 노트가 하나이고 확인됩니다 | REQ-0002-FR-0001 |
| AC-0007 | 재시도 횟수와 간격, 복원 보류, 인증 실패, 잘못된 인증서, 다른 주소로 넘기는 응답, 너무 큰 응답이 계약의 코드가 됩니다. 확인에 대한 404는 Gateway의 코드가 있을 때만 `replaced`입니다 | REQ-0002-FR-0001, REQ-0002-NFR-0001 |
| AC-0008 | 실행 신호와 백업 신호의 이름, 값, 지우는 조건이 계약과 같습니다. 잠금으로 멈춘 실행은 실행 신호를 보내지 않고, 신호나 로그의 실패는 수신 결과를 바꾸지 않습니다. 신호 주소가 없으면 신호 요청도 없습니다 | REQ-0002-FR-0007 |
| AC-0009 | 표식을 넣은 토큰, 주소, 제목, 본문이 로그, 결과, 오류에 나오지 않고, 14일이 지난 로그가 지워집니다 | REQ-0002-NFR-0001, REQ-0002-NFR-0002 |
| AC-0010 | 프록시와 이전 설정의 환경 변수를 넣어도 요청과 결과가 같습니다. 모듈은 Tauri나 다른 모듈에 의존하지 않습니다 | REQ-0002-FR-0005, REQ-0002-FR-0009 |
| AC-0011 | 출처를 읽지 못한 보고서는 두 번 돌려도 확인되지 않습니다. 같은 원문을 읽게 되면 판이 그대로인 채 블록이 다시 만들어지고 한 번 확인됩니다 | REQ-0002-FR-0011 |
| AC-0012 | 계약 문서의 설정 규칙마다 어긴 값이 항목 이름과 코드로 거부됩니다 | REQ-0002-FR-0005 |
| AC-0013 | 벡터에 없는 합성 글에서도 이전 수신기와 결과가 같습니다. 공백과 줄바꿈 문자, 한글과 결합 문자, 이모지, 아주 긴 줄을 포함합니다. 안전을 위해 네 가지는 일부러 다릅니다. 호스트에 영문자, 숫자, `.`, `-`, `_` 밖의 문자가 있거나 `_`가 강조로 읽히는 주소와 IPv6 주소는 링크로 만들지 않습니다. 매개변수 이름에서 마지막 `;` 뒤가 민감한 이름인 주소도 링크로 만들지 않고, 그 밖의 주소에 든 `&amp;` 아닌 HTML 엔티티는 글자로 적습니다. 주소 안의 `{`, `}`, `\`는 퍼센트 인코딩으로 적습니다. 앞머리의 끝이 지워져 블록을 바꾸거나 더할 수 없는 노트는 바꾼 것으로 치지 않고 거부합니다. Task에 적은 드문 주소와 새 유니코드 문자의 차이는 허용합니다 | REQ-0002-NFR-0003 |
| AC-0014 | 비밀정보 검사가 두 벡터 파일을 통과시키고, 한 글자를 바꾸거나 다른 경로에 두면 실패합니다 | REQ-0002-NFR-0002 |

FR-0005와 FR-0009의 나머지와 FR-0006, FR-0008, NFR-0004는 다음 Spec이 다룹니다.

### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-0001-01 | AC-0001 | `cargo test` | contract-test | `modules/vault-receiver/tests/item_id.rs` |
| V-0001-02 | AC-0002 | `cargo test` | contract-test | `modules/vault-receiver/tests/note_vectors.rs` |
| V-0001-03 | AC-0003 | `cargo test`와 이전 수신기로 하는 PC 안의 왕복 확인 | contract-test | `modules/vault-receiver/tests/lock.rs`, Task 증거 |
| V-0001-04 | AC-0004 | `cargo test` | behavior-test | `modules/vault-receiver/tests/place.rs`, `modules/vault-receiver/tests/run.rs` |
| V-0001-05 | AC-0005 | `cargo test` | behavior-test | `modules/vault-receiver/tests/place.rs` |
| V-0001-06 | AC-0006 | `cargo test`. 단계 사이에 부르는 함수를 인자로 받아 멈춤을 만듭니다 | behavior-test | `modules/vault-receiver/tests/place.rs`, `modules/vault-receiver/tests/run.rs` |
| V-0001-07 | AC-0007 | `cargo test` | behavior-test | `modules/vault-receiver/tests/gateway.rs` |
| V-0001-08 | AC-0008 | `cargo test` | contract-test | `modules/vault-receiver/tests/signal.rs`, `modules/vault-receiver/tests/run.rs` |
| V-0001-09 | AC-0009 | `cargo test`와 보안 리뷰 | behavior-test | `modules/vault-receiver/tests/run.rs` |
| V-0001-10 | AC-0010 | `cargo test` | behavior-test | `modules/vault-receiver/tests/run.rs`, `modules/vault-receiver/tests/borders.rs` |
| V-0001-11 | AC-0011 | `cargo test` | behavior-test | `modules/vault-receiver/tests/run.rs` |
| V-0001-12 | AC-0012 | `cargo test` | behavior-test | `modules/vault-receiver/tests/config.rs` |
| V-0001-13 | AC-0013 | 이전 수신기와 PC 안의 비교 | contract-test | Task 증거 |
| V-0001-14 | AC-0014 | `python -m unittest discover -s tests` | behavior-test | `tests/test_secret_scan.py` |

QA Inspector가 결과를 판정합니다. 이전 수신기와의 왕복 확인과 비교는 비공개 코드가 필요해 이 PC에서만 돌리고, 결과만 Task에 적습니다.

#### Historical and Navigation

- [작업 계획](plan.md)
