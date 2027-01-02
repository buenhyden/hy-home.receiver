---
title: "Budget and Context Control"
version: "6.0.2"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2027-01-03"
scope: {"subject": "hy-home.receiver agent execution", "layer": "agent"}
---
# Budget and Context Control

## Purpose

Separate the consumption limits this repository actually enforces from the ones
it can only advise, so that no document claims a control that nothing applies.

## Scope

Applies to agent work in this repository: model and tool invocation, workflow
execution, retries, concurrency, context assembly, and the size of the
instruction surface an agent loads. It governs where a limit is enforced and how
an unenforced limit is recorded.

### Exclusions

It does not set prices, entitlements, or account configuration, and it does not
govern the rule sets inside a provider's own product.

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Reporting consumption | 1. These quantities are named separately | manual review | none |
| R2 | Recording a limit | 2. Distinguish configuration from observed enforcement | the mechanisms in the section 2 table | Run receipt or hosted observation where the table requires it |
| R3 | Safety refusal and required checks | 2. Distinguish configuration from observed enforcement | Approval Boundaries; Provider Support; Preflight | none |
| R4 | Subscription usage, API cost, output tokens, context-window occupancy, and total task resource consumption | 3. A limit without a repository mechanism is advisory | manual review | The advisory record |
| R5 | Work run through the bounded self-heal helper | 3. A limit without a repository mechanism is advisory | `scripts/hooks/stop-self-heal.mjs` and its local tests | The owner of the timeout recorded |
| R6 | A correction loop | 3. A limit without a repository mechanism is advisory | `scripts/hooks/stop-self-heal.mjs` | none |
| R7 | Reaching a loop limit | 3. A limit without a repository mechanism is advisory | manual review | The owning Spec Task record |
| R8 | A billed model or API call | 4. No billed call without an approved budget | manual review | The approval; the not-run record |
| R9 | Retrying | 5. Retry is bounded and never evasive | manual review | none |
| R10 | A limit, quota or denial | 5. Retry is bounded and never evasive | manual review | The preserved partial results and failure record |
| R11 | Assembling context | 6. Context is selected, not accumulated | manual review | none |
| R12 | An actual resource limit, cancellation or demonstrated lack of progress | 7. Exhaustion and cancellation stop the affected attempt | manual review | The owning Spec Task record |
| R13 | Verifying this policy | Verification | manual review | The command result and the Task's budget outcome |
| R14 | Deferring a named limit | Exceptions | manual review | The exception record |
| R15 | A Task forecast | 8. Forecasts | manual review | The Task's Forecast and Forecast Outcome tables (section 8). |
| R16 | Sizing a Task | 6. Context is selected, not accumulated | manual review | The Plan's Reading and Handoff table |

The text is canonical; `Where` names the item or section that states each rule.

#### 1. These quantities are named separately

They are different measures and are never reported as one number:

- **Subscription usage** is the provider's own quota against an account.
- **API cost** is billed spend against a key.
- **Output tokens** are a per-response limit.
- **Context window** is a per-request input limit.
- **Instruction surface** is the byte size of the routers, policies, and role
  files an agent loads before work begins.
- **Requests and retries** count attempts, including failures; a retry ceiling
  does not cap the duration of one attempt.
- **Concurrency** counts simultaneous work, independently of request totals.
- **Elapsed time** measures an attempt, job or Task only in its named scope.
- **Task resource limits** record request/retry, concurrency, token and
  spend ceilings where applicable, each in its own unit. No work deadline,
  session time budget or final-verification reserve is required.

#### 2. Distinguish configuration from observed enforcement

Record a limit's scope, enforcing owner, configured value and evidence status.
A static check of a declaration is not an observation that a hosted workflow or
native runtime applied it. The existing mechanisms are:

