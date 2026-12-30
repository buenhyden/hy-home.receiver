---
title: "Agent Handoff Contract"
version: "7.5.2"
type: "governance/prompt"
status: "active"
owner: "Governance Architect"
updated: "2026-12-23"
scope: {"subject": "Project-Template agent execution", "layer": "agent"}
---
# Agent Handoff Contract

## Purpose

Let a receiver resume one bounded assignment from current Task evidence and
public working state. A handoff transfers context, never human authorization
or another provider's private session state.

## Scope

Applies across runtimes, sessions and worktree owners. The receiving action
remains subject to its canonical role and current approval. A packet bound to
another repository or worktree is re-derived there after reconciliation; it is
not accepted by ignoring an identity mismatch.

A handoff at closure records the handoff and its next owner in the owning
Task, and the sender confirms that every handoff target exists.
[Postflight](../../docs/00.workspace/04.quality/0005-postflight.md) blocks
completion while that record is missing.

## Inputs

This record is required when work leaves the session or the worktree: a transfer to
another runtime or session, or a resume from a packet. Work that stays in its
session and worktree needs only the [request intake](./request-intake.md) message and the Task's own
record of goal, scope, paths and checks. A child of the same session that starts
without this conversation gets the [Fresh-Context Child Brief](#fresh-context-child-brief)
instead.

When it is required, the Task's Scope > Inputs and Authority section owns one fenced JSON object with a
`handoff_assignment` member. The external assignment file supplied to the
checker contains that member's value and must equal the current Task record.
The Task retains its existing Baseline Git revision evidence row; do not add a
second baseline ledger. Registry owns Task document shape.

| Assignment field | Required meaning |
| --- | --- |
| `goal`, `non_goals`, `success_criteria` | One concrete outcome, explicit exclusions and an observable completion condition. |
| `role`, `writer` | Canonical responsibility and the one named writer for this assignment. |
| `read_paths`, `write_paths`, `changed_paths` | Explicit repository-relative files; writes stay inside approval and changed files stay inside the write list. An empty write list is read-only. |
| `approval` | Current receipt with `reference`, ISO `date`, `action` and exact `scope`. A Task with execution items also requires the authorized in-progress `item_id`. The receipt does not authenticate the human instruction. |
| `verification` | Each observed `command`, integer `exit_code` and `revision` selector `BASE` or `HEAD`. A `HEAD` entry also requires `attested_current: true` from the sender. |
| `redaction` | `attested: true` and a named `attestor`, after checking the selected content is secret-free. Unknown classification blocks persistence. |
| `budget` | Omit it. An old record may hold `remaining_iterations` and `retry_limit`; neither gates currently authorized execution. |
| `blockers`, `not_run` | Explicit lists, including empty ones. Each not-run check names `check`, `owner` and `resume_condition`. |
| `partial_result`, `next_action` | Work to preserve and the next authorized step, including what must not be replayed. |
| `local_assignments` | Supplied writer/path assignments used to detect a local overlapping writer; this is not a global lock. |
| `selected_facts` | Explicit list of admitted common-knowledge files, or an empty list making no fact claim. Their review and freshness follow Memory and Context. |

The checker derives repository/common-Git identity, worktree, branch, owning
Spec/Task IDs, baseline/current commits and hashes of the Task, its Spec and
Plan, the Registry, selected read paths, changed paths and selected facts.
The baseline must remain an ancestor of current HEAD. The packet binds each
verification selector to its actual baseline or HEAD hash.
`BASE` describes historical baseline evidence; `HEAD` is reserved for evidence
actually observed on the current state. Sender attestation is required because
resolving a selector cannot prove that a historical command ran on those bytes.
Do not change an old result to `HEAD` to make an otherwise stale packet pass.

## Output Contract

### Explicit Task Binding

For work that Inputs says needs a handoff record, use
`scripts/harness/validate-handoff.py` from the current worktree.
After read-only discovery, use one brief for the confirmed request, Task, paths and
checks. Keep source facts and assumptions distinct. Ask only about an unresolved
choice that affects execution. An independent scope can continue on its own
brief while the affected scope waits.

Provide a repository-confined private JSON request record with exactly
`request_ref`, `request_revision`, `request_digest` and `state`. The digest is
the lowercase SHA-256 of the current request supplied through the authorized
channel. The state is `active` or `withdrawn`. Keep the raw request out of the
file. When the prompt hook returned a current-request path, pass that file as
`--request`; write one by hand only when it did not. Briefs and packets live in
the private `.workspace-memory/runtime/dispatch/`. The receiving caller obtains
current identity and withdrawal state independently from the sender's
description and from memory.



Keep the private record ignored.


Use the same inputs in `bash scripts/ws.sh dispatch <type> <slug> --task <task-path>
--assignment <assignment-json> --brief <brief-json> --request <current-request-json>`.
A generated packet remains an input to handoff. For acceptance, first compare
the human instruction, including its current scope, revision and withdrawal.


Format 3 binds the brief and current repository state. Re-derive earlier packets
using the current request before resuming. The explicit checker does not launch
a model, intercept a native tool or acquire human authority. Native chooser
trust and the underlying permission or sandbox still apply.

Exit `0` reports the checked structure plus the caller's attestations; it does
not grant approval or prove secret freedom. Exit `2` is incomplete and stops
resume. Before writing, the receiver records its role, next-action approval
classification, identity/hash comparison and any stale or unresolved field in
the owning Task. A read-only receiver returns this record to the Task owner.

Resume requires current Spec and Plan authorization, safe typed direct-parent
identity/path resolution, and actual in-progress work from the shared Task and
package execution consumers under the Registry contract. Both parents must be approved; re-review preserves Task facts while stopping active execution and completion. A blocked item stops its affected handoff and overall completion; another authorized in-progress item may continue. Invalid execution
or evidence input is unavailable; an item's state grants no additional
permission. A read-only execution view does not create a saved parent summary
or refresh evidence merely because the packet is new.

Completed Tasks stop automatic resume. Reconcile their actual recorded evidence
and reachable commit history with the integrator; never reopen or replay work
because a packet still names it. A live-state mismatch requires a new projection
from the reconciled Task, not an edit to the old packet's hashes.

Packets are ignored convenience projections, not a second progress store.
`dispatch-subagent.sh` draft/dry-run output remains non-resumable until this
check has succeeded.

### Packet Binding

A format 3 packet also carries a `handoff` object. Its fields are `token`,
`task_id`, `request_ref`, `request_revision`, `request_digest`, `workspace_id`,
`generation`, `owned_paths`, `lease`, `question_ledger` (the Task whose question
ledger applies, with its `bound`, `used` and `limit` counters at creation, which
stay out of the token and the comparison) and `authority_ceiling` (the approval `reference`, `action` and `scope`
and nothing broader). `token` is a binding digest of the stable fields, not a
credential and not consent. `workspace_id` and `generation` come from
`.workspace-memory/identity.json` in the canonical root and are empty only in a
legacy workspace.

`create` writes them. `accept` refuses a packet missing a field
(`HANDOFF_FIELDS_MISSING`), a differing `workspace_id` (`STATE_DISALLOWED`) or a
differing `generation` (`STALE_GENERATION`). Every command refuses with a
content-free code while the workspace state is `fenced` (`WRITE_FENCED`),
`maintenance` (`STATE_DISALLOWED`) or `verify_only` (`VERIFY_TOKEN_INVALID`). A
`verify_only` token is never carried or forwarded to an ordinary child: any
input record holding one is refused and no packet is written.

A same-request handoff to another linked worktree needs no new request. The
receiver prepares its own brief there; when the packet's worktree is a registered
worktree of the same repository, `accept` ignores only the checkout
fields (`worktree`, `branch`, `brief`), requires every other field to match,
and prints the recorded switch (`checkout_switch`, from and to). The Task,
request, lease and handoff fields are re-derived there, never copied.

### Fresh-Context Child Brief

A child that starts in a new conversation (an Antigravity child, for example)
has no parent context. Its brief states `task_id`, `request_ref` and
`request_revision`, `workspace_id` and `generation`, the question ledger
binding, the owned paths and lease, the authority ceiling, the required
canonical documents and the completion criteria. Bind parent and child only by
the conversation relation the native tool returns; never invent an ID. The
child compares the brief with the current Task before its first write and
returns findings as data.

## Failure Behavior

- Stop affected writes when identity, HEAD, Task assignment, approval scope or
  a selected input, changed-file or fact hash is stale. Preserve partial
  work and return the conflict to the integrator without overwriting another
  writer.
- Missing mandatory fields, failed verification and not-run checks remain
  explicit. A packet cannot turn incomplete acceptance into a pass.
- A blocked handoff may close the current execution attempt only when the
  repeated blocking condition, current evidence, required authority, and
  recovery trigger are recorded.
- Refuse overlapping named local writers. The checker sees only assignments
  supplied to it; unlisted workers and remote machines require coordination.
- Refuse persistence or transfer without a sender redaction attestation. Never
  carry credentials, private provider stores, authentication state or sensitive
  logs; scanners and hashes do not establish absence of all secrets.
- A missing tool, unreadable source or technical IO failure preserves the
  failure and partial result. Retry only after the cause changes inside the
  current approved scope and actual resource/cancellation conditions; do not silently regenerate state.
- Refuse a selected fact that is expired, unreviewed, source-changed,
  invalidated or erased. External invalidation, claim truth and sensitivity
  still require owner review beyond the local record check.

## Related Documents

The receiver reads the current Task and its authority paths, the receiving role,
Approval Boundaries, Memory and Context and Data Handling first, and treats the
sender's summary and attestations as claims to verify. No provider memory or
private conversation store supplies missing fields.

- [Prompt Contracts Index](./README.md)
- [Request Intake Contract](./request-intake.md)
- [Scoped Task Contract](./scoped-task.md)
- [Memory and Context](../governance/memory-and-context.md)
- [Provider Support Matrix](../governance/provider-support.md)
- [Spec-Driven SDLC](../skills/spec-driven-sdlc/SKILL.md)
- [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- [Data Handling](../../docs/00.workspace/04.quality/0002-data-handling.md)
