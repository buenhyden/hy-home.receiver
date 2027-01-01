# Tauri Capability and IPC Boundary

Applies to `src-tauri/**` and `frontend/src/lib/**`.

1. **Explicit Capability Allowlist**: Every Tauri IPC command exposed to the webview must be explicitly registered in `src-tauri/capabilities/default.json` and implemented as a thin adapter in `src-tauri/src/commands/`.
2. **Token and Wiki IPC Isolation**: Tokens enter via `save_token` and are stored exclusively in Windows Credential Manager (serialized access with read-back verification); commands never return token values to the webview (only set/missing status and stable codes). Wiki commands (`wiki_*`) never accept a wiki API base URL or a PDF file path from the webview (`wiki_send_file` opens the native file picker and reads bytes in Rust without exposing the picked PDF path to the webview). Settings commands (`read_state`, `import_settings`, `pick_path`) expose only user-configured Settings fields for the Settings UI. Error codes, `Summary`, logs, and signals never contain tokens, addresses, or paths.
3. **Native Cancel-Default Confirmation**: Outbound data transfers (external LLM queries, PDF/URL wiki uploads), browser link opens from webview input, and token redirection to a new server must prompt via Windows `MessageBoxW` with Cancel as the default button, serialized so at most one confirmation dialog is open at a time.
4. **No Environment Variable Configuration**: App settings and tokens are never read from process environment variables (`modules/https-client` also ignores proxy environment variables).
5. **No Background OS Mutations**: The app never executes Git commits, never registers Windows services, and never auto-installs or connects to live production services without separate explicit user authorization.
