---
title: "Document Standards"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "Governance Architect"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0009"
scope: {"subject": "hy-home.receiver", "layer": "product"}
---
# Document Standards

## Overview

### Goal

설계를 그것을 만드는 Spec 옆에 두고, 문서와 양식의 언어, 형식과 상태를 한 기준으로 맞춥니다. 그러면 한 변경의 승인과 정리가 한 폴더에서 끝나고, 양식만 보고도 같은 모양의 문서를 씁니다.

#### Owning Requirements

앱의 요구사항이 아니라 정책 변경입니다. 바꿀 정책은 [Document Lifecycle](../../00.workspace/03.process/0003-document-lifecycle.md), [Document Language and Naming](../../00.workspace/03.process/0002-document-language-and-naming.md), [Documentation Protocol](../../00.workspace/03.process/0005-documentation-protocol.md), [SDLC](../../00.workspace/03.process/0010-sdlc.md)와 [SDLC Gates](../../00.workspace/03.process/0011-sdlc-gates.md)입니다. 남은 문장을 고치는 정책에는 [Approval Boundaries](../../00.workspace/04.quality/0001-approval-boundaries.md), [Data Handling](../../00.workspace/04.quality/0002-data-handling.md), [Git Workflow](../../00.workspace/03.process/0006-git-workflow.md)와 [GitHub Repository Governance](../../00.workspace/03.process/0007-github-repository-governance.md)도 있습니다.

#### Design

설계의 자리를 정한 결정은 [WS-ADR-0002](../../00.workspace/02.architecture/02.decisions/0002-design-in-the-spec-package.md)입니다. `design.md`의 양식은 이 Spec이 만들므로 지금 규칙대로 결정 기록에 적습니다.

### Consumers

이 저장소에서 문서를 쓰는 에이전트와 저장소 소유자입니다.

## Scope

### In Scope

- 아직 만들지 않은 설계의 자리와 양식, `docs/02.architecture/`의 제거
- 문서와 양식의 언어, 형식, 상태에서 기준에 어긋난 곳
- SPEC-0007의 점검이 남긴 문장들
- 소유자가 삭제를 승인한 SPEC-0007 묶음의 제거

### Out of Scope

- 앱의 동작과 코드. 옛 번호를 말하는 주석 세 줄은 고칩니다
- 이미 있는 문서를 한꺼번에 새 형식으로 고치는 일. 다음에 고칠 때 맞춥니다
- 끝난 기록의 글
- 쓰지 않는 스택의 양식과 초기화 스크립트의 동작
- 공통 Stage 00 정책, Stage 99 양식·등록부 스키마 및 공통 검증기의 로컬 독자 분기. 해당 항목(`D01`~`D11`, `F01`~`F06`, `R01`, `R03`, `R04`)은 초안으로 보존하고 상위 템플릿 동기화에서 일괄 정렬하며, `R02`(시크릿 노출 시 이력 재작성 모순 해소)만 선행 적용합니다.

## Behavior Contract

### Inputs and Outputs

#### Place of a Design

