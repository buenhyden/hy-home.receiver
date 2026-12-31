---
title: "Postflight"
version: "6.5.0"
type: "governance/control"
status: "active"
owner: "Governance Architect"
updated: "2026-12-31"
artifact_id: "WS-QUA-0005"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-quality-standard"
created: "2026-08-11"
---
# Postflight

## Purpose

Prevent a work unit from closing before its implementation, documentation, evidence, links, risks, and handoffs are reconciled.

## Scope

Applies before completion and handoff, when judging the change scope, the
actual verification, the review its Review risk requires, the update of durable owners and the
remaining duties.

### Exclusions

Verification under Enforcement states its boundary: authoring regression and
generated-release, committed-candidate and hosted execution retain their own
obligations.

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Before closure | Requirements, item 1 | integrator final-input assessment (Verification) | Commands, results and final artifact status retained in the owning Spec Task (Evidence). |
| R2 | Before closure | Requirements, item 2 | integrator final-input assessment (Verification) | Commands and results retained in the owning Spec Task (Evidence). |
| R3 | Before closure | Requirements, item 3 | integrator final-input assessment (Verification) | Review disposition retained in the owning Spec Task (Evidence). |
| R4 | Before closure | Requirements, item 4 | integrator final-input assessment (Verification) | Final artifact status retained in the owning Spec Task (Evidence). |
| R5 | Before closure | Requirements, item 5 | integrator final-input assessment (Verification) | Final artifact status retained in the owning Spec Task (Evidence). |
| R6 | Before closure | Requirements, item 6 | integrator final-input assessment (Verification) | The recorded disposition under Quality Standards (Requirements). |
| R7 | Before closure | Requirements, item 7 | integrator final-input assessment (Verification) | Final artifact status retained in the owning Spec Task (Evidence). |
| R8 | Before closure | Requirements, item 8 | integrator final-input assessment (Verification) | Residual risks and rollback state retained in the owning Spec Task (Evidence). |
| R9 | Before closure | Requirements, item 9 | integrator final-input assessment (Verification) | Final artifact status retained in the owning Spec Task (Evidence). |
| R10 | Before closure | Requirements, item 10 | integrator final-input assessment (Verification) | The new owning Task's record (Requirements). |
| R11 | Before closure | Requirements, item 11 | integrator final-input assessment (Verification) | Commands and results retained in the owning Spec Task (Evidence). |
| R12 | Broken links, failed required validation, unexplained scope drift, missing evidence, or unresolved protected-action state | Mechanisms | integrator final-input assessment (Verification) | none |
| R13 | Recording postflight evidence | Evidence | manual review | The owning Spec Task (Evidence). |
| R14 | A read-only reviewer returns evidence | Evidence | writer | The completion record (Evidence). |
| R15 | Recording executed checks | Evidence | manual review | The owning Spec Task (Evidence). |
| R16 | Later local validator invocations | Evidence | local validators | none |
| R17 | Final-input assessment | Verification | integrator | none |
| R18 | Missing or failed required proof | Verification | integrator | none |
| R19 | Closure of a Task delivered by a pull request | Requirements | manual review | The owning Spec Task (Evidence). |

The text is canonical; `Where` names the item or section that states each rule.

Before closure, verify:

- the diff matches the approved scope and role ownership;
- required focused tests, validation, review, and security checks passed or have an explicit blocker;
- routine semantic verification satisfies [Quality Standards](0006-quality-standards.md)
  through applicable automated checks and the review [Independent Review](0004-independent-review.md) requires for its Review risk;
- requirements, decisions, Spec Package records, operations documents, and cross-links reflect the final state;
- durable conclusions and still-valid invariants from superseded, one-off, legacy or duplicate surfaces are present in their current owner, and live consumers use that owner; any separate disposition follows [Document Lifecycle](../03.process/0003-document-lifecycle.md);
- tests and production scanners retired after necessity review have their retained owner or authorized discontinued-requirement disposition recorded under Quality Standards;
- no temporary, generated, secret, deprecated, or compatibility-only file remains tracked, and the Task's own untracked temporary work is disposed of under [Workspace Maintenance](../06.maintenance/0001-workspace-maintenance.md);
- residual risks and rollback are recorded, and any handoff carries the record the [Agent Handoff Contract](../../../.agents/prompts/agent-handoff.md) requires;
- active Spec Package state is updated and no Stage 00 progress shadow exists;
- completed Spec/Task evidence is not rewritten, and removed packages and former Archive bodies remain in Git history; new execution belongs to the new owning Task, with actual applicability and unavailable checks recorded;
- phase evidence follows the Validation Lifecycle allocation, including current-input release validation when generated bytes differ from authoring inputs.

For a Task delivered by a pull request, closure happens in that PR before
integration: these checks apply to its verified head, and the acceptance,
Promotion Receipt and completion are recorded in the same PR, as
[Document Lifecycle](../03.process/0003-document-lifecycle.md) R45 states. A
merge is not closure, and no separate closure PR follows.

## Enforcement

### Mechanisms

Broken links, failed required validation, unexplained scope drift, missing evidence, or unresolved protected-action state blocks completion.

#### Evidence

Retain commands, results, review disposition, residual risks, rollback state,
and final artifact status in the owning Spec Task. Where SDLC needs no Spec Package,
the pull request body is that record, here and in the table above. The writer records the
read-only reviewer's returned evidence under the [Independent Review](0004-independent-review.md) R7 contract;
the reviewer does not edit the completion record or authorize protected actions.
Name the executed command and relevant inputs under
[Quality Standards](0006-quality-standards.md). Retain completed leaf observations
whose relevant final inputs are demonstrably unchanged, and record refreshed
affected checks separately. Include index, history and refs where consumed;
unchanged source bytes alone cannot renew their earlier results. Later local
validator invocations follow [Validation Lifecycle](0007-validation-lifecycle.md)
R15, which owns the no-PASS-cache rule. Local results do not establish hosted execution, required settings,
human approval or release status.

#### Verification

Review the final diff, applicable leaf evidence and the semantic
review its Review risk requires
under [Validation Lifecycle](0007-validation-lifecycle.md) and
[Independent Review](0004-independent-review.md). The integrator
owns that final-input assessment; a final handoff or Task receipt alone does
not require a new aggregate. Retain valid observations, refresh checks affected
by source, toolchain, index, history or ref changes, and select the broader
applicable profile when impact cannot be established. Authoring regression and
generated-release, committed-candidate and hosted execution retain their own
obligations. Missing or failed required proof remains incomplete.

### Limits

Local results do not establish hosted execution, required settings, human
approval or release status (Evidence).

## Ownership

### Owner

The Governance Architect writes this policy. The integrator owns the final-input
assessment, and the writer records the read-only reviewer's returned evidence, as
Enforcement states. Amending it is a Stage 00 policy change under [Approval
Boundaries](0001-approval-boundaries.md).

#### Related Documents

- [Preflight](../../../.agents/governance/preflight.md)
- [Approval Boundaries](0001-approval-boundaries.md)
- [Documentation Protocol](../03.process/0005-documentation-protocol.md)
- [Document Lifecycle](../03.process/0003-document-lifecycle.md)
- [Validation Lifecycle](0007-validation-lifecycle.md)
- [Memory and Context](../../../.agents/governance/memory-and-context.md)
- [Agent Handoff Contract](../../../.agents/prompts/agent-handoff.md)
- [Workspace Maintenance](../06.maintenance/0001-workspace-maintenance.md)
