---
title: "Features as Separate Cargo Crates"
version: "1.0.0"
type: "sdlc/architecture-decision"
status: "accepted"
owner: "System Architect"
updated: "2026-12-30"
layer: "architecture"
artifact_id: "PROD-ADR-0001"
scope: {"subject": "hy-home.receiver", "layer": "product"}
---
# Features as Separate Cargo Crates

## Context

### Problem and Drivers

The user decided that the receiver and the later wiki reader are modules. Each must be switched on and off, and tested without a window. The CI settings name `src-tauri/Cargo.lock` and `src-tauri/target/`.

### Decision Scope

The Rust code of the app and its modules. Screens stay in `frontend/`.

## Options

### Considered Options

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Folders in `src-tauri/src/` | Least setup | Nothing stops an import between features or of Tauri | Rejected: the border would be a habit only |
| Workspace at the repository root | The usual Cargo layout | Moves the lockfile and the build folder, so CI and every path in the stack settings change | Rejected: cost without gain here |
| Workspace at `src-tauri/`, crates in `modules/` | An undeclared import does not compile; the present paths stay | Each module names its workspace; the stack settings must add `modules/`; checks must cover all members | Chosen |

### Trade-offs

A crate outside the workspace folder is less common, so its `Cargo.toml` carries a `workspace` key. A trial on 2026-12-30 kept the lockfile and the build folder in `src-tauri/`.

## Decision

### Chosen Option

`src-tauri/Cargo.toml` is the workspace root. Each feature is a crate in `modules/<name>` that depends on neither Tauri nor another module. All members are default members, so that the declared lint and test commands reach them too. Lint rules are set once for the workspace, and a test refuses a module that declares Tauri or another module.

### Authority and Effect

The user asked for modules on 2026-12-30. The user accepted this layout on 2026-12-30; pull request 4 quotes the approval.

## Consequences

### Impacts

A module gets its tokens, paths and clock as arguments, so its tests need neither the credential store nor a real Vault.

### Follow-up

The first implementing Task confirms that the format, lint and test checks reach `modules/` and adds that path to the stack settings. Reconsider the layout if a module needs a release of its own.
