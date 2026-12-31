---
title: "Agent Environment"
version: "1.4.9"
type: "governance/rule"
status: "active"
owner: "Infra DevOps"
updated: "2026-12-31"
artifact_id: "WS-ENV-0001"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-environment-spec"
created: "2026-12-01"
---
# Agent Environment

## Purpose

Define the execution boundary agents and validation runs work inside: the
owned validation toolset, the isolated validation run, the shared resource
admission pool and its limits, and who cleans up what an execution leaves
behind.

## Scope

Applies to
`scripts/harness/parallel-dispatch.py` and the shared admission pool in
`scripts/lib/execution_resources.py`.

### Exclusions

It does not cover tool availability, prerequisite classes, stack profiles or
restricted review execution, which
[Environment Readiness](0002-environment-readiness.md) owns; when a check runs,
which [Validation Lifecycle](../04.quality/0007-validation-lifecycle.md) owns; or
the self-hosted PR runner's isolation, which
[CI/CD Workflow](../03.process/0001-ci-cd-workflow.md) owns.

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R4 | Admitting an execution | Admission pool | `scripts/lib/execution_resources.py` | none |
| R5 | Resource limits of an admitted execution | Admission pool | `scripts/lib/execution_resources.py`; the in-scope supervisor | none |
| R6 | Cleanup and recovery of an execution | Cleanup ownership | `scripts/lib/execution_resources.py`; `cleanup --apply` | The reported blocker |
| R7 | The dispatcher's final patch | Cleanup ownership | `scripts/harness/parallel-dispatch.py` | none |
| R8 | Reusing native capability evidence | Native capability evidence | manual review | none |
| R10 | Proving the distributable template | Native capability evidence | manual review | Owning Task record |
| R11 | Hooks this repository loads | Hook inventory | manual review | none |

The text is canonical; `Where` names the item or section that states each rule.

#### Validation toolset


The workspace validation environment is provided by the selected stack.

#### Isolated run

A sandboxed validation run follows the selected stack's isolation procedure.


#### Admission pool

`scripts/harness/parallel-dispatch.py` uses the shared private host-user
admission pool through `scripts/lib/execution_resources.py`.
Changing a run directory, dispatcher state directory or temporary-directory
environment variable does not create another resource allowance. Linked Git
worktrees share the main root's common-directory identity; independent clones
have separate workspace identities but still consume the same host pool.

The pool admits at most two executions, reserving CPU 2, memory 8 GiB and
owned disk 4 GiB in aggregate. Each execution reserves CPU 1, memory 4 GiB and
owned disk 2 GiB; a dispatcher unit may name a smaller `budget`; model work
runs as the session's native subagents, outside this pool. Finite authoring
commands are limited to 3600 seconds. Each child must enter a user systemd
scope with actual CPUQuota and MemoryMax limits; missing enforcement rejects
startup instead of falling back to an unlimited process. The supervisor checks
its effective CPU and memory cgroup limits, remaining deadline and measurable
owned disk before launching the payload; an unreadable owned subtree fails
closed. Disk reservations and an owned-path/log watchdog police the recorded
trees; they are not a filesystem quota or protection against arbitrary writes
elsewhere by trusted dispatcher commands. Controller overhead is outside the
worker scopes, so these limits do not claim whole-host isolation.

#### Cleanup ownership

Before a child starts, atomic intent records bind its workspace, owner identity,
resource reservation and deterministic scope identity. A startup gate prevents
payload execution until the parent's started record is durable. A supervisor
inside the owned scope enforces the remaining deadline and disk budget even
if the initiating parent is killed. Recovery verifies scope ownership and
process start identity, including descendants whose original leader exited;
it releases capacity only after owned processes and paths are gone. Failed or
unknown cleanup keeps capacity reserved and reports the blocker. Dispatcher
worktrees separate Git changes; arbitrary dispatcher commands gain no file or
network sandbox merely from their role or worktree name.

`cleanup --apply` recovers this workspace's verified runs after checking
process identity and the owned systemd scope. A free lock or expired lease
alone proves no resource has stopped. It removes contents first and marker
last, preserving unmarked, foreign or uncertain resources.

The dispatcher's final patch is a durable caller-owned deliverable. Before
publication its bytes count against the execution's owned-disk allowance and
its temporary file stays inside a recorded owned path. Atomic transfer to the
reported output path ends temporary execution ownership; persistent caller
storage thereafter is not an execution reservation or an archive quota.

#### Native capability evidence

