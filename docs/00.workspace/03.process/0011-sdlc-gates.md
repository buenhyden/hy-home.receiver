---
title: "SDLC Gates"
version: "9.1.1"
type: "governance/control"
status: "active"
owner: "Governance Architect"
updated: "2026-12-30"
artifact_id: "WS-PRC-0011"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-process-policy"
created: "2026-08-11"
---
# SDLC Gates

## Purpose

Define only the transitions that move work along the canonical SDLC spine.

## Scope

Applies to the human approval transitions for Spec scope, execution
authorization and integration.

### Exclusions

Automated checks and agent verdicts own the
evidence that informs that judgment.

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Moving work through the Scope, Authorization or Integration transition | Control | validators report missing or inconsistent evidence | the exit evidence listed in the Control table |
| R2 | Governance maintenance | Control | none | the explicit user approval |
| R3 | Checks, merges and tags | Control | none | none |
| R4 | Distinct lifecycle states | Control | none | none |
| R5 | Wording about gates | Control | manual review | none |
| R6 | Spec and Plan status during execution | Mechanisms | shared package execution view | none |
| R7 | Validators and aggregates | Mechanisms | none | none |
| R8 | Recording transition evidence | Evidence | none | the Spec and owning Task records; the Promotion receipt |
| R9 | Before integration or final handoff | Verification | none | final-input evidence |
| R10 | Deferring a named check | Exceptions | manual review | the exception record |

The text is canonical; `Where` names the item or section that states each rule.

#### Control

| Gate | Transition | Entry criteria | Exit evidence |
| --- | --- | --- | --- |
| Scope | SDLC-REQUIREMENT → SDLC-ARCHITECTURE | current approved requirements and unresolved architectural concerns identified | reviewed Architecture Description and accepted required ADRs |
| Authorization | SDLC-ARCHITECTURE → SDLC-SPEC and SDLC-PLAN, opening SDLC-IMPLEMENTATION | current upstream authority, bounded scope, owner, risk, rollback, verification design, and protected-action approval when required | approved Spec and Plan with executable Tasks |
| Integration | SDLC-VERIFICATION → SDLC-PROMOTION, then SDLC-OPERATIONS or closure | accepted Tasks, the disposition of the review their Review risk requires, and applicable final-input verification evidence | integrated behavior, triggered Operations records, promoted durable authority, and evidence-derived package completion |

Governance maintenance may use the Authorization Gate from explicit user
approval and current Stage 00/99 authority when product requirements and
architecture are not being changed.

The canonical SDLC transition names and related terms are:

- `Scope Gate` / `Authorization Gate` / `Integration Gate`: the three transitions in the table above, named by the [SDLC stages](0010-sdlc.md#sdlc-stages) they connect; the document Stage that records each stage is a separate axis;
- `approval requirement`: a human decision before a protected action;
- `entry criteria` / `exit criteria`: conditions for a work unit;
- `check`: one executable verification;
- `validation profile`: a named collection of checks;
- `workflow job` / `workflow step`: CI units;
- `threshold`: a numeric acceptance boundary;
- `approval`: a human decision authorizing one protected action or lifecycle
  path for a named scope, under [Approval Boundaries](../04.quality/0001-approval-boundaries.md);
- `execution`: Task-owned work state; only the Task records it;
- `verification`: an executed check that produces a result; it never moves a
  state by itself, and a review disposition is recorded beside it;
- `acceptance`: the owning Task's Criterion Decisions row; a merge, check,
  tag or release never supplies it;
- `completion`: Task or package state derived from accepted criteria,
  final-input evidence and the review its Review risk requires, and for a package also from
  Promotion to durable owners;
- `promotion`: moving a durable contract to its current Stage 00, 01, 02 or 05
  owner, recorded once in the integrating Task;
- `closure`: the exit of the last transition in the table above that is not
  into Operations;
- `removal`: an authorized deletion of a completed package from the current
  tree, recoverable from Git history; and
- `supersession`: a later current authority replacing an earlier one, kept as a
  disposition or in Git history.

The entries from `approval` onward, except `closure`, take their meaning from
[Repository Vocabulary](../../../.agents/knowledge/glossary.md), whose rows name the owner of
each operating rule. `closure` is defined by the table above.

These states never stand in for one another. The
[status axes](0003-document-lifecycle.md#2-current-status-execution-and-completion) and the "Is not" column of the
[SDLC stages](0010-sdlc.md#sdlc-stages) state each distinction once, and
[GitHub Repository Governance](0007-github-repository-governance.md#2-ownership-and-metadata)
owns the rule that an Issue or board state never supplies acceptance. What this
policy owns is that no check result, hosted check success, merge or tag, at any
commit, push, pull-request or merge event, completes one of the three
transitions above or supplies its exit evidence.

The common noun `gate`, a code identifier, a historical quotation or a
prohibition alone never blocks a document. Wording that auto-approves the three
canonical transitions is still refused, and the owner and the review its Review risk requires
confirm the actual approval authority and the meaning of the evidence.

### Exceptions

An exception may defer a named check only when
[Approval Boundaries](../04.quality/0001-approval-boundaries.md) allows it and records an owner,
compensating control, expiry, and return condition. It cannot approve missing
requirements, expose a secret, or bypass a protected branch.

## Enforcement

### Mechanisms

The current Spec Package and Registry-selected profiles provide authority
transitions. The shared package execution view supplies Task-owned execution
and completion evidence under Document Lifecycle. New authority-only
Spec/Plan statuses never encode execution progress; completion leaves approved
parents approved. Re-review preserves Task facts and stops active execution
and completion until both parents are approved. Validators report missing or inconsistent
evidence; they do not create lifecycle stages, approvals or document authorities.

Executable composition owns checks and validation profiles. Transition
authority remains limited to the three entries in the Control table. A
validator or aggregate may report transition evidence, but it must not create
another lifecycle transition from an executable check, profile, workflow job,
or threshold. Invocation contexts, changed-profile selection and full-profile
fallback follow [Validation Lifecycle](../04.quality/0007-validation-lifecycle.md). A package execution
query does not supply a reusable PASS verdict for another validation invocation.

#### Evidence

Record the upstream authority and intended acceptance in the Spec. Record the
actual approving instruction when required, accountable owner, verification
result, review disposition, residual risk and next owner in the owning Task.
The Promotion receipt identifies each durable contract's current
owner. Tables, hashes and passing checks establish no human consent.

#### Verification

Resolve documents through the Stage 99 Registry and verify applicable current
links and status transitions. Before integration or final handoff, apply
[Quality Standards](../04.quality/0006-quality-standards.md) and [Postflight](../04.quality/0005-postflight.md)
to final-input evidence and [Independent Review](../04.quality/0004-independent-review.md) to the review its Review risk requires; refresh affected checks and
select broader verification when impact cannot be established.

### Limits

Validators report missing or inconsistent evidence; they do not create
lifecycle stages, approvals or document authorities, and a package execution
query does not supply a reusable PASS verdict for another validation invocation
(Mechanisms). Tables, hashes and passing checks establish no human consent
(Evidence).

## Ownership

### Owner

The Governance Architect writes this policy. The owner and the review its Review risk
requires confirm the actual approval authority and the meaning of the evidence, as the
Requirements state. Amending it is a Stage 00 policy change under [Approval
Boundaries](../04.quality/0001-approval-boundaries.md).

### Review Triggers

A change to this policy is governance maintenance, which may use the Authorization Gate
as the Requirements state.

#### Related Documents

- [SDLC](0010-sdlc.md)
- [Approval Boundaries](../04.quality/0001-approval-boundaries.md)
- Spec Packages (`docs/03.specs/README.md`)
- Document Registry (`docs/99.templates/registry.json`)
