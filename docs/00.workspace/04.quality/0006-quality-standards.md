---
title: "Agent Quality and Safety Standards"
version: "9.4.1"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2027-01-01"
artifact_id: "WS-QUA-0006"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-quality-standard"
created: "2026-03-26"
---
# Agent Quality and Safety Standards

## Purpose

Define proportional correctness, safety, review, testing, and evidence
expectations for human- and agent-produced work.

## Scope

Applies to source, tests, documents, governance, runtime adapters, automation,
operations, and the evidence used for Spec, pull-request, release, or handoff
decisions.

### Exclusions

This policy does not redefine the human authorization points that
[SDLC Gates](../03.process/0011-sdlc-gates.md) owns, does not decide when checks run, which the
[Validation Lifecycle](0007-validation-lifecycle.md) stage allocation owns, does not decide what a review
must find or supply, which [Independent Review](0004-independent-review.md) owns, and does not own the
exact tables, values and states that Stage 99 owns; section 5 and the current
role-document evidence rule record these boundaries.

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Every change | 1. Evidence follows risk and change type | manual review | Minimum evidence for the change type (section 1) |
| R2 | Every current Task | 1. Evidence follows risk and change type | manual review | `Change kind` row (section 1) |
| R3 | Each change type | 1. Evidence follows risk and change type | the checks the change-type table names | Change-type table (section 1) |
| R4 | Check applicability | 1. Evidence follows risk and change type | none | none |
| R5 | Before work starts | 1. Evidence follows risk and change type | none | Owning Task record (section 1) |
| R6 | Application test and coverage obligations | 2. Testing and coverage | manual review | Coverage evidence (section 2) |
| R7 | Coverage evidence | 2. Testing and coverage | manual review of counts and threshold | XML or LCOV report (section 2) |
| R8 | A coverage report | 2. Testing and coverage | manual review | Preexisting candidate identity and file state (section 2) |
| R9 | Implementation and documentation Tasks | 2. Testing and coverage | manual review | RED, GREEN, REFACTOR evidence or exemption record (section 2) |
| R10 | Permanent tests, production scanners and new or changed checks | 2. Testing and coverage | manual review | Cited rule (section 2) |
| R11 | Retiring redundant tests | 2. Testing and coverage | manual review | Retained owner and equivalent assurance (section 2) |
| R12 | A requirement discontinued under current authorization | 2. Testing and coverage | semantic review its Review risk requires | Recorded disposition (section 2) |
| R13 | Validator changes | 2. Testing and coverage | manual review | Validator coverage measurement (section 2) |
| R14 | Safety baseline for all work | 3. Safety baseline | manual review | Recorded assumptions, residual risk, rollback and unavailable checks (section 3) |
| R15 | Checks, profiles and authorization points | 5. Verification and validation | none | none |
| R16 | Verification credit for a check | 5. Verification and validation | seeded break | Seeded-break result (section 5) |
| R17 | A check that cannot be triggered | 5. Verification and validation | none | Unreachable record with reason (section 5) |
| R18 | Claims about GitHub settings, hosted execution, human approval, or deployment | 5. Verification and validation | none | Actual evidence source (section 5) |
| R19 | A claim whose required evidence was not obtained | 5. Verification and validation | none | Owner and evidence still needed (section 5) |
| R20 | A KEEP disposition | 5. Verification and validation | manual review | Fitness evidence (section 5) |
| R21 | Validation composition | 5. Verification and validation | manual review | none |
| R22 | Check ownership across modes and trust boundaries | 5. Verification and validation | none | none |
| R23 | A wider test result covering a narrower request | 5. Verification and validation | none | Completed case IDs (section 5) |
| R24 | Validators, full validation and final handoff | 5. Verification and validation | the selected stack's checks | Final-input evidence (section 5) |
| R25 | Completing a work unit | 7. Completion | postflight control | Recorded check results; owning Spec Task (section 7) |
| R26 | Acceptance decisions and blocking observations | Current role-document evidence | manual review | Criterion Decisions table (Current role-document evidence) |
| R27 | A later PASS and Task meaning changes | Current role-document evidence | the review its Review risk requires | Resolves reference (Current role-document evidence) |
| R28 | Each criterion's acceptance decision | Evidence invariants | the review its Review risk requires | Mapped check results and review (Evidence invariants) |
| R29 | RED, negative-test and resolving observations | Evidence invariants | the review its Review risk requires | Evidence rows (Evidence invariants) |
| R30 | Changed scope, completed Tasks and obsolete content | Evidence invariants | manual review | Completed Task history (Evidence invariants) |
| R31 | Running checks for a change | Verification | the checks of the Validation Lifecycle stage table | Recorded outcomes in the owning Spec Task (Verification) |
| R32 | A tool-specific substitute check | Exceptions | manual review | Owning Spec record (Exceptions) |
| R33 | One run serving verification and validation | 5. Verification and validation | manual review | The criterion decision in the owning Task (section 5) |
| R34 | Executable diagnostic prefixes | 5. Verification and validation | manual review | Emitting module of the diagnostic (section 5) |

