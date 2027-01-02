---
title: "Workspace Maintenance"
version: "3.1.0"
type: "governance/workspace-maintenance"
status: "active"
owner: "Infra DevOps"
updated: "2027-01-02"
artifact_id: "WS-MNT-0001"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-maintenance-guide"
created: "2026-11-20"
---
# Workspace Maintenance

## Overview

This procedure operates the 100% native Node 26 ESM + Rust 1.100.1 workspace
governance toolset: fast policy/security gates, shared memory and session
lifecycle, ephemeral scratch cleanup, isolated `.worktrees/` management,
weekly request codification, continuous evaluations, and template feedback.
The [workspace architecture descriptions](../02.architecture/01.descriptions/README.md)
hold the present structure of the product.

Infra DevOps owns this operating procedure. Environment preparation, data
handling, and common memory behavior remain at the policy owners linked below;
this document describes their current application without becoming another
policy source. A maintenance observation belongs in the affected Task,
including its actual target, result, and remaining conditions.

## Prerequisites

- Work from the intended Git worktree and identify its owning Task and common
  directory before a mutating operation. Linked worktrees share the main
  worktree's state; an independent clone does not acquire that state.
- Use the existing approval scope under [Approval Boundaries](../04.quality/0001-approval-boundaries.md).
  A command preview or passing diagnostic supplies no new authorization.
- Classify required tools with [Environment Readiness](../05.environment/0002-environment-readiness.md).
  An absent optional application stack does not authorize installing one.
- Access memory and session metadata only within the approved data scope in
  [Data Handling](../04.quality/0002-data-handling.md). Keep source text and private
  runtime files out of the maintenance receipt. Preserve active work, valid
  memory, and input packages still required by later prompts.
- Know the 3-folder runtime layout (`workspace-profile.yaml` `2027.01.3`, 100% Node 26 ESM):
  - `.workspace-memory/` holds durable 9-scope shared memory (`shared/`, `captures/`, `diagnostics/`, `handoffs/`, `facts/`, `identity.json`).
  - `.workspace-sessions/{session-id}/` holds physically separated session logs, 1:N `briefs/RB-{seq}.md`, `compactions/`, `locks/`, `state.json`, and OTel `gen_ai.*` `traces.jsonl`.
  - `.workspace-tmp/{session-id}/` is the ephemeral on-demand scratch buffer created only during active execution, deleted completely (including `.workspace-tmp/` itself) by `scripts/hooks/stop-self-heal.mjs` on Stop, and verified absent (`exit 2`) by `npm run verify:fast`. Legacy `.workspace/` is forbidden (`exit 2`).
  - `.worktrees/` holds isolated parallel feature worktrees managed by `scripts/worktree-runner.mjs` under `max_parallel_agents`.
- Before reading a temporary output, confirm the command that produced it
  and the checkout `HEAD`; regenerate it when either changed. A preview is
  for review, not release approval, and diagnostics never replace a
  required check's result. Evidence to keep is redacted and moved to the
  owning Task.

## Procedure

1. **Run the single fast verification gate:** Execute `npm run verify:fast`
   (`node scripts/verify-fast.mjs`) to verify forbidden-directory/file guards,
   unconditional zero-foreign-script enforcement (`PY_COUNT=0`, `SH_COUNT=0`),
   instruction router caps, 2027.01.01 model lineup, fail-closed
   `.agents/config/secret-scan-allowlist.json`, relative Markdown links, native
   secret scan (`SCAN_ACCEPTED` golden vectors preserved), design-system
   isolation, provider projections, and impact-filtered Frontend/Rust checks.
   Escalate any policy or harness failure to Platform Engineer.

2. **Verify native harness tests, continuous evals, and provider projections:**
   Run `npm run test:harness`, `npm run eval:run` (16 domain Golden Evals), and
   `npm run projections:check` (`node scripts/render-projections.mjs --check`).
   If canonical roles or skills changed under an approved scope, regenerate
   projections with `npm run projections:write` and re-run `--check`.

3. **Inspect runtime memory, sessions, and OTel traces (read-only):**
   Review aggregate metadata under `.workspace-memory/` (9-scope shared memory
   managed by `scripts/hooks/session-runtime.mjs`) and
   `.workspace-sessions/{session-id}/` (`state.json`, `briefs/RB-{seq}.md`,
   `compactions/`, `traces.jsonl`) without copying raw secrets or private text
   into tracked artifacts. Only curator-level roles may promote verified facts
   into `.workspace-memory/`.

