---
title: "Document Links"
version: "1.4.6"
type: "governance/rule"
status: "active"
owner: "Docs Governance"
updated: "2026-12-30"
artifact_id: "WS-PRC-0004"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-process-policy"
created: "2026-12-01"
---
# Document Links

## Purpose

Define which references a governed document may make, in which direction, and
with what authority, so that a link never grants authority its target does not
hold and a retained body never becomes a current dependency.

## Scope

Applies to links and citations in tracked files, directory indexes, README
navigation, relation keys in frontmatter, Archive links, Stage 98 references, and
machine access to a governed target.

### Exclusions

The Registry's `link_classes` and check code own the mechanical form of each link
class. [Document Lifecycle](0003-document-lifecycle.md) owns what a Stage 98 disposition
means and whether a document may leave its stage. Language and file naming are
owned by [Document Language and Naming](0002-document-language-and-naming.md).

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Links in tracked files and directory indexes | 1. Links, indexes and machine access | none | none |
| R2 | Current navigation READMEs | 1. Links, indexes and machine access | none | none |
| R3 | A folder README | 1. Links, indexes and machine access | manual review | none |
| R4 | A path marked `linguist-vendored` | 1. Links, indexes and machine access | the named checks (section 1) | none |
| R5 | Numbered-stage references outside `docs/` | 1. Links, indexes and machine access | checking and semantic review (section 1) | none |
| R6 | Machine access to a target | 1. Links, indexes and machine access | review at the owner (section 1) | The owning Task records the concrete inventory and verification (section 1). |
| R7 | Links to the Archive and Stage 98 | 2. Link roles, Archive and relations | manual review | none |
| R8 | Requirements, Architecture and Specs citing the Archive | 2. Link roles, Archive and relations | manual review | none |
| R9 | Link roles | 2. Link roles, Archive and relations | Registry `link_classes` (section 2) | none |
| R10 | Release document role and relation keys | 2. Link roles, Archive and relations | manual review | none |
| R11 | Reference direction | 2. Link roles, Archive and relations | review at the owner (section 2) | none |

The text is canonical; `Where` names the item or section that states each rule.

#### 1. Links, indexes and machine access

Use repository-relative links in tracked files. When a governed document is added,
relocated, or retired, update the README that indexes its directory; a directory
without a README is indexed by its parent's row for that directory.

Current navigation README uses `common/readme`, constant `active`, and the README
form its Registry profile binds. The root README uses the `root-readme` role: the
ordered Purpose, Getting Started, Repository Map and Support sections. A document
stage or package README uses `stage-readme`: the ordered Responsibility, Current
Contents and Usage sections. A repository surface README (`scripts/`, `tests/`,
provider, evaluation, workspace and `.github` surfaces) owns no document stage and
uses the local README-SURFACE-FORM-1 form: Surface Responsibility, Contents, Workflow
and Related Documents, with Change and Retirement in place of Transition and Exit. A
`services/*/README.md` uses the `service-readme` role: Service, Usage and Checks. The
archive catalog keeps its own form: Overview, Scope, Access and Recovery and Related
Documents. In a README bound to a form, each section carries its registered H3s in
the registered order, at the levels the form gives them. A record that still has the
outer of WORKSPACE-DOCUMENT-CORE 1.1.1 nests these role sections under its Body and
Rules heading, and readers consume both shapes through the shared logical view. Native Markdown outputs retain their own grammar. The
Documents index stays under the logical role parent that the Registry's
`readme.documents_parent` and `readme.documents_heading` name, and uses Path and
Purpose. Existing stable reference package anchors retain their own registered form
until a later phase binds them.

A folder README indexes the direct members of its directory and links a child
directory as its folder or its existing README. No block anywhere in it, whether a
table, a list, an HTML block, the reference definitions, or a code tree, names two
entries, files or folders, inside one descendant directory, and a README link counts
as its folder. A prose paragraph may cite files as evidence. A folder-shaped link label
must match its target.

A path the project marks `linguist-vendored` in its `.gitattributes` is third-party
content kept as received. The descendant-listing, Korean-first, and README identifier
checks skip a vendored README; the path-label and cross-link checks do not. A README a
Registry target governs is never vendored, whatever its marking. The project owns and
reviews the marking and never marks a document it authors.

Outside `docs/`, numbered-stage directories and README links may explain folder
purpose and provide navigation. Individual numbered-stage documents must not become
current runtime authority through a reference. Apply this boundary to root, provider
and GitHub surfaces, Skill resources, templates, and generated output, including
Markdown, reference, HTML, wiki and YAML links, code fences and same-repository forge
URLs. Normalize encoded targets, case, separators, anchors and slash-containing refs
before checking. A fence is not an exemption; invalid fixtures must have a bounded
test purpose. Review plain paths, identifiers and historical decisions semantically
too: replacing a forbidden link with an ID does not remove its authority claim. Issue
forms may collect optional coordination IDs and acceptance context, without treating
them as policy. Internal document traceability and reading the current Spec to perform
approved work remain valid.

Machine access is a separate consumer relationship, not a Markdown citation exception.
Admission names the target or validated selector, actual consumer, necessity and
validity boundary; a claimed consumer alone supplies no proof. The existing admitted
relationships are:

- `docs/99.templates/registry.json` to Registry loading, document validation and
  governed authoring, including bootstrap: shape, identity and lifecycle resolution.
- `docs/99.templates/01.contracts/document-frontmatter.schema.json` to
  `scripts/lib/document_content.py`'s `_version_pattern()`: the version grammar only,
  with no admission for sibling schemas.
