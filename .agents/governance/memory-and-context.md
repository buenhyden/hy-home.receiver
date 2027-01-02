---
title: "Memory and Context"
version: "7.8.5"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2027-01-01"
scope: {"subject": "hy-home.receiver agent execution", "layer": "agent"}
---
# Memory and Context

## Purpose

Keep provider context useful without allowing it to become policy, current
authority, or a parallel progress system.

## Scope

Applies to provider-native memory, the shared memory store, the session
capture archive, conversation context, `.workspace-tmp/** (ephemeral; .workspace-memory/** & .workspace-sessions/** for runtime state)`, local diagnostics, handoff summaries, project facts,
and Stage 90 evidence.

### Exclusions

This policy holds no Task state: Requirements item 3 keeps current scope,
status, blockers, approvals, and verification evidence in the owning Task under
[Documentation Protocol](../../docs/00.workspace/03.process/0005-documentation-protocol.md).

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Sources of authority conflict in ranking | item 1 | manual review | none |
| R2 | Provider memory, the shared memory store, local coordination, generated summaries, and `.workspace-tmp/** (ephemeral; .workspace-memory/** & .workspace-sessions/** for runtime state)` | item 2 | manual review | none |
| R3 | Current scope, status, blockers, approvals, and verification evidence | item 3 | Verification confirms Stage 00 contains no Task state | The owning Task |
| R4 | A reusable fact | item 4 | The handoff checker for selected facts; owner review | The fact's promotion record |
| R5 | A selected fact exposes a `current_fact` record | item 4 | The handoff checker | The `current_fact` record |
| R6 | Conflict with higher authority | item 5 | manual review | none |
| R7 | Secrets, credentials, private keys, unredacted sensitive logs, and personal data without an approved purpose | item 6 | manual review | none |
| R8 | Copying normative text into memory | item 7 | manual review | none |
| R9 | A handoff | item 8 | The handoff checker; the receiver's comparison | The handoff packet and approval receipt |
| R10 | Before resuming | item 9 | The local checker, for supplied assignments only | Completed Task evidence and reachable commits |
| R11 | The shared memory store | item 10 | `scripts/hooks/session-runtime.mjs` | The original record or a rerun check |
| R12 | A memory source or idempotent request | item 10 | `scripts/hooks/session-runtime.mjs` | none |
| R13 | A store backup or growth | item 10 | The memory store CLI (cooperative) | none |
| R14 | Schema 2 queries | item 10 | The memory store CLI | none |
| R15 | The store identity is mismatched after a move or Git directory separation | item 10 | The memory store CLI; the owner's separate approval | The owner's confirmation and approval |
| R16 | Knowledge navigation | Requirements | The handoff consumer checks declared digests, dates and validity states | none |
| R17 | Verifying this policy | Verification | The handoff checker and the focused tests | Test results |
| R18 | Exceptions | Exceptions | manual review | none |
| R19 | A baseline, an expiry or a provider sandbox mount | item 10 | `scripts/hooks/session-runtime.mjs`; shared memory store tests | none |
| R20 | A Hangul or mixed-script query, or a memory with an unanswered conflict | item 10 | `scripts/hooks/session-runtime.mjs`; shared memory retrieval tests | none |
| R21 | A provider session in this workspace | item 11 | `scripts/hooks/session-runtime.mjs`; the runtime hook contract; session capture tests | none |
| R22 | The scheduled analysis of the session capture archive | item 12 | `.agents/skills/request-codification-review/scripts/codify-requests.mjs`; the runtime hook contract; session analysis tests | none |
| R23 | Loading context and recording durable results | item 13 | manual review | The active Spec Package or applicable Stage 05 record |

The text is canonical; `Where` names the item or section that states each rule.

1. Authority precedence is current governed authority, current reviewed Stage
   90 evidence, reviewed project fact, task-local context, then transient
   provider context.
2. Provider memory, the shared memory store, local coordination, generated
   summaries, and `.workspace-tmp/** (ephemeral; .workspace-memory/** & .workspace-sessions/** for runtime state)` are suggestion-only and non-authoritative.
