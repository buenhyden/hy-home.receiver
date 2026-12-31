---
title: "Request Intake Contract"
version: "1.2.0"
type: "governance/prompt"
status: "active"
owner: "Governance Architect"
updated: "2026-12-31"
scope: {"subject": "Project-Template agent execution", "layer": "agent"}
---
# Request Intake Contract

## Purpose

Show the user what was understood before the first change, bound to the request
that was actually delivered. [SDLC intake](../../docs/00.workspace/03.process/0010-sdlc.md#contract)
owns request understanding and authority, and the
[Request Intake rule](../../docs/00.workspace/03.process/0009-request-intake.md)
owns the question budget, which plain-text questions also use, and says which requests
for approval it does not count.

## Scope

Applies to every user request, in every provider. It records and shows an
understanding; it grants no approval and never widens a role. Work that leaves
the session or the worktree also needs the [handoff contract](agent-handoff.md).

## Inputs

A supported prompt hook runs `scripts/harness/native-request-brief.py hook
--provider <provider>`. It writes a private four-field record (`request_ref`,
`request_revision`, `request_digest`, `state`) under
`.workspace-memory/runtime/native-brief/`, one folder per provider, workspace
and session, and returns its path. A second record holds the session's
latest request, for questions asked before a Task. It stores no raw prompt and reads no
transcript or memory. Session capture is a separate silent hook.

| State | Meaning |
| --- | --- |
| Same text in a new turn | A new request |
| Same native key and content again | The same request, unless it was withdrawn |
| Same key with changed content | An identity conflict; the hook reports itself unavailable |
| No usable turn key | Each delivery is a new request; duplicates are not detected |
| Hook unavailable, silent or unsupported | Take the actual request yourself and send the message below; never reuse an old record. Say that no `request_ref` exists; the admission hook may then refuse a file-writing tool and says what to do. A handoff writes the four fields by hand |

A key does not authenticate order: compare the actual request yourself.

## Output Contract

1. Compare the user's request with the current Task, source and inputs.
2. Before the first write, edit or file-changing command, send the user one
   separate message: goal, scope, what is preserved and changed, material inputs,
   actual authority, assumptions, questions, selected checks and the current
   `request_ref`. Name the request's class, clear, assumable or materially
   ambiguous, and what follows from it, as the
   [Request Intake rule](../../docs/00.workspace/03.process/0009-request-intake.md#requirements)
   defines; a materially ambiguous request asks first, with the question tool,
   even before its Task exists.
3. Use the surface's message channel: assistant text, or `SendUserMessage` on
   Claude CLI with `--brief` when that tool is available. Only its successful
   result with the actual content counts.

Reasoning, tool arguments, injected context, a `discovered` or `ready` record
and a message sent after the change are not that message. Facts a caller
verified may be cited with their source and the checks still pending; do not
claim to have read them. Then compare the actual inputs before the change, and
correct the understanding if they differ materially.

## Failure Behavior

- Material ambiguity stops only the assignment that depends on it; other
  authorized work continues on its own brief.
- After an evidence-only change, refresh the affected binding and confirm the
  retained scope briefly. Do not repeat unaffected research or claim a verification
  that did not run on the current state.
- Record native event order only as capability evidence in the owning Task; it
  is not a gate on ordinary work.

## Related Documents

- [Prompt Contracts Index](README.md)
- [Provider Support Matrix](../governance/provider-support.md), which owns what was observed on each surface
- [Data Handling](../../docs/00.workspace/04.quality/0002-data-handling.md)
