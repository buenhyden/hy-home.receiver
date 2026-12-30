---
title: "Validation Lifecycle"
version: "1.4.10"
type: "governance/rule"
status: "active"
owner: "Platform Engineer"
updated: "2026-12-30"
artifact_id: "WS-QUA-0007"
scope: {"subject": "Project-Template", "layer": "workspace"}
lifecycle: "active"
kind: "ws-quality-standard"
created: "2026-12-01"
---
# Validation Lifecycle

## Purpose

State in one place when each check runs across author, commit, push, pull
request, merge and release, why that stage needs it, and when an earlier
observation may be reused instead of run again.

## Scope

Applies to every local, hook, hosted and release invocation of the
repository's validation profiles and checks, and to the evidence those
invocations leave for a Task, pull request, handoff or release.

### Exclusions

It does not decide what evidence a risk or change type needs or how checks
compose, which
[Quality Standards](0006-quality-standards.md) owns, or what a review must find, which
[Independent Review](0004-independent-review.md) owns; hosted job structure, trust
boundaries, coverage and the result aggregate, which
[CI/CD Workflow](../03.process/0001-ci-cd-workflow.md) owns; branching, commits,
pull requests and merge conduct, which
[Git Workflow](../03.process/0006-git-workflow.md) owns; tool availability, which
[Environment Readiness](../05.environment/0002-environment-readiness.md) owns; or
the release operating steps, which
[Stage 05 Operations](../../05.operations/README.md)
owns.

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Each point in the stage table | Stage table | the checks and profiles the table names | Owning Task record (Stage table) |
| R2 | Allocating a check to a stage | Allocation | none | none |
| R3 | A check that runs after an action has completed | Allocation | none | none |
| R4 | Authoring regression | Selection | `bash scripts/ws.sh test` in an initialized project | none |
| R5 | Commit and PR stage selection | Selection | `scripts/project/checks.py` in a project that has it, manual review elsewhere | Stage plan, where one applies (Selection) |
| R6 | A changed-impact result | Selection | manual review | none |
| R7 | A change confined to ordinary current governed Markdown | Selection | manual review | none |
| R8 | Integrated pushes and retiring a check producer | Allocation | none | none |
| R9 | Final-input evidence across handoffs | Evidence reuse | integrator | none |
| R10 | A failed or unavailable required check | Exceptions | none | Prospectively recorded exception (Exceptions) |
| R12 | Document content checks and the classification of a Markdown document | Selection | manual review | none |
| R13 | Shared preparation in one invocation | Selection | none | Retained diagnostics (Selection) |
| R14 | The changed-input route | Selection | manual review | none |
| R15 | Local invocations and retained evidence | Evidence reuse | manual review | Owning Task input relationship (Evidence reuse) |
| R16 | Check latency targets | Latency | none | none |
| R17 | A measured latency regression | Latency | none | Owning Spec Task record (Latency) |
| R18 | Speed versus correctness | Latency | none | none |
| R19 | Verifying the lifecycle | Verification | manual review | Recorded actual executions (Verification) |
| R20 | First-commit and corrupt-ref baseline | Selection | none | none |

The text is canonical; `Where` names the item or section that states each rule.

#### Stage table

Verification has one owner at each stage. The table allocates different
questions to their necessary inputs and trust boundaries; it does not reuse an
unproven PASS from another run.
[Quality Standards](0006-quality-standards.md)
owns applicability and coverage evidence. The
repository's one check list owns exact leaf membership.

| Point | Required check | Why this stage |
| --- | --- | --- |
| Before execution | Record purpose, changed surfaces, prerequisite plan, actual resource constraints and cancellation/failure handling in the owning Task; no work deadline or verification-reserve approval | Later checks need a declared scope to select against |
| While authoring | Meaningful affected negative/boundary regressions for changed behavior; the whole regression suite supplies broader acceptance only when that scope or unknown impact requires it | Only the author sees behavior change before it is committed |
| Local ordinary Markdown authoring | Common read-only diff hygiene plus profile/shape, document relationships, links and lifecycle checks; no implementation regressions solely because prose changed | Prose changes document contracts, not executable behavior |
| Commit | Always-run `scripts/project/checks.py` in a project that has it; final-index lint/format is read-only on staged bytes/configuration, and changes require explicit writer then restaging | The final index is a different input from the worktree, and author-stage evidence cannot certify it |
| Commit message | The `commit-msg` hook on the actual message file, using the grammar in `.cz.toml` | The message exists only at this point |
| Push | Commit/PR grammar, delivery metadata and current-input checks or security observations applicable to that delivery; no unconditional application suite after commit and no separate selection over the outgoing range | A push adds delivery metadata, not new source: each outgoing commit's staged tree was selected at commit, and a local hook can be skipped, so the PR's base-to-candidate selection is the gate for any change the commit stage did not verify |
| Pull request to `dev` or `main` | Changed-impact verification, including selected read-only format/lint checks, workflow security lint (`actionlint`/`zizmor`), the security checks the repository has selected, and the affected tests for impacted code or test changes, using a validated PR-base-to-candidate comparison in an isolated ephemeral job, including repository-confined document links, plus advisory PR review triage, the semantic review its Review risk requires, and human integration authorization; CI/CD Workflow owns coverage and the result aggregate | The candidate is untrusted and compared against its exact base |
| Integrated `dev` or `main` push | Operational metadata and authorized release/tag operations only; no repetition of authoring or PR QA | The merged input was already verified as the PR candidate |
| Final handoff | Integrator reviews applicable final-input evidence and the review its Review risk requires, retains valid unchanged-input leaf results, and refreshes affected checks; unresolved impact selects the complete applicable scope through the selected stack's complete check set | The integrator owns the final input as a whole |
| Release preparation and publication | Strict verification of the exact release candidate, and its read-only format/lint before publishing; the release procedure in Stage 05 owns the steps | Generated release bytes are a different input from the authoring tree |
| Applicable server build or deployment | Read-only format/lint validation of the selected candidate before build or deployment; one consuming check owner for the same purpose, inputs and trust boundary | The consumer must verify the bytes it consumes |
| Security review after a change is integrated | Independent purpose-specific security observations with their own prerequisites | Security purpose and scanner differ from delivery checks |