3. Current scope, status, blockers, approvals, and verification evidence live
   in the owning Task under [Documentation Protocol](../../docs/00.workspace/03.process/0005-documentation-protocol.md).
   Stage 00 stores no progress instance.
4. Keep a reusable fact at its existing implementation or policy owner. Only a
   reviewed fact with no such owner and a named current consumer may live in
   common knowledge, within an existing registered knowledge document's Entries.
   Owner maps remain maps; no new fact store or specimen dataset is required.
   Stage 90 holds source evidence where needed, not a second current fact body.
   Promotion requires the claim, owner, scope, source and source digest,
   observation and verification dates, expiry, invalidation condition and state,
   review state, sensitivity/access boundary, consumer, and correction and
   erasure routes. Dates place observation no later than verification and neither
   in the future; expiry ends reuse eligibility, not retention. Only the named owner may
   promote, correct or erase the fact. Correction, erasure or source change also
   invalidates dependent summaries and indexes. An expired, unreviewed,
   source-changed or externally invalidated fact is excluded from current use
   until its owner re-verifies it, and its record is kept; refreshing a date
   alone is not verification. Only erasure removes content.
   A selected fact may expose one optional `current_fact` JSON record for the
   handoff consumer. The closed record keys are `fact`, `owner`, `scope`, `source`,
   `source_sha256`, `observed_at`, `verified_at`, `expires_at`, `invalidated_by`,
   `invalidation_status`, `review_status`, `erased`, `sensitivity`,
   `current_consumer`, `correction_route` and `erasure_route`. Source and consumer
   name actual repository files; dates use ISO dates. No record is created without
   an actual selected fact. That record is data,
   never policy, Task state, a raw conversation, provider memory or credentials.
5. Conflict with higher authority fails closed until the lower context is
   corrected, reviewed and promoted, or superseded.
6. Secrets, credentials, private keys, unredacted sensitive logs, and personal
   data without an approved purpose must not be persisted.
   [Data Handling](../../docs/00.workspace/04.quality/0002-data-handling.md) owns
   what counts as protected data and how it is handled; this item applies it to
   memory and adds no second data rule.
7. Copying normative text into memory does not promote it and must not create a
   second policy owner.
8. A handoff derives its bounded assignment from the owning Task and public
   working state, using the [handoff contract](../prompts/agent-handoff.md).
   It carries no private provider store or authentication state. Unknown
   required inputs or an absent sender redaction attestation block persistence.
   A hash or scanner cannot prove human authorization or secret-free content;
   the receiver compares the approval receipt with the current human instruction
   before resuming a protected action.
9. Recheck repository/worktree identity, branch, baseline, current HEAD, Task
   assignment and changed-path/fact hashes before resuming. Reconcile completed
   Task evidence and reachable commits instead of replaying completed work.
   One file has one writer at a time. A conflicting named local assignment or
   stale packet returns to the integrator without overwriting a partial result.
   The local checker observes supplied assignments only; it provides no global
   lock or discovery of other machines' writers.
