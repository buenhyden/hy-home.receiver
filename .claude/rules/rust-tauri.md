---
paths:
  - "src-tauri/**"
  - "modules/**"
---
# Rust & Tauri Scoped Rule (`hy-home.receiver`)

- Follow `src-tauri/AGENTS.md` and `modules/AGENTS.md`.
- Preserve `modules/vault-receiver/tests/data/*.vectors.json` byte-for-byte (`SCAN_ACCEPTED` SHA-256 contract) and `WS-ADR-0001` shared HTTPS client / TLS invariants.
- Keep tokens exclusively in Windows Credential Store; never log secrets, note bodies, or real internal addresses.
- Run `cargo fmt --check` and `cargo test --locked -q` in `src-tauri/`.
