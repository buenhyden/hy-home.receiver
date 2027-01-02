---
title: "Agent Bootstrap Governance"
version: "6.1.1"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2027-01-01"
scope: {"subject": "hy-home.receiver agent execution", "layer": "agent"}
---
# Agent Bootstrap Governance

## Purpose

Define the smallest session-entry sequence needed to act under current
workspace authority.

## Scope

Applies when an agent begins work, resumes a Spec Package, changes primary
role, or initializes a derived project.

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Session entry; before working inside a folder | item 1 | Verification confirmation of the provider route (Mechanisms) | none |
| R2 | Session entry | item 2 | Verification confirmation of the approval classification (Mechanisms) | none |
| R3 | Session entry | item 3 | Verification confirmation of the primary role (Mechanisms) | none |
| R4 | Session entry | item 4 | Verification confirmation of current authorities and Spec ownership (Mechanisms) | none |
| R5 | The owner of a concern is not already known | item 4 | none | none |
| R6 | Work arrives from another runtime or session, or is delegated onward | item 4 | none | none |
| R7 | Governed documents and forms | item 5 | Verification confirmation of the selected Registry profile (Mechanisms) | none |
| R8 | Before executing a procedure | item 5 | none | none |
| R9 | `.workspace-tmp/** (ephemeral; .workspace-memory/** & .workspace-sessions/** for runtime state)` and provider context | item 6 | none | The owning Spec Task (Requirements, step 6). |
| R10 | While working | item 7 | none | none |
| R11 | Final input and handoff | item 7 | integrator; Verification confirmation of applicable final-input evidence (Mechanisms) | Applicable final-input evidence, including retained observations and actual refreshed checks (Verification). |
| R12 | Derived-project initialization | Requirements | none | none |
| R13 | Navigation READMEs and evaluations | Requirements | none | none |
| R14 | Adding a namespace, workflow, ledger or instruction source | Requirements | none | none |
| R15 | Bootstrap verification | Verification | manual review | none |
| R16 | Missing optional tooling | Exceptions | none | The deferral recorded in the owning Spec Task with its named owner (Exceptions). |

The text is canonical; `Where` names the item or section that states each rule.

1. Load the root router and matching provider note and, before working inside
   a folder, the closest folder `AGENTS.md`.
2. Read [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md) and classify the next
   state-changing action.
3. Select one primary role from [Roles](../roles/README.md); add a reviewer or
   second owner only for a disjoint responsibility.
4. Read the current Requirement, applicable Architecture, active Spec Package,
   and only the policies needed for the assigned scope. When the owner of a
   concern is not already known, resolve it through the
   [knowledge index](../knowledge/README.md) rather than by searching; that
   index shortens the search and never substitutes for the read it points at.
   When work arrives from another runtime or session, or is delegated onward,
   the applicable [prompt contract](../prompts/README.md) states the fields that
   request or handoff must carry.
5. Resolve governed documents and forms through the Stage 99 Registry. Select
   an applicable procedure from the [Skill catalog](../skills/README.md) and
   read its linked `SKILL.md` before executing it. This mandatory policy-reading route
   is independent of provider-native Skill discovery and explicit invocation.
6. Use `.workspace-tmp/** (ephemeral; .workspace-memory/** & .workspace-sessions/** for runtime state)` and provider context only as transient support; synchronize
   durable scope, blockers, approvals, and evidence to the owning Spec Task.
7. Follow [Validation Lifecycle](../../docs/00.workspace/04.quality/0007-validation-lifecycle.md) for authoring regression and the
   smallest focused checks while working. The integrator applies
   [Postflight](../../docs/00.workspace/04.quality/0005-postflight.md) to final-input evidence and the review its Review risk requires;
   handoff alone does not require a new aggregate.

For derived-project initialization, complete project intake and environment
classification before authoring downstream records or enabling optional tools.

The common tree separates policy meaning, role responsibility, Skill procedure,
prompt request shape, knowledge orientation and provider-native differences.
A navigation README routes to these owners and grants no authority. Evaluations
are evidence owned by Agent Evaluator, never Task approval or policy. Do not add
a parallel namespace, workflow, ledger or instruction source without an actual
consumer and scoped adoption.

### Exceptions

Missing optional tooling may be deferred in the owning Spec Task with a named
owner, compensating check, and activation trigger. Current authority, secret
hygiene, role ownership, and applicable final-input verification cannot be skipped.

## Enforcement

### Mechanisms

#### Verification

Confirm the provider route, primary role, current authorities, Spec ownership,
approval classification, selected Registry profile, and applicable final-input
evidence, including retained observations and actual refreshed checks.

## Ownership

### Owner

Governance Architect writes this policy. Amending it is a Stage 00 policy change under
[Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md).

#### Related Documents

- [Agent Governance Hub](../README.md)
- [SDLC](../../docs/00.workspace/03.process/0010-sdlc.md)
- [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- [Project Initialization Intake](../../docs/00.workspace/03.process/0008-project-initialization-intake.md)
- [Provider Support](./provider-support.md)
