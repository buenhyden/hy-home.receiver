---
title: "Governed Skills Catalog"
version: "3.3.0"
type: "common/readme"
status: "active"
owner: "Governance Architect"
updated: "2027-01-02"
scope: {"subject": "hy-home.receiver agent execution", "layer": "agent"}
---
# Governed Skills Catalog

## Responsibility

### Purpose

This catalog indexes narrow, reusable common Skills for governed workspace execution. Agents, maintainers, and reviewers read this catalog before selecting a procedure.

#### Inputs and Outputs

Owns the active `.agents/skills/*/SKILL.md` inventory. Provider-specific projections mirror into `.claude/skills/*/SKILL.md` via `node scripts/render-projections.mjs --write`. Local repository-only skills live under `.agents/local/skills/`.

### Excluded Responsibilities

#### Classification

Common policies, canonical roles, lifecycle contracts, and provider runtime mechanisms stay with their owning Stage 00 / `.agents/governance/` documents.

## Current Contents

### Paths

#### Documents

| Path | Purpose |
| --- | --- |
| [agent-eval](./agent-eval/) | Evaluate agent surfaces, golden datasets, and trajectories |
| [change-review](./change-review/) | Classify change findings by severity and issue a fixed verdict |
| [ci-quality-check](./ci-quality-check/) | Diagnose quality checks and select impacted verification stages |
| [doc-hygiene-auditor](./doc-hygiene-auditor/) | Audit docs across 7 hygiene axes and SDD traceability (Node 26 ESM) |
| [git-flow-pr-policy](./git-flow-pr-policy/) | Apply GitHub Flow commit, branch, and PR policy to a change |
| [governance-audit](./governance-audit/) | Audit governance surfaces and produce actionable dispositions |
| [request-codification-review](./request-codification-review/) | Weekly promotion of recurring patterns and 30-day stale rule pruning (Node 26 ESM) |
| [research-brief](./research-brief/) | Gather evidence-backed technical research before implementation |
| [risk-report](./risk-report/) | Score change risk with owner, mitigation, and monitoring signals |
| [spec-driven-sdlc](./spec-driven-sdlc/) | Execute and close a Spec Package through SDD (`spec`/`design`/`plan`/`tasks`) |
| [template-feedback](./template-feedback/) | Self-contained Node 26 weekly template improvement tracker (zero root `scripts/`/`tests/` refs) |

### Owners

Owned by Governance Architect.

## Usage

### Entry Points

#### Upstream and Downstream

- [Agent Governance Hub](../README.md)
- [Local Repository Skills & Rules](../local/README.md)

#### Policy and Templates

- [Harness Governance](../governance/harness-library.md)
- [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- [Workspace Profile](../../workspace-profile.yaml)

### Checks

#### Create and Review

Run `npm run projections:check` and `npm run test:harness` after adding or modifying any Skill.

#### Transition and Exit

Adding, modifying, or retiring a Skill updates this Documents table and refreshes provider projections via `npm run projections:write`.
