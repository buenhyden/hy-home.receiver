# AGENTS.md

> Agent route for Stage 02 Architecture.

## Scope

### Allowed Scope

Stage 02 holds the Architecture Description (`01.descriptions/`) and the
Architecture Decision Records (`02.decisions/`) of the product, service or
infrastructure this project builds. Agents record structure, quality
attributes and each architecturally significant decision that Stage 01
requirements need. The owning role is named under Instruction Precedence.

#### Non-goals

Requirement wording returns to the Product Manager; this stage cites it. The
structure of the workspace and its harness belongs to
`docs/00.workspace/02.architecture/`.

### Instruction Precedence

- Owner: [System Architect](../../.agents/roles/system-architect.md)
- Procedure: [Spec-Driven SDLC](../../.agents/skills/spec-driven-sdlc/SKILL.md)
  and [Documentation Protocol](../00.workspace/03.process/0005-documentation-protocol.md)
- Forms: `sdlc:architecture-description` and `sdlc:architecture-decision` in
  the [Registry](../99.templates/registry.json)
- Claude: [agent](../../.claude/agents/system-architect.md) and
  [Skill](../../.claude/skills/spec-driven-sdlc/SKILL.md)
- Codex: [agent](../../.codex/agents/system-architect.toml)

## Workflow

### Intake

- A new instruction surface, document family or stage is a workspace decision. It
  belongs to `docs/00.workspace/02.architecture/02.decisions/`, not here, and is
  accepted before its Spec runs.
- A new ADR that starts as `accepted` carries `initial_authorization` and a
  `Lifecycle Authorizations` row in its owning Task.
- Where an Architecture Description exists, its Requirement Disposition table is
  the single writer of each requirement's Architecture owners, and the
  Requirement's derived copy agrees with it. Without one, a
  requirement names no architecture owner.

### Execution

One current decision per architectural concern; a new decision amends or
supersedes an earlier one through `superseded_by` rather than rewriting it. A
superseded document leaves the tree through Git history and is not archived.

## Boundaries

### Authority

The Hard Stops and Handoffs of [System
Architect](../../.agents/roles/system-architect.md#hard-stops) state when work
in this folder stops and where it escalates; [Approval
Boundaries](../00.workspace/04.quality/0001-approval-boundaries.md) states when a
protected operation stops for new authorization;
[Postflight](../00.workspace/04.quality/0005-postflight.md) states what blocks
completion.

### Secrets and External Effects

[Approval Boundaries](../00.workspace/04.quality/0001-approval-boundaries.md) names
the protected actions and the approval each needs.

## Verification

### Checks

- Run the checks the project's selected stack provides.

### Reporting

Record results, checks not run and acceptance in the owning Spec Task under
[Postflight](../00.workspace/04.quality/0005-postflight.md).

#### Handoff

Hand work off through the owning Spec Task, as the root router requires.