#### Allocation

Each necessary observation has one stage, input and accountable owner. The
authoring acceptance result belongs to the implementation change, not each
commit containing its documentation. Relevant executable or contract changes
invalidate affected evidence; run the affected checks again. A whole suite is
not repeated merely because a commit, push or handoff occurred.

The before, during and after phases of a commit, push, PR or merge, the SDLC
stages and the numbered document Stages are separate axes; one never implies
another. A check that runs after an action has completed observes it. It
records evidence and can hold later delivery, but it never claims to have
blocked the completed action.

An integrated push to `dev` or `main` does not schedule another copy of already
allocated QA merely because integration produced a push event. A changed input,
a different security purpose, a separate scanner, version or scope, or a
required integration observation remains an independent obligation. A check
producer is removed only while its consumer conditions and failure propagation
remain satisfied; declaring two checks equivalent does not prove input or tool
equivalence.

#### Selection

In an initialized project, the direct authoring regression route is
`bash scripts/ws.sh test`. Known ordinary document changes select their applicable
document and common checks; known implementation changes use affected
regressions, while unknown authoring impact retains broader acceptance. Commit
and PR fallback remains bounded to those stages and does not schedule that
suite. Current-surface final validation and authoring regression answer
separate questions.

Commit and PR stages select the affected static or contract checks for their
current inputs. Unknown classification expands to the complete applicable
stage scope or reports a blocker; it must not silently omit an obligation.
An ordinary-document-only PR selects document content checks and common
diff/style/commit observations at their existing stages; application verification
and coverage report not applicable for that impact. Common PR style checks
include code-style hygiene and Markdown linting; these do not select an
application suite. Ambiguous, authority or implementation changes retain the
conservative stage scope. An explicit generated release candidate is a distinct
input and retains strict release verification. A stage plan, where the repository has one, identifies its
base, changed paths, selected checks and required tools before execution. Document-link
validation follows the document content checks below.

A commit-stage check with `--base HEAD` on an unborn branch selects its staged
tree against an empty prior input. A corrupt or unreadable ref is not an unborn
branch and fails closed, as does a `--base` that does not resolve to an existing
commit. The identity check reads only the committed Registry and the committed
artifact IDs at `HEAD`; earlier commits and other refs are not read. An unborn
branch or an uncommitted bootstrap has an empty identity baseline, and a `HEAD`
tree without a Registry is empty too. A committed Registry at `HEAD` that is
unreadable or invalid leaves the identity baseline unavailable, and no unused gap
is inferred from it.

A change confined to ordinary current governed Markdown takes the changed-impact
route at every stage and on every branch, including `main` and derived
workspaces.

A changed-impact result supplies only its declared focused evidence. It waives no
aggregate or release validation, certifies no uninspected index, commit, PR
candidate, generated skeleton or release asset, and establishes no trusted
reuse by another process, host or CI run. The selector accounts for additions,
deletions, renames and relevant untracked input; path uncertainty cannot prove
an input unaffected.

Local document content checks cover four concerns: Registry profile and shape,
document relationships, links, and lifecycle/status consistency. Relationship
checks cover identity, parent and package relationships, acceptance references
and other declared document dependencies. Exact leaves belong to the repository's
check list. The repository-confined document-link leaf applies in local CLI, hooks
and isolated Actions checkouts. Its source and target enumeration rejects
outside paths, unsafe links and unsupported file kinds before reading; it
fetches no network destinations. Actions presence is not an applicability
exemption, and a missing applicable link check remains incomplete evidence. A document serving as executable configuration, authority or
generated distribution input is classified by that role; a Markdown suffix
alone cannot exclude its affected contract checks. Common style checks include
read-only formatting and linting for the selected document inputs; they do not
activate application tests or coverage.

