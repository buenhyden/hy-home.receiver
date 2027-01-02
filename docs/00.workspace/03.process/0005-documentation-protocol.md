---
title: "Documentation Protocol"
version: "21.2.1"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2027-01-02"
artifact_id: "WS-PRC-0005"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-process-policy"
created: "2026-03-25"
---
# Documentation Protocol

## Purpose

Define how governed documents acquire authority, where execution evidence lives,
and how Stage 99 contracts are applied. Document lifecycle, completion and removal,
citation and link rules, and language and file naming are owned by the policies
named in section 3 and section 4 below.

## Scope

Applies to tracked documentation, root documentation routers, document links,
runtime-generated output, and every human or agent that creates, changes,
completes, retires, or references a governed artifact.

### Exclusions

Evidence artifacts and transient records follow their own owners, not the
retention and removal rules of [Document Lifecycle](0003-document-lifecycle.md): runtime
logs, CI artifacts, agent memory and context ([Memory and Context](../../../.agents/governance/memory-and-context.md)), and any
Vault or personal knowledge area under its own rules. Governed Stage 05
documents, incidents and postmortems included, are governed documents and
follow [Document Lifecycle](0003-document-lifecycle.md).

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Before authoring a governed path | 1. Authority and contract resolution | manual review | none |
| R2 | An approved Registry profile, form or policy differs from a current common target or requirement | 1. Authority and contract resolution | manual review | none |
| R3 | Authored document metadata and form instructions | 1. Authority and contract resolution | manual review | none |
| R4 | The `owner` key | 1. Authority and contract resolution | none | none |
| R5 | A closed audit item, such as an earlier prompt package's OPEN or handoff item | 1. Authority and contract resolution | none | The owning Task's statement of the obligation (section 1). |
| R6 | Policy text and other surfaces | 1. Authority and contract resolution | none | none |
| R7 | Each owner-ID family | 1. Authority and contract resolution | manual review | none |
| R8 | Owner-ID allocation | 1. Authority and contract resolution | validation (section 1) | none |
| R9 | A numbering generation in Stage 99 `identity_controls.numbering_generations` | 1. Authority and contract resolution | none | The generation's migration table (section 1). |
| R10 | Owner-ID allocation | 1. Authority and contract resolution | manual review | none |
| R11 | Contract adoption state | 1. Authority and contract resolution | manual review | none |
| R12 | Stage authority | 2. Stage boundaries | none | none |
| R13 | Spec Package identity | 2. Stage boundaries | none | none |
| R14 | A recorded approval or past implementation instruction | 2. Stage boundaries | none | The owning Task's disposition record (section 2). |
| R15 | A Task's execution source | 2. Stage boundaries | the effective-Task parser | none |
| R16 | A Task's Evidence | 2. Stage boundaries | none | The Task's Evidence and Criterion Decisions rows (section 2). |
| R17 | A retained evidence reference changes form | 2. Stage boundaries | none | none |
| R18 | Common governance documents | 2. Stage boundaries | none | none |
| R19 | Method vocabularies | 2. Stage boundaries | none | none |
| R20 | A decision that changes a component boundary or interface ownership, the direction of a dependency between components, a technology or external dependency at a boundary, or an accepted quality trade-off, or adds an instruction surface, document family or stage | 2. Stage boundaries | none | none |
| R21 | An accepted decision | 2. Stage boundaries | none | none |
| R22 | A specific release event | 2. Stage boundaries | none | The listed release evidence (section 2). |
| R23 | A document's version | 4. Authoring and language | none | none |
| R24 | A governed edit | 4. Authoring and language | none | none |
| R25 | Copy forms and metadata values | 4. Authoring and language | none | none |
| R26 | Markdown value tokens | 4. Authoring and language | Registry template_defaults (section 4) | none |
| R27 | Operations Guides, Policies and Runbooks | 4. Authoring and language | the Registry, the form and the reader verify form, order and generic content boundary (section 4) | Recorded semantic review, apart from actual observations (section 4). |
| R28 | Retention modes | 5. Current-only retention and Archive boundary | manual review | none |
| R29 | Runtime output and context | 7. Runtime output and context | none | none |
| R30 | `.workspace/**`, `.agent-work/**`, and provider-native memory | 7. Runtime output and context | repository ignore entries, including the `.agent-work/**` entry (section 7) | none |
| R31 | Conflicting context | 7. Runtime output and context | none | none |
| R32 | Creation, destructive normalization, status promotion, and retirement | 8. Approvals and change behavior | Scope Gate, Authorization Gate, or Integration Gate (section 8) | none |
| R33 | New output paths and families | 8. Approvals and change behavior | none | none |
| R34 | Tracked content and reusable files | 8. Approvals and change behavior | manual review | Confirmation that tracked links are portable (Verification). |
| R35 | Governed Skill metadata | Native Skill Envelope | Registry and schema (Native Skill Envelope) | none |
| R36 | Document verification | Verification | manual review | none |
| R37 | A Task's envelope `lifecycle: draft` | 2. Stage boundaries | manual review | none |
| R38 | Reusing CI, review, release or artifact evidence | 2. Stage boundaries | manual review | The owning Task's Evidence rows (section 2). |
| R39 | A diagram for an architecture document or a policy | 2. Stage boundaries, Architecture diagrams | manual review | none |

