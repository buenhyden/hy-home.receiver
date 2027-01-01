# Local Agent Rules and Skills (`hy-home.receiver`)

Repository-specific AI agent rules and skills for the `hy-home.receiver` Windows 11 Tauri 2 desktop application.

- Common workspace governance, roles, and shared skills remain under `.agents/governance/`, `.agents/roles/`, and `.agents/skills/`.
- Local files in `.agents/local/` never weaken common approval boundaries, secret handling, or Stage 00 policies.

## Local Rules

- [Tauri Capability and IPC Boundary](./rules/tauri-capability-and-ipc.md)
- [Vault Receiver Golden Vectors and Safety](./rules/vault-golden-vectors.md)
- [Design System Console Theme and Accessibility](./rules/design-system-console-theme.md)

## Local Skills

- [tauri-desktop-verify](./skills/tauri-desktop-verify/SKILL.md)
