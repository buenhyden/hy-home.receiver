---
title: "Project Initialization Intake"
version: "1.0.1"
type: "sdlc/requirement"
status: "draft"
owner: "Product Manager"
updated: "2026-12-30"
layer: "requirements"
artifact_id: "REQ-0001"
scope: {"subject": "hy-home.receiver", "layer": "product"}
---

# Project Initialization Intake

## Overview

This draft Requirement Package records the reviewed initialization inputs for hy-home.receiver. It authorizes no downstream decision until review.

Product purpose: Receive queued documents over HTTPS on a Windows PC, write them as notes into a local Obsidian vault and acknowledge them.

### Problem and Outcome

Problem: Windows desktop app that receives queued documents and writes them as Obsidian notes.

| Kind | Statement |
| --- | --- |
| Goal | The app passes the item ID and note format contracts and takes over from the temporary script without losing or recreating a note |
| Intended capability | Queue receiving and acknowledgement, note writing that keeps the person's text, run and backup signals, in-app settings for every value and token |

### Stakeholders

| Stakeholder or persona | Need | Primary use case | Decision boundary |
| --- | --- | --- | --- |
| Target users | The operator who owns the vault on the Windows PC | Use the scoped capabilities | Product Manager review |
| Project owner | Confirm scope, stack, security, and downstream transitions | Govern delivery from reviewed requirements | Human approval |

## Scope

### In Scope

| Kind | Statement |
| --- | --- |
| In scope | Queue receiving and acknowledgement, note writing that keeps the person's text, run and backup signals, in-app settings for every value and token |

### Constraints and Exclusions

| Area | Constraint or assumption | Review owner |
| --- | --- | --- |
| Stack | app=desktop application, language=rust, typescript, framework=tauri, runtime=Tauri 2 with WebView2, package manager=cargo, npm, database=none | System Architect |
| Integration | external services=A private queue gateway and a private signal collector over HTTPS; addresses are set in the app | System Architect |
| Delivery | deployment=Windows 11 desktop, CI=github-actions, release=not selected, git_strategy=github-flow, deploy_environment=none | Delivery Lead |
| Assumption | All bootstrap inputs remain draft until the owning review approves them. | Product Manager |
| Non-goal | Treating bootstrap inputs as approved architecture, implementation, rollout, or operations decisions. | Product Manager |

## Requirements

### Functional Requirements

| Requirement ID | Statement | Rationale | Acceptance | Priority |
| --- | --- | --- | --- | --- |
| REQ-0001-FR-0001 | Preserve reviewed intake before downstream authoring. | Bootstrap inputs | AC-001 | must |
| REQ-0001-FR-0002 | Deliver the scoped capabilities: Queue receiving and acknowledgement, note writing that keeps the person's text, run and backup signals, in-app settings for every value and token | Product review | none | must |
| REQ-0001-FR-0003 | Use registered profiles for every downstream governed record. | Document registry | AC-002 | must |

No concrete interface is declared in this intake. A functional or quality requirement owns each interface need and connects its contract through interface_refs; no separate IF requirement identity is issued. Concrete OpenAPI, GraphQL or Proto artifacts belong to the implementing Spec Package.

| ID | Given | When | Then | Requirement |
| --- | --- | --- | --- | --- |
| AC-001 | Reviewed initialization inputs | Bootstrap completes | This draft Requirement Package exists at the registered Stage 01 path | REQ-0001-FR-0001 |
| AC-002 | A downstream record is needed | Its governed transition is reached | The matching registered profile and trace links are used | REQ-0001-FR-0003 |

The Product Manager judges each condition against the bootstrap output and the registered profile validation; a passing check is not approval.

### Quality Requirements

| Requirement ID | Attribute | Measure | Unit | Environment | Criterion |
| --- | --- | --- | --- | --- | --- |
| REQ-0001-NFR-0001 | Security | Security review | pass or fail | One Windows PC | Tokens only in the Windows credential store; no Google credential on the PC; no service registration |
| REQ-0001-NFR-0002 | Data | Data review | pass or fail | One Windows PC | No report text, real note, document ID, internal address, token or private path in the repository, issues, pull requests or logs; tests use synthetic data |
| REQ-0001-NFR-0003 | Operations | Derived validation | pass or fail | One Windows PC | observability=Run signals and a local log of counts and codes kept for 14 days; SLO needed=not selected |

## Traceability

### Sources

Source intake, with the changes made since the initialization:

- 2026-12-30: `stack.formatter` from `biome` to `oxfmt`, by the user's decision to use Oxlint and Oxfmt.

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
| `REQ-0001-FR-0001` | Acceptance criterion `AC-001` | Reviewed intake is preserved |
| `REQ-0001-FR-0003` | Acceptance criterion `AC-002` | Derived validation passes with registered profiles |
| Product outcome | Product review | The app passes the item ID and note format contracts and takes over from the temporary script without losing or recreating a note |
