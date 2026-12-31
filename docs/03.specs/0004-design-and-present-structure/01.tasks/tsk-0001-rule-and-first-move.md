---
title: "Rule and First Move"
version: "1.0.0"
type: "sdlc/task"
status: "completed"
owner: "System Architect"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0004-TSK-0001"
parent_ids: ["SPEC-0004-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "draft"
---
# Rule and First Move

## Scope

### Objective and Parent

WU1 of the [Plan](../plan.md): every architecture document stands in the folder that its content belongs to, by a rule that says how content moves.

#### Related Documents

- [Spec](../spec.md)
- [Document Lifecycle](../../../00.workspace/03.process/0003-document-lifecycle.md)

### Inputs and Authority

#### Ownership

The Governance Architect owns the policies, the System Architect the two architecture folders, and Docs Governance the Registry and the guides of Stages 90 and 99.

Final candidate: `5cb774a412d109ec3ede0252b83edabb3bcad1c9`, the verified head of pull request 30.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | Policy change and move of documents | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Review risk | high: the meaning of a policy changes | [Independent Review](../../../00.workspace/04.quality/0004-independent-review.md) |
| Plan authority and execution scope | Approved Spec and Plan | Lifecycle Authorizations below |
| Sources | `docs/02.architecture/01.descriptions/0001-desktop-receiver.md` and `docs/02.architecture/02.decisions/0001-feature-modules.md` at `9548d7f` | `main` |

#### Lifecycle Authorizations

The owner asked for the move on 2026-12-31: "아키텍처 옮기기 먼저, 이후에 템플릿 개선점 등록 구현" (move the architecture first, then implement the registration of improvements to the template).

The owner was then asked, in Korean, whether to approve the changed policy with this Spec and its Plan, the two new documents, the changed Plans of SPEC-0002 and SPEC-0003, the removal of the one file with no reason to keep it separately, and, once review and checks pass, the acceptance of the result and the merge of pull request 30 into `main`. The answer on 2026-12-31 was "승인" (approved).

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0004 | `docs/03.specs/0004-design-and-present-structure/spec.md` | "승인" | Repository owner | EVD-0005, EVD-0008 |
| SPEC-0004-PLAN-0001 | `docs/03.specs/0004-design-and-present-structure/plan.md` | "승인" | Repository owner | EVD-0005, EVD-0008 |
| SPEC-0004-TSK-0001 | This document | "승인" | Repository owner | EVD-0005, EVD-0008 |
| WS-AD-0007 | `docs/00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md` | "승인" | Repository owner | EVD-0001 to EVD-0003, EVD-0008 |
| WS-ADR-0001 | `docs/00.workspace/02.architecture/02.decisions/0001-feature-modules.md` | "승인" | Repository owner | EVD-0001 to EVD-0003, EVD-0008 |
| SPEC-0002-PLAN-0001 | `docs/03.specs/0002-desktop-app-core/plan.md` | "승인" | Repository owner | EVD-0001 to EVD-0003, EVD-0008 |
| SPEC-0003-PLAN-0001 | `docs/03.specs/0003-wiki-reading/plan.md` | "승인" | Repository owner | EVD-0001 to EVD-0003, EVD-0008 |

#### Removal

| Item | Value |
| --- | --- |
| File | `docs/02.architecture/02.decisions/0001-feature-modules.md` |
| Source | The same path at `9548d7f`, reachable from `origin/main`; restored byte for byte (EVD-0004) |
| Executed by | System Architect, on the approval above |
| Hold | The owner was asked on 2026-12-31: no reason to keep it separately |
| Consumers | `PROD-ADR-0002`, the border test of the receiver, SPEC-0001, SPEC-0002 and SPEC-0003, all repaired (EVD-0006, EVD-0007) |
| Rollback | A commit that reverts pull request 30 |

#### Integration Authorization

The approval above covers the merge of pull request 30 into `main`, only when an independent review and the hosted checks pass.

## Execution Log

### Work Performed

- 2026-12-31: Policies, guides, the two new documents, links and the removal were drafted on a work branch before this package was written. The rule that a changed policy needs a Spec Package was named by the second review, after the first commits. Nothing of it takes effect before the package is approved and the branch merged.
- 2026-12-31: The owner approved the package. The two new documents went from draft to review and became active.

### Blockers and Decisions

- What did not move: the design of the wiki, because it is not implemented; the trial of 2026-12-30 in `PROD-ADR-0001`, because it is no present structure; `PROD-ADR-0002`, because SPEC-0003 is open.
- Versions: a policy or guide whose meaning or obligation changed is raised by a major version, a widened one by a minor and a corrected link by a patch version.
- Conditions for another look at a decision are only written where a source names them.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0001, AC-0002 | WU1 | review | `de8174a` | independent read-only reviewer | review | n/a | FAIL | five blocking findings | true | none |
| EVD-0002 | AC-0001, AC-0002 | WU1 | review | `cc8e4fe` | independent read-only reviewer | review | n/a | FAIL | one blocking finding: removal before acceptance | true | none |
| EVD-0003 | AC-0001, AC-0002 | WU1 | review | `b498fe0` | independent read-only reviewer | review | n/a | PASS | the open points and the text of the pull request, in which two points were corrected | true | EVD-0001, EVD-0002 |
| EVD-0004 | AC-0003 | WU1 | automated | The source at `9548d7f` and the removed file | Git | `git merge-base --is-ancestor 9548d7f origin/main`, `git show`, `cmp` | 0 | PASS | reachable from the fetched `origin/main`, equal byte for byte | true | none |
| EVD-0005 | AC-0001, AC-0002 | WU1 | review | `df39a0f` | independent read-only reviewer | review | n/a | FAIL | two blocking points: the order of acceptance, the work table of the Plan | true | none |
| EVD-0006 | AC-0003 | WU1 | automated | Every Markdown file of the repository but the forms of Stage 99, `0b5436d` | Python 3.14 | A script that opens the target of each relative link | 0 | PASS | no broken link | true | none |
| EVD-0007 | AC-0003 | WU1 | review | The difference of SPEC-0001 and of the Tasks of SPEC-0002 to `9548d7f` | Git, read by the author | review | n/a | PASS | links became identifiers, with new versions and dates; the Tasks did not change | true | none |
| EVD-0008 | AC-0001, AC-0002 | WU1 | review | `0b5436d` | independent read-only reviewer | review | n/a | PASS | small notes about versions and evidence, corrected afterwards | true | EVD-0005 |
| EVD-0009 | AC-0001, AC-0002, AC-0003 | WU1 | review | `5cb774a` | independent read-only reviewer | review | n/a | PASS | nothing to change in the files | true | none |
| EVD-0010 | AC-0003 | WU1 | automated | Pull request 30 at `5cb774a` | GitHub Actions, windows-latest | `python scripts/project/checks.py run --stage pr` and the script tests | 0 | PASS | run 52897491668, Checks (windows) | true | none |

### Resolution Links

EVD-0003 confirms the corrections of both earlier reviews, and EVD-0008 those of the third.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0001 | accept | accepted | EVD-0008, EVD-0009 | The owner answered "승인" on 2026-12-31 to the acceptance once review and checks pass; both have passed | Repository owner | System Architect | none |
| AC-0002 | accept | accepted | EVD-0003, EVD-0008, EVD-0009 | The owner answered "승인" on 2026-12-31 to the acceptance once review and checks pass; both have passed | Repository owner | System Architect | none |
| AC-0003 | accept | accepted | EVD-0004, EVD-0006, EVD-0007, EVD-0009, EVD-0010 | The owner answered "승인" on 2026-12-31 to the acceptance once review and checks pass; both have passed | Repository owner | System Architect | none |

### Remaining Conditions

None. The completed package stays in Stage 03, because nobody has authorized its removal.

## Handoff

### Promotion Receipt

| Promotion ID | Durable contract | Promoted to | Where | Target Commit | Consumer Updated | Verification Result | Accepted By | Residual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PRM-0001 | The two folders and the rule for moving an implemented design | `docs/00.workspace/03.process/0003-document-lifecycle.md` | Section 7, Moving an implemented design | `5cb774a412d109ec3ede0252b83edabb3bcad1c9` | yes | PASS | Governance Architect | none |
| PRM-0002 | The present structure of the app | `docs/00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md` | The whole document | `5cb774a412d109ec3ede0252b83edabb3bcad1c9` | yes | PASS | System Architect | The design of the wiki stays in `PROD-AD-0001` |
| PRM-0003 | One crate for each feature | `docs/00.workspace/02.architecture/02.decisions/0001-feature-modules.md` | The whole document | `5cb774a412d109ec3ede0252b83edabb3bcad1c9` | yes | PASS | System Architect | `PROD-ADR-0002` stays until SPEC-0003 is completed |

Sources: `docs/02.architecture/01.descriptions/0001-desktop-receiver.md` and `docs/02.architecture/02.decisions/0001-feature-modules.md`, both at `9548d7f`. The second is removed. What did not move, and why, is under Blockers and Decisions.

### Next Owner

The Backend Engineer goes on with SPEC-0003, whose completion follows the new rule.