The text is canonical; `Where` names the item or section that states each rule.

#### 1. Evidence follows risk and change type

Every change must have evidence for the behavior or contract it affects. Do not
manufacture coverage, TDD, deployment, security, or hosted-enforcement claims
for a surface that does not exist.

Every current Task records one `Change kind` row in its Scope > Inputs and
Authority Ownership table. Use `behavior` when the Task changes executable behavior,
`documentation` when it changes only authored meaning or guidance, and
`mechanical` for a deterministic representation change that preserves meaning
and behavior. Classify the whole Task by its strongest effect; any executable
behavior change makes it `behavior`. The row names this document or another
current authority as its source. Execution items inherit the whole Task's
strongest change kind; splitting a Task into items cannot lower its evidence
obligation.

| Change type | Minimum evidence |
| --- | --- |
| Documentation or governance only | Relevant document, Registry, link, runtime, or workspace checks; review of authority conflicts |
| Implementation behavior | Reproducing or RED evidence, GREEN test result, REFACTOR review, and stack checks |
| CI or GitHub metadata | Workflow and metadata validators, local workspace check, and hosted evidence for hosted claims |
| Runtime, hook, or harness | Runtime contracts, deterministic replay where applicable, and workspace check |
| Security-sensitive | Scoped security checks, secret checks, threat/risk review, and workspace check |
| Operations | Procedure-specific verification, rollback route, and current incident or release evidence |

Applicability follows the declared project purpose and changed contract. The
base template repository validates its governance and delivery implementation.
Kubernetes, Docker, blog and Vault checks apply only when the corresponding
surface is active in the derived project and the changed inputs affect it.
Do not install or demand absent application tools solely to make an unrelated
stage look complete. An unavailable tool for an applicable check is incomplete
evidence, not a reason to relabel that check as not applicable.

Before work starts, record scope, prerequisites, expected commands, actual
resource constraints and cancellation/failure handling in the owning Task.
Mandatory attempt budgets or exhausted historical counters do not gate a
currently authorized handoff; explicit user cancellation and actual resource
constraints remain facts.
Do not require a work deadline, session time budget or final-verification
reserve approval. Elapsed time is an observation, not execution authority. The
non-executing profile plan exposes the selected leaves and required tools.
A changed classification or prerequisite invalidates the affected plan.

Document-only selection and document content checks are placed by
[Validation Lifecycle](0007-validation-lifecycle.md).

#### 2. Testing and coverage

The base template has no application coverage obligation before a derived
project declares an implementation stack. Once a stack is active, changed core
behavior requires appropriate unit and integration tests. A project that adopts
a coverage gate has its quality
owner declare the measured scope, risk, baseline, measurement environment and
line coverage threshold in its current policy or Task. No universal percentage
or stricter-only exception applies. With the gate, a missing threshold is incomplete
evidence; without it, no threshold is asked for. The gate is one of the project's own
checks; the recipes measure no
coverage.
A passing percentage does not replace behavior-boundary proof.

Coverage evidence must contain nonempty measured line counts in XML or LCOV.
XML uses `lines-valid` and `lines-covered`; LCOV uses complete `LF` and `LH`
records. Counts must be nonnegative, covered lines cannot exceed measured
lines, and the total measured count must be positive. Any declared rate and
the configured threshold must be finite and within their percentage bounds.
Compare measured counts before rounding for display. Rate-only XML and text
percentage summaries do not establish coverage evidence.
A report counts only when a producer wrote it during the current preparation
run, including one already at the configured path. Record
preexisting candidate identity and file state before execution; an
unchanged old candidate cannot establish production even if its timestamp is
in the future. A check of counts and threshold says nothing about the
producer, so accept its result only after a successful preparation.

Implementation Tasks record RED, GREEN, and REFACTOR evidence. An exemption
must state the reason, owner, alternate evidence, and human approval. Pure
documentation work records the applicable contract checks instead of fake TDD
or coverage evidence.

