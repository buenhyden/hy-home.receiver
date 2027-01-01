# AGENTS.md

> Agent route for the Tauri 2 desktop core (`src-tauri/`). Extends `/AGENTS.md` with Rust/Tauri commands and security boundaries.

## Scope

### Allowed Scope

`src-tauri/` is the Cargo workspace root (`src-tauri/Cargo.toml`) and owns the
Tauri 2 shell (`lib.rs`, `tray.rs`, `window.rs`), narrow IPC commands
(`src/commands/`), core domain orchestration (`src/domain/`), Windows Credential
Manager access, native `MessageBoxW` dialogs, and `capabilities/default.json`.

#### Non-goals

Headless feature crates belong to `modules/` (`modules/AGENTS.md`); frontend
screens and styles belong to `frontend/` (`frontend/AGENTS.md`).

### Instruction Precedence

- Owner: [Backend Engineer](../.agents/roles/backend-engineer.md)
- Architecture & Local Rules: [WS-AD-0007](../docs/00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md),
  [WS-ADR-0001](../docs/00.workspace/02.architecture/02.decisions/0001-feature-modules.md),
  [Tauri IPC Rule](../.agents/local/rules/tauri-capability-and-ipc.md), and
  [Tauri Desktop Verify](../.agents/local/skills/tauri-desktop-verify/SKILL.md)
- Procedure: [Spec-Driven SDLC](../.agents/skills/spec-driven-sdlc/SKILL.md),
  [Quality Standards](../docs/00.workspace/04.quality/0006-quality-standards.md)
- Claude: [agent](../.claude/agents/backend-engineer.md) | Codex: [agent](../.codex/agents/backend-engineer.toml)

## Workflow

### Intake

- Read `WS-AD-0007`, `src-tauri/Cargo.toml`, `src-tauri/capabilities/default.json`,
  and the owning Spec/Task before changing commands, capabilities, or domain code.
- Keep `src-tauri/Cargo.lock` and `rust-toolchain.toml` aligned with
  `.agents/config/stack-profile-bindings.json`.

### Execution

- Allow every IPC command explicitly in `capabilities/default.json`. Tokens enter
  via `save_token` and are never returned to the webview (only set/missing status).
  Wiki commands (`wiki_*`) never accept an API URL or PDF file path from the
  webview (`wiki_send_file` opens the native picker and reads bytes in Rust);
  `read_state`, `import_settings`, and `pick_path` expose only Settings UI fields.
- Use Windows `MessageBoxW` directly with Cancel as default for outbound data,
  external links, and new-server token confirmations (one dialog at a time).
- Store tokens exclusively in Windows Credential Manager (serialized + read-back).
  Never read settings/tokens from env vars, run Git commits, or register services.
- Register new crates in both `members` and `default-members` of `Cargo.toml`.

## Boundaries

### Authority

[Backend Engineer](../.agents/roles/backend-engineer.md#hard-stops),
[Approval Boundaries](../docs/00.workspace/04.quality/0001-approval-boundaries.md),
and [Postflight](../docs/00.workspace/04.quality/0005-postflight.md) govern
escalation, protected actions, and completion blockers.

### Secrets and External Effects

Never log or return tokens, real notes, private hostnames, or local paths in
error codes, `Summary`, logs, or signals. Live connections and app installation
require separate explicit user authorization.

## Verification

### Checks

Run from `src-tauri/`:

- Format & lint: `cargo fmt --check` and `cargo clippy --locked --all-targets -- -D warnings`
- Tests: `cargo test --locked`
- Merge build: `cargo tauri build --debug` (requires `frontend/dist/`)

### Reporting

Record commands, exit codes, and results in the owning Spec Task (or PR body
when no Spec Package is required) under
[Postflight](../docs/00.workspace/04.quality/0005-postflight.md).

#### Handoff

Hand work off through the owning Spec Task or PR record, as `/AGENTS.md` requires.
