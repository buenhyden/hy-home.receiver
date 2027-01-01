---
title: "프로젝트 초기화 인테이크"
version: "1.0.2"
type: "sdlc/requirement"
status: "draft"
owner: "Product Manager"
updated: "2027-01-01"
layer: "requirements"
artifact_id: "REQ-0001"
scope: {"subject": "hy-home.receiver", "layer": "product"}
---

# 프로젝트 초기화 인테이크

## Overview

이 초안 요구사항 패키지는 `hy-home.receiver`의 검토된 초기화 입력값을 기록합니다. 리뷰 전까지 하위 결정을 승인하지 않습니다.

제품 목적: Windows PC에서 HTTPS로 대기열 문서를 수신하고 로컬 Obsidian Vault 노트로 저장한 뒤 수신을 확인합니다.

### Problem and Outcome

문제: 대기열 문서를 받아 Obsidian 노트로 기록하는 Windows 데스크톱 앱이 필요합니다.

| Kind | Statement |
| --- | --- |
| Goal | 앱이 항목 ID 및 노트 형식 계약을 통과하고, 임시 스크립트로부터 노트를 유실하거나 재생성하지 않고 역할을 인계받습니다 |
| Intended capability | 대기열 수신 및 확인, 사람 작성 텍스트를 보존하는 노트 기록, 실행 및 백업 신호, 모든 설정값과 토큰의 앱 내 관리 |

### Stakeholders

| Stakeholder or persona | Need | Primary use case | Decision boundary |
| --- | --- | --- | --- |
| Target users | Windows PC에서 Vault를 소유한 운영자 | 범위 내 수신·관리 기능 사용 | Product Manager 검토 |
| Project owner | 범위, 스택, 보안 및 하위 단계 전이 확정 | 검토된 요구사항 기반 전달 거버넌스 | 사람 승인 |

## Scope

### In Scope

| Kind | Statement |
| --- | --- |
| In scope | 대기열 수신 및 확인, 사람 작성 텍스트를 보존하는 노트 기록, 실행 및 백업 신호, 모든 설정값과 토큰의 앱 내 관리 |

### Constraints and Exclusions

| Area | Constraint or assumption | Review owner |
| --- | --- | --- |
| Stack | app=desktop application, language=rust, typescript, framework=tauri, runtime=Tauri 2 with WebView2, package manager=cargo, npm, database=none | System Architect |
| Integration | external services=HTTPS 기반 비공개 대기열 Gateway 및 비공개 신호 수집기; 주소는 앱에서 설정 | System Architect |
| Delivery | deployment=Windows 11 desktop, CI=github-actions, release=not selected, git_strategy=github-flow, deploy_environment=none | Delivery Lead |
| Assumption | 모든 부트스트랩 입력은 소유자 검토 승인을 받을 때까지 초안(`draft`) 상태로 유지됩니다. | Product Manager |
| Non-goal | 부트스트랩 입력값을 승인된 아키텍처, 구현, 출시 또는 운영 결정으로 간주하지 않습니다. | Product Manager |

## Requirements

### Functional Requirements

| Requirement ID | Statement | Rationale | Acceptance | Priority |
| --- | --- | --- | --- | --- |
| REQ-0001-FR-0001 | 하위 문서 작성 전에 검토된 인테이크 입력을 보존합니다. | 부트스트랩 입력 | AC-001 | must |
| REQ-0001-FR-0002 | 범위 내 기능 제공: 대기열 수신 및 확인, 사람 작성 텍스트를 보존하는 노트 기록, 실행 및 백업 신호, 모든 설정값과 토큰의 앱 내 관리 | 제품 검토 | none | must |
| REQ-0001-FR-0003 | 모든 하위 거버넌스 기록에 등록된 프로필을 사용합니다. | 문서 레지스트리 | AC-002 | must |

이 인테이크에는 구체적인 인터페이스를 선언하지 않습니다. 기능 또는 품질 요구사항이 각 인터페이스 필요를 소유하고 `interface_refs`로 계약을 연결하며 별도의 IF 요구사항 ID는 발급하지 않습니다. 구체적인 OpenAPI, GraphQL 또는 Proto 산출물은 구현 Spec Package에 속합니다.

| ID | Given | When | Then | Requirement |
| --- | --- | --- | --- | --- |
| AC-001 | 검토된 초기화 입력값 | 부트스트랩 완료 | 등록된 Stage 01 경로에 이 초안 요구사항 패키지가 존재합니다 | REQ-0001-FR-0001 |
| AC-002 | 하위 거버넌스 기록이 필요함 | 해당 거버넌스 전이 단계에 도달함 | 일치하는 등록 프로필과 추적 링크가 사용됩니다 | REQ-0001-FR-0003 |

