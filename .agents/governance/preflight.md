---
title: "Preflight"
version: "5.1.0"
type: "governance/control"
status: "active"
owner: "Governance Architect"
updated: "2026-12-22"
scope: {"subject": "Project-Template agent execution", "layer": "agent"}
---
# Preflight

## Purpose

Prevent execution before authority, ownership, scope, evidence, environment, and rollback are decision-complete.

## Scope

Applies to the procedure that confirms current authority, inputs, dependencies
and recoverability before a Spec Task starts or resumes or its ownership scope
changes.

### Exclusions

Read-only discovery is covered under Exceptions, and the decision on a protected action
follows [Approval
Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md).

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Before mutation | Requirements, item 1 | manual review | The active Spec and Task record inputs before execution begins (Evidence). |
| R2 | Before mutation | Requirements, item 2 | manual review | The active Spec and Task record role and owned paths before execution begins (Evidence). |
| R3 | Before mutation | Requirements, item 3 | manual review | The active Spec and Task record inputs and approvals before execution begins (Evidence). |
| R4 | Before mutation | Requirements, item 4 | manual review | The active Spec and Task record owned paths before execution begins (Evidence). |
| R5 | Before mutation | Requirements, item 5 | manual review | The active Spec and Task record the verification plan before execution begins (Evidence). |
| R6 | Before mutation | Requirements, item 6 | manual review | The active Spec and Task record the verification plan before execution begins (Evidence). |
| R7 | Before mutation | Requirements, item 7 | manual review | The active Spec and Task record approvals before execution begins (Evidence). |
| R8 | Before mutation of a material change | Requirements, item 8 | manual review | The active Spec and Task record rollback before execution begins (Evidence). |
| R9 | Missing authority, ambiguous ownership or corrective scope, inaccessible required evidence, or an unapproved protected action | Mechanisms | manual review | The blocker recorded in the owning Spec Task (Mechanisms). |
| R10 | A refusal or budget limit | Mechanisms | none | none |
| R11 | Before execution begins | Evidence | manual review | The active Spec and Task (Evidence). |
| R12 | Preflight verification | Verification | Scope Gate, Authorization Gate, or Integration Gate | none |
| R13 | Read-only discovery that does not mutate external state or protected local data | Exceptions | none | none |

The text is canonical; `Where` names the item or section that states each rule.

Before mutation, verify:

- the owning artifact and exact Spec Package;
- active role, allowed paths, prohibited paths, and required handoffs;
- applicable requirements, architecture dispositions, acceptance criteria, approvals, and non-goals;
- current worktree state and concurrent ownership;
- required environment, tools, credentials boundary, and focused validation commands;
- the required checks' technical timeout/cancellation, retry, concurrency and any billed budget under
  [Budget and Context](./budget-and-context.md), with authorized execution
  permissions before starting; a required check is not silently waived when
  its environment or actual resource allowance is unavailable; work deadlines
  and session time/reserve approvals are not prerequisites;
- external, protected, paid, or destructive approval boundaries;
- rollback or recovery route for material changes.

### Exceptions

Read-only discovery may proceed without implementation approval when it does not mutate external state or protected local data. Its findings do not authorize implementation.

## Enforcement

### Mechanisms

Missing authority, ambiguous ownership or corrective scope, inaccessible
required evidence, or an unapproved protected action stops the affected action.
An explicitly authorized policy repair may resolve the conflict it was assigned;
follow [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md) for the decision. Record
the blocker in the owning Spec Task and continue independent approved work.
Do not rephrase commands or use wrappers to evade a refusal or budget limit.

#### Evidence

The active Spec and Task record inputs, role, owned paths, approvals,
verification plan, risks, and rollback before execution begins.

#### Verification

Confirm every checked item resolves to a current path and that the selected
role and applicable Scope Gate, Authorization Gate, or Integration Gate match
the planned mutation.

## Ownership

### Owner

The Governance Architect writes this policy. The active Spec and Task record the
preflight evidence before execution begins, as Enforcement states. Amending it is a
Stage 00 policy change under [Approval
Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md).

#### Related Documents

- [Role activation](./role-activation.md)
- [Approval boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- [SDLC Gates](../../docs/00.workspace/03.process/0011-sdlc-gates.md)
- [Postflight](../../docs/00.workspace/04.quality/0005-postflight.md)