4. **Audit documentation hygiene and run weekly request codification:**
   Run `npm run docs:hygiene` (`node .agents/skills/doc-hygiene-auditor/scripts/audit-docs.mjs`)
   to check the 7 documentation hygiene axes (bloat, staleness, thinness, SSOT,
   code conflicts, inter-doc conflicts, missing coverage). Run
   `npm run codify:review` (`node .agents/skills/request-codification-review/scripts/codify-requests.mjs --dry-run`)
   on the weekly cadence configured in `workspace-profile.yaml` (`min_recurrence_threshold: 2`,
   `stale_rule_prune_days: 30`) to inspect recurring review findings and stale
   rule pruning candidates before opening any codification change.

5. **Clean ephemeral scratch directories and stale worktrees:**
   Verify `.workspace-tmp/` is completely removed on session completion via
   `node scripts/clean-workspace-tmp.mjs` (or `--session <id>` for a single
   session; `scripts/hooks/stop-self-heal.mjs` also deletes it automatically on
   Stop). Inspect and prune merged isolated worktrees under `.worktrees/` via
   `node scripts/worktree-runner.mjs status` and `git worktree list`, preserving
   any unmerged work until explicitly merged or retired.

   | Path | Scope | Deletion Method | Safety Guard |
   | --- | --- | --- | --- |
   | `.workspace-tmp/` | Active ephemeral scratch | `node scripts/clean-workspace-tmp.mjs` (auto on Stop) | Deleted completely including parent dir; verified absent (`exit 2`) by `verify-fast.mjs` |
   | `.worktrees/<slug>` | Parallel feature checkout | `git worktree remove` after PR merge | Never delete unmerged work without explicit owner confirmation |
   | `.workspace-memory/` | Durable shared memory | Explicit curator maintenance only | Preserved across sessions; never auto-wiped |
   | `.workspace-sessions/` | Session logs, briefs, traces | Explicit session retention maintenance | Preserved across sessions; never auto-wiped |

6. **Track template improvements when enabled:**
   Use the self-contained Node 26 ESM CLI
   `node .agents/skills/template-feedback/scripts/template-feedback.mjs status`
   (or `notice` / `on --repository <owner/repo>` / `on --unnamed` / `off` / `record`) to inspect or record
   template-file improvements once per week when the user has enabled template
   feedback. Never issue network calls or publish issues without explicit user
   confirmation.

7. **Verify CI latency and nightly coverage reports:**
   Inspect GitHub Actions runs for `Project CI` (`pr-triage`,
   `native-harness-gate`, `checks-windows`, `merge-build`) and
   `Nightly Quality and Coverage` (`governance-and-evals`,
   `coverage-and-regression`, invoking `node scripts/eval-diff-coverage.mjs`
   against Rust `lcov-rust.info` and Frontend `coverage/lcov.info`). Never
   enable `src-tauri/target` caching or build-artifact uploads in public CI.

## Validation

Check this document against its registered form.
Check its links and the affected owner/index consumers through the current
changed route (`npm run verify:fast` and `npm run docs:hygiene`). No new
validation wrapper is needed.

For an actual maintenance execution, record the command, affected workspace,
expected and observed result, failure owner, and recovery condition in the
owning Task. Before/after evidence must show that running or foreign state was
preserved. A drafted command is not an executed operation; configured hooks
are not native/runtime success or user acceptance.

Document review checks the commands and side effects against their current
implementation. Infra DevOps receives any reliability or incident concern and
keeps this procedure aligned after its owner changes implemented behavior.

## References

- [Environment Readiness](../05.environment/0002-environment-readiness.md):
  prerequisite and preparation authority.
- [Agent Environment](../05.environment/0001-agent-environment.md): toolset and
  isolation authority.
- [Memory and Context](../../../.agents/governance/memory-and-context.md): shared
  memory, capture, analysis, and approval meaning.
- [Data Handling](../04.quality/0002-data-handling.md): protected-data boundary.
- [Script inventory](../../../scripts/README.md): current native Node 26 ESM command owners.
- [Session runtime](../../../scripts/hooks/session-runtime.mjs),
  [stop self-heal](../../../scripts/hooks/stop-self-heal.mjs), and
  [weekly request codification](../../../.agents/skills/request-codification-review/scripts/codify-requests.mjs):
  actual native Node 26 ESM operational consumers.
- [Workspace Architecture](../02.architecture/README.md): current implemented
  product structure, decisions, and diagrams.
- [Spec Packages hub](../../03.specs/README.md): navigation to the affected
  workspace's actual execution, checks, and acceptance records.
- [Registry hub](../../99.templates/README.md): current document-form owner.
