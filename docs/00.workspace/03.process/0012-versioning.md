---
title: "Versioning"
version: "5.6.5"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2026-12-29"
artifact_id: "WS-PRC-0012"
scope: {"subject": "Project-Template", "layer": "workspace"}
lifecycle: "active"
kind: "ws-process-policy"
created: "2026-11-14"
---
# Versioning

## Purpose

Give every versioned object in this workspace one version field, one owner and
one rule for when its version changes, so a version value always states which
public contract a consumer can rely on.

## Scope

A product's own releases, the Registry data structure, the common contract
editions this workspace adopts, each governed document's own revision, the
document identity space and the input packages this workspace reads.

### Exclusions

What a project releases, and when, is that project's decision. Who may create
a tag or publish a release is Stage 05 operations and
[Git Workflow](0006-git-workflow.md); this policy states only what the version
value means. Document status, Task completion and a merged PR are not version
values.

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Each versioned object | 1. Version objects | manual review (the review its Review risk requires) | The Version objects table |
| R2 | Status, approval, execution, acceptance, completion and integration | 1. Version objects | manual review (the review its Review risk requires) | none |
| R3 | A document or contract `version` value | 2. Grammar and precedence | The front matter schema and every reader of it (`scripts/lib/document_content.py`) | Schema and reader result |
| R4 | A product release tag | 2. Grammar and precedence | The release producer, where the repository has one; manual review elsewhere | none |
| R5 | Each versioned object | 3. Compatibility and increments | manual review (the review its Review risk requires) | The owning Task records the judgment |
| R6 | A version change | 3. Compatibility and increments | manual review (the review its Review risk requires) | The owning Task records the judgment and the checks run |
| R7 | A form generation that `dev` adopts while earlier-generation documents stay frozen and readable | 3. Compatibility and increments | manual review (the review its Review risk requires) | The value `main` carries, read from Git |
| R8 | A released or adopted contract ID and version | 4. Immutability and adoption | manual review against the pinned digest | The adoption record and its pinned digest |
| R9 | Existing editions such as `v14.5`, `v14.6` and the integer schema versions | 4. Immutability and adoption | manual review (the review its Review risk requires) | none |
| R10 | A published tag or release | 4. Immutability and adoption | a person's approval ([Approval Boundaries](../04.quality/0001-approval-boundaries.md) R24); the release producer, where the repository has one | none |
| R11 | A Conventional Commit type | 5. Commit intent and numbering | The Commitizen grammar in `.cz.toml` for breaking markers | none |
| R12 | A new namespace or a version change | 5. Commit intent and numbering | manual review (the review its Review risk requires) | none |
| R13 | A candidate with a version change | Verification; Mechanisms | manual review (the review its Review risk requires) | The owning Task records the judgment and the checks run |
| R14 | A version that cannot follow this policy | Exceptions | manual review | The owning Task |

The text is canonical; `Where` names the item or section that states each rule.

#### 1. Version objects

Each object has one version field written in one place; every other mention is
derived from it or refers to it.

| Object | Version field | Rule | Producer |
| --- | --- | --- | --- |
| Template product release | Git tag `v<SemVer>` and its CHANGELOG entry | SemVer with the 0.y.z rule in section 3 | the template's release producer, the sole producer <!-- only:template --> |
| Project release | The version in the project's manifests, the Git tag `v<SemVer>` of the released commit and its CHANGELOG entry | SemVer with the 0.y.z rule in section 3 | The person who approves the release, as [CI/CD Workflow](0001-ci-cd-workflow.md) section 4 states |
| Registry data structure | `schema_version` in `docs/99.templates/registry.json` | Registry Schema Version: MAJOR when a reader of the earlier structure breaks | The Registry change under its Spec |
| Common contract edition | `contract_adoptions[].version` | Contract Version is X.Y.Z. The contract ID and external package label have their own fields | The common contract snapshot |
| Per-profile form binding | `template_definition.contract_version` | The bound common edition, or the local template's own numeric edition when no shared form is bound | The Registry |
| Adoption reader | `contract_adoptions[].consumer_version` | The `schema_version` the adoption was checked against | The Registry |
| Governed document | front matter `version` and `updated` | Document Revision: the Registry template seed, `1.0.0` at first stable approval, then section 3 | The document's owner |
| Identity space | `identity_controls.baseline_namespace` | Baseline Namespace; not SemVer | A new lineage, the release that starts a derived project, or a renumbering within the same history that a person approved |
| Input package | the package name and its revision | Kept as named; not SemVer | The user |

