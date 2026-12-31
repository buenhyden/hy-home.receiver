---
title: "Workspace Maintenance"
version: "2.10.9"
type: "governance/workspace-maintenance"
status: "active"
owner: "Ops Manager"
updated: "2026-12-31"
artifact_id: "WS-MNT-0001"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-maintenance-guide"
created: "2026-11-20"
---
# Workspace Maintenance

## Overview

This procedure operates the workspace governance toolset: its validation
environment and temporary runs, shared memory, session capture and scheduled
analysis. In the Template maintenance workspace these support template
development. A derived workspace uses its own declared toolset and adopted
runtime bindings. The [workspace control-plane view](../02.architecture/01.descriptions/0001-workspace-control-plane.md)
owns the structural relationships; the [product architecture hub](../../02.architecture/README.md)
holds the structure of the product that workspace builds.

Ops Manager owns this operating procedure. Environment preparation, data
handling and common memory behavior remain at the policy owners linked below;
this document describes their current application without becoming another
policy source. A maintenance observation belongs in the affected Task, including
its actual target, result and remaining conditions.

## Prerequisites

- Work from the intended Git worktree and identify its owning Task and common
  directory before a mutating operation. Linked worktrees share the main
  worktree's state; an independent clone does not acquire that state.
- Use the existing approval scope under [Approval Boundaries](../04.quality/0001-approval-boundaries.md).
  A command preview or passing diagnostic supplies no new authorization.
- Classify required tools with [Environment Readiness](../05.environment/0002-environment-readiness.md).
  An absent optional application stack does not authorize installing one.
- Access memory/capture metadata only within the approved data scope in
  [Data Handling](../04.quality/0002-data-handling.md). Keep source text and private
  runtime files out of the maintenance receipt. Preserve active work, valid
  memory and input packages still required by later prompts.
- Know the layout. `.workspace-memory/` holds the stores and, under
  `runtime/`, coordination state: request briefs (`native-brief`), the
  question ledger (`tasks`) and dispatch packets (`dispatch`); it is not
  temporary work. `.workspace/**` is the ignored temporary tree of this
  checkout: per-request folders and the registered leaves `analysis`,
  `audit`, `dry-run`, `intelligence`, `previews`, `tmp` and
  `diagnostics/{ci,hooks,validation}`. One-off files and scripts go to
  `tmp/<task>/<session>/`, which `bash scripts/ws.sh tmp new` makes; the tracked
  tree and the host's shared temporary folder hold none.
  A new leaf is added to the registered leaves, never by creating a
  folder, and no README is tracked there. `.workspace-memory` and
  `.worktrees` are separate exact paths, never matched by one wildcard
  with the temporary tree.
- Before reading a temporary output, confirm the command that produced it
  and the checkout `HEAD`; regenerate it when either changed. A preview is
  for review, not release approval, and diagnostics never replace a
  required check's result. Evidence to keep is redacted and moved to the
  owning Task.
- An input package is a direct child of the temporary tree holding a regular
  `README.md` and a bounded `manifest.json` (a JSON object with a non-empty
  `package` and an `X.X.X` `version`). It is classified by that structure,
  still passes the secret, link and size checks, and is never authority or
  approval; it stays until the last prompt that requires it.

## Procedure

1. Inspect local readiness with `bash scripts/ws.sh setup`.
   Setup reports prerequisites and hook activation without installing tools.
   Resolve a missing selected prerequisite through Platform Engineer.


4. Inspect the already authorized state through
   `python3 scripts/harness/memory-store.py usage`,
   `python3 scripts/harness/session-capture.py status` and
   `python3 scripts/harness/session-analysis.py status` as applicable.
   Record aggregate usage, completeness/gaps and run state rather than source
   text. Status reads are read-only: they create no store, change no
   permission and report a missing store as empty.
   They initiate no model analysis. Missing state is unavailable, not evidence
   of successful capture. Platform Engineer investigates collector/schema
   errors; provider delivery or trust gaps require the actual provider owner.

