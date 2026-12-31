---
title: "One HTTPS Client for All Modules"
version: "0.1.0"
type: "sdlc/architecture-decision"
status: "proposed"
owner: "System Architect"
updated: "2026-12-31"
layer: "architecture"
artifact_id: "PROD-ADR-0002"
scope: {"subject": "hy-home.receiver", "layer": "product"}
---
# One HTTPS Client for All Modules

## Context

### Problem and Drivers

`modules/vault-receiver` holds an HTTPS client that carries a token: HTTPS only, no redirect, no proxy of the environment, a CA file that must be read whole, a limit for each answer, and codes that name no address. `modules/wiki` needs the same rules for another token. [PROD-ADR-0001](0001-feature-modules.md) forbids that one module uses another.

### Decision Scope

Where the client lives. Its behavior does not change.

## Options

### Considered Options

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| A copy in each module | No new crate | A correction of a security rule can miss one copy | Rejected |
| The core makes the requests and hands the answers over | Modules need no network code | The core learns the API of each module, and the receiver has to be rebuilt | Rejected |
| A small crate `modules/https-client` that both use | One place for the rules, and the tests of the receiver keep proving them | One exception to the border between modules | Chosen |

### Trade-offs

A change of the client reaches both modules, so the tests of both run for it. The checks run all of them anyway.

## Decision

### Chosen Option

The client moves from `modules/vault-receiver` to `modules/https-client`. This crate is no feature: it knows no API, no setting and no token of its own, and depends on neither Tauri nor a feature. A feature module may depend on it and still on no other feature. The test that guards the border allows this one name.

### Authority and Effect

Proposed to the user with SPEC-0003. It takes effect when the user accepts it. PROD-ADR-0001 stays in force and is not replaced.

## Consequences

### Impacts

The receiver keeps its codes, limits and tests. No package is added.

### Follow-up

The first Task of SPEC-0003 moves the client alone, before any code of the wiki, so that a difference in the receiver can be seen.