One invocation may share read-only preparation and parsed input only while
its repository, Git context, contract and input bytes remain the same. Such
sharing is not a cached verification verdict and must not cross invocations
or isolated fixture inputs. Unavailable preparation retains its diagnostics.

The changed-input route selects canonical leaves by declared stage, current
Registry, dependency classification and project applicability. Author input is
the worktree against an explicit Git base; commit input is the final staged
index and its configuration, and PR input is the validated candidate checkout.
The executable plan and consuming checks bind the same input. A temporary
canonical checkout may materialize staged input without mutating source/index. Unknown
classification follows the stage selection above. A stage must not silently omit checks or
expand ordinary prose into an unrelated implementation suite. Its plan explains
selection, fallback and prerequisites without executing checks. This policy remains the single owner of when checks run.

#### Evidence reuse

The integrator applies the final-input evidence rule of
[Quality Standards](0006-quality-standards.md) across handoffs. Neither final
handoff nor a Task receipt alone requires a new aggregate. Actual index,
history or ref changes invalidate checks that consume those inputs even when
source bytes are unchanged; refresh those checks rather than relabeling their
earlier result. Unknown impact retains the broader applicable scope. Generated
release bytes and the materialized release tree are different inputs from the
authoring tree and require their own verification.
[CI/CD Workflow](../03.process/0001-ci-cd-workflow.md) owns hosted trust boundaries
and the single SemVer tag/Release producer.

Local invocations run the selected canonical checks directly and consume no
persistent PASS cache. Final-input review may retain actual completed leaf
evidence whose relevant inputs remain unchanged. The owning Task records the
observed input relationship and the review its Review risk requires: source and candidate bytes,
validator modules, toolchain and configuration, and the Git index, history and
refs wherever that check consumes them. Compare these dependencies with the
actual final inputs; unchanged source files alone do not establish unchanged
Git-dependent evidence. Refresh affected checks after a dependency changes.
Missing or unavailable proof requires fresh execution; uncertain impact selects
the broader applicable stage scope or leaves an actionable blocker. A Task
receipt or handoff alone does not invalidate unrelated observations. This
evidence assessment neither creates a result cache nor discharges required
execution at a different stage, input or trust boundary.


#### Latency

Feedback speed is a property of where a check runs, not a target every check
must meet. Two of the numbers below are sourced and one set is this
repository's own decision; they are kept apart on purpose.

- Sourced: DORA's continuous-integration guidance states that a commit's
  automated tests should give feedback "in a few minutes", with "an upper
  limit of about 10 minutes", and that longer acceptance and performance work
  belongs in later pipeline stages rather than the commit path. The hosted
  required checks are held to that.
- Not sourced: pre-commit publishes no hook-latency figure. Any second-level
  local target here is therefore a repository decision, and is written as a
  direction rather than an enforced threshold: the commit path should stay in
  seconds, the work-unit path in tens of seconds, and the handoff path may
  take minutes.

Latency is not a check and has no threshold that fails a run. A measured
regression is recorded in the owning Spec Task with the command, the input,
and the environment, because a number taken on a different tree or a
contended host is not comparable to one that is not.

Correctness is never traded for speed. A check is not narrowed, skipped, or
moved to a later stage to meet a latency figure; it is narrowed only when the
narrower input still answers the same question.


### Exceptions

A failed or unavailable required check remains incomplete unless the governing
authority permits a scoped, prospectively recorded exception under
[Approval Boundaries](0001-approval-boundaries.md). Preserve actual hosted outcomes;
a local result supplies no hosted PASS or permission to bypass server
protection. Historical task-specific merge exceptions stay in their original
Task and grant no standing exception to future work.

#### Approval and Review

The governing authority that permits the exception approves it before use, as Approval
Boundaries requires.

## Enforcement

### Mechanisms

The commit and commit-message
hooks and the hosted PR checks enforce the stage
table where they run; the integrator enforces final-input evidence.

#### Evidence

The owning Task records each actual execution with its stage, input and result,
the stage plan where one applies, and any prospectively recorded exception.

#### Verification

Confirm that each executed check matches the stage table for the candidate's
actual inputs and that reused evidence still binds those inputs. Record actual
affected or aggregate executions without inventing a new run for retained
evidence.

### Limits

A local result supplies no hosted PASS (Exceptions).
Rules with `none` in the Enforcement column are conduct rules
that no tool enforces.

## Ownership

### Owner

The Platform Engineer is accountable for this policy; Governance Architect writes it.
Amending it is a Stage 00 policy change under [Approval
Boundaries](0001-approval-boundaries.md).

#### Related Documents

- [Quality Standards](0006-quality-standards.md)
- [Independent Review](0004-independent-review.md)
- [Postflight](0005-postflight.md)
- [Git Workflow](../03.process/0006-git-workflow.md)
- [CI/CD Workflow](../03.process/0001-ci-cd-workflow.md)
- [Environment Readiness](../05.environment/0002-environment-readiness.md)
- Operations procedures (`docs/05.operations/README.md`)
