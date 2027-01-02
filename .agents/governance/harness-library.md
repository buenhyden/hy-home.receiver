---
title: "Harness Governance"
version: "6.2.6"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2027-01-01"
scope: {"subject": "hy-home.receiver agent execution", "layer": "agent"}
---
# Harness Governance

## Purpose

Keep runtime adapters, Skills, hooks, fixtures, and validation thin,
provider-aware, and subordinate to current Stage 00 authority.

## Scope

Applies to `.claude/**`, `.codex/**`, governed Skills, `scripts/harness/**`,
runtime conformance, provider hooks, runtime fixtures, and derived-project
activation.

### Exclusions

This policy does not own native event wiring, which Requirements item 1 keeps
at its provider, and it grants no plugin installation or native change, as the
Skill source rule states.

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Placing common policy, role semantics and provider-native material | item 1 | manual review | inspection of the final tracked and untracked tree confirms the single common root |
| R2 | Deriving the adapter inventory | item 2 | manual review | none |
| R3 | Contents of `.agents/` | item 3 | manual review | inspection of the final tracked and untracked tree confirms the single common root |
| R4 | Retired roots | item 3 | `scripts/verify-fast.mjs` | inspection of the final tracked and untracked tree confirms no retired namespace |
| R5 | A host-created read-only mount blocks retirement | item 3 | none | none |
| R6 | Assessing prose meaning | item 3 | manual review | none |
| R7 | Authoring a Skill | item 4 | manual review | Skill quality verification |
| R8 | Authoring a hook | item 5 | manual review | verification of provider-native hooks |
| R9 | Authoring a fixture | item 6 | manual review | none |
| R10 | Runtime conformance | item 7 | manual review | verification of affected runtime contracts |
| R11 | Unsupported native behavior | item 8 | none | the recorded gap |
| R12 | Runtime output, dispatch packets, logs, and generated intelligence | item 9 | none | inspection of the final tree confirms no generated output became authority |
| R13 | Enabling a dependency, model, MCP server, hook, permission, or external integration | item 10 | manual review | none |
| R14 | Running a correction loop | item 11 | `scripts/hooks/stop-self-heal.mjs` (only for the observations it executes) | none |
| R15 | Each correction in a loop | item 11 | `scripts/hooks/stop-self-heal.mjs` (optional explicit cap) | none |
| R16 | Stopping a correction loop | item 11 | `scripts/hooks/stop-self-heal.mjs` (only for the observations it executes) | the recorded authorization the loop needed |
| R17 | Before each loop iteration | item 11 | none | none |
| R18 | Reaching a loop limit | item 11 | none | the owning Spec Task record |
| R19 | Stopped loop observations | item 11 | `scripts/hooks/stop-self-heal.mjs` | the recorded reset reason |
| R20 | Using another loop mechanism | item 11 | none | none |
| R21 | Loop helpers and checks | item 11 | none | the separate contract-change Task |
| R22 | Using or changing a Skill | Skill authority and source selection | none | none |
| R23 | Selecting a Skill source | Skill authority and source selection | none | distinct runtime evidence for discovery, explicit invocation and enforcement |
| R24 | Skill bundle resources | Skill authority and source selection | manual review | none |
| R25 | A derived project activating stack- or provider-specific tooling | Exceptions | manual review | intake, approval and the executable rollback |

The text is canonical; `Where` names the item or section that states each rule.

1. Provider-neutral agent execution and enforcement policy and role semantics
   live in the real repository-owned `.agents/` directory. Workspace policy
   shared by people and agents remains at
   [Workspace Policies](../../docs/00.workspace/README.md). Provider-owned sources hold native metadata, permissions and
   model eligibility; generated role adapters carry one route to their canonical
   authority. Native event wiring stays at its provider. Common selection intent
   and native expression are separate owners, not duplicate model catalogs.
2. Canonical role filenames derive the adapter inventory. Do not maintain a
   separate role TSV, frozen hash list, count-only fixture, or copied role body.
3. `.agents/` is the common authority, not a compatibility namespace. Its
   governance, roles and Skills must be ordinary repository-owned files and
   directories; external links, duplicate common bodies and legacy consumers
   fail validation. The former physical governance hub and unrelated retired
   namespace roots must be absent
   from both Git and the filesystem, including empty directories and symlinks.
   A host-created read-only mount is a required blocker; never bypass it or
   report it as successful retirement. `RETIRED_ROOTS` in
   `scripts/verify-fast.mjs` is the one list of retired roots.
   Runtime and router checks protect actual surfaces and authority routes;
   the semantic review that [Independent Review](../../docs/00.workspace/04.quality/0004-independent-review.md) requires assesses prose meaning.
   Retired-name word bans and fixed Skill counts do not supply that review.
   A check that another owner already supplies is not repeated here.
4. Skills are narrow reusable procedures. They may sequence work but cannot
   define a new lifecycle, approval boundary, role, status, or policy.
5. Hooks are provider-native event handlers for advisory context or named checks.
   A hook cannot authorize
   an SDLC transition, must not duplicate validator logic, and is never replayed
   across providers.
6. Fixtures contain minimum scenario input only. They do not own provider
   inventory, canonical paths, role counts, workflow topology, tool versions,
   or policy; validators derive those facts from current owners.
7. Runtime, adapter, hook, retired-surface, and Skill conformance has one
   owner, and wider validation relies on that owner instead of a second check.
8. Provider capability parity is not required. Unsupported native behavior is
   recorded as a gap and is never simulated by an unverified compatibility
   surface.
