---
title: "Gaps of the Development Procedure"
version: "1.0.1"
type: "sdlc/spec"
status: "approved"
initial_authorization: "SPEC-0007-TSK-0001"
owner: "Governance Architect"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0007"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
---
# Gaps of the Development Procedure

## Overview

### Goal

에이전트가 문서만 읽고 일을 요청부터 정리까지 마칠 수 있게 합니다. 지금 문서에는 규칙대로 하면 나아갈 수 없는 곳과, 문서끼리 답이 다른 곳이 있습니다.

#### Owning Requirements

앱의 요구사항이 아니라 정책 변경입니다. 그래서 아래 기준에는 요구사항 번호가 없습니다. 정본은 [SDLC](../../00.workspace/03.process/0010-sdlc.md)와 [Document Lifecycle](../../00.workspace/03.process/0003-document-lifecycle.md)입니다.

### Consumers

이 저장소에서 일하는 에이전트와 저장소 소유자입니다.

## Scope

### In Scope

2026-12-31에 문서를 쓰지 않은 에이전트 둘이 여섯 가지 일을 문서만으로 따라가 찾은 것입니다. 여섯 가지는 새 기능, 작은 버그 수정, 정책 변경, 장애와 사후 분석, 결정 전의 조사, 저장소를 새로 시작한 뒤의 첫 작업입니다. 아래 Behavior Contract의 표가 고칠 곳의 전부입니다.

### Out of Scope

- 앱의 동작과 코드
- 새 검사 도구, 새 역할, 새 문서 종류
- 끝난 Spec Package의 삭제. 이 Spec은 언제 누가 묻는지만 정합니다
- 등록부의 전이마다 적힌 `actor` 값

## Behavior Contract

### Inputs and Outputs

두 문장이 다르면 하나를 지우고, 규칙은 소유 문서 한 곳에만 적습니다. 정도는 막음(규칙대로는 나아갈 수 없음), 중간(두 답 가운데 골라야 함), 낮음(찾기 어려움)입니다.

#### Flow of a Change

| ID | 정도 | 지금 | 바꾼 뒤 | 고칠 문서 |
| --- | --- | --- | --- | --- |
| G01 | 막음 | 요구사항은 Spec의 Task 안에서만 쓰는데, 그 Task는 승인된 요구사항이 있어야 시작합니다 | 요구사항과 결정은 사용자가 승인한 범위에서 먼저 씁니다. 승인은 그 PR의 본문에 적고, 그것을 쓰는 첫 Task가 옮겨 적습니다 | `docs/01.requirements/AGENTS.md`, SDLC, Research Brief Skill |
| G02 | 중간 | 작은 수정에 Spec이 필요한지 세 문서의 답이 다릅니다 | 문서나 시험이 이미 말하는 동작으로 되돌리는 수정은 실패하는 시험과 PR 하나로 합니다. 요구사항, 구조, 인터페이스, 정책, 의존성, 데이터, 신뢰 경계를 바꾸거나 확실하지 않으면 Spec을 씁니다. SDLC의 표 하나에만 적습니다 | SDLC, Request Intake, `CONTRIBUTING.md`, `README.md`, `scripts/AGENTS.md` |
| G03 | 중간 | Spec이 필요 없는 변경도 Task에만 기록하라는 문장이 있습니다 | Spec이 필요 없으면 PR 본문이 기록입니다 | `AGENTS.md`, Postflight |
| G04 | 중간 | 승인 기록은 Task에 적는데 Task는 승인 뒤에 만듭니다 | Task의 초안을 Plan과 함께 만들고, 첫 Task가 승인 기록을 담습니다. 시작은 승인 뒤입니다 | Spec-Driven SDLC Skill |
| G05 | 중간 | 전이를 맡는 사람이 SDLC와 등록부에서 다릅니다 | 문서의 소유자가 합니다. 등록부의 `actor`는 그 전이의 규칙을 관리하는 역할이라고 적습니다 | SDLC |
| G06 | 중간 | 승인된 Spec을 고칠 때 다시 승인받아야 하는지 없습니다 | 범위, 기준, Work Unit의 뜻이 바뀌면 다시 승인받습니다. 나머지는 판 번호만 올립니다 | SDLC |
| G07 | 중간 | 새 커밋마다 다시 리뷰하라는 문서와, 바뀐 부분만 리뷰하라는 문서가 있습니다 | 검사는 새 커밋마다, 리뷰는 바뀐 내용이 영향을 줄 때 다시 합니다. 병합하는 커밋까지 바뀐 내용은 모두 리뷰를 거칩니다 | Git Workflow |
| G08 | 중간 | 완료만 적는 커밋에 리뷰가 필요한지 답이 다릅니다 | 사용자의 승인을 그대로 옮긴 완료 기록만 있는 커밋은 새 리뷰가 필요 없습니다 | Change Review Skill |
| G09 | 중간 | 정책의 뜻을 바꾸는 일의 리뷰 등급이 없습니다 | `medium`입니다. `high`에 적힌 것을 건드리면 `high`입니다 | Independent Review |
| G10 | 중간 | 승인을 묻는 것도 질문 다섯 번에 들어가, 필요한 승인을 못 물을 수 있습니다 | 보호된 작업의 승인과 완료 인정을 묻는 것은 세지 않고 답의 끝에 글로 묻습니다. 요구를 묻는 질문은 지금처럼 셉니다 | Request Intake |
| G11 | 중간 | 정한 적이 없는 시험 커버리지 기준이 없으면 완료가 막힙니다 | 커버리지 검사를 쓰기로 한 프로젝트에만 기준을 요구합니다 | Quality Standards, PR 양식, `.github/repository-surface.md`, `tests/README.md` |
| G12 | 낮음 | 상시 위임을 적으라는 자리에 기록이 없습니다 | 사용자가 준 위임의 말과 범위를 그 자리에 적습니다. 새 권한은 더하지 않습니다 | Approval Boundaries |
| G13 | 낮음 | 브랜치 이름이 `feat/`와 `feature/`로 다릅니다 | `feat/`만 씁니다 | Git Workflow, `CONTRIBUTING.md`, PR 양식 |