Native capability evidence may be reused only with matching binary version,
permissions and execution boundary. Read-only enforcement of native parent and
child contexts and file-tool observations are recorded separately from shell
isolation. Representative native runs carry the selected existing account and
model, at most 600 seconds, up to 6 turns where supported, at most 2 concurrent
contexts and the stricter account allowance. No new subscription, billing
change or repeated per-commit paid probe follows from an environment check.
Provider hooks, MCP and file tools require their own applicable boundary; a
worktree or shell-only sandbox proves none of them.

The configured development workspace and the distributable template are
different inputs. Release preparation projects provider choices to the existing
`intake` state. A temporary independent instance must pass report-only setup,
bootstrap, representative common document creation and selected validation,
then be removed. This proof neither publishes nor resets `main`.

#### Hook inventory

Initially verified on 2026-12-13 against Claude Code 2.1.346, codex-cli 0.173.0 and agy
1.5.30, and updated on 2026-12-24 for `post-edit-notice.py` and the Antigravity Git
guard and on 2026-12-31 for `template-feedback.py` of the Skill `template-feedback`, natively seen in neither provider. Each loaded hook is listed once. Timeouts are seconds. "Blocks" means the
provider's supported deny stops the tool; "observes" means a failure is recorded
or ignored and never stops work.

Claude (`.claude/settings.json`, all `type: command`, timeout 15). A command
hook is non-blocking by default, so a crash, timeout or invalid JSON lets the
call through; `onFailure: "block"` makes any failure block.

| Event | Matcher | Script | Meaning | Failure |
| --- | --- | --- | --- | --- |
| PreToolUse | `Bash` | `scripts/harness/git-delivery-guard.py --provider claude` | blocks (deny); `onFailure: block` | any failure blocks |
| PreToolUse | `AskUserQuestion\|Edit\|Write\|MultiEdit\|NotebookEdit\|Bash` | `scripts/harness/workspace-admission.py hook --provider claude` | blocks (question budget, first write) | any failure blocks |
| PostToolUse | `AskUserQuestion` | `workspace-admission.py` | observes (marks asked items) | non-blocking |
| PostToolUse | `Edit\|Write\|MultiEdit` | `post-edit-notice.py` | observes (quick checks of the edited file as context; changes no file) | non-blocking (`\|\| true`) |
| SessionStart | `*` | `.claude/hooks/session-start.sh`; `session-capture.py` | observes (`\|\| true` on capture) | non-blocking |
| UserPromptSubmit | `*` | `session-capture.py`; `native-request-brief.py` | observes (context) | non-blocking |
| Stop, StopFailure, PostToolUseFailure, SubagentStop, PreCompact, SessionEnd | `*` | `session-capture.py hook --provider claude` | observes (bounded spool) | non-blocking |

Codex (`.codex/hooks.json`, timeout 15, except 3 on `SessionEnd`, the most Codex allows there; the project and each hook need trust).
Codex has no `onFailure`: a non-zero exit other than 2, a timeout or invalid
JSON does not block. A required guard therefore denies in its own output (the
`hookSpecificOutput` deny form) and its command ends `|| exit 2`; `continue:
false`, `permissionDecision: ask`, `stopReason` and `suppressOutput` are never
used as a block.

| Event | Matcher | Script | Meaning | Failure |
| --- | --- | --- | --- | --- |
| PreToolUse | `Bash` | `scripts/harness/git-delivery-guard.py --provider codex` | blocks (deny, exit 2 on a crash) | blocks via `\|\| exit 2`; a timeout does not, so the guard keeps its own 10 s deadline and denies |
| PreToolUse | `apply_patch\|Bash` | `workspace-admission.py hook --provider codex` | blocks (first write) | blocks via `\|\| exit 2` |
| PreToolUse | `apply_patch\|Bash` | `folder-router-context.py` | observes (advisory context) | prints a notice |
| PostCompact | `*` | `folder-router-context.py`; `session-capture.py` | observes | non-blocking |
| SubagentStart | `*` | `folder-router-context.py` | clears the delivery record | non-blocking |
| PostToolUse | `Bash` | `session-capture.py hook --provider codex` | observes | non-blocking |
| PostToolUse | `apply_patch` | `post-edit-notice.py` | observes (quick checks of the edited files as context; changes no file) | non-blocking (`\|\| true`) |
| SessionStart | `*` | `session-capture.py`; `session-analysis.py notice`; `template-feedback.py notice` | observes | non-blocking |
| UserPromptSubmit | `*` | `session-capture.py`; `native-request-brief.py` | observes (context) | non-blocking |
| Stop, SubagentStop, PreCompact, SessionEnd | `*` | `session-capture.py hook --provider codex` | observes | non-blocking |

