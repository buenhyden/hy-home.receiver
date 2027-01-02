# AGENTS.md

> Agent route for repository scripts.

## Scope

### Allowed Scope

`scripts/` holds the 100% native Node 26 ESM (`.mjs`, zero third-party root deps)
validators, hooks, CI runners, and QA utilities that make declared policy enforceable.
`npm run verify:fast` (`node scripts/verify-fast.mjs`) is the canonical fast verification gate.
Agents change or add checks here. Foreign `.py` and `.sh` runtime scripts are prohibited.

#### Non-goals

Work outside this folder routes to its own folder router or the root router.

### Instruction Precedence

- Owner: [Platform Engineer](../.agents/roles/platform-engineer.md)
- Procedure: [CI Quality Check](../.agents/skills/ci-quality-check/SKILL.md),
  [Quality Standards](../docs/00.workspace/04.quality/0006-quality-standards.md) and
  [Harness Library](../.agents/governance/harness-library.md)
- Claude: [agent](../.claude/agents/platform-engineer.md) and
  [Skill](../.claude/skills/ci-quality-check/SKILL.md)
- Codex: [agent](../.codex/agents/platform-engineer.toml)

## Workflow

### Intake

- A new check needs a policy owner and a test; a validator
  never mutates documents or work state.
- List every script in `scripts/README.md`.
- A script that scans or copies repository directories, or reads files named
  by data, documents the `scripts/` and `tests/` trees it reads in its header
  comment and unit tests; omit speculative claims when unsure.

### Execution

- Shared code lives in `scripts/lib/`; reuse it before adding a helper.
- A cleanup, merge or helper change that needs a Spec under the Proportional
  Records table of [SDLC](../docs/00.workspace/03.process/0010-sdlc.md) runs under
  an approved Plan with the [Governance Audit](../.agents/skills/governance-audit/SKILL.md)
  Skill: start from `scripts/README.md`, `package.json`, workflow references
  and `.agents/`/`.claude/`/`.codex/` hook consumers, and search active references before removing,
  moving or merging a tracked script.

## Boundaries

### Authority

The Hard Stops and Handoffs of [Platform
Engineer](../.agents/roles/platform-engineer.md#hard-stops) state when work in
this folder stops and where it escalates; [Approval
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

Hand work off through the owning Spec Task, as the root router requires.