5. Check scheduled analysis through the analysis status and
   `python3 scripts/harness/session-analysis.py notice`. A blank notice is not
   proof that a timer or database exists. The `timer` field is a recorded
   binding, not proof that the user unit is active: Infra DevOps checks that
   exact root-bound user unit and its run history when installation is in doubt.
   Verify the observed run's `trigger`, timestamps, state and source scope.
   A manual call is not evidence of a scheduled execution. Failed, stopped,
   abandoned or overdue runs return to Platform Engineer and Infra DevOps with
   the actual error and target; a local fixture cannot resolve that observation.

   `python3 scripts/harness/session-analysis.py status --effects` reads the
   same store without writing it or calling a model. It reports runs by state,
   the duration distribution of runs that made a model call, the
   CLI-reported cost (not billing) with unknown-cost runs counted by state,
   and each candidate's chain: source events, hypothesis, the user's `decide`
   review, the Task, that Task's state and its effect. Every effect is
   `unobserved` with its reason, for example awaiting review, not a Task, the
   Task not completed or unavailable, or recurrence not measurable from
   existing records once the Task completes. It is never counted as a success
   or a failure. From a linked worktree the Task is read from the main
   checkout, whose branch decides its state. A candidate is a
   hypothesis: its review chooses memory, a Task or rejection, and the Task,
   not the analysis, owns any change, its checks and any effect observation.
   Candidate expiry follows [Memory and Context](../../../.agents/governance/memory-and-context.md);
   a pending promotion does not extend it.

   The same status reports `next_slot` and a `run_events` aggregate per stage,
   action and check or unit: the count, completed, failed and cancelled runs,
   the distinct Tasks (a resume or provider switch under one Task is not
   another sample), the median execution time and the median active (setup,
   install, cache, execution) and wait (queue, wait) time of completed runs
   only, with measured and unmeasured counts kept apart (an unmeasured value
   is null, not zero). It also reports `refused`, the lines of another
   generation, untagged lines older than the current generation and lines of
   an unknown event version, which are never re-counted as new work, and the
   observed provider and surface (`unobserved` when the agent states none).
   Read them with the effects report as
   inputs to improvement candidates: selected-check excess, repeated failures,
   and queue and setup cost of one change type. Record whether each observation
   comes from a natural scheduled run (its `trigger`) or from a manual call; a
   manual call is not scheduled evidence. A candidate records the observation,
   the estimated cause, the proposed change, the expected effect and its check.
   An improvement effect is not proven before it is observed in later run
   events or outcomes; until then it stays unobserved. A scheduled run also
   turns four operational observations into deterministic candidates that
   cite only safe identifiers: a check that passed more than once on an
   identical staged tree (`duplicated_check`), a check that failed at least
   three times in 30 days (`repeated_check_failure`), a question asked
   again within one Task's ledger of the current generation, written in the
   last 30 days and counting only questions actually asked
   (`repeated_question`) and a finding key that at least two review rows name in
   the Tasks updated in the last 30 days (`repeated_finding`). `candidates` shows
   each candidate's `cost` (observed seconds or question slots, otherwise
   `unmeasured`), `expected_effect` and `owner` (`unassigned` for a model
   candidate until its reviewer assigns one; a model candidate's text never
   states a cost). A run-event source expires 90 days after it ended and a
   question source 90 days after its ledger was written, a finding source 90 days
   after the Task was last updated; each bounds the
   candidate's expiry like a capture source, and a duplicated check cites
   every run it saw. No candidate changes a policy, Skill or check without its review.

   PR timing is read after the fact with
   `python3 scripts/harness/pr-latency.py <PR>...`, an explicit read-only
   command that needs the network and that no hook or CI job runs. It reads the
   PR head's workflow runs and jobs through `gh api` and splits each job into
   the wait for earlier jobs, the runner queue, setup, install, cache, check and
   post steps, the unattributed rest and the wall time; a phase with no
   observed step is null. With `--baseline-pr <PR> --job-name <prefix>` it
   sets each run's job of that name beside the same job of the baseline PR;
   without them it reports only the split, and the project chooses its own
   baseline. n counts workflow runs; compare like with like and never report
   one run as a p95.

   The copied implementation currently defaults to a daily 03:00 Asia/Seoul
   slot, a unit name derived from the workspace root, a 64 KiB input bound and
   at most three attempts per run through the existing headless Claude path.
   Each attempt requests a USD 0.50 CLI budget; this is not a billing guarantee.
   These describe the source defaults, not an installed timer, successful run
   or every derived project's adopted configuration. The source owners are
   `scripts/harness/session-analysis.py` and `scripts/lib/session_analysis_support.py`.
   This procedure adds no timer or model call. A timer installation preview
   uses `python3 scripts/harness/session-analysis.py install-timer`; applying or
   removing that exact binding requires its existing scoped authorization.
   Confirm the preview's root-bound unit and selected `ExecStart` script path.