- Registry-selected `profile.template` values to form validation and authoring, and
  `human_contract` / `family_contracts` values to Registry integrity checks and
  diagnostic routes: only the selected current fields.
- The validated `$schema` in `.agents/roles/role-projections.json` and each native
  `.claude/role-projections.json` / `.codex/role-projections.json`, plus the native
  `templates.role` and `templates.skill` fields, to
  `scripts/harness/render-provider-projections.py`: only the corresponding closed
  schemas and selected provider role/Skill forms. Native source paths are fixed by the
  renderer; no sibling schema or arbitrary template is admitted.
- `docs/99.templates/01.contracts/common-document-contract.json` and its exact local
  `common-document-bindings.json` to the shared common-document reader, TemplateDefinition
  projector and bound validators/producers: only the adopted document shape and its
  section rules, metadata, kind and payload mapping. The local binding enumerates actual
  profiles and targets and is not an arbitrary Stage 99 file selector. Native output
  extraction grants no new setting or permission.
- Tracked contract JSON files actually selected by `scripts/docs/build-docs.sh` for
  documentation publication: publication inputs only, not runtime instruction
  authority or citation permission.

Other relationships require review at the Documentation Protocol owner before use. No
Stage 99 wildcard, matching extension, sibling file or arbitrary Markdown reference
inherits admission. Removing a consumer invalidates its admission; the owning Task
records the concrete inventory and verification.

No unregistered outer or role heading is added. The Documents index has no manual
status, date or completion column. A physical index and the bootstrap writer use the
adopted document shape. Native JSON, YAML, TOML, GraphQL and Proto assets keep their
grammar with no Markdown envelope. A rule that a README holds moves to its policy
owner before navigation replaces it.

#### 2. Link roles, Archive and relations

A current document may link to the Archive index for discovery. It does not link to a
body that has left the tree. A Git lineage may be started anew,
so no durable document cites an earlier commit, tag or Git history as authority,
evidence or the source of its meaning; it states that meaning itself. For current
Requirements, Architecture and Specs, readiness rejects an archived body as an explicit
normative target. This applies in `Normative` and `Normative Links` sections and in the
requirement and architecture authority cells of a Spec.

A `superseded/` body is cited through its successor, and a `resolved/` record through
the corrective-work owner it names. A `retired/` body is closed to citation, and a
Tombstone is cited only through the current route or owner it names. An incident
record and its postmortem are persistent documents like any other: they name the owner
that answers for the matter today and link no archived body
([Document Lifecycle](0003-document-lifecycle.md) section 7). Links between
documents inside `docs/` keep their existing contracts, and a machine
reference a program opens is not a link.

A link has one of four roles, and the Registry's `link_classes` name each role's
attributes. A normative link cites the canonical owner's ID, the applied edition (the
current one unless the citing row states another) and the applied scope, and must
resolve; Related Documents and traceability entries are normative. An evidence link is
a Task Evidence Location naming the candidate revision, input, result and location of a
check. A historical link names evidence of a past state inside the current lineage,
such as the candidate revision of a Task evidence row; it is neither authority nor
content. The reference policy's REF-004 refuses a durable document whose current
meaning needs Git history, so the citing document stands without it. A navigation link is a README Documents row
or index entry and asserts only that its target, and its anchor when it names one,
exists.

No profile registers a separate Release document role under any name. Release facts
belong to Task evidence, the operations procedures, Git tags, GitHub Releases and the
CHANGELOG release history, and no profile re-registers
the role. In-tree links outside Stage 98 resolve. Among frontmatter
relation keys, only the supersession pair is written on both sides, and the two
sides agree.

Reference direction follows the stage boundaries of the Documentation Protocol, which
section 2 states. The direction itself is set by the current workspace document-boundary
decision, not by an earlier recorded decision. A kept current document in Stage 00, 01, 05 or 90 does not cite temporary Stage 02
decision records or Stage 03 Spec Packages as its authority, and does not depend on
their temporary content. Spec to Plan to Task links and temporary-to-current links are
allowed. A current owner never depends on a temporary body to stand.

A frozen record that a document must still name is named by identifier and reached
through the Archive index. A Plan may link to its Spec and Tasks, and a Task may link
to its Plan.

### Exceptions

A link to a former Stage 98 body is not admitted. A registered profile may define a narrower link rule for its artifact family. No
exception admits a Tombstone as a citation target, and no exception lets a current
document depend on a retained body as authority.

#### Approval and Review

A machine access admission is reviewed at the Documentation Protocol owner, as
Requirements R6 states.

## Enforcement

### Mechanisms

#### Verification

Confirm that each in-tree link
resolves, active links target current authority or the Archive index, that no forbidden numbered-stage reference is current
authority, and that each README indexes its directory without a descendant listing.

### Limits

Whether a citation names the current owner remains a review judgement. Structural
checks confirm that a link resolves and that its role is declared; they do not decide
whether a reference is authority.

## Ownership

### Owner

Docs Governance is accountable for this policy; Governance Architect writes it. Amending
it is a Stage 00 policy change under [Approval
Boundaries](../04.quality/0001-approval-boundaries.md).

#### Related Documents

- [Documentation Protocol](0005-documentation-protocol.md)
- [Document Lifecycle](0003-document-lifecycle.md)
- [Document Language and Naming](0002-document-language-and-naming.md)
- [Approval Boundaries](../04.quality/0001-approval-boundaries.md)
- Stage 99 Templates (`docs/99.templates/README.md`)
