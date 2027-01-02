---
title: "Model Policy & Reasoning Effort"
version: "5.3.0"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2027-01-02"
scope: {"subject": "hy-home.receiver agent execution", "layer": "agent"}
---
# Model Policy & Reasoning Effort

## Purpose

Define provider-neutral model selection intent, review depth, access evidence
and fallback approval. Concrete model identifiers, aliases, effort syntax,
allowlists and exclusions belong to the selected provider's authored source.

## Scope

Applies to common role assignments, native projection, derived-project intake
and Task-scoped model invocation. The [common role manifest](../roles/role-projections.json)
assigns each canonical role one abstract class.

### Exclusions

Native mappings live in the
[Claude source](../../.claude/role-projections.json),
[Codex source](../../.codex/role-projections.json) and Antigravity source
(`.agents/providers/antigravity/role-projections.json`). The Antigravity
source maps classes and tools only. Those files are the single
native authors; generated adapters and native notes do not own another catalog.

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Assigning a model class | Role classes and task profiles | none | none |
| R2 | Read-only reviewers sharing a class with an author | Role classes and task profiles | none | none |
| R3 | Before invocation | Role classes and task profiles | none | the owning Task record |
| R4 | Provider native sources | Single native source | `python3 scripts/harness/render-provider-projections.py --check` | none |
| R5 | An eligible alternative | Single native source | none | none |
| R6 | Configuring a route | Single native source | none | dated evidence in the Task |
| R7 | Generated release and derived intake | Derived-project intake | `python3 scripts/harness/render-provider-projections.py --check` | intake output retains no upstream concrete choices |
| R8 | Before a destination adopts configured mappings | Derived-project intake | none | the destination record |
| R9 | Completing model intake | Derived-project intake | none | none |
| R10 | Observing access | Access and fallback | none | the recorded observation or unobserved access |
| R11 | The assigned route is unavailable | Access and fallback | none | the existing approval |
| R12 | A billed probe | Access and fallback | none | none |
| R13 | Recording invocation evidence | Verification | none | the owning Task record |
| R14 | A compatibility or fallback exception | Exceptions | manual review | the prospective approval |
| R15 | Mapping a class in several provider sources | Single native source | manual review | none |

The text is canonical; `Where` names the item or section that states each rule.

#### Role classes and task profiles

| Class | Required intent |
| --- | --- |
| reasoning | Deep analysis for planning, architecture, governance, risk and independent review. Preserve the review depth required by the assigned decision. |
| operations | Delivery and service operations execution with reasoning sufficient for consequential recovery and operational decisions. |
| implementation | Domain, client, validation, security, research and evaluation work requiring substantive reasoning and affected-behavior evidence. |
| bounded | Narrow message, documentation and document-structure work whose inputs and outputs can be checked within an explicit assignment. |

The class states selection intent, not runtime permission, price, provider
parity or an ordering of people. Canonical role contracts continue to own paths,
responsibility and hard stops. Read-only reviewers retain independence even
when their model class is shared with an author. Native tool and sandbox fields
project only their documented granularity; they do not enforce writable path
ownership.

Before invocation, the owning Task records purpose and risk, canonical role,
selected provider/model/effort/tools, available access evidence, actual
applicable resource constraints and any fallback approved for that condition.
Reuse the configured route when applicable. Deterministic checks run their
existing checker and require no model call.

#### Single native source

Each provider source declares class mappings, per-role native permissions,
Skill invocation metadata and its concrete model policy. The renderer combines
that source with canonical role identity and the common class assignment.
Validation checks the closed source, configured mappings, exclusions and
rendered bytes. A generated adapter is a projection, not a second model choice.

Every configured source gives one class the same capability grade and the same
effort, so a role works at the same depth whichever provider runs it. The grade
follows each provider's own description of its models: the most capable one for
reasoning, the main one for operations and implementation, the efficient one for
bounded work. A provider with more grades than that may split the middle one.
An equal grade states the same selection intent; it claims no equal behavior or
price between providers.

