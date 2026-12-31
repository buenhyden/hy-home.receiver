---
title: "Request Intake"
version: "2.0.0"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2026-12-31"
artifact_id: "WS-PRC-0009"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-process-policy"
created: "2026-12-12"
---
# Request Intake

## Purpose

Define how an agent receives a user request, shows its understanding before
the first write, and spends one bounded budget of questions per Task.

## Scope

Applies to every agent on Codex, Claude and Antigravity working in this
workspace, in every session, child agent, resume and worktree of a Task.

### Exclusions

Answers to the user that ask nothing are not questions. A request to approve a
protected action, a Spec or a Plan, or to accept finished work, follows Approval
Boundaries. It is no question of this budget: it is asked in plain text at the end
of a reply, names each action and its target, and asks for nothing else. A choice
between options, or anything about what the user wants, is a question and counts.

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | A user request arrives | Requirements | the intake hook records the request; the admission hook refuses a write when no current request is recorded for the session (Mechanisms) | the owning Spec Task |
| R2 | An agent asks the user a question | Requirements | the admission hook reserves each item in the Task ledger before the question is shown (Mechanisms) | the Task ledger |
| R3 | Asking before a Task exists, or from a worktree bound to none | Requirements | the admission hook counts the question against the current request, and refuses it when there is none (Mechanisms) | the question ledger |
| R4 | A question item is recorded | Requirements | the ledger's states and atomic reservation (Mechanisms) | the Task ledger |
| R5 | The budget is spent, or the ledger cannot be read or written | Requirements | the admission hook refuses on every failure (Mechanisms) | the owning Spec Task |
| R6 | A question in plain text, other than a request for approval or acceptance | Exclusions and Requirements | manual review (Limits) | the owning Spec Task |
| R7 | Before the first write of a request | Requirements | manual review | the briefing in the owning Spec Task |
| R8 | Binding a worktree to a Task whose request already asked | Requirements | `bind --task <Task ID> --request <request_ref>` moves the questions; naming the request is manual review (Limits) | the Task ledger |

The text is canonical; `Where` names the item or section that states each rule.

A request is shown back to the user before anything is changed: goal, scope,
what stays and what changes, material assumptions, open questions, selected
checks and the request reference. The intake hook of each provider records
the current request when it arrives; on Antigravity that is the first model
call of a user turn, not every model call.

The briefing also names one class for the request, with its reason:

| Class | When | What follows |
| --- | --- | --- |
| Clear | Purpose, scope and acceptance are evident, and the change is small | No question; the records follow the Proportional Records table of [SDLC](0010-sdlc.md), and the work starts with the failing test, or with the document check for a document |
| Assumable | A reversible default can reasonably be chosen | Record the assumption in the Task and proceed |
| Materially ambiguous | The purpose, the scope, a destructive boundary or an authority is unclear | Settle it with a structured question first; independent work continues |

The class is the agent's judgment and grants nothing: whether an action needs
approval stays with [Approval Boundaries](../04.quality/0001-approval-boundaries.md).

Questions are a shared budget per Task, not per session. The value lives in
`.agents/config/interaction-policy.json`; this control owns its meaning. A
worktree is bound to its Task with
`python3 scripts/harness/workspace-admission.py bind --task <Task ID>`, and
every session there counts against the same ledger, whichever provider it runs. Bind
before asking. Parent and child agents, a resume, and a handoff to another worktree
bound to the same Task share the one budget.

A question that comes before its Task, from a worktree bound to none, counts
against the user request it belongs to, within the same limit. When the Task exists,
bind its worktree with one `--request <request_ref>` for each request that already
asked: the questions move to the Task and count there. A request that belongs to a
Task uses that Task's budget from every unbound worktree; a worktree bound to another
Task uses its own Task's. The current request is the one of the user's latest message
in the session, whichever worktree recorded it. Without one an unbound worktree
cannot ask.

Each question item has an identity from its text, so the same question
asked again is not counted twice. An item is reserved before it is shown;
a crash or lost answer never gives the slot back; only evidence that the
question never reached the user does. When the budget is spent or the ledger
fails, the question is refused, the dependent work waits and the
independent work continues.

The budget value is `max_questions_per_task` in that file, and every question item
counts, several in one call included. A refused question is not asked another way: a
question in plain text counts the same and is a recorded violation, because no
provider lets a hook intercept plain text.

### Exceptions

The budget value is changed only by amending the interaction policy under this control.

## Enforcement

### Mechanisms

`scripts/harness/native-request-brief.py` records the current request and
injects the briefing route on Codex, Claude and Antigravity. Claude also
delivers agent reports, background-task notices and messages of other sessions
as prompts; one that holds nothing else is not a user request, so the recorded
request stays.
`scripts/harness/workspace-admission.py`, run at `PreToolUse`, reserves
question items in the ledger of the Task, or of the request before a Task exists
(`scripts/lib/question_ledger.py`), and refuses a question beyond the budget, one
with neither a Task nor a current request, or when the ledger fails, and refuses a write when no current request is recorded; at
`PostToolUse` it marks the items answered.

#### Evidence

The Task ledger keeps each item's identity and state; the owning Spec Task
records the briefing, the questions asked and any violation.

#### Verification

Check that a briefing preceded the first write, that the Task ledger shows no
more items than the budget unless a `bind` moved items there, and that every
refusal left the dependent work held.

### Limits

In an unbound worktree each user request that belongs to no Task has its own budget,
also while a Task elsewhere has spent its own, because no hook can tell that the
request belongs to that work. Moving such questions can take a Task past its budget;
it then asks no more. Binding the worktree first, and naming every earlier request at
`bind`, is agent conduct. A hook sees tool calls, not plain text, so a question written as plain text
cannot be refused before it is shown. Antigravity lets a hook that crashes,
prints invalid output or times out pass, so the admission hook prints a
decision on every path and gives up a busy ledger within seconds. Write
admission covers file-writing and shell tools; it checks that a current
request exists, not what a shell command does. A session whose request was
recorded in one worktree is refused writes in another until its intake runs
there. Codex's question tool and its
refusal format were not observed; its hook entry is not registered until they
are.

## Ownership

### Owner

The Governance Architect writes this control. Amending it is a Stage 00 policy change
under [Approval Boundaries](../04.quality/0001-approval-boundaries.md).

#### Related Documents

- [Approval Boundaries](../04.quality/0001-approval-boundaries.md)
- [SDLC](0010-sdlc.md)
- [Agent Bootstrap Governance](../../../.agents/governance/bootstrap.md)