The text is canonical; `Where` names the item or section that states each rule.

#### 1. Authority and contract resolution

Stage 00 owns human-readable policy meaning, approval, responsibility, and
method boundaries. Stage 99 owns the executable Registry, schemas, profile
contracts, forms, and validation. Resolve every governed path through
`docs/99.templates/registry.json` before authoring it; unknown or ambiguous
profiles fail closed.

Approval does not freeze a contract. When an approved Registry profile, form or
policy differs from a current common target or requirement, it changes through
a reviewed Stage 99 or Stage 00 change. Its approval history stays as the
baseline. A directed common target form that is not yet adopted does not
govern: each document role's current Registry profile governs until that
role's migration lands, and the new edition's approval and adoption follow
[AI Agent Standards](../01.project/0001-standards.md) section 6.

Authored documents expose one classifier, `type`, as `family/kind`. The
Registry may use `family:kind` internally only behind its tested bijection.
Current governed Markdown follows the Registry's canonical key order, uses a
single flat Frontmatter mapping, and double-quotes every scalar. Shared Markdown
forms use registered uppercase author tokens and the date token; native forms
use double-underscore uppercase tokens. Every instruction is an author-prompt
HTML comment, labeled in the form's prompt language, removed during instantiation.

The `owner` key names the party accountable for a document's content: one of
the canonical roles, or `Project Maintainers` where the content needs human
authority, as for most Stage 00 role contracts and the root README. It does not
name the writer. The default writer comes from
[Role Activation](../../../.agents/governance/role-activation.md) Requirements
item 7 and may differ from the owner.

A closed audit item, such as an earlier prompt package's OPEN or handoff item,
is not current work. It is never repeated as a question, a blocker, a check or
the stated reason for code; an identifier kept for traceability changes no
current state. A real remaining obligation is stated in its owning Task by its
function, current owner and completion condition.

Do not repeat Registry field lists, lifecycle graphs, allowed-set selectors, or
form bodies in policy. Do not use a README, provider adapter, template comment,
fixture, generated artifact, or retained payload as a second document contract.

For each owner-ID family, the allocation floor is the committed `HEAD` Stage 99
`identity_controls.issued_high_water` value in the current Baseline Namespace,
`identity_controls.baseline_namespace`. An ID at or below the floor stays
issued when its document is absent from the current tree. The committed
Registry and tree are the whole input: other refs and earlier commits are not
read, so a shallow clone suffices and an unreadable committed Registry is
unavailable. The commit hook compares each change with the previous commit;
in CI the checked commit is itself `HEAD`, so there only the loader's check
that the high-water covers every current owner applies.

New owner IDs allocate sequentially above the floor, starting at `floor + 1`.
Each new owner document and the matching Registry increase form one atomic
logical change. The author of the document raises that one number, also when the
role may not change Stage 99 otherwise, and the approval of the scope under which
the document is written covers it. Lower unused numbers and gaps are never reusable. Gaps and
decreases fail validation. Plan, Task, evidence-member and other component IDs
compose their owner and do not advance this map. A numbered Stage 00 document has no
entry in the map: its number is the one after the highest in its folder.

