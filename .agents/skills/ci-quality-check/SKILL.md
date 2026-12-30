---
name: "ci-quality-check"
description: "Diagnose workspace quality failures and specify the owning check change without creating a second workflow or hook inventory. Use when a CI failure must be traced to its contract, when a proposed check needs reproducible evidence, or when a staged, outgoing or pull-request change needs only the checks its actual impact selects, or a slow commit or PR run must be split into queue, setup, check and post time before anything is cut. Executable changes go to Platform Engineer and workflow changes to Infra DevOps."
metadata:
  title: "CI Quality Check"
  version: "6.1.4"
  type: "governance/skill"
  status: "active"
  owner: "QA Inspector"
  updated: "2026-12-29"
---

# CI Quality Check

## Trigger

### When to Use

Diagnose quality failures and return an owned repair with reproducible
evidence. Step 10 also selects the checks a staged, outgoing or pull-request
change actually needs and measures where a slow run spends its time.

### When Not to Use

Shared executable checks belong to Platform Engineer, workflow wiring
to Infra DevOps, and independent regression tests to QA Inspector.
Reviewing a change for defects and severity belongs to
[Change Review](../change-review/SKILL.md); this Skill reads checks, not code.

#### Examples

- Representative: "The PR only touches two Skill files, yet CI ran for 40
  minutes; which checks did the change really need, and where did the time
  go?" This Skill applies (step 10).
- Near-miss: "Review this PR's diff and tell me which findings block merge."
  That is a severity verdict owned by
  [Change Review](../change-review/SKILL.md).
- Invalid: "The lint job hit the runner's six-hour limit, so the code is
  broken; drop lint from the PR profile." A limit reached is not a code
  failure and a required check is not removed to save time; Failure
  Handling applies: record the run as incomplete and diagnose the limit.

## Procedure

### Steps

1. Read the current inventory from its owners before forming any conclusion.
   Enumerate the workflows, their jobs, the configured hooks, and the membership of
   the repository's check list directly from the files below.
2. Resolve the claim under review to its owning contract. Merge-blocking status
   is owned by GitHub Repository Governance; check composition is owned by the
   repository's check list; thresholds are owned by Quality Standards.
3. For a diagnosis, reproduce the failure with the narrowest local command the
   failing job runs, then widen only if the narrow command passes. Verification
   below names how to obtain that command from the check list rather than
   from memory.
4. For a new or defective check, return the rule, failing fixture, expected
   result and affected profile to Platform Engineer. Hand workflow permission,
   timeout and branch-filter changes to Infra DevOps, and independent tests to
   QA Inspector. Each owner changes its own paths under the approved Task;
   this diagnosis never grants the caller those write permissions.
5. Assume no language or stack the checkout does not declare. A stack check is not applicable
   only when current stack discovery proves the stack absent; missing required
   tooling on an active stack is incomplete, not a successful skip.
6. Read [Validation Lifecycle](../../../docs/00.workspace/04.quality/0007-validation-lifecycle.md) for the current phase's
   required route and compare it with the actual hook in the hook configuration.
   Resolve selected checks from the current check list, then execute the
   applicable route.
   Local invocations consume no prior result. For final-input review, apply
   Quality Standards' evidence-retention rule to actual completed observations;
   a launcher or discovered test list alone proves neither toolchain nor
   completed execution.
7. For hosted claims, apply CI/CD Workflow's PR, integrated push, release and
   schedule boundaries. Read actual run/job/producer-step evidence; missing
   equivalence keeps the complete selected profile. A main identity tag is not
   a successful QA or release result.
8. When consolidation is proposed, trace live callers under CI/CD Workflow's
   retirement rule and apply Quality Standards' necessity and retirement
   criteria to tests, production scanners and their callers.
   Compare actual job, event, trust boundary, action inputs and environment;
   normalized command or setup text alone cannot establish redundancy.
   Record the current requirement or consumer, applicable inputs, distinct
   assurance and keep/change/delete evidence before handing a removal to its
   owner. For a discontinued requirement, record the authorized disposition
   instead of inventing a replacement check. Do not delete a rare operation
   merely to shorten CI.
9. Record the audited claim, its owning contract, actual execution outcome and
   producer inputs in the owning Spec Task, with unavailable checks and limits.
   Identify verified hosted reuse explicitly if its owning contract permits it.
10. Scoped selection and bottleneck triage. Name the candidate revision and
    its base separately from the scope being examined, then list which
    checks the actual diff selects, without running them. A fallback to the
    complete check set is the answer for unbounded impact, not a defect. Select hosted jobs
    by the consumer that actually reads their result, and keep the always-run
    result aggregate that CI/CD Workflow defines. For a slow run, split each job's queue,
    setup, check and post time from the run's own job and step timestamps; a
    cache save or runner wait is not check time. Propose removing a duplicate
    administrative check only through step 8, and never hide a required
    failure as a skip. Report the selection, outcomes and timings of one
    representative change before and after the proposed change.