Regressions, including unit tests, bind the current contract. Prefer isolated
positive and negative cases that exercise a meaningful behavior boundary.
Every permanent test or production scanner needs a current requirement or
consumer, applicable inputs, and distinct assurance. A new or changed check cites
the current rule it enforces (a Stage 00 policy, Registry contract, Spec
criterion or ADR) in its docstring, description or owning Task. A test is never
the only statement of a rule and never creates one: an expectation that no
current contract states is unconfirmed until that rule's owner adds it, or the
expectation is removed. Retain a check for its
actual failure detection, not its historical presence. Evaluate these inputs
and its execution boundary before a keep, change or delete disposition.
Retire discarded-name absence assertions, completed-package live-state pins,
fixed inventory counts and live-corpus smoke tests when the selected canonical
leaf already checks their invariant. Record the retained owner and equivalent
assurance before removal; a test's age or name alone does not establish
redundancy. Preserve unique proof, tamper, recovery, lifecycle and boundary
checks and retained-provenance readers. Original
observations and historical evidence remain unchanged.

When the requirement itself is discontinued under current authorization,
record that disposition and remove its dedicated checker, callers and fixtures
without inventing a replacement obligation. Retired-name word bans, fixed Skill
counts and regex guesses about Archive instructions do not establish policy
meaning. Current Registry, runtime and path execution checks retain
their actual structural or behavioral contracts; they do not police arbitrary
prose. The semantic review its Review risk requires owns the remaining meaning
assessment.

For validator changes, measure the changed executable validator source against
the owning Task's approved coverage scope and threshold. That measurement does
not establish application coverage or reduce an applicable project threshold.

#### 3. Safety baseline

- Never store credentials, tokens, private keys, auth databases, shell history,
  unredacted sensitive logs, or private personal data in tracked or generated
  workspace files.
- Do not execute destructive, external, paid, publishing, deployment, or
  protected-branch actions without the applicable approval.
- Keep tracked references portable and do not expose machine-specific paths.
- Record material assumptions, residual risk, rollback, and unavailable checks
  explicitly.
- A skipped, unavailable, not-applicable, neutral or unknown check is not a pass.

#### 4. Review quality

The risk-proportional review a Task needs, its independence, evidence and
verdict limits are owned by [Independent Review](0004-independent-review.md).

#### 5. Verification and validation

Three words are used for three different things. A **check** is an observation
that reports a result and changes no state. A **profile** is a named set of
checks run together. The third term names the human authorization points
`SCOPE_GATE`, `AUTHORIZATION_GATE`, and `INTEGRATION_GATE`, which
[SDLC Gates](../03.process/0011-sdlc-gates.md) owns and this document does not redefine.

A check produces evidence for verification and, where required, an authorized
person's decision at one of those authorization points; it never reaches one
itself. Adding a check therefore adds no authorization
point, and a passing profile authorizes no lifecycle transition. Every other
document routes to these two definitions, and to
[SDLC Gates](../03.process/0011-sdlc-gates.md) for the authorization points, rather than
restating any of the three.

Verification checks conformance to a specified rule or contract. Validation
confirms that the result meets its intended stakeholder use. Commands such as
the selected stack's check commands, or the dev workspace validation command, provide verification despite the command name;
acceptance criteria in the owning Requirement or Spec provide the intended-use
validation basis.
One actual run may provide both verification and validation when it observes
both guarantees on the same input. The Task then cites that one Evidence row
for each purpose and states once, in the criterion decision, why it covers
each; the same check is not run again only to give the second purpose its own
row.

A check earns verification credit only once a deliberate break has shown it
reports. A check that has never failed is an untested claim about the tree
rather than evidence about it, and passing is the state it would hold either
way. A new or changed check is proved by a seeded break against an isolated copy
of the applicable input; preserve the user working tree. The seed asserts the
specific finding rather than that some finding appeared, and a quantified check
also asserts that its input was not empty. A seed the replaced code already
reported proves a restatement, not new coverage.

A check that cannot be triggered is recorded as unreachable with the reason,
not left to look proven. Recording it keeps the untriggerable case
distinguishable from the untested one, which is the same distinction the
skipped-check rule draws for a check that did not run.

Local command output does not prove GitHub settings, hosted workflow execution,
human approval, or deployment results. Capture each claim from its actual
evidence source.

