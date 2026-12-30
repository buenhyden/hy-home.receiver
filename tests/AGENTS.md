# AGENTS.md

> Agent route for repository tests.

## Scope

### Allowed Scope

`tests/` holds this repository's test trees; `application/` is where a derived
project's stack tests go. Agents add and maintain them. The owning role is named
under Instruction Precedence.

#### Non-goals

Work outside this folder routes to its own folder router or the root router.

### Instruction Precedence

- Owner: [QA Inspector](../.agents/roles/qa-inspector.md)
- Procedure: [CI Quality Check](../.agents/skills/ci-quality-check/SKILL.md) and
  [Quality Standards](../docs/00.workspace/04.quality/0006-quality-standards.md)
- Claude: [agent](../.claude/agents/qa-inspector.md) and
  [Skill](../.claude/skills/ci-quality-check/SKILL.md)
- Codex: [agent](../.codex/agents/qa-inspector.toml)

## Workflow

### Intake

- Observe a failing test before the fix that makes it pass; never weaken an
  assertion to pass.
- Fixtures are synthetic and bounded; never read a live Spec Package or freeze
  counts, hook bodies, branches or SHAs.

### Execution

Put a stack test under `tests/application/` once the project's stack manifest
declares its runtime.

## Boundaries

### Authority

The Hard Stops and Handoffs of [QA
Inspector](../.agents/roles/qa-inspector.md#hard-stops) state when work in this
folder stops and where it escalates; [Approval
Boundaries](../docs/00.workspace/04.quality/0001-approval-boundaries.md) states when a
protected operation stops for new authorization;
[Postflight](../docs/00.workspace/04.quality/0005-postflight.md) states what blocks completion.

### Secrets and External Effects

[Approval Boundaries](../docs/00.workspace/04.quality/0001-approval-boundaries.md) names the
protected actions and the approval each needs.

## Verification

### Checks

- the checks the project's selected stack provides

### Reporting

Record results, checks not run and acceptance in the owning Spec Task under
[Postflight](../docs/00.workspace/04.quality/0005-postflight.md).

#### Handoff

Before handoff, run the selected checks and record the commands, results and
any check not run, with its reason, in the owning Task.
