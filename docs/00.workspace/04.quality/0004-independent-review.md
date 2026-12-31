---
title: "Independent Review"
version: "2.0.0"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2026-12-31"
artifact_id: "WS-QUA-0004"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-quality-standard"
created: "2026-12-01"
---
# Independent Review

## Purpose

State the review a Task's risk requires, who may supply it, what it must cover
and what it never grants, so that review stays proportional and is never
repeated for the same semantic obligation.

## Scope

Applies to the review of every current Task and of the findings, verdicts and
evidence a reviewer returns for Spec, pull-request, release or handoff
decisions.

### Exclusions

It does not decide what evidence a risk or change type needs or how checks
compose, which [Quality Standards](0006-quality-standards.md) owns; when each check
runs, which [Validation Lifecycle](0007-validation-lifecycle.md) owns; or the human
authorization points, which [SDLC Gates](../03.process/0011-sdlc-gates.md) owns.

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Actionable review findings | Review quality | Change Review procedure | Recorded findings and disposition (Review quality) |
| R2 | Every current Task's Review risk | Review quality | completion check: `low` needs a review PASS, `medium` affirmative separate-reviewer evidence, `high` independent review evidence; explicit native boundary contradictions fail closed | Review row (Review quality) |
| R3 | The review's scope | Review quality | Change Review procedure | Review verdict (Review quality) |
| R4 | A one-person project's `high` review | Review quality | manual review | One recorded review (Review quality) |
| R5 | After the required review is recorded | Review quality | none | none |
| R6 | Recording review and adding review layers | Review quality | manual review | Findings and disposition in the Task (Review quality) |
| R7 | Retaining review evidence | Review quality | manual review | Owning Task's verification and review sections (Review quality) |
| R8 | Missing evidence and scope decisions in review | Review quality | manual review | Applicability reason (Review quality) |
| R9 | Review verdicts and protected actions | Review quality | none | Hosted evidence for hosted enforcement (Review quality) |
| R10 | A finding recorded in a review row | Review quality | manual review | The key in the review row that reports the finding (Review quality) |

The text is canonical; `Where` names the item or section that states each rule.

#### Review quality

An actionable finding states severity, affected file and location, impact, and
a concrete remediation or blocking question. Reviewers must distinguish
observed defects from unexecuted hypotheses, reconcile duplicate findings, and
return one evidence-backed disposition.

The reviewer names the kind of each blocking or advisory finding with a stable key,
`[finding: weak-test]` for example, and the Task owner copies it into the review row that
first reports the finding; the row that closes it repeats no key.
The [Change Review](../../../.agents/skills/change-review/SKILL.md) Skill holds the
keys in use. A key that two or more review rows name in Tasks updated within 30 days becomes a
candidate of the session analysis. The user decides whether a rule, a Skill reference
or a check follows from it, and earlier rows without a key stay as they are.

Review follows risk. Every current Task records one `Review risk` row, `low`,
`medium` or `high`, in the same Ownership table as its `Change kind`; a Task
without the row is `high`. Classify the whole Task by its most sensitive
surface, and never lower the class to save time:

| Review risk | Applies when the Task changes | Review required beside the applicable automated checks |
| --- | --- | --- |
| `low` | Authored meaning or a deterministic representation only, touching no surface named for `medium` or `high` | The writer's own check of the diff against its criteria, recorded as a review row |
| `medium` | Executable behavior, a validator or a check, or the meaning of a rule in Stage 00, without touching a `high` surface | One review by a reviewer other than the writer, matched to the affected surface |
| `high` | Permissions, secrets or credentials, data loss or destruction, CI trust or the delivery guard, the public or distribution boundary, a new Git lineage, or a review, acceptance or completion procedure | An independent read-only review, separate from writing in context and authority |

The review covers meaning that checks do not decide, including scope and
acceptance alignment, authority conflicts, reference meaning, claim support and
residual risk; a green check alone never supplies it. Independent assignment
follows [Role Activation](../../../.agents/governance/role-activation.md); the existing
[Change Review](../../../.agents/skills/change-review/SKILL.md) procedure supplies the verdict.
The completion check enforces that the declared class has its review row:
`low` needs a review PASS, `medium` a PASS affirmatively naming a non-author, non-writer, non-implementer, separate reviewer or independent review, and `high` independent review evidence.
Whether the declared class is right is not machine-enforced; a Task declared
below its surface is a blocking finding of the review.