Raising `baseline_namespace` starts a new Baseline Namespace: nothing committed
counts as issued in it, so each owner prefix's current owners run from 0001
without gaps and its high-water equals its last owner; a prefix with no owner
has no entry and issues 0001 next. The namespace never decreases. Three events
raise it: an authorized new lineage, a release that starts a derived project, and
a renumbering within the same Git history that a person approved as such. A derived
project's uncommitted bootstrap also starts from an empty baseline, because the
template's numbers are not the project's.

A renumbering within the same history is one change. In it every document of the old
numbers either leaves the tree or takes its new number; its links, every mention of
its number in a current document and the Registry follow; and the namespace rises by
one. Before it, no current document names a leaving
document by number, except in a verbatim quotation or a dated record, because the
same number will later mean other work. The
issue of numbers reads an identifier in an earlier commit in the namespace of that
commit. The change moves no
branch, tag or release and rewrites no commit.

A numbering generation in Stage 99 `identity_controls.numbering_generations`
records how an earlier conversion renumbered its owner prefixes. Its migration
table maps each former ID and path at the base revision to the current ID and
path, so that live Task evidence naming an earlier revision still reads:
identity frontmatter and link targets as converted, prose and evidence as
written, several tables in generation order. The table is not an allocation
input.
A renumbering removes those tables together with the packages that cite earlier revisions.

Do not create a parallel ID ledger or maintain branch-head and recovery-commit
inventories in governed packages.

Contract adoption state has one machine ledger: the Stage 99 Registry's
`contract_adoptions` and each profile's `retention_mode`. A human view of that
state, such as the adoption table in the Stage 99 README, is derived from the
ledger and never edited as a second source. No
view drops, adds or changes a ledger value it shows, section 5 states no stage
set the ledger does not, and no edition stands beside its contract name outside
the generated table. Values the views do not show, such as an adoption record's
approver, digest or approval reference, are read in the ledger itself.
Task status, blockers and open follow-ups stay with the owning Spec Task and are not
part of this ledger.

#### 2. Stage boundaries

| Stage | Authority |
| --- | --- |
| 00 | Workspace policy shared by people and agents in `docs/00.workspace/` (layer W), the structure of the workspace and of the product that exists now in `docs/00.workspace/02.architecture/`, and the agent surface in `.agents/`: agent governance, roles, providers, Skills, owner navigation, admitted reviewed facts without another owner, and delegation contracts (layers A and I) |
| 01 | Current stakeholder requirements and acceptance outcomes |
| 02 | Product design and decisions that are not implemented yet |
| 03 | Approved execution intent and evidence in a Spec Package |
| 04 | Not used; the number is left out on purpose |
| 05 | Current operational policies, runbooks, guides, incidents, and postmortems |
| 90 | Reviewed Audit, Research, and Data evidence with a current consumer |
| 98 | The Archive catalog and four non-current dispositions: superseded, retired, resolved, and Tombstone |
| 99 | Document profiles, schemas, forms, and Registry authority |

The numbered folder layout of each Stage, and the naming of folders and entity
documents, are owned by [Document Language and Naming](0002-document-language-and-naming.md)
section 2. A folder number classifies; it never issues, changes or reserves a
document ID.

The canonical Spec Package identity is `SPEC-####`: the Spec declares it in
`artifact_id`. A Plan has exactly one `parent_ids` entry naming that Spec; a
Task has exactly one naming its Plan. Resolve package identity through these
typed, path-bound relationships; current documents do not duplicate `spec_id`.
The status, execution view, completion and historical-state rules for Spec
Packages are owned by [Document Lifecycle](0003-document-lifecycle.md) section 2.

A recorded approval or past implementation instruction does not renew a scope
that current requirements have replaced. Its acceptance and observations remain
historical facts; only still-valid duties continue under a named current owner.
The owning Task records the disposition of a conflicting instruction and the
transfer or approved replacement of each valid unfinished duty. It does not
rewrite a former failure or acceptance, waive a required check, or execute an
obsolete plan because its old metadata still says approved.

