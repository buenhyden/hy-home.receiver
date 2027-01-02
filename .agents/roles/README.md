---
title: "Governance Roles"
version: "4.1.0"
type: "common/readme"
status: "active"
owner: "Governance Architect"
updated: "2027-01-02"
scope: {"subject": "hy-home.receiver agent execution", "layer": "agent"}
---
# Governance Roles

## Responsibility

### Purpose

This catalog holds the canonical role contracts used across all providers. Each role defines its mission, allowed/prohibited paths, and hard stops.

#### Audience

Orchestrators, specialist subagents, runtime adapter maintainers, and reviewers.

#### Inputs and Outputs

Provider-native projections (`.agents/agents/*.md`, `.claude/agents/*.md`, `.codex/agents/*.toml`) are generated from these canonical role files plus `.agents/config/harness-routing.json` (2027.01.01 4-tier model lineup) by `node scripts/render-projections.mjs --write`.

### Excluded Responsibilities

#### Classification

Generated provider files are projections only and never override canonical role boundaries.

## Current Contents

### Paths

#### Documents

| Path | Purpose |
| --- | --- |
| [agent-evaluator.md](./agent-evaluator.md) | Agent Evaluator (`implementation`) |
| [backend-engineer.md](./backend-engineer.md) | Backend Engineer (`implementation`) |
| [code-reviewer.md](./code-reviewer.md) | Code Reviewer (`planning`, read-only) |
| [docs-governance.md](./docs-governance.md) | Docs Governance (`fast`) |
| [frontend-engineer.md](./frontend-engineer.md) | Frontend Engineer (`implementation`) |
| [git-commit.md](./git-commit.md) | Git Commit (`fast`, read-only) |
| [governance-architect.md](./governance-architect.md) | Governance Architect (`planning`) |
| [independent-evaluator.md](./independent-evaluator.md) | Independent Evaluator (`planning`, read-only diff + Anti-Tampering gate) |
| [infra-devops.md](./infra-devops.md) | Infra DevOps (`implementation`) |
| [platform-engineer.md](./platform-engineer.md) | Platform Engineer (`implementation`) |
| [product-manager.md](./product-manager.md) | Product Manager (`planning`) |
| [qa-inspector.md](./qa-inspector.md) | QA Inspector (`implementation`) |
| [researcher.md](./researcher.md) | Researcher (`fast`, read-only) |
| [risk-manager.md](./risk-manager.md) | Risk Manager (`planning`) |
| [security-engineer.md](./security-engineer.md) | Security Engineer (`frontier`) |
| [system-architect.md](./system-architect.md) | System Architect (`planning`) |
| [technical-writer.md](./technical-writer.md) | Technical Writer (`fast`) |
| [role-projections.json](./role-projections.json) | Common role descriptions and 4-tier routing map |

### Owners

Owned by Governance Architect.

## Usage

### Entry Points

#### Upstream and Downstream

- [Agent Governance Hub](../README.md)
- [Harness Routing Manifest](../config/harness-routing.json)

#### Policy and Templates

- [Role Activation](../governance/role-activation.md)
- [Role Routing](../governance/role-routing.md)
- [Model Policy](../governance/model-policy.md)
- [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)

### Checks

#### Create and Review

Run `npm run projections:check` after any role or routing update.

#### Transition and Exit

Adding or removing a canonical role updates this table, `role-projections.json`, and generated provider projections in one atomic change.
