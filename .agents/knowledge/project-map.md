---
title: "Project Map"
version: "2.0.15"
type: "governance/knowledge"
status: "active"
owner: "Governance Architect"
updated: "2027-01-01"
scope: {"subject": "hy-home.receiver agent execution", "layer": "agent"}
---
# Project Map

## Purpose

Let a reader find the owner of a concern without searching the tree, by naming
the one place each kind of question is answered and the route that reaches it.

## Scope

Covers the top-level surfaces a session actually reads or changes, the
validation and generation routes between them, and the direction each route
runs. Excludes rule content, role behavior, document form, and any statement
about the state of current work.

## Entries

### What this repository is

A project created from a governance template. Its product is described by its
requirements (`docs/01.requirements/`) and its stack by the intake record
(`.agents/config/project-intake.json`). The Python and Bash tools under
`scripts/` maintain the governance system and are not the application stack.

### Where a concern is answered

| Question | Owner | Route |
| --- | --- | --- |
| What may I do without asking? | [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md) | Read before the next state-changing action |
| What must I read to start? | [Bootstrap](../governance/bootstrap.md) | Read at session entry and on role change |
| Which role am I? | [Roles](../roles/README.md) | Select one primary role |
| How does work move? | [SDLC](../../docs/00.workspace/03.process/0010-sdlc.md) and [SDLC Gates](../../docs/00.workspace/03.process/0011-sdlc-gates.md) | Three transitions, no fourth |
| Which layer owns this rule, and what record does my change need? | [SDLC](../../docs/00.workspace/03.process/0010-sdlc.md) Responsibility Layers and Proportional Records | One layer per policy; a typo fix, release notes or a rewording that keeps the meaning needs no Spec Package |
| What does a version value mean, and when does it change? | [Versioning](../../docs/00.workspace/03.process/0012-versioning.md) | One field, rule and producer per versioned object |
| What shape must this document have? | Stage 99 Registry (`docs/99.templates/registry.json`) | Resolve the profile, copy its template |
| How do I run this procedure? | [Skills](../skills/README.md) | Read the selected `SKILL.md` before executing |
| What is the current work? | Spec Packages (`docs/03.specs/README.md`) | The owning Tasks of the package |
| What did we decide, and why? | Decisions in force of the workspace and the product (`docs/00.workspace/02.architecture/`); unimplemented design is planned for its Spec Package (`design.md`) once Stage 99 registers the form (`WS-ADR-0002` draft) | One accepted decision record per decision |
| Where does a reviewed fact belong? | [Memory and Context](../governance/memory-and-context.md) and [Common Knowledge](./README.md) | Keep its existing owner; common knowledge holds only reviewed facts without one, with source evidence in Stage 90 when needed |
| What does a provider actually support? | [Provider Support Matrix](../governance/provider-support.md) | Product support, adoption, and evidence kept separate |
| Which model may a role use? | [Model Policy](../governance/model-policy.md) | Abstract class intent and routes to native model sources |
| What is enforced versus advised? | [Budget and Context](../governance/budget-and-context.md) | An enforced row names its mechanism |
| How do I branch, commit, open a pull request, merge or clean up? | [Git Workflow](../../docs/00.workspace/03.process/0006-git-workflow.md) | Branch roles, merge method and limits; approval stays with Approval Boundaries |
| When and how may I ask the user? | [Request Intake](../../docs/00.workspace/03.process/0009-request-intake.md) | Briefing before the first write; one question budget per Task |
| Which checks run at which stage? | [Validation Lifecycle](../../docs/00.workspace/04.quality/0007-validation-lifecycle.md) | Focused checks while working, the changed scope at commit |
| What evidence does my change need? | [Quality Standards](../../docs/00.workspace/04.quality/0006-quality-standards.md) and [Postflight](../../docs/00.workspace/04.quality/0005-postflight.md) | By review risk; an expected failure is a FAIL row that a later row resolves |
| Who must review it? | [Independent Review](../../docs/00.workspace/04.quality/0004-independent-review.md) | By review risk, never the author |
| May I read, store or send this data? | [Data Handling](../../docs/00.workspace/04.quality/0002-data-handling.md) | Secrets and personal data |
| How do I prepare the tools and the environment? | [Environment Readiness](../../docs/00.workspace/05.environment/0002-environment-readiness.md) | Prerequisites and the isolated validation environment |
| What do I show the user before the first change? | [Request Intake Contract](../prompts/request-intake.md) | The user's current request |
| How do I hand off between runtimes? | [Agent Handoff](../prompts/agent-handoff.md) | Derived from the owning Task |

### How the surfaces connect

Common authority under `.agents/` is provider-neutral. `.claude/**`,
`.codex/**` and, for Antigravity, `.agents/providers/antigravity/` with the
generated `.agents/agents/*.md` hold provider-owned native sources and generated adapters. Adapters
combine the common role/class manifest, each native source and registered
Stage 99 forms through
`scripts/harness/render-provider-projections.py`. Change the owning common or native source and
regenerate; a rendered adapter is never the place to make a change.


`scripts/harness/**` coordinates execution. `.workspace/**` is ignored transient support and is never authority.

### Which route verifies what

| Need | Route |
| --- | --- |
| Prerequisite status without installing | `bash scripts/ws.sh setup` |
| The workspace-mode checks and tests | `bash scripts/ws.sh check`, `bash scripts/ws.sh test` |
| Adapter drift without writing | `python3 scripts/harness/render-provider-projections.py --check` |

The aggregate route already composes the focused checks. Running the whole
suite again after the complete check set passed repeats work rather than
adding evidence.

## Maintenance

The Governance Architect owns this map. An entry is added only when a reader
would otherwise search for the owner, and is removed in the same change that
moves or retires its target, so a stale row cannot outlive what it points at.

Map rows record structure, never Task state or a duplicate rule. Keep a fact
at an existing owner; only the knowledge admission rule permits a separately
identified reviewed fact in Entries. No fact record is needed merely to keep
this navigation map populated.

A reader who finds this map disagreeing with a named document follows the
document and reports the map as defective. That report is a change to this file,
not an exception to the document.

## Related Documents

- [Common Knowledge Index](./README.md)
- [Repository Vocabulary](./glossary.md)
- [Agent Governance Hub](../README.md)
- [Scripts Inventory](../../scripts/README.md)
- [Repository README](../../README.md)