9. Runtime output, logs, and generated intelligence remain under ignored
   `.workspace-tmp/** (ephemeral; .workspace-memory/** & .workspace-sessions/** for runtime state)` paths; dispatch packets and the dispatcher's default run state
   stay under the private `.workspace-memory/runtime/dispatch/`. None of them becomes governed authority.
   The run that creates one removes it on success or cancel; one kept to
   recover a failure names its owner, resume point and deletion condition in
   the owning Task.
10. Enabling a dependency, model, MCP server, hook, permission, or external
    integration follows Approval Boundaries. MCP is an explicit approved
    opt-in; the repository tracks no default server.
11. A correction loop states its actual stopping conditions. No default work
    deadline or correction-count allowance limits authorized progress. One iteration is a single observe-change-observe cycle against a
    named check: read the failure, make one change addressing it, run that same
    check again. Work that does not run the check again is not an iteration of
    this loop.

    Each correction needs a new hypothesis and an observable change. The helper
    has no default correction cap. An explicit caller-requested cap must name
    its actual resource purpose; it is not a repository-wide work allowance or
    a requirement to reauthorize independently approved work. Stop on the second
    occurrence of an identical failure identity. Failure identity is the
    diagnostic code together with its path where the check emits one, and
    otherwise the normalized first error line.

    Stop on stagnation, meaning an iteration whose change set is empty or
    byte-identical to the previous iteration's. Stop on cancellation, meaning
    a user interrupt, or an iteration that would cross an approval boundary;
    in the second case record the authorization the loop needed and stop,
    rather than rephrasing the action into something that avoids asking.
    Classify the next state-changing action against
    [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md) before each iteration, not
    once at the start.

    Reaching any of these limits is a recorded outcome, never a lifecycle
    transition. Record it in the owning Spec Task under
    [Memory and Context](./memory-and-context.md), naming the last failure and
    the next action. The Task is where a loop's state lives.

    `scripts/hooks/stop-self-heal.mjs` applies these conditions only to the
    observations it executes. It runs a named check, derives failure identity,
    compares change sets and returns a continue-or-stop decision. Its optional
    explicit cap does not constrain unobserved agent work. Existing stopped
    observations remain stopped until an explicit reset records its reason;
    resetting the projection grants no new authority and moves no lifecycle.
    Agents preserve the same failure, cancellation and authorization guards
    when using another mechanism.

    The prohibition that survives is on a second authority, not on a mechanism.
    The loop adds no scheduler, no daemon, no public workspace command, and no
    tracked ledger; helper state is transient support and is a projection of the
    owning Task, never the record. A helper must not weaken a check to make a
    loop finish, and a change to a check's own definition during a loop ends
    that loop and routes the change to a separate contract-change Task.

#### Skill authority and source selection

A Skill cannot expand its caller's role, tool allowlist or approval scope. Reuse
an existing procedure; changes stay within an approved Task and update its
current catalog. Workspace Skills and identically named installed plugins are
distinct sources: read the intended `.agents/skills/<name>/SKILL.md` or its
generated entrypoint rather than assuming a bare name selects that procedure.
Codex discovers the common packages; Claude uses generated ordinary-file
entrypoints. Discovery, explicit invocation and enforcement require distinct
runtime evidence. This policy grants no plugin installation or native change.

A Skill owns only resources unique to its procedure: scripts for execution,
references reached by a step and assets filled by its output. A second consumer
moves a shared resource to its existing common owner. Every bundled file is
reachable from SKILL.md or a linked resource index; transitive links suffice.
Empty bundle directories are defects, not placeholders. Forms and bundled
documents continue to resolve through Registry.

### Exceptions

A derived project may activate stack- or provider-specific tooling after
intake, approval, and an executable rollback. It must preserve canonical
authority routing and cannot restore retired namespaces or copy role and policy
bodies into adapters.

#### Approval and Review

Activation requires intake and approval, as Exceptions states, and Requirements item 10
routes enabling a dependency, model, MCP server, hook, permission, or external
integration through [Approval
Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md).

## Enforcement

### Mechanisms

#### Verification

Verify affected runtime contracts, provider-native hooks, Skill quality and
retired-surface behavior. Final-input evidence and any broader profile selection
follow [Quality Standards](../../docs/00.workspace/04.quality/0006-quality-standards.md) and
[Validation Lifecycle](../../docs/00.workspace/04.quality/0007-validation-lifecycle.md); handoff alone adds no aggregate invocation. Inspect the
final tracked and untracked tree to confirm the single common root and no retired namespace,
generated output, or provider-local credential became authority.

### Limits

`scripts/hooks/stop-self-heal.mjs` applies the loop's stopping conditions
only to the observations it executes, and its optional explicit cap does not
constrain unobserved agent work; agents keep the same guards themselves when
using another mechanism (Requirements item 11). Runtime and router checks
protect actual surfaces and authority routes, not prose meaning; retired-name
word bans and fixed Skill counts do not supply the semantic review that Quality
Standards section 4 requires (Requirements item 3). Skill discovery, explicit
invocation and enforcement each require their own runtime evidence (Skill
authority and source selection).

## Ownership

### Owner

Governance Architect writes this policy. Amending it is a Stage 00 policy change under
[Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md).

#### Related Documents

- [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- [Role Routing](./role-routing.md)
- [Memory and Context](./memory-and-context.md)
- [Provider Support](./provider-support.md)
- [Environment Readiness](../../docs/00.workspace/05.environment/0002-environment-readiness.md)
- [Scripts Inventory](../../scripts/README.md)
