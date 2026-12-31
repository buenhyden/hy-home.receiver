---
title: "Project Initialization Intake"
version: "4.18.0"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2026-12-31"
artifact_id: "WS-PRC-0008"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-process-policy"
created: "2026-05-19"
---
# Project Initialization Intake

## Purpose

Require explicit project identity, scope, ownership, runtime, quality, security,
and operations decisions before a derived project creates governed artifacts or
stack-specific automation.

## Scope

Applies when this repository is converted from the reusable template into a
derived project or when a derived project activates a new application stack.

### Exclusions

Stack activation under this policy does not gate template release, validation,
documentation, security, and operations work; section 4 keeps that work available
without an application stack. Model and account selection follows
[Model Policy](../../../.agents/governance/model-policy.md), as section 3 records.

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R6 | Generated TODOs | 2. Template-to-derived transition | none | none |
| R10 | Model and account selection at intake | 3. Release-template boundary | none | the recorded provider, choice, access evidence and constraints |
| R11 | An unavailable observation at intake | 3. Release-template boundary | none | none |
| R12 | Activating a stack | 4. Conditional stack activation | none | the corresponding manifest and the enabled binding entry |
| R13 | Before activating an implementing role | 4. Conditional stack activation | none | the intake record |
| R14 | Work without an application stack | 4. Conditional stack activation | none | none |
| R15 | Once a stack is active | 4. Conditional stack activation | none | none |
| R16 | Base template | 4. Conditional stack activation | none | none |
| R17 | Runtime surfaces during bootstrap | 5. Runtime surfaces | none | none |
| R18 | After the identity transition | 6. Authoring sequence | none | the approved exception record when used |
| R19 | Deferring an intake item | Exceptions | none | the recorded owner, decision trigger and affected downstream work |
| R21 | Visibility, license and security channel | 2. Template-to-derived transition | Bootstrap | LICENSE, `.github/SECURITY.md` and the intake record |

The text is canonical; `Where` names the item or section that states each rule.

In a project that has started, the intake record `project-intake.json` in `.agents/config/`
states what was chosen,
the README states it, and a bootstrap is refused. What the project did not choose is not in
its policies, roles and Skills. A later choice, such as another language or a first screen, is a
change of a Stage 01 Requirement of the product with the user's approval; its rules and references come
back from the template release the project started from.

#### 2. Template-to-derived transition

A derived repository adopts a later template release only through its own reviewed
change; it does not copy the template's own QA tree or call a check the release does
not ship, and it generates the checks of its own stack after its own design.

Visibility and license are separate decisions. A new public project gets the
MIT license, naming the license holder or author, and GitHub private
vulnerability reporting as its security channel; a repository owner or admin
enables that reporting in the repository settings, which bootstrap does not
change. A new private project gets a LICENSE holding exactly "All rights
reserved. No license is granted." and a confidential channel: an issue in the
private repository, an internal channel, or an email address, with the contact
recorded at intake. An existing LICENSE is never changed. Without a recorded
visibility neither the license nor the channel is set, and `--security-email`
is no longer required.

Generated TODOs are draft intake prompts, not approved requirements. The Requirement
that bootstrap writes, `REQ-0001`, stays a draft: it records what was chosen first. The
requirements of the product take new numbers, from `REQ-0002`.

#### 3. Release-template boundary

Model/account selection follows [Model Policy](../../../.agents/governance/model-policy.md). Generated
intake carries no upstream configured model or effort. Record destination
provider, authorized model/effort choice, available account access evidence and
permission constraints before configuring its native source. An unavailable
observation remains unobserved; do not collect credentials or private stores,
make a paid probe or change global runtime settings to complete intake.

Every role has one of four classes, and each provider gets one model and effort per
class. Choose the same intent on every provider; no equal behavior follows from it. Use
this table to choose; Model Policy owns the classes, and the common role manifest gives
each role its class:

