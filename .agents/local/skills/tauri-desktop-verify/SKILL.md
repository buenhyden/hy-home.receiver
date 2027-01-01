---
name: tauri-desktop-verify
description: Run fast native verification for the hy-home.receiver Windows 11 Tauri 2 desktop app (frontend React/Vite/Vitest + Rust/Cargo workspace + built-worker check) without unnecessary full installs or builds.
---

# Tauri Desktop Verify

## When to Use

Use this local skill whenever modifying `frontend/`, `src-tauri/`, or `modules/` in `hy-home.receiver` before committing or opening a pull request.

## Procedure

1. **Frontend Fast Verification** (when `frontend/**` changed):
   ```powershell
   Set-Location frontend
   npm run verify:fast
   ```
   - Runs `oxlint`, `oxfmt --check`, `tsc --noEmit`, and fast `vitest run` (excluding `tests/worker.build.test.mjs`).
   - Run `npm run build` followed by `npm run test:build` whenever `render.worker.ts`, `vite.config.ts`, or bundling dependencies change.
   - Run `npm run test:coverage` to emit V8 text + `coverage/lcov.info` reports.

2. **Rust Workspace Verification** (when `src-tauri/**` or `modules/**` changed):
   ```powershell
   Set-Location src-tauri
   cargo fmt --check
   cargo clippy --locked --all-targets -- -D warnings
   cargo test --locked
   ```
   - Verifies formatting, zero-warning clippy, unit/integration tests, `tests/borders.rs` crate isolation, and `vault-receiver` golden vectors.

3. **Impact-Aware Governance & Secret Checks** (from repository root):
   ```powershell
   python scripts/project/checks.py run --stage pr --installed
   ```
   - Use `--all` when full-repository verification is explicitly required.
   - Never bypass `detect-secrets` or alter `SCAN_ACCEPTED` without an approved golden-vector contract update.