10. Every supported provider shares one memory store,
   `scripts/hooks/session-runtime.mjs`, at `.workspace-memory/memory.sqlite3` in
   the main worktree; every linked worktree resolves the same file and no
   second store is created. It keeps decision context, failure causes,
   resolutions and reuse conditions in short-term, long-term and domain tiers
   with one schema per tier. Ordinary writes append revisions and conflicts; reuse
   eligibility (candidate, current, needs-review, superseded, withdrawn) and a
   changed source decide only what a default read returns. Task completion,
   session end, promotion, age or low use never delete a body. A full quota
   rejects the new write only. Explicit scoped erasure is the content-removal
   exception below. The store holds no Task status, result,
   approval, secret or raw transcript, and never imports or syncs native
   provider memory, which stays off. A history read marks each revision and
   conflict `current`, `changed` or `unavailable` against its sources. A memory
   ID, body, summary or copied text is never Task execution, acceptance,
   approval or QA evidence; retrieve the original record it points at or rerun
   the check on current inputs. Tool output from testing the store itself is
   evidence only for that store.

   A repository source must be a regular file inside the calling worktree. An absolute
   path, a parent path or a symlink detour is refused before any read, and a
   past source that is unsafe or unreadable keeps its body but is excluded from
   current reuse. The hash algorithm, the source kind and edition and the work
   context stay distinct, and an existing envelope is never rewritten
   retroactively. An idempotency key is reused only for a request with the same
   target, tier, owner, body, sources and digest, expected revision,
   eligibility, sensitivity and expiry. Any difference is refused as a conflict, and an
   earlier success is never returned as the success of a new request.

   Canonical strict JSON preserves value types and rejects nonfinite values.
   Its request digest binds target, tier, owner, body, scope, source snapshots,
   expected revision, eligibility, sensitivity and expiry. Key/result, CAS,
   capacity, revision and index update share one immediate transaction. Source
   hashing precedes that write transaction. A path-only request hashes current
   files, so changed sources change its identity. An explicitly frozen snapshot
   can identify an identical committed retry before source revalidation; a new
   uncommitted request must still validate its actual sources. Provider name
   alone never creates a different memory.

   Selected capture-event references use the capture owner's read-only
   snapshot API, not arbitrary paths or imported provider transcripts. Missing
   or withdrawn events are unavailable; an explicit owner expiry marker, or a
   stored body older than its 30-day lifetime, is `content_expired`. Null content alone does not prove expiry. Changed,
   unavailable and content-expired sources have distinct default exclusions.
   A new owner-reviewed revision can reaffirm a claim using a redacted summary
   and current canonical sources. Copying expired session bodies into memory
   to evade their lifetime is forbidden; session capture, not the memory
   store, applies retention and expiry to its own records.

   Default `read` and `query` require the caller's current actual Task artifact
   ID as `--task-ref`; it is scope context, not authentication or approval.
   Short-term items match that Task; long-term items remain workspace-wide;
   domain items require a selected matching domain. Other-workspace,
   other-Task/domain, candidate, withdrawn, conflict, baseline, expiry and
   source exclusions remain distinguishable. Queries bound bytes, scanned work
   and exclusion detail and report truncation. Explicit `read --history` stays
   separate from current evidence.

   `erase --memory-id <id> --expected-revision <n>` previews one selected item;
   `--apply` records a contentless tombstone before cleanup. Erasure removes
   selected revisions, conflicts, derived search content, logical charges,
   matching analysis promotion payloads and content from the owned fixed backup.
   Both old and new retry keys refuse a tombstoned ID. Partial cleanup remains
   pending and resumes through that explicit operation; backup or maintenance
   cannot reintroduce erased content. This covers the cooperative CLI and
   owned fixed copy, not arbitrary external backups, same-UID direct replacement
   or every storage device's physical remnants. Installing or testing this
   feature authorizes no live memory erasure.

   Reviewed analysis promotion binds the candidate revision and an outbox in
   the existing analysis database. It atomically freezes a request and fixed
   key, releases locks, writes through the memory interface, then records the
   resulting ID/revision. Retry uses that frozen request after interruption;
   changed sources cannot silently rebuild a reviewed request. Shared lock
   order is memory mutation lock then analysis transaction; external/native
   calls hold neither lock. Erasure cancels pending payloads and scrubs matching
   retained request bodies; a late acknowledgement cannot undo cancellation.
   Owner strings and review flags generate no user consent or policy.

   A backup writes a SQLite online snapshot, serialized from the same store,
   to a unique temporary file, confirms that schema, workspace identity,
   revisions and conflicts are preserved and that integrity holds, and then
   atomically replaces the fixed backup. On failure the previous good backup
   stays and the run reclaims only its own temporary file. No path through a
   symlink is allowed for the store, the database or the backup. The logical
   quota, database page limit and cooperative aggregate storage limit stay
   distinct. The existing defaults are 64/128/256 MiB for short-term,
   long-term and domain tiers, 64 MiB per domain, 256 KiB per payload, 1 GiB
   for the database and 4 GiB for the whole store area. The CLI serializes
   mutations and reserves space before growth, accounting for the database,
   journal, fixed and temporary backups, index and sidecars. A saturated store
   remains readable and refuses growth without deleting history. This is a
   cooperative CLI guarantee, not an OS quota or protection against direct
   writes by the same UID. Marking a record `current` is a review
   duty of the accountable owner; the CLI argument itself authenticates
   neither review nor consent. A lookup by ID follows the current reuse
   conditions too, and `--history` is used only for an explicit history read.
   The store claims no sandbox that blocks access by the same OS user and no
   independent user authentication.

   Schema 2 and later support bounded query summaries in the same database. Its search
   projection is derived, never a second source of memory bodies, and can be
   rebuilt from retained revisions. Query and ID expansion recheck latest
   revision, eligibility, scope, unresolved conflicts and current source digests. A source that becomes
   unsafe or unavailable is excluded from current reuse while explicit history
   remains preserved. Cursors bind the query, filters and index generation;
   stale cursors require a fresh query. Migration and reindex are explicit,
   default to dry-run, and never run implicitly during a read. Schema 1 keeps
   its existing read and history behavior until an owner approves migration.
   Query returns bounded IDs, revisions, source pointers and snippets; use
   ID lookup to expand a body. Neither an index nor a query result proves Task
   state, review, acceptance or permission. A query term that contains Hangul
   matches syllable by syllable as a substring of the record's normalized text
   with whitespace removed, after one trailing particle is dropped when at
   least two syllables remain. A bare particle is ignored, a one-syllable
   Hangul piece is ignored inside a word that also has other characters, and a
   Hangul term shorter than two syllables on its own is refused. A word that
   mixes Hangul with other characters is also indexed by its script pieces,
   and a store indexed before that rule needs `reindex --apply` for them. Each
   query result and each record of a default read reports
   `unresolved_conflicts`: the conflicts stored against its current revision
   that no later write has answered.

   The store records its current baseline, `initial` until an owner runs
   `rebaseline --baseline-id <id> --apply`; without `--apply` it reports how
   many records would leave default reads. Each new revision carries the
   baseline current at its write, and a store or envelope without one belongs
   to `initial`. A default read and a query return only records of the current
   baseline, and a new baseline invalidates earlier query cursors. Earlier
   records stay in explicit history; a new baseline deletes nothing. Making an
   earlier baseline current again returns its records to default reads, which
   is the route back after a mistaken cutover. An idempotent replay returns its
   stored revision even when a later baseline excludes it. A write
   may carry `valid_until`, an ISO time with an offset that is stored in UTC
   and is part of the idempotent request. Once it passes, the record leaves
   default reads and query while its history stays. A provider sandbox may
   mount empty read-only directories into the store directory when it is a
   writable root, as Codex workspace-write does with `.git` and `.codex`. The
   admission check skips an empty directory and still refuses a symlink, a
   directory with content or any other non-file entry.

   When moving the main worktree or separating the Git directory leaves the
   identity mismatched, the store stays `MEMORY_UNAVAILABLE`. Keeping the
   original database and the existing good backup, the owner confirms the old
   and new roots, the workspace identity, revisions and conflicts, and
   reconnects only with that owner's separate approval. No new database is
   created automatically and no body is summarized with loss. An independent
   clone or another host is never assumed to share the same physical store.
   Safe file access goes through one platform adapter, and the branch follows what
   the host offers. With descriptor-relative no-follow calls (Linux and macOS) every
   operation that opens or checks a file uses them. On Linux SQLite is pinned to the
   checked file through `/proc/self/fd`; a Linux host without it is refused with
   `MEMORY_UNAVAILABLE`, never opened the weaker way. On another OS SQLite opens by a
   verified path and is refused when that path no longer names the checked file. A
   host without a file lock is refused before any data is read, and a host without
   descriptor-relative calls opens the store but refuses a backup. There an erase is
   refused while a fixed backup exists, and otherwise removes the content and leaves
   its cleanup pending.
   Behavior on an OS other than Linux needs its own verification. A temporary database is copied and
   verified through an open no-follow descriptor, and its inode is compared
   just before replacement. The atomic path replacement does not make the inode
   comparison and the rename one compare-and-swap. A direct change to the
   database or a directory entry by the same UID outside the CLI is beyond this
   cooperative lock, and the store claims no OS user isolation.

   Schema 2 keeps its existing meaning until migration. The revision that answers an
   unanswered conflict is a new reviewed CAS revision; only then does the memory
   return to current evidence.