| Limit | Mechanism and available evidence | Boundary |
| --- | --- | --- |
| Workflow job wall-clock | `timeout-minutes` on each workflow job | Static declaration; hosted job enforcement requires a run receipt. |
| Concurrent workflow runs | top-level `concurrency` with cancellation on qualifying triggers | Static workflow/ref declaration; a hosted observation establishes cancellation. |
| Provider hook wall-clock | hook `timeout` in `.claude/settings.json` | Configured per invocation; direct caller-deadline tests do not prove native timeout enforcement. |
| Correction-loop stopping conditions | `scripts/hooks/stop-self-heal.mjs` and its local tests | Bounded at 2 retries and 2-strike identical failure fingerprint escalation; blocks anti-tampering reward hacking. |

Adding a control requires an existing mechanism and scoped evidence. Name a
configured but unobserved control as such instead of promoting it to enforced.

Safety refusal is not a consumption limit. Protected-action authorization
belongs to [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md); native deny and
sandbox declarations and observed enforcement belong to
[Provider Support](./provider-support.md). More time or spend cannot lift a
safety refusal. [Preflight](./preflight.md) resolves the environment, permission,
and actual resource constraints for required checks before execution; command variants and wrappers
must not evade either boundary.

#### 3. A limit without a repository mechanism is advisory

Subscription usage, API cost, output tokens, context-window occupancy, and
total task resource consumption have no enforcement point in this repository. They are
recorded as advisory, and the advisory record names the provider account or
runtime that could enforce them. Writing an advisory limit as enforced is a
defect in the document, not a control.

The correction helper counts observations without a default correction cap,
compares failure identities and change sets, honours cancellation, and refuses
to clear a stopped observation without recording the reset. An explicit
caller-requested cap names an actual resource purpose. These checks cover only work run through
`scripts/hooks/stop-self-heal.mjs` and `scripts/hooks/post-tool-use.mjs`; the same conditions remain advisory for
unobserved iterations. It does not interrupt a long-running check at a deadline.
Use the approved caller or workflow timeout when one exists and record who owns
it; do not claim a new timeout mechanism from an iteration-count test.

Each observed check has a run identity, generation, owning Task and candidate
binding. The helper claims execution under a short cooperative state lock,
runs the check outside that lock, and compares the claim with current state
before publishing a result. Cancellation or reset invalidates the old
generation; a late success or failure cannot overwrite it. The same claim
boundary admits only one execution or handoff owner for that generation.
Atomic state replacement preserves the previous complete observation on a
failed write. This controls callers of the helper, not independent provider
loops or hostile same-UID edits. A cancelled running command may still finish;
its late output grants no new completion or execution authority.

The distinction is not decorative. The helper bounds the iterations it executes
and nothing else: it does not observe a provider's own agent loop, a session
started outside it, or an agent that corrects a failure without calling it. For
those the accountable party is still the agent running the loop, an unmet limit
is still a reporting defect in the owning Spec Task rather than a control
failure, and describing them as enforced is the document defect this rule names.

A loop must not be made to pass by weakening what it observes. The helper ends a
loop when its check command changes, and when a path the caller declared as that
check's definition changes during the loop; either way the change belongs to a
separate contract-change Task rather than to the loop's budget.

Reaching a loop limit produces a recorded outcome in the owning Spec Task that
names the last failure and the next action. A runtime state record under
`.workspace-sessions/**` may project that outcome for a runtime's convenience, but the
Task is the record; the projection is not authority and is not evidence that the
outcome was recorded.

#### 4. No billed call without an approved budget

A billed model or API call requires an approval that names the purpose, the
ceiling, and the stopping condition, under
[Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md). Absent that approval, complete
the local and unbilled work and record the billed step as not run, with its
owner and resume condition. Comparative evaluation that makes billed calls
needs this approval; local fixture evaluation does not establish provider usage
or spend. Record actual cost only when measured, otherwise mark it unknown.

#### 5. Retry is bounded and never evasive

Record externally enforced or explicitly authorized resource limits when
applicable, including concurrency, API retry quotas or spend ceilings. No
maximum work-attempt allowance is a prerequisite for authorized local work. Technical process or network timeouts need a named
resource/safety purpose; they must not become a work deadline or reserve gate. Classify a failure before retrying. For an
approved API integration that exists, honor applicable retry guidance and
`Retry-After`, use bounded backoff with jitter, and stop at the first approved
attempt, token or cost limit. A configured technical timeout ends its invocation
without cancelling the independently authorized work. This policy introduces no API client or retry
executor. Missing tools, invalid input and unavailable authorization require a
correction or decision, not a blind repeated invocation.