| Class | Choose it for |
| --- | --- |
| reasoning | Decisions that are costly to reverse: requirements, architecture, risk, governance and independent review. Take the strongest model the account allows, and never lower it for review. |
| operations | Delivery and recovery steps that act on running services, where a wrong step costs more than a slow one. |
| implementation | Code, tests, security work and research, which are the bulk of the work and are checked by tests and review. |
| bounded | Commit messages, document structure and prose, whose result one reading can check. A fast model is enough. |

#### 4. Conditional stack activation

A stack becomes active only after intake names its concrete choices and creates
the corresponding manifest. Before activating an implementing
role, intake also names concrete implementation paths, accompanying
implementation-test paths, and independent verification paths with one writer
per file. Their available definitions and discovered adapters do not satisfy
this requirement. Template release, validation, documentation, security, and
operations work remains available without an application stack.

Once active, the derived project must align:

- source and test structure;
- deterministic dependency installation and lock strategy;
- lint, format, type, build, test, and project-declared coverage evidence
  with measured scope, risk, baseline, environment and explicit threshold;
- data and secret handling;
- stack-specific CI jobs and deployment approvals;
- root README and `.env.example` placeholder names;
- with a user interface, the `DESIGN.md` and the settings or design values that
  bootstrap wrote ([Design System](../04.quality/0003-design-system.md));
- current Stage 05 release, rollback, incident, and service procedures required
  by the operating model.

Activating a stack writes its entry to the stack-profile binding
`.agents/config/stack-profile-bindings.json` with `enabled: true` only after
intake names the concrete choices and the real manifests exist. Stack discovery
may detect manifests, but it never replaces the intake record or the binding
entry. The binding's shape, path, and execution rules are in
[Environment Readiness](../05.environment/0002-environment-readiness.md#conditional-technology-stack-profiles).

#### 5. Runtime surfaces

`.claude/**`, `.codex/**`, and the Antigravity native files under `.agents/`
(`.agents/agents/*.md`, `.agents/hooks.json`, `.agents/rules/antigravity-workspace.md`,
and `.agents/providers/antigravity/**`) remain provider-native adapters subordinate to
Stage 00. Do not create cross-provider hook stores, a tracked default MCP
server, or a parallel policy tree during bootstrap. `.workspace/**` and
`.agent-work/**` remain local, transient, and untracked.

#### 6. Authoring sequence

After the identity transition, use the Stage 99 Registry and forms in canonical
SDLC order: Requirement, Architecture, Spec Package, then Operations. A new
stage artifact is authored only when the upstream authority is sufficient or
an approved exception records the missing input and risk.

### Exceptions

An optional intake item may be deferred when its owner, decision trigger, and
affected downstream work are recorded. Project purpose, authority ownership,
security contact, protected-action boundaries, and any runtime required for the
next stage cannot be inferred or silently deferred.

## Enforcement

### Mechanisms

#### Verification

Confirm a dry run leaves `.project-template.json` byte-identical, a successful
bootstrap produces `workspace_mode: derived`, and no undeclared stack or stage
artifact appears. Then run the checks the project's selected stack provides.

### Limits

An available role definition and a discovered adapter do not satisfy the activation requirement (4. Conditional
stack activation). Generated TODOs are draft intake prompts, not approved
requirements (2. Template-to-derived transition), and an unavailable model or
account observation remains unobserved (3. Release-template boundary).

## Ownership

### Owner

Governance Architect writes this policy. Amending it is a Stage 00 policy change under
[Approval Boundaries](../04.quality/0001-approval-boundaries.md).

#### Related Documents

- [Bootstrap](../../../.agents/governance/bootstrap.md)
- [Environment Readiness](../05.environment/0002-environment-readiness.md)
- [Documentation Protocol](0005-documentation-protocol.md)
- [SDLC Gates](0011-sdlc-gates.md)
- [Document Lifecycle](0003-document-lifecycle.md)
- Stage 99 Templates (`docs/99.templates/README.md`)
- Project Operations guides (`docs/05.operations/README.md`)