A recorded review row is not an authenticated permission attestation. For an
actual native observation, the existing Tool and Config cell may carry the
logical markers `read_only_status`, `source_write` and `execution_surface`,
using `key=value` or `key: value` values separated by semicolons. If any marker
is supplied, all three must occur exactly once: `read_only_status=enforced`,
`source_write=denied` and a concrete non-null surface are necessary for the row
to establish a successful native boundary. Failed, unobserved, unsupported,
missing, duplicate or contradictory markers do not count as successful review
proof even when Result says PASS. Existing unannotated historical review rows
keep their minimal presence reading; they acquire no native enforcement claim.
The checker cannot authenticate a writer's assertion or infer OS protection from
these strings. The required actual permission and reviewed-input evidence must
still be obtained and examined at the owning Task's execution boundary.

Independence requires a separate judgment context as well as appropriate actual
authority. A role name, a second provider, a worktree or repeated passing tests
alone supplies neither. Use one suitable review route for each logical change;
observe supported provider capabilities once under their finite existing
account limits, and reuse equivalent evidence. Provider boundary outcomes and
actual source-write denials remain separate from the semantic verdict and human
acceptance. Source/authority changes require only their affected review closure;
adding unchanged results or links alone does not require another model call.

For a one-person project, the independent review a `high` Task needs may instead be the accountable
owner's own review of the current diff, criteria and counterexamples, done
separately from writing. That review path calls no agent or model inference
API, under any name such as advice, summary or test generation, and through no
local address or relay. Static tools, tests, direct diff reading and GitHub
business APIs remain allowed. One person's review is recorded as one review,
never as two independent human approvals, and no automated check, App or
signature stands in for that person's acceptance.

Do not require a person to repeat the same semantic verification after the review its
class requires is recorded. The accountable owner still owns corrections and any fact
promotion, modification or erasure; the reviewer returns findings and edits
nothing under review, including its Task record.

Record the actual review findings and disposition in that Task. Do not
add a parallel mandatory QA, readiness or review layer that repeats the same
semantic obligation; a distinct required concern must name its current owner,
affected inputs and additional assurance.

Retain the reviewed subject and paths, writer and separate reviewer identity,
applicable authority and acceptance criteria, actual check results, semantic
findings, verdict, limitations and residual risk in the owning Task's existing
verification and review sections. Bind evidence to the reviewed inputs: a
revision alone is insufficient when uncommitted changes exist. A source,
authority or relevant input change invalidates the affected evidence and
requires the affected checks and semantic review again. An unchanged result
need not be repeated merely at another phase or handoff.

Missing, failed, unavailable or inconclusive required evidence and unresolved
blocking findings leave the affected review incomplete. A not-applicable check
needs its applicability reason and is never reported as a pass. Review does
not settle an unspecified requirement or grant a new scope decision; return
that decision to its authorized owner.

Semantic verification and protected-action authorization are distinct. A
review verdict, including `approve`, grants no human approval for Requirements,
Spec authorization, Git merge, deployment or any other action reserved by
[Approval Boundaries](0001-approval-boundaries.md). Existing user authorization
remains valid for its actual scope; this review process creates no additional
approval request. Hosted enforcement still requires its own evidence.

## Enforcement

### Mechanisms

The completion check enforces the declared class's review row; the Change
Review procedure supplies the verdict.

#### Evidence

The owning Task records the review findings, disposition and retained evidence
its Review risk requires.

#### Verification

Confirm that the declared class has its review row, that the reviewer matches
the class, and that evidence binds the reviewed inputs.

### Limits

Whether a Task's declared Review risk class is right is not machine-enforced;
the review treats a class declared below its surface as a blocking finding. A
recorded review row is not an authenticated permission attestation. Rules with
`none` in the Enforcement column are conduct rules that no tool enforces.

## Ownership

### Owner

The Governance Architect writes this policy. Amending it is a Stage 00 policy change
under [Approval Boundaries](0001-approval-boundaries.md).

#### Related Documents

- [Quality Standards](0006-quality-standards.md)
- [Validation Lifecycle](0007-validation-lifecycle.md)
- [Postflight](0005-postflight.md)
- [Approval Boundaries](0001-approval-boundaries.md)
- [SDLC Gates](../03.process/0011-sdlc-gates.md)
- [Role Activation](../../../.agents/governance/role-activation.md)
- [Change Review](../../../.agents/skills/change-review/SKILL.md)
