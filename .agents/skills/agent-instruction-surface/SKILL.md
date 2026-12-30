---
name: "agent-instruction-surface"
description: "Audit and change the common Stage 00 instruction authority and the three native provider adapter sets without creating another policy or inventory owner. Use this Skill when adding, removing, or renaming a canonical role or its native adapter, when changing a role's model or effort route, when adding, renaming or reviewing a governed Skill's canonical entry, catalog row, description or generated provider routes, or when auditing root routers, provider claims, hooks, MCP, or other executable integrations for authority drift."
metadata:
  title: "Agent Instruction Surface"
  version: "4.3.2"
  type: "governance/skill"
  status: "active"
  owner: "Governance Architect"
  updated: "2026-12-29"
---

# Agent Instruction Surface

## Trigger

### When to Use

Audit and change the common Stage 00 instruction authority and the three native
provider adapter sets (Claude, Codex, Antigravity) without creating another policy
or inventory owner.

### When Not to Use

This procedure owns the change graph: for a governed Skill, that is its
canonical `SKILL.md` authority, its catalog row and description, and the
provider routes the renderer generates from them. It does not measure whether
the Skill's own resources (scripts, references, assets) resolve and survive a
release or derived copy; that is
[Skill Package Conformance](../skill-package-conformance/SKILL.md), whose
report Step 4 consumes. Whether a changed Skill behaves as its trigger
declares is evaluated through [Agent Eval](../agent-eval/SKILL.md).

## Procedure

### Steps

#### Step 1 — Derive the Four Filename Sets

Run these commands from the repository root:

```bash
bash .agents/skills/agent-instruction-surface/scripts/surface-inventory.sh
```

The script is owned by this Skill and prints the four sets in the report's
own field names: the canonical roles and the Claude, Codex and Antigravity adapters. It prints the inventory only; whether the sets agree is a
verdict that the comparison below settles.

Compare the complete sorted sets. An adapter without a canonical role is expected
only for a task agent that `task_agents` in `.agents/roles/role-projections.json`
declares. Do not use a fixed count, a hand-maintained
inventory, or a third projection as evidence.

#### Step 2 — Check Authority and Adapter Content

For every native adapter, confirm exactly one route to its same-name canonical
role and only provider-required metadata or mechanics. Compare root and
provider files with their Stage 00 owners and reject copied policy or role
bodies.

#### Step 3 — Check Executable Integrations and Provider Claims

Inspect native settings and tracked executable routes. Confirm every hook is
provider-local, every executable integration has recorded approval and
rollback, no default MCP server or credential baseline is tracked, and every
product-support claim cites official documentation. Distinguish tracked
adoption and static validation from verified native invocation in Task evidence.

#### Step 4 — Change the Surface

For a role change, update the canonical role and its description/class in
`.agents/roles/role-projections.json`. Native model, effort, permission, Skill
and catalog metadata belong in `.claude/role-projections.json`,
`.codex/role-projections.json` or
`.agents/providers/antigravity/role-projections.json`; change only the affected
provider source. Run
`python3 scripts/harness/render-provider-projections.py --write`, then `--check`;
never edit generated adapters manually. Keep the source, renderer, adapters,
and affected tests in one logical change. For a Skill change, update
`.agents/skills/<name>/SKILL.md` and refresh the governed Skill
catalog. Raise `version` and `updated` in every governed document whose content
changes (Versioning R6); in a `SKILL.md` they are inside `metadata`. For a model or
effort change, follow [Model Policy](../../governance/model-policy.md) R6 and R15:
official documentation, dated evidence, and the same grade and effort per class
for every provider. Have the authorized source owner perform writes; selecting this Skill
does not expand the caller's role. For resource or distribution changes, obtain
the package-conformance report before handoff. Record scope and evidence in the
owning Spec Task.

#### Step 5 — Report the Surface

Return every field, including the empty ones. An omitted field and a field with
nothing in it read the same in a report and mean opposite things: one says the
question was asked and answered, the other says it was never asked.