11. Session capture keeps the visible exchange of this workspace's provider
   sessions so that what was asked and answered can be recovered and later
   analyzed under its own Task. It keeps redacted text only, for the bounded
   lifetimes below.
   - Data: the user prompt and the final assistant message carried by the
     provider hook input (`UserPromptSubmit`, `Stop`, `StopFailure`,
     `SubagentStop`), with session, turn and lifecycle markers (`SessionStart`,
     `PreCompact`, `PostCompact`, `SessionEnd`). A failed Claude
     tool call (`PostToolUseFailure`) keeps only its tool name and redacted
     error; tool input, successful tool output and transcript contents are not
     captured. The Codex `PostToolUse` hook for `Bash` stores a non-zero exit
     as `PostToolUseFailure` and stores nothing for a success; a response it
     cannot read leaves only a textless `unclassified` marker naming the
     response's shape, never its content (an explicit gap), as
     [Provider Support](provider-support.md) states. A transcript is
     checked by file metadata only, and no other personal file is read.
   - Protection: credentials and private keys are detected and replaced with
     `[REDACTED]` before the first durable write. No raw copy is kept, so there
     is no raw-text key to hold. Detection needs the key's name beside the value and a
     known form of assignment; `scripts/lib/secret-scan.mjs` and the Spec of its
     last change name the forms it does not read. A scanner cannot prove secret-free
     content.
   - Storage and access: `scripts/hooks/session-runtime.mjs` writes
     the sessions store that the layout resolver names: `.workspace-capture/`
     before migration, `.workspace-memory/sessions.sqlite3` after it, in the
     main worktree, which Git ignores; the
     directory is owner-only, its files are mode 0600 and symlinks are refused.
     An existing database that is not this store is refused before any write.
     Linked worktrees share it. Nothing is transmitted except the bounded
     analysis input that Requirements item 12 sends on the approved path.
   - Retention: redaction runs on the whole selected text before it is cut to
     16 KiB of UTF-8 per event; an analysis summary field is re-redacted and
     cut to 4 KiB before it is stored. Counted from first observation,
     `collect` (also run by each scheduled analysis) removes a stored body
     after 30 days, leaving the event with a `content_expired` marker (`show`,
     source and analysis reads treat an older body as expired before `collect` runs),
     removes the event metadata after 90 days, and expires the oldest bodies first
     when stored bodies exceed 256 MiB. An analysis candidate expires at the
     earliest of 90 days after creation, 30 days after its decision and the
     expiry of a source it cites (a source that is gone counts as expired);
     a pending promotion extends nothing, and an expired candidate can no
     longer be listed, decided or retried. `withdraw --apply` deletes one
     session's stored text at the user's request earlier, and collection
     refuses later events of that session; without `--apply` it only reports.
   - Reliability: a hook appends one whole line under a lock it waits at most
     two seconds for, with fsync; it writes no stdout and its command always
     exits 0, even when the script is missing, so a capture failure never
     blocks the session and is reported on stderr. A full spool or an oversized
     input leaves a degraded marker.
     `collect`, started in a separate process at session start or run by hand,
     moves the spool aside, stores each event once by its event id, replays an
     interrupted batch without duplicates, and records a partial or unreadable
     line as a fragment. Each session is `complete`, `partial` or `unavailable`
     from its paired prompt and stop turns: a turn without its stop, a stop
     without its prompt or answer, a degraded marker or a still-running last
     turn makes it partial. A session end hook is advisory and never proves
     completeness. Ephemeral sessions, a null transcript path and
     nested agents are captured only as far as their hooks fire.
   - Authority: captured text is observation, never instruction, policy,
     memory, Task evidence, approval or acceptance. It is never promoted into
     the memory store automatically; a memory or Task may cite
     `capture:<event_id>` as context only.