The Git delivery guard lives in `scripts/harness/` and takes `--provider`;
its deadline (10 s, a thread, no signal) is shorter than every hook timeout
that calls it. Changing a hook file needs a re-trust:
Codex skips a changed hook until the operator reviews and trusts it again
with `/hooks`, and the owning Task records that step; Antigravity needs the
folder trust confirmed. The runtime contract pins
`.agents/hooks.json` exactly, as it does the Codex file.

Antigravity (`.agents/hooks.json`; a crashed, non-JSON or timed-out hook does
not block). Only `PreToolUse` can block, through `{"decision": "deny"}`;
`injectSteps` is valid on `SessionStart`, `PreInvocation` and `PostInvocation`.
`Stop` ends one response, never the task or a writer drain. Its `PostToolUse` takes
no context, so the notice after an edit is missing there.

The notice after an edit runs a tool only where the checkout configures it. In another
worktree it runs no code of that worktree: this checkout's own tools check the file,
and Oxlint, ty and rustfmt are left out.

| Event | Matcher | Script | Timeout | Meaning |
| --- | --- | --- | --- | --- |
| PreInvocation | none | `native-request-brief.py hook --provider antigravity` | 10 | observes (`injectSteps`) |
| PreToolUse | `run_command` | `git-delivery-guard.py --provider antigravity` | 15 | blocks (deny, also when the guard cannot start, fails itself or meets an unknown shape); fails open on a timeout or without a shell |
| PreToolUse | `*` | `workspace-admission.py hook --provider antigravity` | 10 | blocks (deny); fails open on a crash |
| PostToolUse | `ask_question` | `workspace-admission.py` | 10 | observes |
| SessionStart, PreInvocation, Stop | none | `session-capture.py hook --provider antigravity` | 5 | observes |
| PostToolUse | `*` | `session-capture.py` | 5 | observes |

Git. `core.hooksPath` is unset in a fresh clone; `pre-commit install` writes
`.git/hooks` for the stages the pre-commit configuration installs by
default (`default_install_hook_types`): `pre-commit` (the commit checks of the
project), `commit-msg` (the grammar in `.cz.toml`) and `pre-push` (the project's
push checks, and the native guard). All block on a non-zero exit.
 The push guard
`scripts/harness/protected-branch-push.py` runs once, from the native wrapper
`scripts/harness/git-hooks/pre-push` that `install-push-guard.sh` links as
pre-commit's `pre-push.legacy` (or as `hook.push-guard` on Git 2.54 and later).
It is not also a pre-commit hook: pre-commit forwards only the first pushed
ref, so the wrapper, which sees every ref and every deletion, is the single
registration. Both ship to `main`. A developer's own chain over this one (a
different `core.hooksPath`) is user-level and not inventoried.

GitHub Actions workflows (`.github/workflows`) run on the repository's runners,
routed under CI/CD Workflow, and are not local hooks.

No tool named `gitdml` is installed in this environment, so none is configured.
User-level hooks (`~/.claude`, `~/.codex`) load beside the project's and are not
inventoried here.

A required guard blocks through the provider's supported deny and denies when it
fails itself; where a provider lets a crashed or timed-out hook pass, the tables say
so. An observing hook never blocks.

### Exceptions

This policy permits no exception to the sandbox boundary: a host that cannot
start the sandbox leaves isolated-run acceptance blocked, not passed.

#### Approval and Review

Installing, updating or removing the toolset with `--apply` requires the user's
instruction.

## Enforcement

### Mechanisms

`scripts/lib/execution_resources.py` and
the in-scope supervisor enforce the admission and cleanup
rules.

#### Evidence

The owning Task records the command or `selftest` result and any reported
cleanup blocker.

#### Verification


Confirm the selected stack's validation tooling on the current host before trusting it.

### Limits

The isolated run depends on bubblewrap and on the host allowing it to create
user namespaces; its boundary is the one `selftest` observes on that host, it
shares the host kernel, and it is not the self-hosted PR runner's isolation
(Isolated run). Disk reservations are not a filesystem quota, and the limits
do not claim whole-host isolation (Admission pool). A worktree or shell-only
sandbox proves no provider hook, MCP or file-tool boundary (Native capability
evidence).

## Ownership

### Owner

Infra DevOps is accountable for this policy; Governance Architect writes it. Amending it
is a Stage 00 policy change under [Approval
Boundaries](../04.quality/0001-approval-boundaries.md).

#### Related Documents

- [Environment Readiness](0002-environment-readiness.md)
- [Validation Lifecycle](../04.quality/0007-validation-lifecycle.md)
- [CI/CD Workflow](../03.process/0001-ci-cd-workflow.md)
- [Provider Support](../../../.agents/governance/provider-support.md)
- [Scripts & Utilities](../../../scripts/README.md)