A Task has one execution source: frontmatter for a single work unit, or the
registered Execution Items H4 under Execution Log > Work Performed, with at
least two items, for multiple work units under the same owner, scope and strongest change kind. The
latter forbids a competing frontmatter status. Item identity is local to its Task;
issued identity cannot be deleted, reused or changed into another mode. Registry
owns the precise shape and graph, and all consumers use the same effective-Task
parser. Invalid input is unavailable rather than guessed. A blocked item blocks its
affected work and overall completion; independent items may continue within current
authority. Actual executable work is required to resume the affected item. Items
grant no additional approval, role or writing scope. A Changes table is a factual
inventory and cannot create a second execution-state source.

Completion counts, Promotion receipts and the cancellation, rebase and new-run
rules are owned by [Document Lifecycle](0003-document-lifecycle.md) section 2. The Task's
Evidence rules below remain the evidence basis that those rules read.

A Task's Evidence owns the observation ID, the criterion and Plan unit, the
actual guarantee, command and input, the result and location, requiredness and
the observation it resolves. Every original cell and its order are preserved.
FAIL, ERROR, NOT_RUN and CANCELLED never become PASS, and adding a
Required=false row never exempts a required criterion. NOT_APPLICABLE needs an
actual applicability judgment and an owner. Only an actual later observation of
the same guarantee with the semantic review its Review risk requires resolves a
past failure. A resolution claim for a different criterion or Work Unit resolves
nothing. A command string or input change alone never decides equivalence
automatically. A merge, a passing hosted check, a tag or a release never accepts a
criterion by itself; only the Task's Criterion Decisions row does.
Recording an actual RED to GREEN in a new run does not require an unnecessary
intermediate commit, and rows already preserved are never rewritten. The final
document update verifies relations, form and state and does not rerun unrelated
checks against itself.

A retained evidence reference may change between a full 40-character Git commit
ID and its canonical GitHub Markdown commit link only when both identify the
same retained commit in complete, readable history of the repository identified
by this checkout's Git origin. The check, command or review, result, remaining
evidence text, and acceptance binding must stay identical. This is reference
equivalence, not arbitrary URL normalization; query strings, fragments and
different repositories do not qualify. It supplies neither approval nor a substitute
for proof integrity or actual observations.

A Task's envelope `lifecycle: draft` is the document-purpose axis: it lets a
writer update the Task's current-state cells (status, Criterion Decisions,
Remaining Conditions and Handoff). It never permits rewriting or reordering a
preserved Evidence row, and Evidence immutability never freezes those
current-state cells.

CI, review, release and artifact evidence is reused only for identical
content: the same tree or bytes, check definition and relevant environment.
A new commit SHA with different content needs its own observation, and a
hosted check, review verdict or release observation made on one SHA is never
relabeled as made on another. A provenance string (source commit, run,
artifact origin or URL) is never rewritten to name a new source;
[Validation Lifecycle](../04.quality/0007-validation-lifecycle.md) owns which
inputs a reused check binds.

Common governance documents are not project stage documents. They define the
reusable control plane and use only the metadata required by their registered
governance profiles.