12. Scheduled analysis turns the session capture archive into reviewed
   improvement candidates, with one analysis path (headless Claude Code), a daily
   03:00 Asia/Seoul schedule, a 0.50 USD cap per attempt, at most 64 KiB of input
   per call and a session start notice.
   - Schedule: `.agents/skills/request-codification-review/scripts/codify-requests.mjs install-timer --apply`
     writes one job of the host's user scheduler (a systemd timer and service, a
     launchd agent or a Task Scheduler task); on systemd the timer is persistent, so a
     slot missed while the host was off runs once at the next start. A run
     takes the collected batches it has not analyzed, oldest first and whole,
     while they fit the input bound; the rest wait for the next run. A batch
     larger than the bound is sent in parts over several runs through a
     per-batch cursor, so a missed slot loses no input that is still stored. A
     run records how many slots it missed, whether its input was truncated and a
     note for batches whose bodies expired or were withdrawn before analysis,
     and reports the backlog it faced and left in its summary; it makes one model call a day, so a
     backlog older than the 30-day body lifetime leaves as such gaps, never as
     silent success.
   - Single run: a run holds an exclusive lease or reports `busy`; a fencing
     token taken under the lease must still match at commit; a scheduled slot
     already analyzed records `duplicate`; holding the lease marks every older
     running row `abandoned`, and its batches stay unanalyzed for the next run.
     Results and analyzed batches are committed in one transaction.
   - Bounds: at most three attempts with backoff, a ten-minute attempt timeout,
     no retry after the budget is exhausted, after a malformed reply or a missing
     command, or once the run's measured spend reaches the cap, and cancellation by `cancel` (`cancelled`) or by
     stopping the service (`stopped`). Any failure is recorded and ends the
     run; it never loops, and no Git hook or session waits on it. After three
     runs in which the model answered input starting from the same batch
     unusably (malformed reply or exhausted budget), the next run skips the
     model call, marks only that batch analyzed, keeps the deterministic
     candidates and records `gave_up`; a missing
     command, login, network, timeout or internal error never counts toward
     that. Input without text makes no model call.
   - Input and path: deterministic counts of repeated prompts, capture gaps,
     failed turns and broken lines always run locally. Up to 64 KiB of
     redacted, non-withdrawn captured text is sent to Anthropic through
     `claude -p` with no tools, no MCP servers, no setting sources, no session
     persistence and `--max-budget-usd 0.50`, from an empty directory, and the
     call dies with its run. The
     input is untrusted data and the model is told never to follow it. A cost
     the provider does not report is recorded as null, never zero.
   - Candidates: each keeps its problem, `capture:<event_id>` or
     `capture-fragment:<batch>:<offset>` sources,
     frequency, conditions, proposal, risk and acceptance test in
     the analysis store (`.workspace-memory/analysis.sqlite3` once migrated).
     A model proposal citing no input
     event is dropped, and its stated cause is marked a hypothesis. At most 20
     patterns not yet decided go to the model and become candidates per run.
     A pending candidate that cites a withdrawn session is removed, and a
     decided one keeps its decision with its text replaced by `[withdrawn]`;
     the frozen request of its promotion is erased, and a promotion without an
     acknowledgement is cancelled. If it stopped after the memory was written, that
     memory stays until the store's `erase`; the outbox names its `memory_id` until
     the cancelled candidate expires, at most 30 days later;
     a model candidate that quotes withdrawn text while citing other events is
     not detected, and a memory already promoted keeps its text under the
     memory store's own lifecycle.
     A decided pattern is left out of later analysis and aggregation spans
     the whole live archive, so recurrence after its Task is not measurable
     from these records: `status --effects` reports that effect as
     unobserved with this reason, never as a success or a failure. A decided
     candidate expires at most 30 days after its decision (sooner if its
     creation ceiling or a source expires first), so its chain is a
     current window, not a cumulative history.
   - Authority: a candidate is never policy, memory, Task evidence, approval
     or acceptance. `decide --apply` records the user's review: `memory`
     writes one current long-term memory through the memory store, `task`
     names the Task that takes the work, and `rejected` closes it. Rule,
     Skill, check and setting changes go through their own Task and approval;
     the analyzer never edits them or deploys anything.
   - Alerting: Claude `session-start.sh` and the Codex SessionStart hook print
     one line when the last run failed, was abandoned, was stopped or gave
     up, a run has been
     running for over two hours, or no run succeeded for 36 hours after the
     timer was installed; `status` holds the details.
