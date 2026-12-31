---
title: "Documents and Links"
version: "0.1.0"
type: "sdlc/task"
status: "in-progress"
initial_authorization: "SPEC-0003-TSK-0005"
owner: "Frontend Engineer"
updated: "2026-12-31"
layer: "specs"
artifact_id: "SPEC-0003-TSK-0005"
parent_ids: ["SPEC-0003-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
lifecycle: "draft"
---
# Documents and Links

## Scope

### Objective and Parent

WU5 of the [Plan](../plan.md): a person reads a document of the wiki, follows its links and comes back, and the whole package is checked. It proves AC-0004, AC-0011 and the parts of AC-0005, AC-0007 and AC-0012 that belong to the window.

#### Related Documents

- [Spec](../spec.md)
- [SPEC-0003-TSK-0004](tsk-0004-wiki-screens.md)

### Inputs and Authority

#### Ownership

The Frontend Engineer owns the code. The Product Manager and the System Architect own the documents that the closing changes.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | New behavior; high Review risk, because text of others is shown and leads out of the app | [Plan](../plan.md) |
| Plan authority and execution scope | Approved Spec and Plan, and the list of files of the web screens that the owner approved | [SPEC-0003-TSK-0001](tsk-0001-shared-https-client.md) |

#### Lifecycle Authorizations

| Artifact | Path | Approving instruction | Authority | Evidence |
| --- | --- | --- | --- | --- |
| SPEC-0003-TSK-0005 | This document, initial status `ready` | The approval that SPEC-0003-TSK-0001 quotes: "승인" (approved), which includes the start of the implementation | Repository owner | [SPEC-0003-TSK-0001](tsk-0001-shared-https-client.md) |

## Execution Log

### Work Performed

- 2026-12-31: The Spec said that no package was needed. That was wrong: the design system asks the app to install the parser of Markdown. The work stopped there. The request named `unified` 11.0.5, `remark-parse` 11.0.0, `remark-gfm` 4.0.1, `remark-rehype` 11.1.2, `rehype-slug` 6.0.0, `rehype-sanitize` 6.0.0 and `rehype-stringify` 10.0.1, and the correction of the Spec. The answer was "승인" (approved). The Spec is 1.1.0.
- 2026-12-31: 89 packages came in, with the licenses MIT or ISC, no script at installation and no known hole. No package that was there changed.
- 2026-12-31: `frontend/src/features/wiki/` got the document, the reader and the rewriting of links. A worker makes the text readable, so a document that needs too long stops after five seconds and is shown raw.
- 2026-12-31: Pictures of the built app under its content policy showed that the worker never worked: the build had chosen a version of one package that needs a page. A test now runs the built worker without a page. It failed before the correction.
- 2026-12-31: Nine defects were put into the corrected code, one at a time. The tests noticed eight. The test of the focus was made stricter and notices the ninth.

### Blockers and Decisions

- A link to the outside stands in the page as a mark of the app with the encoded address, never as the address. Otherwise the browser could look the server up, or save it from its menu, before a person said yes in the dialog of Windows.
- A text of HTML alone would look like an empty document, so it is shown raw. Blocks of HTML in other documents are left out, as the Spec says; that the reader is not told is our choice.
- The choice of package versions for a worker holds for the whole app. Two packages have such a version today, and neither changes the page.
- Known limit: the way back to an earlier document starts at its title, not at the place that was left.
- Known limit: a link to a heading that another document does not have opens that document at its top without a word.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0004, AC-0005, AC-0012 | WU5 | review | The first version, uncommitted | independent read-only reviewer | review | n/a | FAIL | [finding: stuck-following] a wait without end, [finding: dns-prefetch] real addresses in the page, [finding: context-menu-link] a link saved from the menu | true | none |
| EVD-0002 | AC-0004 | WU5 | automated | The built worker of the first version | vitest 5.1.2, vite 8.4.6 | `node node_modules/vitest/vitest.mjs run tests/worker.test.mjs` | 1 | FAIL | `document is not defined` | true | none |
| EVD-0003 | AC-0004, AC-0005, AC-0012 | WU5 | automated | The corrected version, uncommitted | vitest 5.1.2 | `node node_modules/vitest/vitest.mjs run` | 0 | PASS | 127 tests, run again after the last changes to two tests | true | EVD-0002 |
| EVD-0004 | AC-0004, AC-0005, AC-0012 | WU5 | review | The corrected version but for a path and a focus in two tests and a comment | the same reviewer | review | n/a | PASS | none that blocks | true | EVD-0001 |

### Resolution Links

EVD-0003 resolves the worker that did not work. EVD-0004 confirms the corrections of the first review.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0004 | undecided | pending | EVD-0003, EVD-0004 | The tests pass; the owner has not looked at the screens yet | none | Frontend Engineer | none |
| AC-0005 | undecided | pending | EVD-0003, EVD-0004 | The same | none | Frontend Engineer | none |
| AC-0007 | undecided | pending | none | To be tried in the development app | none | Frontend Engineer | none |
| AC-0011 | undecided | pending | none | To be tried in the development app | none | Frontend Engineer | none |
| AC-0012 | undecided | pending | EVD-0003, EVD-0004 | The words are proven; the owner has not looked yet | none | Frontend Engineer | none |

AC-0002, AC-0003, AC-0006 and AC-0008 to AC-0010 come from SPEC-0003-TSK-0004. Their rows follow with the closing of the package.

### Remaining Conditions

The hosted checks; the development app with the wiki of the example, which follows when the owner's try of an earlier build has ended; the look of the owner at the screens; the two promotions of the Plan and the verification links of REQ-0003. A later pull request brings the last three.

## Handoff

### Promotion Receipt

Not yet. PRM-0001 and PRM-0002 of the Plan follow with the closing of the package.

### Next Owner

The Frontend Engineer tries the development app, and the System Architect promotes the design.