Method vocabularies refine an owning artifact; they do not create parallel
families. PRD, SRS, and Interface Requirement are views of one Requirement
Package. Architecture Descriptions apply [arc42](https://docs.arc42.org/section-9/)
proportionally and use C4 as a diagram-selection checklist. ADRs own one
architecturally significant decision. Stage 03 applies the Spec Kit sequence
conceptually while retaining separate Task records. Guides declare a primary
[Diátaxis](https://diataxis.fr/) reader intent; Stage 90 Reference remains a
provenance-bearing evidence family, not that reader mode. These reviewed source
frameworks inform reader-role and decision separation. Approval, execution and
completion follow the locally adopted contract, not an inference that an external
framework or a document count has accepted the work. Incidents and Postmortems
apply factual, blameless SRE practices.

A decision is architecturally significant and needs its own ADR when it
changes a component boundary or interface ownership, the direction of a
dependency between components, a technology or external dependency at a
boundary, or an accepted quality trade-off, or when it adds an instruction
surface, document family or stage. A change that refines a view without
altering any of these amends the Architecture Description only.

An accepted decision is reachable authority. A current requirement or architecture
document names it, beyond its own body and the stage index that lists it. A
decision no current document reaches is indistinguishable from one that was never
adopted, whatever its own status declares, so an amendment and the decision that
authorized it are recorded in both places rather than in either one alone.

The repository uses `external-release-evidence` mode. The Release Runbook owns
the repeatable procedure. The owning Spec/Task, reviewed pull request, CI run,
changelog when applicable, Git tag, and hosted release evidence own a specific
release event.

Each Stage holds only the authority its row gives it.

##### Architecture diagrams

The words of a document are the authority; a diagram that differs from them is drawn
again or removed.

The file stands in `03.diagrams/` of the architecture folder that owns the document:
`docs/00.workspace/02.architecture/03.diagrams/` for every document of Stage 00, and
`docs/02.architecture/03.diagrams/` for a design of Stage 02. No other folder beside a
document holds one. The change that adds the first diagram makes the folder and registers
its path.

What the diagram shows decides its section in an Architecture Description:

| The diagram shows | Section |
| --- | --- |
| What is inside and outside, who uses it, which systems it meets | Context and Boundaries |
| Components, folders, layers, directions of dependency | Structure |
| Steps, requests, states or a deployment in their order | Normal Flow |
| What fails, and how it recovers | Failure and Recovery |

In a policy the diagram stands in the section that states the same rule. A decision
record holds none; the description of the structure that the decision chose does.

The owner of the document owns its diagrams. A change of the structure or flow that a
diagram shows corrects the diagram in the same pull request.

#### 3. Spec Package removal

The removal of a completed Spec Package, including the Stage 03 index repair and
the promotion check that precedes it, is owned by
[Document Lifecycle](0003-document-lifecycle.md) section 3. This policy does not
authorize that removal.

#### 4. Authoring and language

The initial document version is the Registry template seed. The version rules and
the `updated` date rule for a governed edit are stated here, and the increment rules
are owned by [Versioning](0012-versioning.md). First stable approval advances a new
document to `1.0.0`; status and version are independent. Template revision history
belongs to the Registry contract and Git, not the copied document's version field.
A governed edit moves both `updated` and the version, including a patch-level
correction that changes no meaning; `updated` states the date of the revision that
the version records. The date is an authored statement rather than a value derived
from history: Git remains the record of when bytes changed, a date found running
behind is corrected by the next edit to that document, and no sweep recomputes dates
that nothing asserted.

Authority-only packages have no persisted execution summary to synchronize; ordinary
authority or body edits follow the version/date rule above.

Copy forms contain required metadata only. Add optional metadata only when an
actual value exists. Relationship values are arrays with profile-declared
cardinality; single-successor reciprocal supersession remains singular. Plan
and Task direct-parent arrays each contain one appropriately typed identity.
Cancellation is an object with reason, authorization_ref and
criteria_disposition; references preserve the actual approving source and do
not authenticate consent. Scalars are double-quoted strings, dates are ISO
dates, timestamps include a timezone, and booleans remain booleans.
Shared forms resolve their type and layer from the selected Registry profile;
instantiate only that profile's applicable sections and metadata before validation.

Markdown value tokens use uppercase snake case inside double braces. Common
values use TITLE, OWNER, UPDATED, ARTIFACT_ID and PARENT_ID consistently; the
same title in metadata and H1 uses the same TITLE token. Registry
template_defaults declares these bindings. Native name/description and other
provider-specific values retain their native tokens and never receive an
inapplicable governed Markdown envelope. The selected contract owns the sole promotion
receipt; Spec states acceptance and Tasks link verification evidence to it.

- The prose language of each document is owned by
  [Document Language and Naming](0002-document-language-and-naming.md) section 1. This rule
  is common to every repository that adopts these forms: the Registry's `prose_language`
  declarations realize it there, and each profile may not contradict it.
- Operations Guides, Policies and Runbooks keep their own content under the role forms.
  An operations Guide owns the reader purpose and ordinary usage, a Policy its scope,
  controls and exceptions, and a Runbook its execution conditions, actions, expected
  signals, failure and recovery. A Guide's Reader Intent and a Policy's existing controls
  move into the matching items of the new role forms. The form, order and generic content
  boundary are verified as one contract by the Registry, the form and the reader. A
  heading, comment, empty list or placeholder alone does not count as substantive
  content. An item that does not apply explains why and names its actual owner. Service-specific
  commands, or a duty to always write all three role documents, are not fixed in the
  shared forms. A technical form check proves neither that a procedure is current nor
  that it ran, so record semantic review of the changed documents apart from actual
  observations.
- Links in tracked files, README navigation, directory indexes, Archive links, relation
  keys and machine access are owned by [Document Links](0004-document-links.md).
- A path the project marks `linguist-vendored` is third-party content kept as received;
  the marking is reviewed by the project and never applied to a document it authors, as
  [Document Links](0004-document-links.md) states.

Raise the patch version for a correction or metadata alignment without a change of
meaning, the minor version for a compatible addition, and the major version for an
incompatible change of responsibility or contract.

#### 5. Current-only retention and Archive boundary

The active stages carry current authority, not narrative history. A governed
document that is no longer current leaves its stage under its profile's retention
mode, and the disposition, retention and removal rules are owned by
[Document Lifecycle](0003-document-lifecycle.md) section 5. The adoption ledger states
the retention mode of each stage: the `move-frozen-body` profile (Stages 01 and 05)
moves a non-current body to Stage 98; the `git-history-only` profile (Stages 02, 03 and 90)
removes it from the tree; the `retain-in-place` profile (Stages 00) is edited in place.
The `sealed-record` mode is declared by a profile and is not a stage set here.

The `move-frozen-body` mode of Stages 01 and 05 is a conditional extension
of the common end state. Its exception, condition and removal criteria are recorded
as [Document Lifecycle](0003-document-lifecycle.md) section 5 states.

A standing README, folder `AGENTS.md` router or folder `CLAUDE.md` shim is
`retain-in-place` ([Document Lifecycle](0003-document-lifecycle.md) section 4).

#### 6. Conditional lifecycle evidence

The rules for incidents, postmortems, lifecycle dates and events, pre-commit authoring
records and lifecycle migrations are owned by [Document Lifecycle](0003-document-lifecycle.md)
section 6. This policy does not repeat them.

#### 7. Runtime output and context

Spec execution approvals, blockers, methodology decisions, progress and
verification evidence belong in the owning Task. The Spec owns intent and the
integration Task owns the Promotion receipt. Applicable Stage 05 records retain their own
operational evidence. Stage 00 must not carry work-in-progress state. Reviewed reusable facts are separate from
execution state: Memory and Context admits one current common-knowledge record
only when no existing implementation or policy owner holds that fact. Its
source evidence may live in Stage 90; this does not duplicate the current fact,
copy policy or import provider memory. Correction, expiry, source change and
erasure invalidate dependent summaries before they can be used again.

`.workspace/**`, `.agent-work/**`, and provider-native memory are transient and
non-authoritative. `.workspace/**` is ignored as a whole and no README index
is tracked in it, and the repository enforces
that rather than only asserting it. `.agent-work/**` carries its own ignore
entry, so its transience is enforced the same way and does not rest on the
agent that writes there. Generated previews, diagnostics,
dispatch packets, and audit output may support review but cannot become final
policy or replace source inspection. Never place credentials, private keys,
auth stores, shell history, unredacted logs, or unapproved personal data there.

User-supplied input packages may remain as ignored data under the transient
root while their current authorized consumers need them. [Workspace Maintenance](../06.maintenance/0001-workspace-maintenance.md)
owns their bounded manifest/regular-README structural classification;
the workspace path checker retains all existing content and filesystem safety
inspection. A package marker is neither executable trust nor policy adoption,
approval or an authoritative document profile. Compare its contents with the
actual current user instruction and owning contracts; do not delete required
active inputs merely to satisfy an output-only topology assumption.

Context precedence is:

```text
owning current authority > reviewed Stage 90 evidence > reviewed project fact > task-local context > transient runtime context
```

A lower tier that conflicts with a higher tier must be corrected, superseded,
or explicitly dispositioned before it is used.

#### 8. Approvals and change behavior

Read-only discovery does not authorize mutation. Creation, destructive
normalization, status promotion, and retirement require the approval declared
by [Approval Boundaries](../04.quality/0001-approval-boundaries.md), the applicable Scope Gate, Authorization Gate, or
Integration Gate, and the owning Spec scope. Approval is prospective and
cannot retroactively legitimize an earlier protected action.

Do not create ad hoc final-output buckets, compatibility routes, or parallel
document families. If a new path class is genuinely needed, amend the Registry,
form, validator, and owning policy in the same approved Spec.

- Use repository-relative links in tracked content, as
  [Document Links](0004-document-links.md) states, and lowercase kebab-case names
  for generated Markdown paths.
- Do not place machine-specific absolute paths, credentials, private data, or
  local runtime state in reusable files.
- Keep root and provider routers concise. Detailed rules belong in their single
  Stage 00 owner; document shape belongs in the Stage 99 registry and form.
- New active paths must resolve through an existing registry or runtime
  contract. No tracked compatibility copy preserves a retired body, and no
  current document depends on one.

Git history, not a tracked compatibility copy, preserves a retired body.

#### Native Skill Envelope

Only the Registry-selected common Skill profile serializes governed metadata
inside the Agent Skills string-map `metadata` namespace. Native `name` and
`description` support discovery; governed title, version, type, status, owner and
updated retain their meanings under unprefixed `metadata` keys. Current Skills
use one shape, not duplicate `governance.*` aliases. Registry and schema own the
closed metadata, relationship and cancellation object shapes; this is not a
general nested-YAML interface. Native permissions and model fields remain owned
by the provider schema, and metadata cannot authenticate approval.

### Exceptions

A registered profile may define a narrower language, lifecycle, or evidence
rule for its artifact family. Stage 98 Tombstones remain exceptional and are
reviewed against their Registry profile, which validation does not run on
Stage 98; they do not create general Archive, redirect,
or active-stage link behavior.

#### Approval and Review

A Stage 98 Tombstone is reviewed against its Registry profile, as the conditions above
state.

## Enforcement

### Mechanisms

#### Verification

Confirm each governed
path resolves once, active links target current authority or the Archive index, and no redirect,
compatibility copy, or unregistered output
surface remains. Also confirm that no replaced or withdrawn document remains
current authority, that Stage 03 holds only packages with unfinished work or
completed ones whose retention reason a Task records, and that every retained document follows its profile.
Confirm that tracked links are portable.
Lifecycle movement is confirmed under
the Verification of [Document Lifecycle](0003-document-lifecycle.md), under its R38.

### Limits

Whether a citation names the current owner remains a review judgement.
The rules above restate these limits where they apply:

- The adoption views do not show every ledger value; the rest is read in the
  ledger (section 1).
- Structural checks never authenticate consent ([Document Lifecycle](0003-document-lifecycle.md) section 2).
- Local checks verify the declared scope and structure of an authoring
  record; the provider/human boundary authenticates approval ([Document Lifecycle](0003-document-lifecycle.md) section 6).
- Scaffolding and placeholders do not count as content; a link as a section's only
  content is not refused for that. Whether an operations Guide, Policy or Runbook states
  its own content remains a review judgement (section 4).

## Ownership

### Owner

Governance Architect writes this policy. Amending it is a Stage 00 policy change under
[Approval Boundaries](../04.quality/0001-approval-boundaries.md).

#### Related Documents

- [Agent Governance](../../../.agents/README.md)
- [SDLC](0010-sdlc.md)
- [Approval Boundaries](../04.quality/0001-approval-boundaries.md)
- [Document Lifecycle](0003-document-lifecycle.md)
- [Document Links](0004-document-links.md)
- [Document Language and Naming](0002-document-language-and-naming.md)
- Current architecture and Spec Package design (`docs/00.workspace/02.architecture/README.md`, `docs/03.specs/*/design.md`)
- [Memory and Context](../../../.agents/governance/memory-and-context.md)
- Stage 99 Templates (`docs/99.templates/README.md`)