| ID | 지금 | 바꾼 뒤 |
| --- | --- | --- |
| D01 | 만들지 않은 설계는 `docs/02.architecture/`에 있습니다 | 그것을 만들 묶음의 `design.md`에 있습니다. 식별자는 `SPEC-####-DESIGN-0001`이고 상태는 Plan과 같습니다 |
| D02 | 설계가 필요한지 답하는 자리가 없습니다 | Spec의 `Goal` 아래 H4 `Design`에 `design.md`의 링크나, `None:`과 까닭을 적습니다. SPEC-0010부터입니다 |
| D03 | 설계가 필요한 때를 정한 곳이 없습니다 | 부품의 경계나 인터페이스의 소유, 의존의 방향, 경계에 있는 기술이나 외부 의존, 승인된 품질의 맞바꿈, 새 지시 표면이나 문서 종류나 단계를 정할 때 필요합니다 |
| D04 | 구조 기술서와 결정 기록이 따로입니다 | `design.md` 한 파일에 Context and Boundaries, Structure, Runtime Behavior, Quality Scenarios, Decisions and Adoption을 적습니다. 결정은 `DEC-0001`부터 세고, 따로 승인하지 않습니다. 그림은 Mermaid만 씁니다 |
| D05 | 승인의 차례가 없습니다 | System Architect가 쓰고 Plan보다 먼저 리뷰를 받습니다. 승인은 Spec, 설계와 Plan을 한 번에 묻고, 첫 Task가 셋을 함께 적습니다. SDLC Gates의 첫 문도 이 차례로 바꿉니다 |
| D06 | 승인된 설계를 언제 고치는지 없습니다 | 경계, 인터페이스나 결정이 바뀌면 고쳐서 Spec과 함께 다시 승인받고, 그동안 그 설계를 쓰는 열린 Spec은 기다립니다. 작은 차이는 Task에 적습니다. 구현한 뒤에는 고치지 않습니다 |
| D07 | 일부만 만든 설계는 원본에 나머지를 남깁니다 | 만든 부분은 지금 구조의 문서로 옮깁니다. 원하는 나머지는 그것을 만들 묶음의 `design.md`에 다시 쓰고, 어느 묶음인지 Task에 적습니다. 그 묶음이 아직 없으면 무엇을 원하는지가 요구사항에 있는지 확인하고, 설계는 Git 이력에 둡니다 |
| D08 | 여러 Spec이 쓰는 설계의 규칙이 없습니다 | 다른 묶음은 링크 대신 식별자와 `DEC` 번호로 가리킵니다 |
| D09 | 새 문서 종류나 단계의 결정은 처음부터 `WS-ADR`입니다 | 다른 설계와 같이 `design.md`에서 시작하고 만든 뒤에 옮깁니다 |
| D10 | 요구사항의 설계 소유자를 옛 폴더의 표에서 읽습니다 | 만든 것은 지금 구조의 기술서가 소유하고, 만들지 않은 것은 `none`입니다 |
| D11 | 지금 구조의 색인이 작업환경과 제품을 섞어 적습니다 | 두 표로 나눕니다 |

위키의 남은 묶음(지식 페이지, 검토함, 관리, 하늘)은 무엇을 할지가 REQ-0003에 있습니다. SPEC-0003과 SPEC-0008이 만든 설계를 옮긴 뒤 옛 설계 문서에 남는 것은 관리 토큰을 따로 두는 것과 사람만 파일을 저장하는 것뿐이고, 둘 다 REQ-0003에 있습니다. 그래서 새 `design.md`는 각 묶음의 Spec을 쓸 때 만들고, 지금 빈 묶음을 열지 않습니다.

#### Language, Format and Status

| ID | 지금 | 바꾼 뒤 |
| --- | --- | --- |
| F01 | 한글 문서를 만드는 양식 여덟 개의 안내가 거의 영어입니다: Spec, Plan, 구조 기술서, 결정 기록, 감사, 조사, 자료, Tombstone | 안내를 문서의 언어로 씁니다 |
| F02 | 감사, 조사, 자료 기록의 언어를 한 정책이 한글이라고도, 쓰는 사람이 정한다고도 합니다 | 새 기록과 Tombstone은 한글입니다. 있는 기록은 그대로 둡니다 |
| F03 | 문장, 제목, 표, 날짜, 인용을 쓰는 방법이 흩어져 있거나 없습니다 | Documentation Protocol의 표 하나에 둡니다. 한글 문장은 `합니다`로 끝내고, 양식의 제목과 표 머리는 영어 그대로 두고, 더하는 제목과 표는 문서의 언어로 쓰고, 날짜는 `YYYY-MM-DD`로 적고, 인용은 원래 언어로 바꾸지 않습니다 |
| F04 | 안내의 이름표와 주석 모양은 정해져 있지만 몇 개를 어디에 두는지는 없습니다 | 문서 전체의 안내 하나, 등록된 제목마다 안내 하나입니다. 규칙을 되풀이하지 않고 정책을 링크합니다 |
| F05 | 인터페이스 계약과 자료 모델의 상태가 `active`, `completed`를 씁니다 | Spec, Plan과 같은 상태를 씁니다. 있는 자료 모델 하나는 `approved`라 그대로 맞습니다 |
| F06 | 양식의 안내가 맞는 언어인지 보는 검사가 없습니다 | 등록부의 언어와 양식의 안내를 견주는 시험 하나를 더합니다 |

