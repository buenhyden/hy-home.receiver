---
title: "Role Routing"
version: "5.2.4"
type: "governance/control"
status: "active"
owner: "Governance Architect"
updated: "2027-01-01"
scope: {"subject": "hy-home.receiver agent execution", "layer": "agent"}
---
# Role Routing

## Purpose

Ensure every provider adapter projects the canonical role files without
copying role policy or relying on a second inventory fixture.

## Scope

Applies when work is assigned to a canonical role or handed to a
provider-native subagent, and when a folder gains or loses an owning role.

### Exclusions

Role accountability stays apart from the file
ownership scope of the actual executor.

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | For each `<id>` in the canonical inventory, the current Markdown filename set under `.agents/roles/` excluding its README | Requirements | manual review | The check records canonical/adaptor set equality and route cardinality (Evidence). |
| R2 | For each `<id>` in the canonical inventory | Requirements | manual review | The check records canonical/adaptor set equality and route cardinality (Evidence). |
| R3 | Role metadata | Requirements | manual review | The check records provider metadata shape (Evidence). |
| R4 | Every Claude role projection | Requirements | none | none |
| R5 | Mission, permissions, hard stops, and handoffs | Requirements | manual review | none |
| R6 | Role availability and activation | Requirements | none | none |
| R7 | A folder `AGENTS.md` | Requirements | manual review | none |
| R8 | Any change | Requirements | manual review | Confirmation that no such duplicate remains in an active surface (Verification). |
| R9 | Checking the inventory and the adapters | Mechanisms | manual review | The check records canonical/adaptor set equality, route cardinality and provider metadata shape (Evidence). |
| R10 | Intake | Mechanisms | intake | none |
| R11 | The role inventory | Mechanisms | none | none |
| R12 | Verifying a role or adapter change | Verification | manual review | The records of the check (Evidence). |
| R13 | A role alias, addition, removal, or rename | Exceptions | none | none |

The text is canonical; `Where` names the item or section that states each rule.

The canonical inventory is the current Markdown filename set under
`.agents/roles/`, excluding its README; runtime role files derive their
identity and intent from that set. For each `<id>`:

- `.claude/agents/<id>.md` provides Claude-native metadata and one link to
  `roles/<id>.md`;
- `.codex/agents/<id>.toml` provides Codex-native metadata and one route to
  `roles/<id>.md`;
- `.agents/agents/<id>.md` provides Antigravity-native metadata and one link to
  `roles/<id>.md`.

The common role manifest owns descriptions and abstract model classes. Each
provider-owned `role-projections.json` owns native model, effort, permission
and Skill metadata. Every Claude role projection declares a `tools` allowlist
granting what its canonical Inputs and Outputs require and nothing further;
an absent Claude allowlist grants every subagent tool and is a defect. The allowlist is tool-level and does not enforce
the role's path ownership. Mission, permissions, hard stops, and handoffs exist
only in the canonical role file.

A canonical definition establishes role availability. A generated adapter does
not prove provider discovery, and discovery does not activate the role for a
Task. Activation and its intake prerequisites belong to
[Role Activation](./role-activation.md).

A folder `README.md` is written for people: what the folder holds and how to
navigate it. A folder `AGENTS.md` is written for agents and exists only where
an assigned role authors or executes governed work under a folder-specific
route. It states the folder's purpose and function for agents and links the
owning `.agents/roles/` file, the applicable Skill or policy, and the matching
`.claude/` and `.codex/` projections, then lists the folder's working rules
and the checks to run, restating no policy. Every other folder keeps
`README.md` alone, and a subfolder, such as each Spec Package, inherits its
parent's `AGENTS.md` instead of carrying its own. A folder that gains or loses
an owning role adds or removes its `AGENTS.md` in the same change.

Use the smallest sufficient canonical role, limit edits to approved scope, and
record handoffs when ownership changes. Parallel work requires disjoint paths or
an explicit integration owner. Do not create a generic swarm state, shadow
progress store, or frozen inventory that duplicates the canonical role, Skill,
or document source.

### Exceptions

There are no aliases. A role addition, removal, or rename changes the canonical
role file, every provider adapter, indexes, and runtime tests in one approved
logical change.

## Enforcement

### Mechanisms

A check of the roles derives the role set from canonical role filenames and
rejects a missing, extra, duplicate, or mismatched adapter; more than one
canonical route; copied role sections; and concrete provider model metadata on common
role assets. It validates the common and both native source sets together;
intake keeps model mappings empty without dropping permission restrictions. No TSV, count-only fixture, or document table owns the role inventory.

#### Evidence

The check records canonical/adaptor set equality, route
cardinality and provider metadata shape.

#### Verification

Inspect the changed
role and adapter diff and confirm that no duplicate of the canonical role,
Skill, or document source remains in an active surface.

### Limits

The allowlist is tool-level and does not enforce the role's path ownership,
and a generated adapter does not prove provider discovery (Requirements).

## Ownership

### Owner

The Governance Architect writes this policy. Whoever changes a role or an adapter carries out the checks
under Enforcement.
 Amending it is a Stage 00 policy change under [Approval
Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md).

#### Related Documents

- [Roles](../roles/README.md)
- [Role Activation](./role-activation.md)
- [Provider Support](./provider-support.md)
- [Harness Governance](./harness-library.md)