A limit, quota or denial cannot be evaded by switching accounts, keys or
projects, disabling checks, or silently choosing a costlier model. A permitted
model substitution must already satisfy the model policy's approved profile.
Preserve partial results, last failure, attempts used and the next owner/action
when a retry is not allowed or the budget is exhausted.

#### 6. Context is selected, not accumulated

Load the smallest set of files the current task needs, add more only when a
specific question requires it, and summarize with a link to the source rather
than by copying a body. A summary without its source is not admissible as
evidence, and copying normative text into context does not promote it.

A Task is sized for one context before it starts. What it has to read first, the
files its Plan names under Read First, stays within 200 KB in all, counted once per
file. That is roughly 60,000 tokens and leaves room for the work, its output and its
checks. The number is an adjustable default, not a measured limit of a model: a
project with a smaller context lowers it, and a Task over it is divided, or the Plan
says under Over Limit why it cannot be. A large source that is only searched, or read
through its index, is not named there. [SDLC](../../docs/00.workspace/03.process/0010-sdlc.md)
item 5 states what else makes a Task atomic.

#### 7. Exhaustion and cancellation stop the affected attempt

Reaching an actual resource limit, cancellation or demonstrated lack of progress ends the affected attempt and records the state in the owning
Spec Task, whether enforcement was automatic or the operator stopped it. Return
the partial result, last failure, checks not run with owner/resume condition,
any actual remaining quota and authorization needed for the affected external
step. Output brevity cannot hide those facts; a local correction count does not
require renewed approval for already authorized work.
A stop never escalates into wider permission, a disabled check or an unapproved
retry at a higher tier.

#### 8. Forecasts

A Task may forecast its completion time under Inputs and Authority, in a
`#### Forecast` table with the columns Revision, Scope, Task Type, Time Basis,
Unit, Start, End, P30, P50, P80, Reference Class, Sample Size, Confidence,
Assumptions, Input and Forecasted At. It records each result under Work
Performed in a `#### Forecast Outcome` table with the columns Revision,
Started At, Finished At, Outcome, Actual, User Wait, Runner Wait and Tokens
and Cost; an unknown wait, token count or cost is `unknown`.

P30, P50 and P80 are quantiles of the stated time: the time by which the work
is forecast to be done with probability 0.3, 0.5 and 0.8. They are not 30, 50
and 80 percent progress. P30 to P80 is not a central 80% interval. The forecast is committed no later than the start the
row defines, and a changed scope adds a revision instead of editing a
committed row. A completed outcome records its actual seconds; a cancelled,
failed or incomplete one records `none` and counts apart, never as zero or a
typical value. Active time excludes the waits elapsed time includes.

A forecast is `uncalibrated` until at least its stated sample size of
earlier completed outcomes of the same task type, time basis and unit exist;
even then it is `empirically-evaluated`, never calibrated or guaranteed. It is
an uncertainty reference for planning: it is not an approval, a deadline or a
timeout, and work that runs past it keeps every required check. Parallel work
is forecast as a whole, with its dependencies, resource limits and
integration (the critical path of its dependency graph), because the sum of
per-task P80 values is not the P80 of the whole. Only outcomes completed
before a forecast count as its comparable samples. A forecast error is never
a commit or merge gate; under- and over-estimation per comparison class feeds
later observability analysis instead.
A report that scores past forecasts gives coverage and pinball
loss with N per task type, time basis and unit, its source (the Task files
read, the records and the observation period) and each group's period. It
also states its method (recorded quantiles scored against completed
actuals; no fitted model, no restored calibration state and no multiplier
by worker count), the quantile meaning, and per group `cold_start` (no
completed sample), a sample class (`none`, `small` below its stated minimum,
whose coverage is shown as counts (k/n) rather than a probability, or
`sufficient`; the minimum of 10 is an adjustable judgment value, not a
fixed rule), the coverage counts and the known and unknown waits. It
sets the serial sum of per-unit P30, P50 and P80 apart from
the critical path of the dependency graph; neither is a quantile of the
whole, and integration, review and waits are extra.

