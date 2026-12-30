---
title: "Stack Reference: Rust"
version: "1.0.2"
type: "governance/skill-reference"
status: "active"
owner: "Platform Engineer"
updated: "2026-12-22"
scope: {"subject": "Project-Template agent execution", "layer": "agent"}
---
# Stack Reference: Rust

## Purpose

The [Repo Bootstrap](../../SKILL.md) Skill sends a reader here at step 2 of the initial setup, when intake selects the `rust-backend` or `tauri-application` recipe. This reference carries the researched, source-recorded detail that the procedure deliberately leaves out: current versions, folder layouts, configuration defaults and the reasons behind each choice. It records what the generated configuration follows; the procedure, not this reference, decides what runs.

## Reference

Researched and accessed 2026-12-15.

### Version snapshot

| Item | Value | Source |
| --- | --- | --- |
| Latest stable rustc | 1.100.0 (2026-11-12). 1.101 is expected about 2026-12-24 | [R7] |
| Current edition | 2024 (stable since 1.85.0, 2025-02-20). No successor announced | [R5] |
| Resolver | `"3"` (MSRV-aware). Edition 2024 implies it. Virtual workspaces must set it | [R2] |
| rustfmt | 1.10.x (ships with the toolchain) | local `rustfmt --version` |
| `@tauri-apps/cli` | 2.13.1 | npm, 2026-12-15 |

### Crate layout (Cargo conventions) [R1]

```
Cargo.toml  Cargo.lock
src/lib.rs            # library target (put most logic here)
src/main.rs           # thin binary: parse args, call lib
src/bin/<name>.rs     # extra binaries (kebab-case file names)
tests/<name>.rs       # integration tests: public API only
tests/common/mod.rs   # shared helpers (no top-level tests/common.rs)
benches/<name>.rs     # benchmarks (criterion or divan, harness = false)
examples/<name>.rs    # runnable examples, compiled by `cargo test`
build.rs              # optional build script
```

- Unit tests go inline in `#[cfg(test)] mod tests` inside the module. Integration
  tests go in `tests/` and can see only the public API.
- Binaries should stay thin over `lib.rs`. Integration tests can only reach library crates.
- Commit `Cargo.lock` as the starting point for every package, libraries included. Since August 2023 the Cargo team
  recommends doing what is best for the project, suggests committing it as a starting point, and `cargo new`
  no longer ignores it for libraries [R8].

### Workspace layout [R2]

```
Cargo.toml          # virtual manifest: [workspace] only
crates/
  <name>-core/      # domain logic, no I/O
  <name>-cli/       # binary
  <name>-server/
```

```toml
[workspace]
members = ["crates/*"]          # flat crates/ dir is the documented recommendation
resolver = "3"

[workspace.package]
edition = "2024"
rust-version = "1.85"
license = "MIT OR Apache-2.0"

[workspace.dependencies]
serde = { version = "1", features = ["derive"] }

[workspace.lints.rust]
unsafe_code = "forbid"
[workspace.lints.clippy]
all = { level = "warn", priority = -1 }
pedantic = { level = "warn", priority = -1 }   # strict option
unwrap_used = "warn"                            # cherry-picked restriction lint
```
Members inherit with `edition.workspace = true`, `serde.workspace = true` and
`[lints] workspace = true` (Rust 1.74+) [R2]. `[profile.*]` and `[patch]` work
only in the root manifest [R2].

### rustfmt

- Put `rustfmt.toml` (or `.rustfmt.toml`) at the workspace root. Keep it minimal. Use only
  stable options such as `edition`, `style_edition = "2024"`, `max_width` and `newline_style`.
  Unstable options need nightly [R4].
- CI runs `cargo fmt --all -- --check`.

### Clippy lint levels [R3]

| Group | Default | Policy |
| --- | --- | --- |
| correctness | deny | keep |
| suspicious, style, complexity, perf | warn | CI turns warnings into errors: `cargo clippy --all-targets --all-features -- -D warnings` |
| pedantic | allow | strict option. Expect some `#[allow]`s |
| nursery | allow | cherry-pick only |
| restriction | allow | never enable as a whole group. Clippy warns if you do. Cherry-pick (`unwrap_used`, `dbg_macro`, `print_stdout` for libraries) |
| cargo | allow | enable for crates you publish |

Put lint levels in `[workspace.lints]` / `[lints]`, not in `#![warn]` attributes spread
across files. Use `#[expect(lint, reason = "...")]` for local exceptions.

### Tauri `src-tauri` [R6]

```
package.json  index.html  src/            # web frontend (see typescript.md)
src-tauri/
  Cargo.toml  build.rs (tauri_build::build())
  tauri.conf.json                          # also tells the CLI where the Rust project is
  capabilities/default.json                # command permissions for the webview
  icons/   gen/schemas/ (generated, git-ignore)
  src/lib.rs   # app code + mobile entry
  src/main.rs  # desktop entry; only calls app_lib::run()
```
Edit `lib.rs`, not `main.rs` [R6]. If you need several Rust crates, make `src-tauri` a member
of a root Cargo workspace and keep the domain logic in `crates/` so you can test it without Tauri.

### Anti-patterns

- A crate with only `main.rs` that holds all its logic, which you cannot integration-test.
- `#![deny(warnings)]` in source. It breaks builds on new toolchains. Deny in CI instead.
- `clippy::restriction` as a whole group. Per-crate copies of the lint config when a workspace exists.
- A virtual workspace with no `resolver` set. Mixed editions without a reason.
- `tests/common.rs`, which Cargo treats as its own test crate. Use `tests/common/mod.rs`.

### Sources
- [R1] https://doc.rust-lang.org/cargo/guide/project-layout.html (Cargo, current stable), accessed 2026-12-15
- [R2] https://doc.rust-lang.org/cargo/reference/workspaces.html (Cargo, current stable), accessed 2026-12-15
- [R3] https://doc.rust-lang.org/clippy/lints.html (Clippy, current stable), accessed 2026-12-15
- [R4] https://rust-lang.github.io/rustfmt/ (rustfmt 1.x), accessed 2026-12-15
- [R5] https://doc.rust-lang.org/edition-guide/rust-2024/index.html (edition 2024), accessed 2026-12-15
- [R6] https://v2.tauri.app/start/project-structure/ (Tauri 2, updated 2026-12-06), accessed 2026-12-15
- [R7] https://blog.rust-lang.org/ and https://www.phoronix.com/news/Rust-1.100-Released (Rust 1.100, 2026-11-12), accessed 2026-12-15
- [R8] https://blog.rust-lang.org/2023/08/29/committing-lockfiles.html (Cargo team guidance, 2023-08-29; now served at https://blog.rust-lang.org/2023/08/29/committing-lockfiles/), accessed 2026-12-15

### Applicability
Rust >= 1.85 (edition 2024, resolver 3). `[lints]` tables need 1.74+. Tauri 2.x.

### Review by
2027-06-15

### Refresh trigger
A new Rust edition announcement (expected 2027). Changes to Clippy lint groups. rustfmt `style_edition`
changes. Tauri 3. Cargo changes to workspace or lockfile defaults.

## Related Documents

- [Repo Bootstrap](../../SKILL.md)
- [Reference Index](../README.md)
- [Quality Tooling Policy](../quality-tooling.md)
- [Reference Refresh Procedure](../REFRESH.md)
- [Environment Readiness](../../../../../docs/00.workspace/05.environment/0002-environment-readiness.md)
