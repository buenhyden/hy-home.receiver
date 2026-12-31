---
title: "Design and Present Structure"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "System Architect"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0004"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
---
# Design and Present Structure

## Overview

### Goal

두 아키텍처 폴더의 뜻을 나누고, 구현한 설계를 옮기는 규칙을 정하고, 이미 구현한 설계를 처음으로 옮깁니다.

- `docs/02.architecture`에는 아직 구현하지 않은 설계만 둡니다.
- `docs/00.workspace/02.architecture`에는 지금 있는 구조만 둡니다.

지금은 앞의 폴더를 "제품의 구조"라고도 "임시 설계"라고도 적어, 구현한 구조의 자리가 분명하지 않습니다.

#### Owning Requirements

앱의 요구사항에 답하는 일이 아니라 정책 변경입니다. 저장소 소유자는 아키텍처를 먼저 옮기라고 했고, 정책의 새 뜻은 이 Spec을 승인해야 정해집니다. 그래서 아래 기준에는 요구사항 번호가 없습니다. 정본은 [Document Lifecycle](../../00.workspace/03.process/0003-document-lifecycle.md)입니다.

### Consumers

이 저장소의 설계, Spec, 정책을 쓰거나 리뷰하는 사람과 에이전트입니다.

## Scope

### In Scope

- Document Lifecycle 7절의 새 규칙과, 두 폴더를 다르게 설명하는 정책과 안내문
- `PROD-AD-0001` 가운데 구현한 부분과 `PROD-ADR-0001`을 옮기고, `PROD-ADR-0001`의 원본을 지우는 일
- 그 문서들을 가리키던 링크와, SPEC-0002와 SPEC-0003의 Promotion Map

### Out of Scope

- 앱의 동작
- `PROD-ADR-0002`를 옮기는 일. SPEC-0003을 완료할 때 합니다
- Stage 99의 문서 양식과 검사 도구

## Behavior Contract

### Inputs and Outputs

규칙의 본문은 Document Lifecycle 7절에만 적습니다. 그 절은 아래를 정합니다.

- **언제:** 설계를 구현한 Spec Package를 완료하기 전에 옮깁니다. 일부만 구현했으면 그 부분만 옮깁니다.
- **어디로:** 내용의 종류마다 받을 문서가 하나입니다.
- **무엇을:** 질문 세 개에 모두 그렇다고 답한 문장만 옮깁니다. 이유와 거절한 선택은 뒤의 두 질문만 봅니다. 없던 조건을 지어내지 않습니다.
- **어떻게:** 코드와 견주고, 새로 쓰고, 소비자를 고치고, 쓰지 않은 사람이 원본과 새 문서와 코드를 대조한 뒤 원본을 지웁니다.
- **지우는 승인:** 삭제를 적은 Plan의 승인이 삭제의 승인입니다. 보관할 이유를 묻는 일과 복원 비교는 그대로 합니다.

작업환경 자체의 결정은 예외입니다. 처음부터 `docs/00.workspace/02.architecture/02.decisions`에 씁니다.

### Failure Behavior

- 코드와 원본이 다르면 옮기기를 멈추고, 어느 쪽이 맞는지 먼저 정합니다.
- 대조에서 빠진 의미가 나오면 고친 뒤 다시 대조합니다. 그 전에는 원본을 지우는 PR을 병합하지 않습니다.
- 새 문서가 `active`가 아니면 병합하지 않습니다. 효력이 있는 문서가 하나도 없는 때가 생기지 않게 하려는 것입니다.

## Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-0001 | 문서의 형식과 링크가 맞습니다 | 바뀐 문서 | none | PR | V-0004-03 |

### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | 7절이 언제, 어디로, 무엇을, 어떤 순서로 옮기는지와 지우는 승인을 정하고, 다른 정책과 안내문에 두 폴더를 옛 뜻으로 적은 문장이 없습니다 | none |
| AC-0002 | 새 문서의 모든 문장이 코드와 맞고, 원본에서 효력이 있던 의미가 빠지지 않았습니다. `PROD-AD-0001`에는 구현하지 않은 설계만 있습니다 | none |
| AC-0003 | 지운 문서를 가리키는 링크가 없고, 끝난 Spec과 Task의 글은 링크 말고 바뀌지 않았으며, 원본을 `main`의 기록에서 바이트까지 같게 꺼낼 수 있습니다 | none |

### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-0004-01 | AC-0001 | 쓰지 않은 리뷰어의 검토 | manual-review | Task 증거 |
| V-0004-02 | AC-0002 | 쓰지 않은 리뷰어가 원본, 새 문서, 코드를 대조 | manual-review | Task 증거 |
| V-0004-03 | AC-0003 | 링크 확인, 복원 비교, 저장소의 검사 | manual-review | Task 증거 |

#### Historical and Navigation

- [작업 계획](plan.md)
