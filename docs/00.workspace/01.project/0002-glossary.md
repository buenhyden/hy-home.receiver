---
title: "Project-Template Workspace Glossary"
version: "2.1.0"
type: "governance/workspace-glossary"
status: "active"
owner: "Governance Architect"
updated: "2026-12-29"
artifact_id: "WS-PRJ-0002"
scope: {"subject": "Project-Template", "layer": "workspace"}
lifecycle: "active"
kind: "ws-glossary"
created: "2026-11-20"
---
# Project-Template Workspace Glossary

## Purpose

이 워크스페이스의 브랜치와 모드 바인딩을 정의합니다. 공통 의미는 [Repository Vocabulary](../../../.agents/knowledge/glossary.md)가 소유하며, 이 문서는 그 원본을 바꾸거나 복사하지 않고 연결합니다.

## Scope

유지보수하는 Project-Template 저장소와 그 [정체성 매니페스트](../../../.project-template.json)에 적용합니다. 정의는 역할과 바인딩을 밝힐 뿐 브랜치나 Task의 진행 상황을 적지 않습니다. Repository Template과 Derived project를 포함한 공통 용어의 의미는 공통 용어집에 그대로 있습니다. 다른 저장소는 접수 때 자기의 지역 바인딩을 기록합니다.

## Local Extensions

| Term ID | Term | Korean | Definition | Not to Confuse | Policy Owner | Contract Version |
| --- | --- | --- | --- | --- | --- | --- |
| LOCAL-TEMPLATE-DEV | Template dev | 템플릿 개발 브랜치 | 범위: 이 Project-Template 저장소. dev라는 이름의 브랜치는 Template main을 위해 템플릿의 기능을 고도화하고 유지보수하며, 그 원본, 기록과 검사를 담습니다. 주제별 작업은 거버넌스 대상 PR 경로로 이 브랜치에 들어옵니다. | 초기화된 배포 브랜치; 현재의 주제 브랜치 | [Git Workflow](../03.process/0006-git-workflow.md) | None |
| LOCAL-TEMPLATE-MAIN | Template main | 초기화된 배포 브랜치 | 범위: 이 Project-Template 저장소. main이라는 이름의 브랜치는 다른 프로젝트의 시작점입니다. 새 프로젝트에 필요한 것만 담은 배포본을 버전을 붙여 발행합니다. dev의 변경만으로 그 표면이 발행되지는 않습니다. | 개발 브랜치; 다른 저장소의 일반적인 main 브랜치 | [Git Workflow](../03.process/0006-git-workflow.md) | None |
| LOCAL-TEMPLATE-MODE | Template workspace mode | 템플릿 작업환경 모드 | 범위: 지역 .project-template.json 바인딩. workspace_mode=template은 템플릿 유지보수를 나타내며, 이 저장소는 현재 그 값을 선언합니다. 이 값이 애플리케이션 스택을 활성화하지는 않습니다. | 브랜치 이름; 채택한 애플리케이션 스택 | [Project Initialization Intake](../03.process/0008-project-initialization-intake.md) | None |
| LOCAL-DERIVED-MODE | Derived workspace mode | 파생 작업환경 모드 | 범위: 지역 .project-template.json 바인딩. workspace_mode=derived는 초기화와 접수를 마친 개별화된 프로젝트를 나타냅니다. Derived project의 공통 정의(LOCAL-DERIVED-PROJECT)는 여기서 다시 정의하지 않습니다. | 현재 템플릿 모드인 체크아웃; 모델·계정의 사용 가능 여부 | [Project Initialization Intake](../03.process/0008-project-initialization-intake.md) | None |

## Maintenance

이 바인딩은 Governance Architect가 소유합니다. 지역 변경은 이름을 밝힌 정책 소유자와 [Versioning 정책](../03.process/0012-versioning.md)을 따릅니다. 지역 행은 공통 정의의 독립된 판이 아니므로 Contract Version에 None을 씁니다. 공통 정의의 변경은 여기서 덮어쓰지 않고 Repository Vocabulary에서 합니다.

## References

- [Repository Vocabulary](../../../.agents/knowledge/glossary.md)
- [Git Workflow](../03.process/0006-git-workflow.md)
- [Project Initialization Intake](../03.process/0008-project-initialization-intake.md)
- [Workspace Project Map](README.md)