A claim whose required evidence was not obtained is unverified. It is reported
with its owner and the evidence still needed, and is never written as PASS,
NOT_APPLICABLE, a confirmed gap or completion. It blocks a criterion that
requires that evidence until resolved.

KEEP is chosen only when a document's or implementation's fitness to the
current common target and to its real consumers is confirmed with evidence.
Acceptance still outstanding is recorded separately and is not a reason to
rebuild. A prior approval, adoption or merge never exempts a document from
reform, and a file's existence alone never settles KEEP.

Validation composition is leaf-owned. Each leaf declares its execution form,
required and optional binaries, and applicability condition in the
repository's one check list. Prerequisite checks derive only from the selected profile;
an optional, unavailable, or not-applicable leaf remains distinct from a pass.
Within one aggregate run, a normalized leaf identity executes at most once.
Identity follows the resolved executable and arguments or named adapter, not
only a job or profile label. That list owns membership; orchestration
must not define a second set of checks.

This uniqueness rule applies within the invocation. Command or setup text
normalized across workflows does not prove duplication across jobs, events,
trust boundaries, action inputs or environment. Phase ownership and actual
input relationships determine retirement; index, PR and generated-release
observations retain their distinct purposes and required checks. Commit,
pull-request, server build and deployment placement is owned by
[Validation Lifecycle](0007-validation-lifecycle.md). These distinct modes and trust
boundaries do not discharge one another; within each boundary the same purpose
and inputs have one check owner.

Executable diagnostic codes are grouped by prefix, and each prefix names one
semantic family whose owner is the module set that emits it. `DOC_` covers
document topology, identity, content and links, emitted by the document contract
modules such as `scripts/verify-fast.mjs`, `.agents/skills/doc-hygiene-auditor/scripts/audit-docs.mjs`,
`document_identity.py`, `identity_history.py` and `repository_contracts.py`.
`README_` covers README policy prose and index placement, emitted only by
`scripts/lib/document_validation.py`. `REG_` covers Registry shape and profile
resolution, emitted by `scripts/lib/registry_loading.py`, `registry_parsing.py`,
`registry_profile_parsing.py`, `registry_validation.py`, `registry_role_graphs.py`,
`registry_initial_status.py`, `document_diagnostics.py` and `identity_history.py`.
`FM_` covers frontmatter syntax and the native Skill envelope, emitted only by
`scripts/lib/frontmatter_parsing.py`. `ARTIFACT_` covers repository-wide artifact
identity uniqueness and path binding, emitted only by
`scripts/lib/repository_contracts.py`. `LIFECYCLE_` covers lifecycle snapshot
rules and status movement against `HEAD`, including relocation pairing, emitted by
`scripts/lib/lifecycle_types.py` and the modules that use it. A new diagnostic
joins its family's owner; it does not start a second owner for the same prefix.

A wider test result covers a narrower request only when actual completed,
successful case IDs include every requested case and the toolchain is bound.
Discovery alone proves no execution; a narrower-first run does not discharge a
wider suite, and `test` and `test:coverage` are distinct commands. This inclusion
rule does not enable validators to skip execution using a prior result.

Canonical validators remain read-only. The selected stack's complete check set remains
the direct complete applicable current-surface route when that scope is needed.
Final handoff requires applicable final-input evidence and
the review its Review risk requires, not a newly executed aggregate solely because work is being
handed off or a Task receipt changed. Retain valid leaf evidence, refresh the
affected checks, and use the complete applicable scope when impact cannot be
bounded.
Implementation regression is a separate run; [Validation Lifecycle](0007-validation-lifecycle.md) owns its authoring obligation and
conservative fallback. Prerequisites derive from selected leaves, so a document
check does not require the whole regression toolchain. Generated release trees,
committed publication candidates and hosted observations retain their distinct
required verification; source evidence cannot substitute for them.

#### 6. Check latency

Where checks run, how they are selected and shared, and their latency targets
are owned by [Validation Lifecycle](0007-validation-lifecycle.md).

#### 7. Completion

A work unit is complete only when:

- the final diff remains within approved scope and current authority;
- required focused checks pass and their results are recorded;
- no broken link, unresolved contradiction, deprecated compatibility surface,
  tracked secret, or temporary artifact remains;
- durable conclusions are incorporated into their owning current documents;
- the owning Spec Task, risks, rollback, and handoff state reflect the result;
- the applicable postflight control passes.

#### Current role-document evidence

