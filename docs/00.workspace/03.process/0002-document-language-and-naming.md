---
title: "Document Language and Naming"
version: "1.9.0"
type: "governance/rule"
status: "active"
owner: "Docs Governance"
updated: "2026-12-31"
artifact_id: "WS-PRC-0002"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-process-policy"
created: "2026-12-01"
---
# Document Language and Naming

## Purpose

Keep the prose language of each governed document matched to its actual readers,
and keep folder and file names classifying without ever issuing or changing an
identity.

## Scope

Applies to the prose language of governed Markdown, form explanations and
author-prompt comments, the language of a file no Registry profile resolves, the
numbered layout of folders under `docs/`, and the names of folders and entity
documents.

### Exclusions

The Registry's `prose_language` and `en-first` declarations realize the language
rule per profile and may not contradict it, except for the one path section 1 names. Identity allocation and the Registry
owner-ID rules belong to the [Documentation Protocol](0005-documentation-protocol.md).
Link rules belong to [Document Links](0004-document-links.md).

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Prose language of profile-resolved documents | 1. Prose language | Registry `ko-first` and `en-first` declarations | none |
| R2 | A file that no Registry profile resolves | 1. Prose language | none (no prose check reads these files) | none |
| R3 | The scope of the language rule | 1. Prose language | none | none |
| R4 | Form explanations and author-prompt comments | 1. Prose language | semantic review (section 1) | none |
| R5 | Explanations in two languages | 1. Prose language | none | none |
| R6 | Numbered folder layout under `docs/` | 2. Folder layout and names | manual review | none |
| R7 | Legacy paths | 2. Folder layout and names | `scripts/lib/policy_paths.py` (section 2) | none |
| R8 | Vocabulary tables | 1. Prose language | manual review | none |
| R9 | File names | 2. Folder layout and names | manual review | none |

The text is canonical; `Where` names the item or section that states each rule.

#### 1. Prose language

The `prose_language` of the selected Registry profile sets the prose language, and the
language follows the reader, not the folder. The reader test is one question: does a
person read the document to decide or to learn, or does an agent read it to follow it or
write it?

- Korean-first, for people: README routers (excluding agent-surface READMEs under `.agents/**`, `.claude/**`, and `.codex/**`), Stage 00 `01.project` and `02.architecture`
  documents, Requirements, Stage 03 Specs and Plans, the Stage 05 operations documents
  and new Stage 90 records.
- English-first, for agents: the 22 Stage 00 rule and maintenance documents (`03.process`, `04.quality`,
  `05.environment`, `06.maintenance`), Stage 03 Tasks, folder and root `AGENTS.md`
  routers and the other `.agents/` documents.

The rule documents stay English permanently, because agent surfaces point to them and
Approval Boundaries loads into every Claude session. A rule document gets a short Korean
summary in its folder README; the summary is not a second edition of the rule (R5). Tasks
stay English because agents write and read them and the completion check looks for
English words in them. A form follows the document it creates. The project standards are
the one exception: they use the English rule form but are written in Korean, and are
read as Korean by their path. Each Registry profile's `prose_language` realizes this rule and, that path aside, may not contradict it. Owners and the actual readers of a project choose the
language of Stage 90 audit, research and data record prose, which the Registry declares
`owner-defined`. Changing any other profile's language is a Stage 00 amendment under
Approval Boundaries. Quotations, actual logs and completed records keep their original
language. Translation must never change the shared meaning. The Korean-first and
English-first checks read each document through its profile, except the project standards.

The Stage 03 Spec and Plan profiles and the Stage 00 architecture description and
decision profiles are Korean-first; the Task profile is English-first. A
completed Task body keeps the language of its time and no prose check reads it.

In a vocabulary table, whose header has both `Term ID` and `Korean`, the `Korean` column
holds the Korean form of a term, as the seven Repository Vocabulary columns require; it
is a name, not prose, so an English-first document keeps it.

A file that no Registry profile resolves keeps the language of its actual readers.
`CONTRIBUTING.md` is Korean-first, like the README routers; `.github/SECURITY.md`,
`.github/PULL_REQUEST_TEMPLATE.md` and the issue forms have English headings and a
bilingual body, an English label with its Korean beside it; the root
`CLAUDE.md` shim is English-first. A heading never says one thing in two languages.
A configuration file follows its native format, and a new comment in it matches the
language of that file's existing comments. No prose check reads these files.