6. For an approved shared-memory schema cutover, first keep the compatible
   selected source available at its previewed `ExecStart` path throughout the
   timer handoff. Infra DevOps records the selected unit's enabled and active
   state, stops that timer and its service, and verifies both are inactive;
   stop if another consumer can still write either store. From the selected
   worktree, preview `python3 scripts/harness/memory-store.py migrate --to-schema 3`
   and `python3 scripts/harness/session-analysis.py migrate`. The memory preview
   takes a cooperative lock and opens the store for writing, so it is a dry run
   of the transition, not a pure read. Confirm the reported source schemas,
   available backup space and recovery path before applying either migration.

   Apply `python3 scripts/harness/memory-store.py migrate --to-schema 3 --apply`
   and `python3 scripts/harness/session-analysis.py migrate --apply` only to that
   quiesced binding. Expect the memory command to report schema 3 and a verified
   fixed backup, and the analysis command to report schema 2 and its verified
   schema 1 backup. Check both live databases and backups for integrity,
   the memory workspace identity, the analysis binding and equivalent retained
   record counts/content without
   printing bodies into the Task. A failed or incomplete check leaves the timer
   stopped for the store owner and Infra DevOps to recover from the verified
   pre-migration copies. Do not resume the older executable against upgraded
   stores or use those copies to resurrect content after a later erase.

   Preview `python3 scripts/harness/session-analysis.py install-timer` again,
   confirm the same unit identity, schedule and limits with `ExecStart` at the
   compatible selected source, then use its approved `--apply` form. That form
   enables and starts the timer, so Infra DevOps first checks whether a missed
   persistent slot would immediately invoke the model; if so, defer `--apply`
   rather than cause an unplanned paid run. Verify the installed unit and
   reconcile its prior active/enabled state only after both migrations and the
   executable path pass. An installation or state check does not prove a
   scheduled run. Keep a failed cutover stopped and record its recovery owner
   and trigger in the owning Task.

7. Review the exact data target before an approved corrective operation.
   `python3 scripts/harness/memory-store.py backup` refreshes the fixed verified
   backup and retains its predecessor on failure. Use it only when that backup
   write is in scope; an error does not authorize an invented restore command.
   Session withdrawal is the existing provider/session-specific `withdraw`
   command in `session-capture.py`. Its preview can collect pending spool data;
   only its explicit `--apply` removes the selected stored text and records
   refusal of later capture for that session. It does not establish removal
   from native transcripts, Git history, memory copies or backups. Candidate
   listing can purge candidates whose sources were withdrawn; promotion still
   requires the user's reviewed `decide` action under the common owner. An
   approved memory erase fences the owned fixed memory and analysis backups;
   after erasure those copies are not pre-erase rollback sources.

8. Remove only this task's finished diagnostic copies and temporary outputs:
   probes, one-off scripts and tests, dumps, traces, scratch clones and
   previews, merged local branches whose tip equals the merged pull-request
   head, and empty run state. First move any durable conclusion to its owner.
   Preserve active work, valid memory and persistent regression assets, fixed
   recovery copies a store keeps by design, and another task's or package's
   material, which its own owner disposes of. Never delete through a symlink
   or mount, outside the owned path, or by host-wide prune. Material kept to
   recover a failure names its owner, resume point and deletion condition in
   the owning Task; no indefinite archive is the default. This disposal is
   due before the owning Task closes, where
   [Postflight](../04.quality/0005-postflight.md) checks it. Keep the
   inputs a workspace still needs for the lifetime it records for them. The
   capture and analysis code enforce the retention and candidate expiry bounds
   owned by [Memory and Context](../../../.agents/governance/memory-and-context.md).
   Expiry runs inside collection and analysis; this step deletes nothing by
   hand. Scoped memory erasure stays with its approved owner; locate the
   actual records through the [Spec Packages hub](../../03.specs/README.md),
   rather than treating an old execution record as operating policy.
   Rebaselining or hiding a record from default reads is not physical erasure.
   A broader cleanup remains with its named owner and approved exact targets.

   Who removes what, and when:

   | Area | Kept until | Removed by |
   | --- | --- | --- |
   | Shared memory (`.workspace-memory/memory.sqlite3`, `backups/`) | The user approves an exact erasure | Its owner, with the approved command in Memory and Context |
   | Session records and analysis (`.workspace-memory/`) | The ages stated above | Collection and analysis, while they run |
   | Parallel worktrees | The run that leased them ends | That run; a later run recovers what a stopped one left. Another worktree goes after its branch is integrated, by the session that made it |
   | Diagnostics (`diagnostics`) | The owning Task has recorded its conclusion | The Task that made them, before it closes |
   | Previews (`previews`) | The next preparation of the same preview, or the end of the Task | The preparation, which refuses a preview another run holds; the Task |
   | Temporary folders (`tmp`) | The session's work ends, or the time in the marker: 72 hours unless `--hours` says otherwise, at most 30 days | `bash scripts/ws.sh tmp clean --task <id> --session <id> --apply` at the end of the work; the same command from any session removes folders whose time is over |

   `tmp clean` shows what it would remove until `--apply`. It leaves a folder of
   another live session, one with files and no readable marker, one a process holds, a
   link and a folder that holds a mount; outside Linux it does not see a folder
   bound from the same file system. It ends with 1 when the session's own folder
   is absent or stays. In a session's folder `owner.json` and `lock` belong to the
   command. After a checkout is moved its folders name the old place and stay
   until a person removes them, and a Git worktree made inside one needs
   `git worktree prune` afterwards. A session that still works after the
   time renews its folder with `tmp new`; no hook removes a folder. The path check
   does not look inside a session's folder, so keep no secret there: move what is
   worth keeping to its owner.

