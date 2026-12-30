---
title: "Agent Instructions Template Definition"
version: "1.0.0"
kind: "agent-guide"
owner: "Docs Governance"
updated: "2026-11-20"
scope: {"subject": "Project-Template template definitions", "layer": "template"}
lifecycle: "active"
---
# Agent Instructions Template Definition

<!-- Author prompt: Route an agent working in one folder to its owning role, procedure, forms, projections and checks. Owns the agent route for its scope; every rule it names stays with its Stage 00 owner. Leave out an optional section that does not apply. Never state an unchecked value as fact. -->

<!-- native-payload:start -->
```markdown
# AGENTS.md

> Agent route for __FOLDER_SCOPE__.

## Scope

<!-- Author prompt: The agent's working boundary here and the sources that govern it. -->

### Allowed Scope

<!-- Author prompt: The directories, write permission and owning role agents work under here, and the work outside this scope with the boundary above it. Put that out-of-scope work under a `#### Non-goals` heading. If nothing applies, state why and what would change that; never write a bare N/A. -->

### Instruction Precedence

<!-- Author prompt: Links to the canonical rules, the owning role, the applicable Skill, the Registry forms and the provider projections, in order of precedence. If nothing applies, state why and what would change that; never write a bare N/A. -->

## Workflow

<!-- Author prompt: The actual work sequence. -->

### Intake

<!-- Author prompt: The immediate obligations and prohibitions that apply before work starts here, each a short pointer to its owner; restate no policy. If nothing applies, state why and what would change that; never write a bare N/A. -->

### Execution

<!-- Author prompt: How to check inputs, plan and make the smallest change. If nothing applies, state why and what would change that; never write a bare N/A. -->

## Boundaries

<!-- Author prompt: The boundary for risky actions. -->

### Authority

<!-- Author prompt: When to stop: conflict, failure, cancellation, and the recovery route. Link the owning role's Hard Stops (`.agents/roles/<role>.md#hard-stops`), which the folder-router check requires. If nothing applies, state why and what would change that; never write a bare N/A. -->

### Secrets and External Effects

<!-- Author prompt: Secrets, deletion, external writes and the approvals they need, as pointers to their owners. If nothing applies, state why and what would change that; never write a bare N/A. -->

## Verification

<!-- Author prompt: The checks that fit the change and how results are reported. -->

### Checks

<!-- Author prompt: The commands to run by impact, with their environment and pass or fail result. If nothing applies, state why and what would change that; never write a bare N/A. -->

### Reporting

<!-- Author prompt: How work hands off to the owning Task, writer or interface, and how actual results, checks not run and acceptance are recorded apart. Put the handoff route under a `#### Handoff` heading. If nothing applies, state why and what would change that; never write a bare N/A. -->
```
<!-- native-payload:end -->
