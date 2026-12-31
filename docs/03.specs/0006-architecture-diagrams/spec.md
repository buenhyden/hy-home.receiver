---
title: "Architecture Diagrams"
version: "1.0.0"
type: "sdlc/spec"
status: "approved"
owner: "Governance Architect"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0006"
initial_authorization: "SPEC-0006-TSK-0001"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
---
# Architecture Diagrams

## Overview

### Goal

아키텍처 문서의 그림을 두는 폴더, 문서 안의 위치, 관리하는 방법을 하나로 정합니다.

#### Owning Requirements

앱의 요구사항이 아니라 정책 변경입니다. 그래서 아래 기준에는 요구사항 번호가 없습니다. 정본은 [Documentation Protocol](../../00.workspace/03.process/0005-documentation-protocol.md)입니다.

### Consumers

이 저장소의 아키텍처 문서와 정책을 쓰거나 리뷰하는 사람과 에이전트입니다.

## Scope

### In Scope

- Documentation Protocol 2절의 그림 규칙과, 폴더 이름을 정하는 Document Language and Naming의 목록

### Out of Scope

- 그림을 그리는 일. 지금 이 저장소의 아키텍처 문서에는 그림이 없습니다.
- 그림의 자동 검사와 파일 형식. 첫 그림을 넣을 때 정합니다.
- Stage 99의 문서 양식

## Behavior Contract

### Inputs and Outputs

규칙의 본문은 Documentation Protocol 2절에만 적습니다. 그 절은 아래를 정합니다.

- 그림 파일은 아키텍처 폴더의 `03.diagrams`에만 둡니다.
- 문서 안의 위치는 그림이 보여 주는 것(경계, 구성, 흐름, 실패와 복구)이 정합니다. 결정 문서에는 그림을 넣지 않습니다.
- 그림이 보여 주는 구조나 흐름을 바꾸는 PR에서 그림도 함께 고칩니다. 그림의 소유자는 그 문서의 소유자입니다.

### Failure Behavior

글과 그림이 다르면 글이 맞습니다. 그림을 다시 그리거나 지웁니다.

## Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-0001 | 정책이 규칙을 한 번만, 다른 정책과 어긋나지 않게 적습니다 | 바뀐 문서 | none | PR | V-0006-01 |

### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | 새 그림의 폴더, 절, 소유자와 고칠 때를 정책 하나만 읽고 알 수 있습니다 | none |

### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-0006-01 | AC-0001 | 쓰지 않은 리뷰어의 검토 | manual-review | Task 증거 |

#### Historical and Navigation

- [작업 계획](plan.md)