Product Manager가 부트스트랩 출력과 등록 프로필 검증을 기준으로 각 조건을 판정하며, 검사 통과 자체는 승인이 아닙니다.

### Quality Requirements

| Requirement ID | Attribute | Measure | Unit | Environment | Criterion |
| --- | --- | --- | --- | --- | --- |
| REQ-0001-NFR-0001 | Security | 보안 리뷰 | pass or fail | Windows PC 1대 | 토큰은 Windows 자격 증명 저장소에만 보관; PC에 Google 자격 증명 없음; Windows 서비스 미등록 |
| REQ-0001-NFR-0002 | Data | 데이터 리뷰 | pass or fail | Windows PC 1대 | 저장소·이슈·PR·로그에 보고서 본문, 실제 노트, 문서 ID, 내부 주소, 토큰, 비공개 경로 금지; 테스트는 합성 데이터 사용 |
| REQ-0001-NFR-0003 | Operations | 파생 검증 | pass or fail | Windows PC 1대 | observability=실행 신호 및 14일 보관 로컬 건수·코드 로그; SLO needed=not selected |

## Traceability

### Sources

초기화 이후 반영된 변경 사항을 포함한 원본 인테이크 기록:

- 2026-12-30: 사용자 결정에 따라 `stack.formatter`를 `biome`에서 `oxfmt`로 변경(Oxlint/Oxfmt 채택).

> {
>   "contract_version": "1.3.0",
>   "project": {
>     "name": "hy-home.receiver",
>     "slug": "hy-home.receiver",
>     "description": "Windows desktop app that receives queued documents and writes them as Obsidian notes.",
>     "author": "buenhyden",
>     "purpose": "Receive queued documents over HTTPS on a Windows PC, write them as notes into a local Obsidian vault and acknowledge them.",
>     "purpose_id": "desktop-app",
>     "target_users": "The operator who owns the vault on the Windows PC",
>     "core_features": "Queue receiving and acknowledgement, note writing that keeps the person's text, run and backup signals, in-app settings for every value and token",
>     "success_criteria": "The app passes the item ID and note format contracts and takes over from the temporary script without losing or recreating a note",
>     "visibility": "public",
>     "license_holder": "buenhyden",
>     "github_owner": "buenhyden",
>     "github_repo": "hy-home.receiver",
>     "has_ui": true,
>     "design": {
>       "system": "hy",
>       "platform": "desktop",
>       "archetype": "console",
>       "parallax_profile": "none",
>       "workspace_paths": ["frontend/"]
>     }
>   },
>   "stack": {
>     "recipe_ids": ["tauri-application"],
>     "formatter": "oxfmt",
>     "supported_os": ["windows"],
>     "toolchain": { "node": "26", "rust": "1.100.1", "tauri-cli": "2.13.1" },
>     "app_type": "desktop application",
>     "language": "rust, typescript",
>     "framework": "tauri",
>     "runtime": "Tauri 2 with WebView2",
>     "package_manager": "cargo, npm",
>     "database": "none",
>     "deployment_target": "Windows 11 desktop"
>   },
>   "quality": { "secret_scan": "detect-secrets" }, <!-- pragma: allowlist secret -->
>   "security": { "channel": "github-private-vulnerability-reporting" },
>   "delivery": {
>     "ci_target": "github-actions",
>     "release_model": "not selected",
>     "git_strategy": "github-flow",
>     "deploy_environment": "none"
>   },
>   "operations": {
>     "data_constraints": "No report text, real note, document ID, internal address, token or private path in the repository, issues, pull requests or logs; tests use synthetic data",
>     "security_constraints": "Tokens only in the Windows credential store; no Google credential on the PC; no service registration",
>     "external_services": "A private queue gateway and a private signal collector over HTTPS; addresses are set in the app",
>     "environments": "One Windows PC",
>     "observability": "Run signals and a local log of counts and codes kept for 14 days",
>     "slo_needed": "not selected"
>   }
> }

- [Requirements Guide](README.md)
- [Project Initialization Intake Policy](../00.workspace/03.process/0008-project-initialization-intake.md)
- [Document Lifecycle](../00.workspace/03.process/0003-document-lifecycle.md)
- [Requirement Package Form](../99.templates/02.templates/01.requirements/requirement-package.template.md)

### Verification Links

| Requirement | Covered by | Success measure |
| --- | --- | --- |
| `REQ-0001-FR-0001` | Acceptance criterion `AC-001` | 검토된 인테이크 입력 보존 |
| `REQ-0001-FR-0003` | Acceptance criterion `AC-002` | 등록 프로필 기준 파생 검증 통과 |
| Product outcome | Product review | 앱이 항목 ID 및 노트 형식 계약을 통과하고 임시 스크립트로부터 노트 유실·재생성 없이 인계받음 |
