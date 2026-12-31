# AGENTS.md

> Agent route for Stage 99 Templates and Registry.

## Scope

### Allowed Scope

Stage 99 holds the Registry, its schemas and the copy-ready forms that decide
every governed document's profile, fields, lifecycle and retention. Agents
change document contracts here. The owning role is named under Instruction
Precedence.

#### Non-goals

Work outside this folder routes to its own folder router or the root router.

### Instruction Precedence

- Owner: [Docs Governance](../../.agents/roles/docs-governance.md)
- Rules: [Documentation Protocol](../00.workspace/03.process/0005-documentation-protocol.md),
  [Document Lifecycle](../00.workspace/03.process/0003-document-lifecycle.md)
  and [Approval Boundaries](../00.workspace/04.quality/0001-approval-boundaries.md)
- Claude: [agent](../../.claude/agents/docs-governance.md)
- Codex: [agent](../../.codex/agents/docs-governance.toml)

## Workflow

### Intake

- Forms encode no target path and restate no Registry rule.
- Issued identity high-water only rises.

### Execution

Change the Registry, schema, form, validator and test together as one
reviewed slice; positive cases derive from the Registry.

## Boundaries

### Authority

The Hard Stops and Handoffs of [Docs
Governance](../../.agents/roles/docs-governance.md#hard-stops) state when work
in this folder stops and where it escalates; [Approval
Boundaries](../00.workspace/04.quality/0001-approval-boundaries.md) states when a
protected operation stops for new authorization;
[Postflight](../00.workspace/04.quality/0005-postflight.md) states what blocks
completion.

### Secrets and External Effects

Every change here is a protected Stage 99 contract change and needs
explicit approval. The one line of the Registry that raises a number follows
[Documentation Protocol](../00.workspace/03.process/0005-documentation-protocol.md):
the author of the new document writes it.

## Verification

### Checks

- Run the checks the project's selected stack provides.

### Reporting

Record results, checks not run and acceptance in the owning Spec Task under
[Postflight](../00.workspace/04.quality/0005-postflight.md).

#### Handoff

Hand work off through the owning Spec Task, as the root router requires.
