# AGENTS.md

> Agent route for isolated Rust crates (`modules/`). Extends `/AGENTS.md` with crate-border and golden-vector rules.

## Scope

### Allowed Scope

`modules/` holds headless Rust crates inside `src-tauri/Cargo.toml`:
- `modules/https-client`: shared token-bearing HTTPS client and URL/token/path
  validators (no API knowledge, no Tauri, no feature dependency).
- `modules/vault-receiver`: queue, notes, lock/state records, signals, and
  shared golden-vector tests.
- `modules/wiki`: wiki HTTP API client, `Wiki-Contract` checks, and file/link
  validation.

#### Non-goals

Tauri shell, tray/window, and Credential Manager I/O belong to `src-tauri/`
(`src-tauri/AGENTS.md`); UI belongs to `frontend/` (`frontend/AGENTS.md`).

### Instruction Precedence

- Owner: [Backend Engineer](../.agents/roles/backend-engineer.md)
- Architecture & Local Rules: [WS-ADR-0001](../docs/00.workspace/02.architecture/02.decisions/0001-feature-modules.md),
  [WS-AD-0007](../docs/00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md),
  [Vault Golden Vectors Rule](../.agents/local/rules/vault-golden-vectors.md), and
  [Tauri Desktop Verify](../.agents/local/skills/tauri-desktop-verify/SKILL.md)
- Procedure: [Spec-Driven SDLC](../.agents/skills/spec-driven-sdlc/SKILL.md),
  [Quality Standards](../docs/00.workspace/04.quality/0006-quality-standards.md)
- Claude: [agent](../.claude/agents/backend-engineer.md) | Codex: [agent](../.codex/agents/backend-engineer.toml)

## Workflow

### Intake

- Read `WS-ADR-0001` and each crate's `tests/borders.rs` before editing
  dependencies or module APIs.
- Keep `modules/vault-receiver/tests/data/{item-id-v1,note-output-v1}.vectors.json`
  byte-identical unless a reviewed contract change updates both vectors and
  `SCAN_ACCEPTED` SHA-256 digests in `scripts/lib/policy-constants.mjs`.

### Execution

- Feature modules (`vault-receiver`, `wiki`) must never depend on Tauri, env
  vars, or each other; `modules/https-client` is the sole allowed internal
  dependency (`tests/borders.rs` enforces this).
- Pass tokens, paths, and clocks as arguments so modules stay testable offline.
- Preserve `modules/https-client` invariants: HTTPS only, no redirects, no env
  proxies, full CA file validation, and response size caps.

## Boundaries

### Authority

[Backend Engineer](../.agents/roles/backend-engineer.md#hard-stops),
[Approval Boundaries](../docs/00.workspace/04.quality/0001-approval-boundaries.md),
and [Postflight](../docs/00.workspace/04.quality/0005-postflight.md) govern
escalation, protected actions, and completion blockers.

### Secrets and External Effects

Tests use synthetic data and local mock servers only. Never include real tokens,
private host addresses, real document IDs, or real note text in fixtures or codes.

## Verification

### Checks

Run from `src-tauri/` (workspace root covering all `modules/*` crates):

- Format & lint: `cargo fmt --check` and `cargo clippy --locked --all-targets -- -D warnings`
- Tests (including `borders.rs` and golden vectors): `cargo test --locked`

### Reporting

Record commands, exit codes, and results in the owning Spec Task (or PR body
when no Spec Package is required) under
[Postflight](../docs/00.workspace/04.quality/0005-postflight.md).

#### Handoff

Hand work off through the owning Spec Task or PR record, as `/AGENTS.md` requires.