Status, approval, execution, acceptance, completion and integration are
separate axes under
[Document Lifecycle](0003-document-lifecycle.md#2-current-status-execution-and-completion); none of them is a version
value, and none changes a version by itself.

#### 2. Grammar and precedence

The `version` pattern of
`docs/99.templates/01.contracts/document-frontmatter.schema.json` owns the
document and contract grammar. The whole value consists of three
dot-separated ASCII integers, with no leading zero except for zero itself.
Whitespace, line terminators, prerelease and build suffixes, and a `v` prefix
are rejected. The Python reader and JSON Schema use the same pattern. Parts
compare as integers, so `1.9.0 < 1.10.0`. A transition reader can still compare
a previous revision carrying a historical SemVer suffix.

A product release tag is `v` followed by MAJOR.MINOR.PATCH and an optional
prerelease, with SemVer 2.0.0 precedence and no build metadata. This
section owns that grammar, and a release producer refuses any other tag. Existing tags and published versions keep their
original spelling.

#### 3. Compatibility and increments

Each versioned object first declares its public contract: what its consumers
depend on. For a development document or the Registry that is the keys, types,
requiredness, H2 and H3, table columns, link direction, statuses, diagnostics
and generated output its readers use. Compatibility is whether every earlier
valid producer and consumer still works without breaking that contract. An
object with no such surface is not given one.

| Change | Increment |
| --- | --- |
| An earlier valid input or consumer breaks: a required key, heading or column, a removed status, a changed meaning, a stronger obligation or a changed known output | MAJOR |
| An addition that every earlier producer and consumer still accepts | MINOR |
| A compatible fix that enforces an already declared contract, or an edit that changes no meaning | PATCH |
| The object's own content and compatibility do not change | NO_CHANGE |

- Fixing every consumer in the same change does not make a breaking change
  compatible.
- An added key that a strict reader rejects is not a MINOR change.
- A checker fix is PATCH only when it rejects no earlier valid input; its name
  alone settles nothing.
- Another object's change never raises this object's version.
- Several changes not yet adopted in one release unit take the highest
  increment of that unit. A MAJOR increment resets MINOR and PATCH to 0, and a
  MINOR resets PATCH.
- Adopting the deprecation of an API in a contract is at least a MINOR
  change. Removing this workspace's own earlier operating scheme is not such a
  deprecation, and it leaves no permanent deprecated layer behind.
- In the 0.y.z range, where a product starts, a breaking change or a feature
  raises MINOR and a compatible fix raises PATCH.
- `1.0.0` is an explicit act that declares a contract stable. It is never
  reached by renumbering.

The release unit of the Registry data structure is a `main` release. A form
generation that `dev` adopts while documents of the earlier generation stay
frozen and readable is an adopted edition, which section 4 forbids overwriting,
so each adopted generation takes its own MAJOR even before the next `main`
release; that release then publishes the latest adopted generation. The
highest-increment rule above covers only changes not yet adopted. The value
`main` carries is read from Git, not restated here.

#### 4. Immutability and adoption

Never silently overwrite a released or adopted contract ID and version.
Changing a common contract's content makes a new edition, and each workspace
records its own adoption after checking its actual producers and consumers.
The adoption record pins the edition's content digest, so a changed body under
the same ID and version no longer matches its pin and is refused. A local binding, such as an
owner or path, is kept apart from the common projection and is not drift of
the common body.

`repository-vocabulary 4.0.1` is the current edition; its adoption record in the Registry names the edition and pins its
digest. A superseded snapshot has no current reader, and no current rule
depends on it.


<!-- only:template:start -->
Each change of the template's `main` is published as its own version. Its notes are
written on `dev` for the people who use the template and reviewed there first.
<!-- only:template:end -->

Approval is not adoption: an `approved` record does not mean every parser,
validator and generator reads the edition. A published tag or release is never
reused or rewound.

#### 5. Commit intent and numbering

A Conventional Commit type is an input to the version decision, never the
decision: `docs:` or `chore:` alone does not settle NO_CHANGE, and the actual
contract difference is judged. Any type may carry a breaking marker, read as
[Git Workflow](0006-git-workflow.md) states. A tag is not created per commit, and
only a release writes a tag or CHANGELOG entry.

Document identifiers live in the Baseline Namespace. A new namespace may issue
`SPEC-0001` again, but it resets no version of any object, and no version change
reissues an identifier.

Allocation reads the committed Registry of the current namespace, as
[Documentation Protocol](0005-documentation-protocol.md) section 1 states, so a new
namespace needs neither earlier history nor a migration table. This
distinction changes neither an object's version nor the publication spelling
of retained product releases.

### Exceptions

A version that cannot follow it is a blocker recorded in the owning Task, not a local
variant.

## Enforcement

### Mechanisms

| Rule | Realized by |
| --- | --- |
| Grammar | The front matter schema and every reader of it (`scripts/lib/document_content.py`) |
| Adoption immutability | manual review against the pinned digest |
| Release order and tag reuse | The person who approves the release refuses an older version, an existing tag and a version already in the CHANGELOG; a release producer, where the repository has one, refuses them first |
| Commit breaking markers | The Commitizen grammar in `.cz.toml` |
| Document version and `updated` moving together | [Documentation Protocol](0005-documentation-protocol.md) section 4 and the review its Review risk requires |

A rule this table does not list is confirmed by the review its Review risk requires until a
check realizes it. The owning Task records which checks ran on its candidate,
and a missing check is never reported as a pass.

#### Verification

Review each version change in a candidate against the increment table and the
object's declared public contract, and record the judgment and the checks run
in the owning Task.

### Limits

A rule the Mechanisms table does not list has no automated check until one
realizes it (Mechanisms).

## Ownership

### Owner

The Governance Architect writes this policy. Each object's producer in the Version
objects table writes its version value. The review its Review risk requires confirms the
increment of each change. Amending it is a Stage 00 policy change under [Approval
Boundaries](../04.quality/0001-approval-boundaries.md). It is the Policy Owner of the
SemVer terms in [Repository Vocabulary](../../../.agents/knowledge/glossary.md), which
keeps their meaning.

### Review Triggers

A change to this policy is governance maintenance under [SDLC](0010-sdlc.md).

#### Related Documents

- [SDLC](0010-sdlc.md)
- [Documentation Protocol](0005-documentation-protocol.md)
- [Git Workflow](0006-git-workflow.md)
- [CI/CD Workflow](0001-ci-cd-workflow.md)
- [Repository Vocabulary](../../../.agents/knowledge/glossary.md)