The report's form is
[`assets/surface-audit.schema.yaml`](./assets/surface-audit.schema.yaml),
which this Skill owns and nothing else uses. Fill every key it declares.

#### Inputs

The boundaries this audit measures against are not restated here. A copy of a
rule is a second place it can change, and drift between an owner and its copy
is the defect this Skill exists to find; a procedure that carried its own copy
would be one of the surfaces under audit. Read each boundary from its owner
before forming a conclusion, and cite the owner rather than this Skill when
reporting one.

Name the source revision, changed surfaces, provider scope, owning Task and
applicable resource/cancellation constraints before starting.

#### Required Reading

1. `.agents/README.md` — which surface owns policy, roles, Skills, prompts and
   knowledge; the one-concern-one-owner rule; provider-native hooks; and the
   MCP opt-in
2. `docs/00.workspace/01.project/0001-standards.md`
3. `.agents/governance/harness-library.md`
4. `.agents/governance/role-routing.md`
5. `docs/00.workspace/04.quality/0001-approval-boundaries.md`
6. `.agents/governance/provider-support.md`
7. `docs/00.workspace/03.process/0011-sdlc-gates.md` — the transitions the hard stops under Failure Handling
   forbid an adapter from weakening
8. `AGENTS.md`, `CLAUDE.md` and the folder `AGENTS.md` routers (Role Routing,
   the folder `AGENTS.md` rule)

#### Related Documents

- [Standards](../../../docs/00.workspace/01.project/0001-standards.md)
- [Harness Governance](../../governance/harness-library.md)
- [Approval Boundaries](../../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- [Role Routing](../../governance/role-routing.md)
- [Provider Support](../../governance/provider-support.md)
- [Governance Architect](../../roles/governance-architect.md)

### Failure Handling

On unavailable tooling or timeout, return the completed inventory and checks,
the unanswered report fields and the next owner. Retry only the affected check
after its prerequisite or source changes, under any applicable actual resource
limit and the failure, stagnation, cancellation and authorization conditions in
[Harness Governance](../../governance/harness-library.md). No ordinary work
budget or correction allowance is required.
Never regenerate or install a runtime merely to avoid reporting incomplete
native evidence.

#### Hard Stops

- STOP on any filename-set difference between the canonical roles and the
  Claude, Codex or Antigravity adapters, other than the task agents that
  `task_agents` in `.agents/roles/role-projections.json` declares.
- STOP when a root or provider adapter duplicates a policy or role body.
- STOP when an executable integration lacks explicit approval or rollback.
- STOP when a claim of successful native behavior lacks execution evidence.
  Product support and unadopted capabilities remain separately labeled.
- STOP when an adapter weakens Stage 00 lifecycle, approval, role, Scope Gate,
  Authorization Gate, or Integration Gate authority.

## Outputs

### Artifacts

This Skill produces the four filename sets Step 1 prints and the surface report
Step 5 returns; Step 4 records scope and evidence in the owning Spec Task.

### Handoff

The run is complete when every surface in scope has a report row; any surface it
could not read is listed as remaining work, and the report goes to the owning
Task's Governance Architect or the role that requested it.

## Verification

### Checks

Select commands for the questions affected by the actual input, and quote each
observed result next to the field it settles. Apply Quality Standards and
Postflight to retain valid evidence and refresh affected checks; handoff alone
adds no aggregate:

| Command | What it settles |
| --- | --- |
| `python3 scripts/harness/render-provider-projections.py --check` | the generated adapters match their manifest, with a second run changing nothing |
| the checks the project's selected stack provides | broader current-surface verification when impact cannot be bounded or the current phase requires it |

### Limits

The renderer's row was measured, not assumed. Deleting one rendered
adapter and hand-editing another were both seeded, and the renderer reported each.

A Skill routes to an owner instead of republishing what the owner holds. No
command settles that for ordinary prose, so a report records it as a judgement.


A field in the report that no command settles is a judgement, and the report
says so rather than presenting it as an observation.