The rule applies to explanations. Code, commands, paths, stable IDs, native keys, state
names and machine-read headings and markers keep their original grammar. A native
document follows its native format and actual readers and gets no shared Markdown
envelope. A frozen Archive and completed records keep the language and contract of their
time.

A form's explanations and author-prompt comments follow the language of the documents the
form creates, and so does the comment label (`작성 안내` in Korean, `Author prompt` in
English). Profiles that share a form choose compatible language policies. Semantic review confirms the fit of
owner-defined prose. A historical input with no language declaration takes the fallback of
its time, and the frozen original is not rewritten. A language policy is neither a
lifecycle state nor a new approval gate.

When explanations in two languages are needed, state the actual reader purpose and keep
one owner of the meaning. Do not create duplicate editions of one policy, and never
translate a retained original in bulk. A planned translation moves one current document in
place: its owning Task lists the document, compares the rule numbers before and after, and
has an independent review.

#### 2. Folder layout and names

Every classification folder under a Stage is numbered `NN.name`; an entity folder that
already carries `####-slug` or `YYYY` keeps its name, and a folder is created only when it
holds a document. The numbered layout is: Stage 00 `01.project`, `02.architecture` with
`01.descriptions` and `02.decisions` (and `03.diagrams` once a diagram exists),
`03.process`, `04.quality`, `05.environment` and `06.maintenance`; Stage 02
`01.descriptions` and `02.decisions` (and `03.diagrams` once a diagram exists); each
Spec Package `01.tasks` and `02.contracts`; Stage 05 `01.guides`, `02.policies`,
`03.runbooks` and `04.incidents`; Stage 90 `01.research`, `02.audits` and `03.data`; Stage
98 `01.superseded`, `02.retired`, `03.resolved` and `04.tombstones`, numbering their
nested stage paths the same way; Stage 99 `01.contracts` and `02.templates`, whose form
folders take their Stage number or `91.agent-governance`, `92.runtime`, `93.common` and
`94.evaluations`. A folder number classifies; it never issues, changes or reserves a
document ID.

A file name is a lower-kebab-case meaning name of ASCII letters, digits and hyphens, with
its extension: `0004-document-links.md`, `registry.json`. Native reserved names keep their
spelling: `README.md`, `AGENTS.md`, `CLAUDE.md`, `SKILL.md` and the other names a provider
or tool reads by exact name. A number prefix such as `0001-` is a document identifier
where its folder issues one, never a version, and a guideline without an identifier takes
no number. A document path carries no date and no year, except an Incident, whose year folder is
part of its identifier. A number of 1000 or more reads as a year and is refused, so one
series holds at most 999 documents. A tracked file never keeps a leftover's name, such as
`tmp_probe.py`, `plan copy.md`, `plan (1).md` or `plan.md.bak`: it gets a meaning name or
stays untracked.

A record written before this layout keeps the path it was written with, and
`scripts/lib/policy_paths.py` maps each former path to exactly one current path for
readers.

### Exceptions

A registered profile may define a narrower language rule for its artifact family. A
frozen Archive body and a completed record keep their original language and need no
translation.

#### Approval and Review

A language policy change to any profile other than this rule's realization is a Stage 00
amendment under Approval Boundaries.

## Enforcement

### Mechanisms

#### Verification

Confirm each profile's
`prose_language` matches this policy, each README and Stage 05 operations document is
Korean-first, and each English-first document is checked as English. Confirm each folder
name follows the numbered layout and that no folder name issues an identifier.

### Limits

Prose checks cannot judge whether owner-defined prose fits its readers; semantic review
does. No prose check reads a file that no Registry profile resolves.

## Ownership

### Owner

Docs Governance is accountable for this policy; Governance Architect writes it. Amending
it is a Stage 00 policy change under [Approval
Boundaries](../04.quality/0001-approval-boundaries.md). Changing another profile's
language is a Stage 00 amendment under the same policy.

#### Related Documents

- [Documentation Protocol](0005-documentation-protocol.md)
- [Document Links](0004-document-links.md)
- [Document Lifecycle](0003-document-lifecycle.md)
- [Approval Boundaries](../04.quality/0001-approval-boundaries.md)
- Stage 99 Templates (`docs/99.templates/README.md`)