The samples are only the Tasks of the current tree. A forecast needs no Git
history beyond the commit of its own row and no removed Spec or trial record.
In a new namespace, after a renumbering or a derived-project
initialization, work starts from new samples: its forecasts stay
`uncalibrated` with the actual n of that report, and a small n is shown
as small, never filled from the former namespace.

Run events are observations of queue, setup and execution time written by the
changed-check route, the parallel `run` and `check --unit` when capture is
installed. They are kept apart from forecast outcomes and are never used as
another forecast's actual. Event version 2 adds the generation, the bound
Task, the branch, the staged-tree scope, the provider surface the agent
observably states, a session digest and the wait, install and cache times;
a version 1 line is still read with its missing fields unmeasured, while a
line of another generation, an untagged line older than the current
generation and a line of an unknown version are refused and counted as
refused. The log keeps only safe identifiers for 90 days. After a
reset a new generation starts at zero samples: its forecast groups show
`cold_start` and its run-event summary counts no event. Its forecasts stay
`uncalibrated` until its own completed outcomes reach a forecast's stated
sample size, as above, and are then `empirically-evaluated` from those
outcomes alone, never from a former generation. A forecast quantile stays a probability, not a
deadline (above); the technical timeouts, retry bounds, queue, capacity and
loop limits that already exist remain in force and are not replaced by a
forecast.

### Exceptions

A named limit may be deferred only through the exception route in
[Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md), with an owner, compensating
control, expiry, and return condition. There is no exception to the billed-call
approval requirement or to the prohibition on evading a limit.

## Enforcement

### Mechanisms

#### Verification

Confirm every mechanism exists and each claim distinguishes configuration,
local observation and hosted/native enforcement. Check that an iteration guard
is not described as a wall-clock bound, advisory limits are not called enforced,
unapproved billed steps are not run, and the Task records the budget outcome. Confirm that each
workflow job declares its limit. Final-input evidence and any broader profile selection follow
[Quality Standards](../../docs/00.workspace/04.quality/0006-quality-standards.md) and [Postflight](../../docs/00.workspace/04.quality/0005-postflight.md).
Confirm that no Task forecast is malformed or inverted, that no committed forecast or
outcome row changed since the last commit, and, when a row is first
recorded, that its forecast is not committed after its start or labelled without
enough earlier samples (R15).
For each open Task, add up the files of the Plan's Read First; a sum over the limit
states its reason (R16).

### Limits

A static check of a declaration is not an observation that a hosted workflow or
native runtime applied it (section 2). The correction helper controls only its
own callers, not independent provider loops or hostile same-UID edits, and it
does not interrupt a long-running check at a deadline; for loops outside it, an
unmet limit is a reporting defect in the owning Spec Task (section 3). Local
fixture evaluation does not establish provider usage or spend (section 4).
The size of what a Plan names is not what a session loads: routers, tool output and
the work itself come on top, and a reviewer judges whether a named list is complete
(section 6). The forecast timing and label proofs run when a row is first recorded,
at the commit the hook checks, and use Git author dates as recorded: an amend
or fixup that adds a row to an earlier commit keeps that commit's date, and a
forecast squash-merged before its outcome is recorded takes the merge date. A
later squash, rebase or amend is not re-judged. The scorer reads only the Tasks in
the current tree, so samples leave with removed packages and long-term
calibration has not accumulated; a new namespace starts from zero samples and
reports its actual n, and a Sample Size is the author's stated minimum
(section 8).

## Ownership

### Owner

Governance Architect writes this policy. Amending it is a Stage 00 policy change under
[Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md).

#### Related Documents

- [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- [Model Policy](./model-policy.md)
- [Memory and Context](./memory-and-context.md)
- [Harness Governance](./harness-library.md)
- [CI/CD Workflow](../../docs/00.workspace/03.process/0001-ci-cd-workflow.md)