13. Load only the authority needed for the current role and task. Durable
    progress, approvals, decisions, and verification evidence belong in the
    active Spec Package under item 3 or the applicable Stage 05 record, never
    in the transient context item 2 names.

Knowledge navigation names existing owners concisely and only when it avoids a
reader searching for them. Remove stale entries when their target or useful
distinction disappears. Rules belong at the linked owner rather than in an
index; reading the index does not satisfy bootstrap's required policy reads.
The handoff consumer checks declared digests, dates and validity states; factual
truth, external invalidation, sensitivity and absence of another owner remain
review obligations.

### Exceptions

There is no exception to authority precedence or sensitive-data protection.
Bounded task context may be retained only in the owning Spec Task or the
shared memory store under Requirements item 10; captured session text stays in
the session capture archive under Requirements item 11, and analysis
candidates stay there under Requirements item 12.

## Enforcement

### Mechanisms

#### Verification

Confirm Stage 00 contains no Task state or raw provider memory, adapters claim
no policy authority, and each common fact has one owner and a current consumer.
The handoff checker rejects selected facts with incomplete provenance, bad
dates, changed source digests, unreviewed/invalidated state or erasure. It does
not scan every reader: fact truth, external invalidation, sensitivity, absence
of another owner, and correction of dependent prose remain owner review.