#### Incidents, References and Finished Work

| ID | 정도 | 지금 | 바꾼 뒤 | 고칠 문서 |
| --- | --- | --- | --- | --- |
| G14 | 막음 | 사후 분석을 쓸지 정하는 정책이 없습니다 | SRE Ops가 이미 적힌 네 가지(위험, 복구의 중요도, 반복 가능성, 읽을 사람)로 정합니다 | 장애 폴더의 README, Document Lifecycle |
| G15 | 중간 | 그 결정을 적는 자리가 두 곳입니다 | 양식에 있는 `Resolution`의 `Remaining Work`입니다 | Document Lifecycle |
| G16 | 중간 | 사후 분석 양식의 설명이 없는 제목을 말합니다 | 그 문장을 지웁니다 | Stage 99 README |
| G17 | 중간 | 끝난 장애 기록을 언제 누가 옮기는지 없습니다 | 해결되고 사후 분석이 정해지면 `closed`로 바꾸고, Docs Governance가 옮깁니다 | 장애 폴더의 README, Document Lifecycle, 등록부의 설명 한 줄 |
| G18 | 중간 | 참고 자료를 두는 기간이 두 문서에서 다르고, 누가 다시 보는지 없습니다 | 지금 쓰는 곳이 있는 동안 둡니다. 결정을 적는 Task가 남길지도 적습니다 | Document Lifecycle |
| G19 | 중간 | 끝난 Spec Package를 언제 누가 다시 보는지 없습니다 | 마지막 Task가 남길 이유를 적고, 이유가 없으면 삭제를 사용자에게 묻습니다. 삭제는 다음 묶음의 Task가 합니다 | Document Lifecycle |
| G20 | 중간 | 오래 남을 내용을 옮길 곳에 Stage 02가 든 문서와 빠진 문서가 있습니다 | Stage 02를 뺍니다. 그곳에는 아직 만들지 않은 설계만 둡니다 | SDLC Gates, Document Lifecycle |

#### Numbers and Forms

| ID | 정도 | 지금 | 바꾼 뒤 | 고칠 문서 |
| --- | --- | --- | --- | --- |
| G21 | 중간 | 새 문서의 작성자가 번호를 올려야 하는데 그 파일을 고칠 수 없습니다 | 승인된 새 문서의 번호 한 줄은 그 작성자가 올립니다. 문서의 승인이 그 줄도 덮습니다 | Stage 99의 `AGENTS.md`, Documentation Protocol |
| G22 | 중간 | Stage 00 문서의 다음 번호를 정하는 방법이 없습니다 | 그 폴더의 가장 큰 번호 다음입니다 | Documentation Protocol |
| G23 | 중간 | 초기화가 만든 요구사항 초안을 어떻게 끝내는지 없습니다 | 처음 고른 것의 기록으로 초안인 채 둡니다. 제품 요구사항은 새 번호로 씁니다 | Project Initialization Intake |
| G24 | 낮음 | Task 양식에 꼭 적어야 하는 리뷰 등급 줄이 없습니다 | 줄을 더합니다 | Task 양식 |
| G25 | 낮음 | Spec 양식이 정책 변경일 때 채울 값을 말하지 않습니다 | 안내 한 줄을 더합니다 | Spec 양식 |
| G26 | 낮음 | Stage 04가 빠진 것처럼 보입니다 | 쓰지 않는 번호라고 적습니다 | Documentation Protocol |
| G27 | 낮음 | 큰 등록부에서 양식을 찾는 방법이 없습니다 | 찾는 방법 한 줄과 폴더 안내문의 양식 이름을 더합니다 | Stage 99 README, Stage 05와 90의 `AGENTS.md` |
| G28 | 낮음 | 장애 번호를 정하는 방법이 없습니다 | 그해 폴더의 다음 번호이고 0001에서 시작합니다 | 장애 폴더의 README |
| G29 | 낮음 | Stage 05 안내가 옛 폴더 이름을 씁니다 | 지금 이름으로 고칩니다 | Stage 05 README |
| G30 | 낮음 | 초기화 Skill이 없는 규칙 번호를 가리킵니다 | 있는 번호만 남기고, 첫 요구사항은 0002부터라고 적습니다 | Repo Bootstrap Skill |

### Failure Behavior

고치다가 표에 없는 정책이나 검사 코드를 바꿔야 하면 멈추고 이 Spec을 고쳐 다시 승인받습니다. 고친 문장이 다른 문서와 다시 어긋나면 병합하지 않습니다.

## Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-0001 | 표의 항목이 고쳐지고 문서끼리 답이 같습니다 | 바뀐 문서 | none | PR | V-0007-01, V-0007-02 |

### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | G01부터 G30까지 각 항목의 답이 문서 한 곳에 있고, 다른 문서가 다른 답을 하지 않습니다 | none |
| AC-0002 | 문서를 쓰지 않은 에이전트가 같은 여섯 가지 일을 문서만으로 다시 따라가 막음을 찾지 못합니다 | none |

### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-0007-01 | AC-0001 | 쓰지 않은 리뷰어의 검토와 저장소의 검사 | manual-review | Task 증거 |
| V-0007-02 | AC-0002 | 같은 여섯 가지 일을 다시 따라가 본 결과 | manual-review | Task 증거 |

#### Historical and Navigation

- [작업 계획](plan.md)