#### Remainders

| ID | 지금 | 바꾼 뒤 |
| --- | --- | --- |
| R01 | 보통의 회귀인 장애에 Spec이 필요한지 두 답이 있습니다 | 원인이 문서나 시험이 말하는 동작으로 되돌리는 수정이면 SDLC의 표대로 PR 하나로 합니다 |
| R02 | 비밀이 새었을 때 이력을 다시 쓰는 일을 두 문서는 하라고, 한 문서는 하지 말라고, 한 문서는 따로 승인받으라고 합니다 | 먼저 그 비밀을 못 쓰게 합니다. 에이전트는 이력을 다시 쓰지 않습니다. 필요하면 저장소 소유자가 GitHub Repository Governance의 조건대로 직접 정하고 합니다. 다른 문서는 그곳을 가리킵니다 |
| R03 | 등록부에 초안 요구사항은 하나만 된다는 제한이 있는데 아무것도 지키지 않습니다 | 제한을 지웁니다 |
| R04 | 바뀐 것 없이 끝난 조사의 마무리, 장애 기록을 옮기는 Task, 복구를 증명하는 브랜치, 리뷰 등급 `low`나 정책의 병합, Task 없는 수정의 인수, 고친 정책의 상태를 찾기 어렵습니다 | 각각 소유 정책의 한 문장으로 답합니다 |

### Failure Behavior

옛 폴더를 지운 뒤 그 폴더를 읽는 검사나 링크가 남으면 병합하지 않습니다. 양식을 바꾼 탓에 이미 있던 문서가 검사에 걸리면 양식을 고치고, 끝난 기록은 고치지 않습니다. 담을 수 없는 설계가 나오면 예외를 만들지 않고 멈춰 이 Spec을 고칩니다.

## Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-0001 | 표의 각 답이 정책 한 곳에 있고 검사가 새 자리를 읽습니다 | 바뀐 문서, 등록부, 프로그램 | none | PR | V-0009-01, V-0009-02, V-0009-03 |

### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | `docs/02.architecture/`와 그 양식 둘이 없고, 지난 기록, 이 묶음과 그 결정, 비워 둔 번호를 말하는 문장, 옛 경로의 대응표 말고는 그 폴더를 말하는 파일이 없습니다. `docs/03.specs/0007-sdlc-gaps/`도 없습니다 | none |
| AC-0002 | D01부터 D11, F01부터 F05, R01부터 R04까지의 "바꾼 뒤"가 그대로이고, 각 규칙은 문서 한 곳에만 있습니다 | none |
| AC-0003 | 양식의 안내를 다른 언어로 바꾸면 시험이 실패합니다 | none |
| AC-0004 | 새 양식으로 만든 예시 Spec과 `design.md`가 등록부의 문서 검사 함수를 통과하고, `Design` 답이 없는 SPEC-0010은 걸립니다 | none |

### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-0009-01 | AC-0001, AC-0002 | 저장소 전체의 검색 결과와 쓰지 않은 리뷰어의 검토 | manual-review | Task 증거 |
| V-0009-02 | AC-0003 | 양식의 안내를 읽는 시험과, 일부러 어긋나게 한 경우 | schema-check | `tests/` |
| V-0009-03 | AC-0004 | 임시 폴더의 예시 문서에 검사 함수를 부르는 시험 | schema-check | `tests/` |

#### Historical and Navigation

- [작업 계획](plan.md)