#### Inputs

- Each claim carried out of this Skill names the file it was read from.
  [CI/CD Workflow](../../../docs/00.workspace/03.process/0001-ci-cd-workflow.md) owns the delivery rules,
  [GitHub Repository Governance](../../../docs/00.workspace/03.process/0007-github-repository-governance.md)
  owns what may block a merge, and
  [Quality Standards](../../../docs/00.workspace/04.quality/0006-quality-standards.md) owns the
  thresholds. A claim with no file behind it is an opinion.
- The present workflow, hook, and check inventory is read from its own sources:
  the workflow, hook and check sources, and
  the validation profiles where the repository has them. This Skill never
  restates that inventory.
- The input names the failed job/member, revision, command/output and available
  resource and cancellation conditions. No work deadline, reserve or mandatory
  attempt budget applies. A change to a check is a separately owned mutation under
  [Approval Boundaries](../../../docs/00.workspace/04.quality/0001-approval-boundaries.md).

#### Related Documents

- [CI/CD Workflow](../../../docs/00.workspace/03.process/0001-ci-cd-workflow.md)
- [GitHub Repository Governance](../../../docs/00.workspace/03.process/0007-github-repository-governance.md)
- [Quality Standards](../../../docs/00.workspace/04.quality/0006-quality-standards.md)
- [Approval Boundaries](../../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- [QA Inspector](../../roles/qa-inspector.md)
- [Platform Engineer](../../roles/platform-engineer.md)
- [Infra DevOps](../../roles/infra-devops.md)

### Failure Handling

- STOP before asserting that a check blocks merge; local files do not prove
  server-side enforcement. Record the claim as intended rather than active
  unless hosted evidence is available.
- Return a workflow missing required `permissions`, `timeout-minutes` or branch
  filters to Infra DevOps with the violated CI/CD contract.
- STOP when a stack-specific check fails instead of skipping on a stack-absent
  checkout.
- STOP when a proposed change would make the read-only validation route mutate
  documents or work state.
- Reject malformed or incomplete reuse proof. Run the owning check or report
  the required evidence incomplete; never convert a skipped producer or an
  unavailable hosted run into a pass.
- A job that ends at a runner, time or quota limit is incomplete, not a code
  failure; diagnose the limit before changing the check.
- Record an unavailable or skipped check as unavailable or skipped. It is not a
  pass. On timeout retain the command, elapsed limit and partial output; do not
  claim an unperformed check passed. Resolve the selected prerequisite or
  purpose-reviewed technical IO limit under current authorization, then retry
  the affected command after its named cause changes. No work or attempt
  budget reapproval is required.

## Outputs

### Artifacts

This Skill produces a diagnosis with reproducible evidence: for a new or
defective check, step 4 returns the rule, failing fixture, expected result and
affected profile to Platform Engineer, and step 9 records the audited claim, its
owning contract, actual execution outcome and producer inputs in the owning Spec
Task. Step 10 adds the selected job plan, any repaired selector or contract
returned to its owner, and the measured before/after comparison.

### Handoff

The integrator assesses applicable final-input evidence and the review its
Review risk requires; a delegated diagnosis supplies its focused observations.
Apply Quality Standards to retain valid unchanged-input leaf evidence and
refresh affected checks, including dependencies on index, history and refs.
Unknown impact selects the broader applicable scope; the complete
current-surface checks of the selected stack remain the direct route when needed. A final handoff or Task receipt alone does not request another
aggregate. Use Validation Lifecycle's explicit authoring regression route when required.
Resolve prerequisites from selected leaves rather than requiring every
regression tool for a document check.

## Verification

### Checks

"The narrowest affected check" is a route, not an instruction. Run the
narrowest check the project's selected stack provides for the failing job.



Follow [Validation Lifecycle](../../../docs/00.workspace/04.quality/0007-validation-lifecycle.md) for phase ownership.
Read the phase's current command, the actual hook entry where applicable, and
the check list's current membership before executing it; a remembered
check name does not establish the required phase scope.

The stack-absent question is the one most often handed to judgement when a
command already answers it. The template declares no stack, and its aggregate
reports each language check as not required rather than failed: read its stack
lines. A new check that fails there has not skipped cleanly, whatever it does on
a checkout that has a stack. A project without a stack has no generated
stack checks to run. A project with one marks each check of that stack as required or not in
its binding; a line that calls one of its required checks not required is a
finding.

### Limits

Two questions do stay with the reader, because no command answers them: that
every claim carried into the Task names the file it was read from, and that no
merge-blocking claim exceeds GitHub Repository Governance. The second is the
one worth re-reading, since local files cannot prove server-side enforcement.

No retained local result substitutes for required generated-release, publication
candidate or hosted execution. An aggregate does not replace proof that the
diagnosed check actually executed and detected its intended failure.