An eligible alternative is a candidate for prospective Task approval, never an
automatic fallback. Restrictions on narrow utility, asynchronous review or
compatibility exceptions stay beside the relevant identifier in the native
source. Their presence does not override the role contract or approve use.
When configuring a route, verify official provider documentation and installed
runtime support for its exact fields, then record dated evidence in the Task.
Preserve configured choices until a scoped change approves a replacement.

#### Derived-project intake

Maintenance-source choices are not destination account access or project
approval. Generated release and derived intake preserve canonical roles, native
discovery routes and permission restrictions while marking model selection as
`intake`. Every native class mapping is empty in that state, and no upstream
concrete model, effort or model eligibility catalog is retained. Missing model
fields delegate selection to the actual runtime; they do not prove a particular
model or permission to use an account.

The destination records supported provider, actual model/account availability,
selected model and supported effort, tool restrictions and approving scope
before adopting configured mappings. Credentials and private runtime stores
are never intake artifacts. Selection of one provider does not establish access
to another. Unobserved native behavior remains explicitly unobserved; do not
install, upgrade, probe a paid route or alter global settings to make intake
appear complete.

#### Access and fallback

Repository adoption, published product support, account access, native
invocation and observed enforcement are separate observations. A catalog entry
or static check proves neither access nor successful invocation. Use an
authorized read-only runtime observation when available; record runtime/version,
command, date, result and limits. Otherwise record access as unobserved.

If the assigned route is unavailable, stop that invocation and report the
missing capability. A substitute requires an existing approval naming its
profile, condition, model/effort/tools and any applicable actual resource
ceiling. Do not silently choose a nearby class, broaden tools, increase cost,
lower review depth or infer approval from a listed alternative. No fallback
executor is adopted by this policy.

A billed probe is a billed call under [Budget and Context](./budget-and-context.md),
not a free access observation. Technical IO limits, actual token/spend ceilings
and cancellation retain their purpose. Ordinary authorized work needs no
session deadline, attempt allowance or verification-reserve approval.

### Exceptions

A compatibility or fallback exception requires prospective approval for its
actual condition and scope under [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md).
Without that approval the unavailable route remains unavailable. Cost or speed
cannot waive review independence, required evidence or a security check.

## Enforcement

### Mechanisms

#### Verification

Use `node scripts/render-projections.mjs --check`
for changed projection inputs.
Confirm that each configured adapter matches its role's 2027.01.01 4-tier routing in `.agents/config/harness-routing.json` (`frontier`/`planning`/`implementation`/`fast`) and permission source, with zero pre-2027 legacy model identifiers. When introducing a newer model generation, re-evaluate overly prescriptive prompt constraints against `npm run eval:run` (freedom recalibration).
Apply [Quality Standards](../../docs/00.workspace/04.quality/0006-quality-standards.md) to retained and refreshed
observations; static success does not establish account access or enforcement.
Record support, access, invocation, effort/tools, fallback approval, failures
and not-run checks separately in the owning Task.

### Limits

Native tool and sandbox fields project only their documented granularity and
do not enforce writable path ownership (Role classes and task profiles). A
catalog entry or static check proves neither access nor successful invocation
(Access and fallback), and static success does not establish account access or
enforcement (Verification). Missing model fields do not prove a particular
model or permission to use an account (Derived-project intake). No fallback
executor is adopted by this policy (Access and fallback).

## Ownership

### Owner

Governance Architect writes this policy. Amending it is a Stage 00 policy change under
[Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md).

#### Related Documents

- [Provider Support Matrix](./provider-support.md)
- [Role Routing](./role-routing.md)
- [Project Initialization Intake](../../docs/00.workspace/03.process/0008-project-initialization-intake.md)
- [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- [Budget and Context](./budget-and-context.md)
- [Standards](../../docs/00.workspace/01.project/0001-standards.md)
