---
title: "Template Feedback"
version: "1.2.0"
type: "sdlc/spec"
status: "approved"
owner: "Ops Manager"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0005"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
---
# Template Feedback

## Overview

### Goal

이 프로젝트가 템플릿에서 받은 파일을 고치며 알게 된 점을 매주 한 번, 있을 때만 템플릿에 이슈로 등록합니다. 사용자가 켜고 끌 수 있습니다.

#### Owning Requirements

앱의 요구사항이 아니라 작업환경을 유지하는 일입니다. 그래서 아래 기준에는 요구사항 번호가 없습니다. 정본은 [Workspace Maintenance](../../00.workspace/06.maintenance/0001-workspace-maintenance.md)와 Skill `template-feedback`입니다.

### Consumers

이 저장소에서 일하는 에이전트와 저장소 소유자입니다.

## Scope

### In Scope

- Skill `template-feedback`: 절차, 스크립트와 그 시험, 이슈 양식과 보기, 이 프로젝트의 참고 내용
- Claude Code와 Codex의 세션 시작 알림
- 유지보수 정책의 한 항목
- Windows에서 세션 시작 훅이 멈추던 문제, 시험이 Git 훅의 환경 변수를 물려받던 문제

### Out of Scope

- 앱의 동작
- 템플릿에서 이슈를 판단하고 고치는 일
- 이슈를 자동으로 올리는 별도 프로그램이나 예약 작업

## Behavior Contract

### Inputs and Outputs

- 이 기능의 파일은 Skill 폴더 안에만 둡니다. 저장소의 `scripts/`와 `tests/`를 쓰지 않습니다.
- 켬과 끔, 마지막 등록일과 그 커밋만 `.agents/config/template-feedback.json`에 둡니다. 템플릿의 이름을 적는 칸은 비워 둡니다.
- 모든 저장소가 함께 쓰는 공통판을 씁니다. 이 프로젝트의 내용은 `references/project.md`에만 적고, 공통판과 다르게 둔 곳도 거기에 적습니다.
- 세션을 시작할 때 등록할 때가 된 경우에만 한 줄로 알립니다. Skill이 그 뒤를 맡습니다.

| 상태 | 동작 |
| --- | --- |
| 정하지 않음 | 시작한 지 7일이 지나면 사용자에게 한 번 물으라고 알립니다. 등록하지 않습니다 |
| 켬 | 7일마다 알립니다. 개선점이 있으면 등록하고, 없으면 날짜만 적습니다 |
| 끔 | 알리지도 등록하지도 않습니다. 마지막 등록일과 커밋은 남깁니다 |

켜고 끄는 일은 이 저장소의 사용자만 정합니다. 바뀐 상태는 끌 때도 `main`까지 병합해야 다른 작업 폴더에서도 같습니다. 스크립트는 아무것도 보내지 않고, Git이 빠진 내용을 원격에서 받아 오게 하지도 않습니다(Git 2.45부터).

### Failure Behavior

- 상태 파일을 읽을 수 없으면 켜진 것으로 보지 않습니다. 아직 정하지 않은 것으로 보고 사용자에게 다시 물으며, 그 답이 파일을 새로 씁니다. 그 뒤의 목록은 프로젝트의 시작부터 다시 셉니다. 앞의 등록일은 Git 이력에 남습니다.
- 켬 여부를 적는 칸이 빠졌거나 그 칸에 참이나 거짓이 아닌 값이 있으면 꺼진 것으로 봅니다. 다만 템플릿의 이름이 적힌 파일에 그 칸만 없으면 켜진 것으로 봅니다. 스크립트는 그런 파일을 쓰지 않습니다.
- 이력이 잘렸거나 일부만 받은 clone에서는 목록을 만들지 않고 이유를 말합니다. 읽을 수 있는 상태 파일이 없으면 그런 clone에서는 켜거나 끄지도 않습니다.
- 알림이 실패하거나 Git이 5초 안에 답하지 않아도 세션은 시작합니다.
- 등록할 권한이 없거나 밖에 적어도 되는 글인지 분명하지 않으면 멈추고 사용자에게 넘깁니다.

## Acceptance Criteria

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-0001 | 스크립트와 훅의 시험이 통과합니다 | Skill의 `scripts/`, `tests/` | 임시 저장소 | PR | V-0005-01, V-0005-02 |

### Criteria

| ID | Observable result | Requirement ID |
| --- | --- | --- |
| AC-0001 | 세 상태가 표대로 움직이고, 끈 뒤에 다시 켜도 마지막 등록일과 커밋이 그대로입니다 | none |
| AC-0002 | 세션 시작 훅이 Windows에서 끝까지 돌고, 다른 폴더에서는 거절합니다 | none |
| AC-0003 | 시험을 Git 훅의 환경에서 돌려도 다른 저장소가 바뀌지 않습니다 | none |
| AC-0004 | 이 기능의 파일이 Skill 폴더에만 있고, 커밋한 파일에 템플릿의 저장소 주소를 새로 적지 않습니다 | none |

### Verification Strategy

| Verification ID | Acceptance ID | Observable evidence | Method | Test or evidence location |
| --- | --- | --- | --- | --- |
| V-0005-01 | AC-0001 | `python -m unittest discover -s .agents/skills/template-feedback/scripts` | behavior-test | `.agents/skills/template-feedback/scripts/test_template_feedback.py` |
| V-0005-02 | AC-0002 | `python -m unittest discover -s tests` | behavior-test | `tests/test_session_start.py` |
| V-0005-03 | AC-0003 | 미끼 저장소를 가리키는 환경에서 시험을 돌려 봄 | behavior-test | Task 증거 |
| V-0005-04 | AC-0004 | 파일 목록과 글의 검토 | manual-review | Task 증거 |

#### Historical and Navigation

- [작업 계획](plan.md)