The Task's Criterion Decisions table owns the single decision for each AC of the full Spec.
Evidence keeps its actual observation, requiredness, inputs and guarantee
apart from the decision, approval and deployment. Contributions from several
Tasks link as qualified evidence and create no competing decision. A required
FAIL, ERROR, NOT_RUN or CANCELLED observation, or a material review finding,
blocks completion until resolved. NOT_APPLICABLE and not-required rest on an
actual applicability or scope decision. A later PASS names the earlier
observation in Resolves, and the review its Review risk requires confirms that it observed the
same criterion, work unit and guarantee again. The command may differ, but
the meaning of that difference must be explained. A failed observation and
the PASS that resolves it stand in the same Task. A criterion decision may cite another
Task's evidence; a RED and GREEN pair cited that way counts only while that Task's
retained Git history can be read. Every earlier cell, its
order and the actual inputs and results are preserved. A full suite whose raw
result is FAIL is never written as PASS on the strength of a baseline
comparison or a partial refresh. Stage 99 owns the exact tables, values and
states, and a checker authenticates neither the truth of evidence nor consent.
For common-envelope Tasks, a concrete input/dependency description plus the
actual method, tool/configuration, result and location identifies the observation;
there is no universal separate full-commit or whole-corpus pin requirement.
An explicitly supplied Git identity still needs valid provenance. Unchanged
relevant inputs can retain valid evidence; a different HEAD alone does not prove
that those inputs changed. Frozen earlier records retain their original rules.
When the meaning of a current Task changes, the related verification and
review run again.

#### Evidence invariants

Each criterion has one acceptance decision: pending, accepted, rejected or not-required. Accepted requires successful mapped checks and the review its Review risk requires; a checkbox or authored word supplies neither. A not-required criterion needs an approved withdrawal or cancellation disposition.

An expected RED observation is FAIL with its reproduction context, not PASS. A negative test that observes its expected rejection records PASS and names that rejection in Evidence. A later PASS resolves an earlier observation only through `Resolves` with the review its Review risk requires; earlier rows stay unchanged.

Changing relevant scope, acceptance or input invalidates affected completion evidence. Preserve completed Task history and open a new Task for new work; do not reopen a completed Task to make old evidence appear current. Completion has no time-based grace window. Obsolete active content is merged or removed when its current replacement is ready; Git history supplies recovery. Structural checks cannot authenticate command execution, evidence truth or human consent; the review a Task's Review risk requires evaluates these claims within its stated limits.

### Exceptions

A tool-specific substitute is allowed when it checks the same changed behavior
and failure class and the owning Spec records why the normal check is
unavailable. A substitute cannot erase a failure, silently lower coverage,
waive human authorization, or claim evidence it did not produce.

#### Approval and Review

The owning Spec records a substitute, as Exceptions states, and a testing exemption
under section 2 states its reason, owner, alternate evidence, and human approval.

## Enforcement

### Mechanisms

A rule holds whether or not a check looks at it. Where no check does, the review the
change requires looks at the same point, and `scripts/project/checks.py`, where the
project has it, covers what the project selected.

#### Verification

Run the narrowest affected tests first, then the profile the Validation Lifecycle
stage table names for the point being reached.
For security-sensitive work also run the security checks the repository has selected.
Inspect the final diff and record actual pass, fail, skipped, and unavailable
outcomes in the owning Spec Task.

### Limits

A passing profile authorizes no lifecycle transition, and local
command output does not prove GitHub settings, hosted workflow execution, human
approval, or deployment results (section 5). A checker authenticates neither the truth of
evidence nor consent (Current role-document evidence), and structural checks
cannot authenticate command execution, evidence truth or human consent
(Evidence invariants). Whether one run covers both verification and validation
is not machine-enforced; review confirms the stated reason (section 5, R33).

## Ownership

### Owner

Governance Architect writes this policy. Amending it is a Stage 00 policy change under
[Approval Boundaries](0001-approval-boundaries.md).

#### Related Documents

- [Preflight](../../../.agents/governance/preflight.md)
- [Postflight](0005-postflight.md)
- [Validation Lifecycle](0007-validation-lifecycle.md)
- [Independent Review](0004-independent-review.md)
- [Approval Boundaries](0001-approval-boundaries.md)
- [CI/CD Workflow](../03.process/0001-ci-cd-workflow.md)
- [Formatting and Linting Ownership](../../../.agents/governance/formatting-and-linting.md)
- [SDLC Gates](../03.process/0011-sdlc-gates.md)