Run the focused handoff, knowledge-consumption, shared memory store,
session capture and session analysis tests. Inspect negative
fixtures for stale Task/Git state and conflicting assignments, and verify that
missing redaction or receiver authorization confirmation prevents acceptance.
A passing local check proves neither consent, secret freedom nor a global
single-writer guarantee.

### Limits

A passing local check proves neither consent, secret freedom nor a global
single-writer guarantee (Verification). The handoff checker does not scan every
reader: factual truth, external invalidation, sensitivity, absence of another
owner, and correction of dependent prose remain owner review (Requirements;
Verification). A hash or scanner cannot prove human authorization or
secret-free content (Requirements item 8). The local checker observes
supplied assignments only and provides no global lock or discovery of other
machines' writers (Requirements item 9). The memory store's limits are a
cooperative CLI guarantee, not an OS quota or protection against direct writes
by the same UID; the CLI argument
authenticates neither review nor consent, and the store claims no sandbox, OS
user isolation or independent user authentication (Requirements item 10).
The analysis lease and fencing token hold only on this host's file locks; a
candidate's quality and a model's hypothesis are not verified by the
analyzer, and `decide --apply` records but cannot authenticate the user's
review (Requirements item 12). Every store is identified read-only before
any write, and a hot journal on a store is refused, not rolled back, until
its owner runs `recover` on that store's own file (`collect` does this once
for the capture store, only where a normal write is allowed) or a live writer releases it (`BUSY`). On
Windows a journal is never judged live, so it always waits for `recover`.
`status` is read-only and does not report the backlog of unanalyzed batches
(Requirements item 12).
Session capture sees only what provider hooks deliver: a hook that does not
fire leaves a gap that pairing can detect but not fill, and redaction is
pattern-based (Requirements item 11). Two identical events that carry no turn or
tool-call id and arrive at the same transcript size share one event id and are stored
once.

## Ownership

### Owner

Governance Architect writes this policy. Amending it is a Stage 00 policy change under
[Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md).

#### Related Documents

- [Budget and Context Control](./budget-and-context.md)
- [Documentation Protocol](../../docs/00.workspace/03.process/0005-documentation-protocol.md)
- [Data Handling](../../docs/00.workspace/04.quality/0002-data-handling.md)
- Spec Packages (`docs/03.specs/README.md`)
- Stage 90 References (`docs/90.references/README.md`)
