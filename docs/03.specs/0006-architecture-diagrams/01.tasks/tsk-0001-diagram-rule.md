---
title: "Diagram Rule"
version: "1.0.0"
type: "sdlc/task"
status: "completed"
owner: "Governance Architect"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0006-TSK-0001"
parent_ids: ["SPEC-0006-PLAN-0001"]
initial_authorization: "SPEC-0006-TSK-0001"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "draft"
---
# Diagram Rule

## Scope

### Objective and Parent

WU1 of the [Plan](../plan.md): the policy states where a diagram stands and who keeps it.

#### Related Documents

- [Spec](../spec.md)
- [Documentation Protocol](../../../00.workspace/03.process/0005-documentation-protocol.md)

### Inputs and Authority

#### Ownership

The Governance Architect owns the policy, and Docs Governance the Registry.

Final candidate: `a1e72ae0b80ae5ec6ec3bc357e1164e08f5dc9a5`, the verified head of pull request 32.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | Policy, an added obligation for new diagrams | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Review risk | high: a changed policy | [Independent Review](../../../00.workspace/04.quality/0004-independent-review.md) |
| Plan authority and execution scope | Approved Spec and Plan | Lifecycle Authorizations below |

#### Lifecycle Authorizations

On 2026-12-31 the owner was shown the rule in Korean: the files stand only in `03.diagrams` of the architecture folder, the kind of diagram decides its place in the document, a decision holds none, a pull request that changes the structure corrects the diagram, and no automatic check comes before the first diagram. The owner was asked whether to put it into the documentation policy with a small pull request and to merge that into `main` once review and checks pass. The answer was "승인" (approved). The Spec and the Plan state this content. Three clarifications were added and named to the owner afterwards: the words win over a diagram, a diagram in a policy stands with the rule that it shows, and the owner of a document owns its diagrams.

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0006 | `docs/03.specs/0006-architecture-diagrams/spec.md` | "승인" | Repository owner | The question and answer above |
| SPEC-0006-PLAN-0001 | `docs/03.specs/0006-architecture-diagrams/plan.md` | "승인" | Repository owner | The question and answer above |
| SPEC-0006-TSK-0001 | This document | "승인" | Repository owner | The question and answer above |

#### Integration Authorization

The approval above covers the merge into `main`, only when an independent review and the hosted checks pass.

After the merge the owner was asked, in Korean, whether to accept the rule (SPEC-0006) as completed. The answer on 2026-12-31 was "승인" (approved).

## Execution Log

### Work Performed

- 2026-12-31: The rule was written into section 2 of the Documentation Protocol.
- 2026-12-31: After the first review a restriction to one file format, which nobody had approved, left the rule, and the list of folders in Document Language and Naming names `03.diagrams`.

### Blockers and Decisions

- The section names of the table are those of both forms of an Architecture Description, so no form changes.
- Versions of both policies: a minor one, because a rule or a folder was added and no earlier one changed.
- No independent review of the final head is recorded. EVD-0002 covers the corrected version before its commit, and the executor compared the change of the final head with it before the merge.
- This Task closes after its merge and in another pull request, because the owner was asked to accept the result only then.
- The first diagram registers its path and widens the write scope of the System Architect, which names the two present folders.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001 | WU1 | review | The first version, uncommitted | independent read-only reviewer | review | n/a | FAIL | the list of folders, a file format nobody approved, a missing key | true | none |
| EVD-0002 | AC-0001 | WU1 | review | The corrected version, uncommitted | independent read-only reviewer | review | n/a | PASS | the place of brackets and the Promotion Map, corrected afterwards | true | EVD-0001 |
| EVD-0003 | AC-0001 | WU1 | automated | Pull request 32 at `a1e72ae` | GitHub Actions, windows-latest | `python scripts/project/checks.py run --stage pr --installed`, the script tests and the Skill tests | 0 | PASS | run 52904724445, Checks (windows) | true | none |

### Resolution Links

EVD-0002 confirms the corrections of the first review.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0002, EVD-0003 | The owner answered "승인" on 2026-12-31 to the acceptance; review and checks have passed | Repository owner | Governance Architect | none |

### Remaining Conditions

None. The completed package stays in Stage 03, because nobody has authorized its removal.

## Handoff

### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PRM-0001 | Where a diagram stands and who keeps it | `docs/00.workspace/03.process/0005-documentation-protocol.md` | Section 2, "Architecture diagrams" | `a1e72ae0b80ae5ec6ec3bc357e1164e08f5dc9a5` | yes | PASS | Governance Architect | none |

### Next Owner

The System Architect follows the rule with the first diagram.
