# AGENTS.md

> Agent route for Stage 02 Architecture.

## Scope

### Allowed Scope

Stage 02 holds the Architecture Description (`01.descriptions/`) and the
Architecture Decision Records (`02.decisions/`) of the product, service or
infrastructure this project builds, only as long as they are not implemented. Agents record structure, quality
attributes and each architecturally significant decision that Stage 01
requirements need. The owning role is named under Instruction Precedence.

#### Non-goals

Requirement wording returns to the Product Manager; this stage cites it. The
structure that exists, of the product as well as of the workspace and its harness,
belongs to `docs/00.workspace/02.architecture/`.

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
  accepted before its Spec runs. This is the one design that starts there.
- A new ADR that starts as `accepted` carries `initial_authorization` and a
  `Lifecycle Authorizations` row in its owning Task.
- Where an Architecture Description exists, its Requirement Disposition table is
  the single writer of the Architecture owners of each requirement that is not
  implemented, and the Requirement's derived copy agrees with it. For an implemented one
  the description of the current structure is. Without either, a
  requirement names no architecture owner.

### Execution

One current decision per architectural concern; a new decision amends or
supersedes an earlier one through `superseded_by` rather than rewriting it.
Implemented content moves before its Spec Package is completed, as
[Document Lifecycle](../00.workspace/03.process/0003-document-lifecycle.md) section 7
states. A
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
