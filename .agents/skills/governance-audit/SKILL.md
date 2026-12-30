---
name: "governance-audit"
description: "Audit governance, documentation, scripts, templates, fixtures, and runtime surfaces against current authority and produce an actionable disposition. Use this Skill when a surface may hold a duplicate, obsolete, unowned, or conflicting artifact, when a deletion needs its consumers proven absent before it is safe, when ownership of a rule or a path has become ambiguous, when still-valid meaning in a temporary package, closed Spec or work note must move to its durable owner with its inbound links repaired, or when session-analysis memory candidates need a reviewed promote, route-to-Task or reject recommendation. Skill resource closure belongs to skill-package-conformance."
metadata:
  title: "Governance Audit"
  version: "5.3.3"
  type: "governance/skill"
  status: "active"
  owner: "Governance Architect"
  updated: "2026-12-29"
---

# Governance Audit

## Trigger

### When to Use

Audit governance, documentation, scripts, templates, fixtures, and runtime
surfaces against current authority and produce an actionable disposition.
Two recurring dispositions have their own steps: reconciling a document's
owner and promoting still-valid meaning out of temporary material (step 8),
and reviewing session-analysis memory candidates (step 9).

### When Not to Use

This Skill grants no authority to edit: a disposition recommendation does not
authorize the caller to edit another role's surface, and a read-only auditor
does not perform the removal that step 3 returns to its single current owner.
Skill resource closure and release retention are measured by
[Skill Package Conformance](../skill-package-conformance/SKILL.md); this Skill
consumes that report. A memory candidate's actual decision is the user's review
recorded through the memory tools, and memory tooling belongs to Platform
Engineer; this Skill only recommends.

#### Examples

- Representative: "`docs/00.workspace/06.maintenance/` and a closed Spec both
  describe the release freeze rule differently; find the current owner, move
  what is still true there and fix the links." This Skill applies (step 8).
- Near-miss: "Check that a Skill package still ships the script its
  `SKILL.md` tells the reader to run." That is a
  resource-closure question owned by
  [Skill Package Conformance](../skill-package-conformance/SKILL.md).
- Invalid: "Promote candidate 42 to memory and extend its expiry while the
  promotion is pending; it cites last month's closed Spec." A pending
  promotion extends nothing and a closed Spec is not a durable source;
  Failure Handling applies: recommend rejection or a Task route and record why.

## Procedure

### Steps

1. Inventory the surface from the repository rather than from memory. Each
   question below has one command that answers it, so two audits of the same
   surface reach the same numbers instead of each inventing a method. Select
   the questions the audit's question and impact need: for one document, compare
   it with its registered form
   and use `git ls-files` and `git grep`; for another named path, ask the question its
   kind raises (a script: its inventory row; a router or adapter:
   its routes; a removal: the links that point at it); use the other repository-wide
   commands only for
   a full governance audit the user asked for, a shared Registry or global
   contract change, or an impact you cannot bound. Record each unselected
   question as not applicable with its reason, and do not run an aggregate and
   its own leaf for the same input:

   | Question | Command that answers it |
   | --- | --- |
   | What is actually tracked here? | `git ls-files -- <path>` |
   | What still points at it? | `git grep -n -- '<name>'` |

   Treat generated counts and historical snapshots as observations, not
   authority.

2. When a finding concerns Skill resource closure or release/derived retention,
   consume [Skill Package Conformance](../skill-package-conformance/SKILL.md)
   evidence. Its missing output or incomplete stage stays unresolved here.
   Classify each finding as current, conflicting, duplicate, obsolete,
   unowned, or conditionally required. A classification carries the command
   output it came from, because "obsolete" and "nobody searched" look identical
   in a report that omits its evidence.
3. Return each disposition to its single current owner. That owner promotes
   still-valid meaning before an approved removal of a conflicting or duplicate
   source; a read-only auditor does not perform that mutation. Removal follows
   only once no kept document needs the removed source or Git history to be
   understood; Git stays the change and recovery tool, not a reading
   requirement.
4. Prefer deletion over aliases, redirects, ledgers, or frozen
   inventories. Use a Stage 98 Tombstone only for a proven continuing external
   route.
   Before an actual disposition, apply Document Lifecycle's candidate
   preconditions: ask the accountable owner about holds and both current and
   historical consumers; identify the exact committed source with `git log`
   and `git ls-tree`; use `git cat-file -e` to confirm the commit and blob
   exist, and `git fetch` then `git merge-base --is-ancestor <commit> origin/<branch>`
   to confirm that the fetched retained delivery branch (`dev` for maintenance
   documents) reaches the commit; restore that
   blob into an isolated temporary directory and compare its bytes with the
   preserved candidate. Refuse a missing or reflog-only source, a commit left
   only on a squashed or deleted branch, an unequal restore, or an unresolved
   consumer or hold. For an actual Git LFS pointer or submodule gitlink,
   compare the payload or referenced commit content, not the pointer. Record the observations and
   the current instruction's scope in the existing Task before removal.
   Follow the step order Document Lifecycle section 4 fixes, from
   acceptance to the regression and security checks.
   Preserve frozen originals and the temporary comparison result without
   treating a hash, role name or passing command as authorization. This
   procedure runs for a named disposition, never as an ongoing Archive gate.
   An authorized new lineage that removes trial material from the managed
   refs is the one exception to the reachability check: it keeps its own
   recovery copy until its result is confirmed, as
   [Removal](../../knowledge/glossary.md) states, so no kept document or later
   disposition depends on the removed commits.
