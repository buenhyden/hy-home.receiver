---
title: "Note Format"
version: "1.0.0"
type: "sdlc/task"
status: "completed"
initial_authorization: "SPEC-0001-TSK-0001"
owner: "Backend Engineer"
updated: "2026-12-30"
layer: "specs"
artifact_id: "SPEC-0001-TSK-0002"
parent_ids: ["SPEC-0001-PLAN-0001"]
scope: {"subject": "hy-home.receiver", "layer": "product"}
lifecycle: "draft"
---
# Note Format

## Scope

### Objective and Parent

WU2 of the [Plan](../plan.md): the text of a report becomes the text of a note of format 1, with its synchronized blocks and corrections. It decides AC-0013 and proves the text part of AC-0002. It reads and writes no file.

#### Related Documents

- [Spec](../spec.md)
- [First Task](tsk-0001-module-and-item-ids.md)

### Inputs and Authority

#### Ownership

The Backend Engineer owns this Task.

| Input | Required state | Source |
| --- | --- | --- |
| Change kind | Behavior; medium Review risk | [Quality Standards](../../../00.workspace/04.quality/0006-quality-standards.md) |
| Plan authority and execution scope | Approved Spec and Plan | [First Task](tsk-0001-module-and-item-ids.md), Lifecycle Authorizations and Integration Authorization, which cover the seven work units |
| Earlier receiver | Its note code at the approved commit, read only | The operator's private checkout on this PC |

## Execution Log

### Work Performed

- 2026-12-30: `note` (run IDs, note, blocks, corrections), `report` (lines, headings, items) and `text` (inert text, links). The tests came first and failed against an empty converter.
- 2026-12-30: A comparison program outside the repository gave random synthetic reports, addresses and mail lines to both receivers. The reports hold white space and line ends of every kind, composed and decomposed Hangul, emoji and other characters above U+FFFF, tables, fences, links and lines around each bound.
- 2026-12-30: The comparison was tested with five rules broken on purpose; it found each of them.
- 2026-12-30: The independent review of pull request 7 passed with corrections, and an automated security review found that the host of an address became the name of a link unescaped. New tests failed first, then the corrections followed. The comparison ran again on the corrected code.
- 2026-12-30: The review of these corrections found the same kind of gap behind the `?` and `#` of an address, and sensitive names behind an HTML entity. New tests failed first, then the corrections followed. The comparison showed that a first form of the entity rule was too wide, so it judged the decoded address then. An automated security review found that named entities still passed. Now every entity but `&amp;` is written as text, and the link opens the address that was checked.
- 2026-12-30: Pull request 7 merged into `main` as `7305b70` after the review, the checks and the approval.

### Blockers and Decisions

- Every rule with look-around sees only a few neighbouring characters, so it is written out. The standard `regex` package replaces `fancy-regex`: no search can end with a backtracking error, and no report is lost to one. Spec and Plan say so.
- Different on purpose, because the earlier receiver is unsafe there:
  - A host with characters such as a backtick, `$`, `{` or `*` would be active text as the name of a link. Only a plain host becomes a link; an IPv6 address stays text too.
  - An address keeps no `{`, `}` or backslash: `{{` is a template variable, and a backslash at the end keeps the address open.
  - Markdown reads HTML entities in an address, so `&amp;token=` opens as `&token=`. An address whose parameter name is sensitive after its last `;` becomes no link, and in any other address every entity but `&amp;` is written as text.
  - `replace_block` gives nothing when the block stands before the end of the front matter. The earlier receiver changes only the day there, and the correction would be lost. `insert_block` refuses such a note too, where the earlier receiver puts the block at the top.
- Known differences that stay, none of which a report is expected to hold:
  - The `url` package reads a path segment such as `C:` or `C|` before `..` in another way and refuses a host such as `xn--a.com`, which is no valid encoding. This changes the item ID and the link.
  - The `regex` package knows Unicode 16 and the earlier receiver Unicode 17, so a `#` or bold beside a character that is new in 17 is written differently.
- The operator approved Spec 1.1.0 and Plan 1.0.1 on 2026-12-30 with "승인", in answer to the question that named both. Spec 1.3.1 adds the rules for `{`, `}`, a backslash and entities, and `insert_block`; the operator approved it on 2026-12-30 with "승인", in answer to the question that named Spec 1.3.1 and the merge of pull request 7.
- `source_url` and `doc_modified` go into the note as they are. The contract document fixes their form, and the code that receives an item has to check it before it builds an `Export`.

## Verification Evidence

### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-0001 | AC-0002 | WU2 | automated | The tests with an empty converter | cargo 1.100.1 | `cargo test -p vault-receiver --test note_vectors` | 101 | FAIL | `modules/vault-receiver/tests/note_vectors.rs` | true | none |
| EVD-0002 | AC-0002 | WU2 | automated | This change: 12 cases with every step | cargo 1.100.1 | `cargo test -p vault-receiver` | 0 | PASS | `modules/vault-receiver/` | true | EVD-0001 |
| EVD-0003 | AC-0013 | WU2 | automated | 682,275 random synthetic inputs in four runs | Node 26.15.1 and a release build | comparison program with seeds 1, 22, 333 and 4444 | 0 | PASS | this PC only; no difference | true | none |
| EVD-0004 | AC-0013 | WU2 | automated | 23 unusual addresses | Node 26.15.1 and a release build | comparison program | 0 | FAIL | this PC only; the three known differences above | false | none |
| EVD-0005 | none | WU2 | automated | 17 lines of 200,000 characters that repeat one mark | a release build | comparison program with a clock | 0 | PASS | this PC only; each below 0.6 s | false | none |
| EVD-0006 | AC-0013 | WU2 | review | Pull request 7 at `f14a920` | independent read-only code reviewer | review | n/a | PASS | pull request 7; its corrections are in this change | true | none |
| EVD-0007 | AC-0013 | WU2 | automated | The new tests for hosts and for a broken front matter on the code of `f14a920` | cargo 1.100.1 | `cargo test -p vault-receiver` | 101 | FAIL | `modules/vault-receiver/` | true | none |
| EVD-0008 | AC-0002, AC-0013 | WU2 | automated | The same tests and the vectors on this change | cargo 1.100.1 | `cargo test -p vault-receiver` | 0 | PASS | `modules/vault-receiver/` | true | EVD-0007 |
| EVD-0009 | AC-0013 | WU2 | automated | 692,898 further inputs on the code of `f14a920` | Node 26.15.1 and a release build | comparison program with seeds 5, 66, 777 and 8888 | 0 | PASS | this PC only; no difference | true | none |
| EVD-0010 | AC-0013 | WU2 | automated | 1,205,112 inputs on this change | Node 26.15.1 and a release build | comparison program with seeds 11, 222, 3333 and 44444 | 0 | PASS | this PC only; 2,229 differ, each only by a link with a refused host | true | none |
| EVD-0011 | AC-0013 | WU2 | automated | Two characters that are new in Unicode 17 | Node 26.15.1 and a release build | comparison program | 0 | FAIL | this PC only; the known difference above | false | none |
| EVD-0012 | none | WU2 | automated | A report of 1 MiB with a heading and a source every few lines | a release build | comparison program with a clock | 0 | PASS | this PC only; 0.13 s | false | none |
| EVD-0013 | AC-0013 | WU2 | review | The code of `f14a920` | automated security review | review | n/a | FAIL | the host of an address was active text | true | none |
| EVD-0014 | AC-0013 | WU2 | review | Pull request 7 at `02f4e2d` | independent read-only code reviewer | review | n/a | FAIL | active text in the query of an address | true | none |
| EVD-0015 | AC-0013 | WU2 | automated | The new tests for the address on the code of `02f4e2d` | cargo 1.100.1 | `cargo test -p vault-receiver` | 101 | FAIL | `modules/vault-receiver/src/text.rs` | true | none |
| EVD-0016 | AC-0002, AC-0013 | WU2 | automated | All tests of the module on this change | cargo 1.100.1 | `cargo test -p vault-receiver` | 0 | PASS | `modules/vault-receiver/` | true | EVD-0013, EVD-0015 |
| EVD-0017 | AC-0013 | WU2 | automated | 1,343,670 inputs on this change, now with addresses that hold `{`, `}` and a backslash | Node 26.15.1 and a release build | comparison program with seeds 9, 98, 987 and 9876 | 0 | PASS | this PC only; 85,537 differ, each only by a rule that AC-0013 names | true | none |
| EVD-0018 | AC-0013 | WU2 | review | The code of `66d11db` | automated security review | review | n/a | FAIL | a named entity hid a sensitive parameter | true | none |
| EVD-0019 | AC-0013 | WU2 | automated | The new test for entities on the code of `66d11db` | cargo 1.100.1 | `cargo test -p vault-receiver --lib` | 101 | FAIL | `modules/vault-receiver/src/text.rs` | true | none |
| EVD-0020 | AC-0002, AC-0013 | WU2 | automated | All tests of the module on this change | cargo 1.100.1 | `cargo test -p vault-receiver` | 0 | PASS | `modules/vault-receiver/` | true | EVD-0018, EVD-0019 |
| EVD-0021 | AC-0013 | WU2 | automated | 1,306,608 inputs on this change | Node 26.15.1 and a release build | comparison program with seeds 12, 123, 1234 and 12345 | 0 | PASS | this PC only; 84,036 differ, each only by a rule that AC-0013 names | true | none |
| EVD-0022 | AC-0013 | WU2 | review | Pull request 7 at `c3d644b` | independent read-only code reviewer | review | n/a | PASS | pull request 7; the wording of AC-0013 follows its finding | true | EVD-0014 |
| EVD-0023 | AC-0002, AC-0013 | WU2 | automated | Pull request 7 at `990a81c` | GitHub Actions, windows-latest | `python scripts/project/checks.py run --stage pr` and the scan tests | 0 | PASS | Checks (windows) of pull request 7 | true | none |

### Resolution Links

EVD-0002 resolves the failure that the tests showed before the code existed. EVD-0008 resolves the failure of the tests that came with the corrections. EVD-0016 resolves the security review and the tests of the second corrections. EVD-0020 resolves the finding on entities and its test. EVD-0022 resolves the second review. EVD-0004 and EVD-0011 stay open as known differences.

## Acceptance Decision

### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AC-0013 | accept | accepted | EVD-0003, EVD-0004, EVD-0006, EVD-0008 to EVD-0023 | Every difference is one that AC-0013 names | QA Inspector | Backend Engineer | none |

### Remaining Conditions

None for this Task. WU4 adds a block only when the body holds the whole block of the first run. WU4 gives a code to the refusal of a note whose front matter has lost its end; the contract document describes `FRONTMATTER_CHANGED` more narrowly. The Task that reads the items of the queue checks `source_url` and `doc_modified` against the contract document before a note is made. WU4 decides AC-0002 with the state records.

## Handoff

### Promotion Receipt

This Task promotes nothing.

### Next Owner

The Backend Engineer goes on with SPEC-0001-TSK-0003.
