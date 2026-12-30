---
title: "hy-home.receiver Workspace Glossary"
version: "2.1.1"
type: "governance/workspace-glossary"
status: "active"
owner: "Governance Architect"
updated: "2026-12-30"
artifact_id: "WS-PRJ-0002"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-glossary"
created: "2026-11-20"
---

# hy-home.receiver Workspace Glossary

## Purpose

이 파생 워크스페이스의 정체성 바인딩을 기록합니다. 공통 의미는 [Repository Vocabulary](../../../.agents/knowledge/glossary.md)가 소유하며, 이 지역 바인딩은 그것을 다시 정의하지 않습니다.

## Scope

프로젝트 hy-home.receiver과(와) 그 [정체성 매니페스트](../../../.project-template.json)에 적용합니다. 초기화가 검토된 프로젝트 이름과 파생 작업환경 모드를 결속합니다. 제품 요구사항과 애플리케이션 스택의 결정은 그 소유자에게 남습니다.

## Local Extensions

| Term ID | Term | Korean | Definition | Not to Confuse | Policy Owner | Contract Version |
| --- | --- | --- | --- | --- | --- | --- |
| LOCAL-WORKSPACE-NAME | Workspace identity name | 작업환경 식별 이름 | 범위: 이 파생 워크스페이스. 정체성 매니페스트가 project_name을 hy-home.receiver에 결속합니다. | 공통 제품 정의; 브랜치 이름 | [Project Initialization Intake](../03.process/0008-project-initialization-intake.md) | None |
| LOCAL-ACTIVE-MODE | Active workspace binding mode | 현재 작업환경 바인딩 모드 | 범위: 이 워크스페이스의 정체성 매니페스트. `workspace_mode=derived`는 초기화와 접수를 마친 개별화를 기록합니다. | Derived project(LOCAL-DERIVED-PROJECT); 채택한 애플리케이션 스택 | [Project Initialization Intake](../03.process/0008-project-initialization-intake.md) | None |

## Maintenance

이 지역 바인딩은 Governance Architect가 소유합니다. 정책 소유자와 [Versioning 정책](../03.process/0012-versioning.md)을 거쳐 고칩니다. 지역 행은 Contract Version에 None을 쓰고, 공통 정의는 Repository Vocabulary에서 바꿉니다.

## References

- [Repository Vocabulary](../../../.agents/knowledge/glossary.md)
- [Project Initialization Intake](../03.process/0008-project-initialization-intake.md)
- [Workspace Project Map](README.md)