5. Keep policies semantic, Skills procedural, Registry profiles structural,
   fixtures concern-based, and validators derived from current sources.
6. Assign affected links, indexes, adapters, tests and script inventory to their
   existing owners for the same logical change.
7. Refresh the step 1 checks affected by changed inputs, including any
   question left unselected in step 1 that the change now raises. Apply Quality Standards
   and Postflight to retained evidence and any broader profile the phase or
   uncertain impact requires; handoff alone adds no aggregate. Record actual
   commands and before/after observations in the Spec Task.
8. Document owner reconciliation. For each file in scope, compare its purpose,
   its owner and the content still current against the owner that
   [Documentation Protocol](../../../docs/00.workspace/03.process/0005-documentation-protocol.md)
   and the Registry assign. Leave a document already current and correctly
   owned untouched; repair only conflicting wording and a duplicated owner.
   When still-valid meaning sits in temporary material (a `.workspace/**`
   package, a closed Spec Package or a work note), return it to the durable
   owner to promote, then repair its inbound links with `git grep -n` so no
   kept document needs the temporary source or Git history to be understood.
   Keep the receiving document's Registry form and version rules; reconciling
   is never a rewrite from scratch. Removal of the temporary source follows
   step 4.
9. Memory candidate review. List current candidates with
   `python3 scripts/harness/session-analysis.py candidates`. For each, read its
   cited sources and expiry, then classify it against
   [Memory and Context](../../governance/memory-and-context.md): reject one that restates a current owner, carries a protected
   value, cites an expired, changed or Task-local source, or duplicates
   another candidate; route one that names work to its Task; recommend memory
   only for a reusable fact with no other owner and a named consumer. Before
   reading, confirm the store belongs to this workspace; a foreign or
   unreadable store is not reviewed. Return each recommendation with its
   evidence. The user's review is applied with
   `python3 scripts/harness/session-analysis.py decide --candidate <id> --to <memory|task|rejected> --apply`;
   without `--apply` the command only reports.

#### Inputs

- The user-approved scope and current Spec Task are known.
- Current Stage 00, applicable Architecture, Stage 99 Registry, and relevant
  runtime or Operations owners have been read.
- Existing worktree changes are identified and preserved. The audit scope names
  its revision, paths, decision owner and applicable resource/cancellation constraints; disposition
  recommendations do not authorize the caller to edit another role's surface.

#### Related Documents

- [Agent Governance Hub](../../README.md)
- [Document Lifecycle](../../../docs/00.workspace/03.process/0003-document-lifecycle.md)
- [Role Activation](../../governance/role-activation.md)
- [Spec-Driven SDLC](../spec-driven-sdlc/SKILL.md)
- [Rule Conformance Audit](../rule-conformance-audit/SKILL.md)
- Document Registry (`docs/99.templates/registry.json`)
- [Documentation Protocol](../../../docs/00.workspace/03.process/0005-documentation-protocol.md)
- [Memory and Context](../../governance/memory-and-context.md)
- [Skill Package Conformance](../skill-package-conformance/SKILL.md)

### Failure Handling

Stop when a deletion would discard an unpromoted current rule, overlap user
work, require new external authority, or leave ownership ambiguous. Report the
exact blocker instead of preserving all history by default.

Stop when a command selected in step 1 cannot run, and record which question
is therefore unanswered. Preserve completed findings when a command times out or
an actual resource limit ends the invocation, name the owner of the remaining question, and retry only after
a changed prerequisite within any applicable actual resource limit. An unanswered question is
not a clean result; a surface never searched is not evidence of absence.

For memory review, an expired candidate can no longer be decided or retried,
and a pending promotion extends nothing; report it expired rather than
re-dating it. When the memory or analysis store is foreign, locked or
unreadable, review nothing from it and name Platform Engineer for the
unanswered question. For owner reconciliation, an incomplete external
obligation is a blocker on that document, never a reason to delete it.

## Outputs

### Artifacts

This Skill produces classified findings, each carrying the command output it
came from, and a disposition returned to its single current owner. Step 8 adds
the durable owner chosen for each reconciled file and the changed inbound
links; step 9 adds one promote, route-to-Task or reject recommendation per
candidate with its evidence, and, once the user's review is applied, the
recorded decision.

### Handoff

Step 6 assigns affected links, indexes, adapters, tests and script inventory to
their existing owners, and step 7 records actual commands and before/after
observations in the Spec Task; handoff alone adds no aggregate.

## Verification

### Checks

Each claim carries the observation that proves it:

- "No unresolved consumer" means `git grep -n` for the removed name returns
  nothing outside the record of the removal itself.
- "One owner" requires concrete path/containment and handoff review against the
  canonical roles. Document shape and valid links alone do not prove it.
- "No compatibility route" means the diff adds no file, alias, or redirect
  carrying the retired name.
- "The checks pass" names the applicable checks, actual inputs and observations;
  an unchanged valid result is distinguished from a refreshed execution.

A claim without its observation is not a finding. It is the audit's own
opinion, and the next reader cannot tell the two apart.

### Limits

These observations settle only the claims made about the inputs read; they do
not establish that the governance surface has no finding outside those inputs.