9. **Improvements of the template.** What this project had to correct in the
   files it received, and what cost its sessions time, shows what the template
   should do better. When a week has passed, the session start says so in
   Claude Code and Codex; in Antigravity run `bash scripts/ws.sh feedback notice`.

   1. Compare the repository in `.agents/config/template-feedback.json` with the
      template this project came from. The user's answer is the approval, and the
      file only a note of it: ask again when the name changed or no answer is
      known. The note is public here.
   2. List the changes with `bash scripts/ws.sh feedback`, and add what the
      sessions and Tasks since the last report show. Leave out what only this
      project needs.
   3. Compare each candidate with the newest release of the template, and search
      its open and closed issues. Report only what still holds and is not there;
      add new evidence to an issue that is.
   4. Write one issue for each cause: the problem, the evidence, a proposal and
      what was not checked. Never copy a secret, personal data, an internal
      address or the code of this project, and never copy the text of a private
      template into this public repository. Read the text again before
      `gh issue create`; GitHub keeps the history of an edited issue.
   5. Note the day with `bash scripts/ws.sh feedback record --repository
      <owner/name>`, also when nothing was found, and tell the user the numbers
      of the new issues. `--decline` ends the notices.

## Validation

Check this document against its registered form.
Check its links and the affected owner/index consumers through the current
changed route. No new validation wrapper is needed.

For an actual maintenance execution, record the command, affected workspace,
expected and observed result, failure owner and recovery condition in the
owning Task. Before/after evidence must show that running or foreign state was
preserved. A drafted command is not an executed operation; configured hooks
and timer files are not native/runtime success or user acceptance.

Document review checks the commands and side effects against their current
implementation. It is separate from installation, cleanup, backup, withdrawal,
scheduled analysis and paid/native execution. SRE Ops receives any reliability
or incident concern; Ops Manager keeps this procedure aligned after its owner
changes implemented behavior.

## References

- [Environment Readiness](../05.environment/0002-environment-readiness.md):
  prerequisite and preparation authority.
- [Agent Environment](../05.environment/0001-agent-environment.md): toolset and
  isolation authority.
- [Memory and Context](../../../.agents/governance/memory-and-context.md): shared
  memory, capture, analysis and approval meaning.
- [Data Handling](../04.quality/0002-data-handling.md): protected-data boundary.
- [Script inventory](../../../scripts/README.md): current command owners.
- [Capture](../../../scripts/harness/session-capture.py),
  [analysis](../../../scripts/harness/session-analysis.py) and
  [analysis support](../../../scripts/lib/session_analysis_support.py): actual
  operational consumers.
- [Product Architecture hub](../../02.architecture/README.md): the
  structure of the product this workspace builds, once it has one.
- [Spec Packages hub](../../03.specs/README.md): navigation to the affected
  workspace's actual execution, checks and acceptance records.
- [Registry hub](../../99.templates/README.md): current document-form owner.
