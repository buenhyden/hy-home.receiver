# AGENTS.md

> Agent route for Stage 01 Requirements.

## Scope

### Allowed Scope

Stage 01 holds the Requirement Package: what the project must do and how
acceptance is judged. Agents author functional, interface and non-functional
requirements, acceptance criteria, metrics and traceability here, under an owning
Spec Task or, before one exists, under the scope the user approved, as
[SDLC](../00.workspace/03.process/0010-sdlc.md) states. The owning role is named under Instruction Precedence.

#### Non-goals

Work outside this folder routes to its own folder router or the root router.

### Instruction Precedence

- Owner: [Product Manager](../../.agents/roles/product-manager.md)
- Procedure: [Spec-Driven SDLC](../../.agents/skills/spec-driven-sdlc/SKILL.md)
  and [Documentation Protocol](../00.workspace/03.process/0005-documentation-protocol.md)
- Form: `sdlc:requirement` in the [Registry](../99.templates/registry.json)
- Claude: [agent](../../.claude/agents/product-manager.md) and
  [Skill](../../.claude/skills/spec-driven-sdlc/SKILL.md)
- Codex: [agent](../../.codex/agents/product-manager.toml)

## Workflow

### Intake

- One Requirement Package per `####-slug.md` file; `README.md`, this file and
  its `CLAUDE.md` import are the only other members.
- Functional and quality Requirement IDs (`REQ-####-FR-####`, `-NFR-`) are
  never reused. Define each once as a `- **REQ-####-XX-####**:` bullet and link
  acceptance to its requirement. Interface needs belong to their FR/NFR through
  the registered `interface_refs` payload. Existing IF spellings remain explicit
  legacy references until the coordinated final display conversion; issue no new
  independent IF requirement and preserve its valid meaning.

### Execution

- State what and how it is verified, not how it is built; unimplemented structural
  design goes to `docs/03.specs/####-*/design.md` (`WS-ADR-0002`), implemented structure
  to `docs/00.workspace/02.architecture/`, and execution to the owning Spec Task.
- Raise `version` and `updated` with every edit. Verification Links owners are
  derived from the Architecture Description; update them when it changes.

## Boundaries

### Authority

The Hard Stops and Handoffs of [Product
Manager](../../.agents/roles/product-manager.md#hard-stops) state when work in
this folder stops and where it escalates; [Approval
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
