---
title: "Purpose Reference: MCP Server"
version: "1.0.2"
type: "governance/skill-reference"
status: "active"
owner: "Platform Engineer"
updated: "2026-12-22"
scope: {"subject": "Project-Template agent execution", "layer": "agent"}
---
# Purpose Reference: MCP Server

## Purpose

The [Repo Bootstrap](../../SKILL.md) Skill sends a reader here at step 2 of the initial setup, when the plugin kind is `mcp-server`. This reference carries the researched, source-recorded detail that the procedure deliberately leaves out: current versions, folder layouts, configuration defaults and the reasons behind each choice. It records what the generated configuration follows; the procedure, not this reference, decides what runs.

## Reference

Researched and accessed 2026-12-15.
Shared rules: plugin.md. An MCP server is a process that a host (client) connects to over stdio or
Streamable HTTP. Spec revision 2026-07-28 [M1].

### Version snapshot (registries, 2026-12-15)

| SDK | Package | Version | Tier [M2] |
| --- | --- | --- | --- |
| TypeScript v2 | `@modelcontextprotocol/server`, `@modelcontextprotocol/client` | 2.5.0 | 1 |
| TypeScript v1 | `@modelcontextprotocol/sdk` (`v1.x` branch, fixes only) | 1.32.2 | 1 |
| Python | `mcp` (PyPI) | 2.3.0 | 1 |
| Rust | `rmcp` (crates.io) | 3.14.0 | 1 |
| Java | `io.modelcontextprotocol.sdk:mcp` | 2.2.1 | 2 |
| Kotlin | `io.modelcontextprotocol:kotlin-sdk` | 0.16.0 | 3 |
| Tools | `@modelcontextprotocol/inspector` 2.19.0, `@anthropic-ai/mcpb` 2.1.2 | | |

The TS v2 SDK implements spec 2026-07-28, takes Standard Schema (Zod v4, Valibot, ArkType) and runs on
Node, Bun and Deno [M3]. Start new TS servers on v2.

### Recommended tree
```
<root>/
  package.json | pyproject.toml | Cargo.toml | build.gradle.kts
  manifest.json            # only when shipping an .mcpb bundle (mcpb pack)
  src/
    main / __main__        # transport selection (stdio default), config, start
    server                 # builds the server: registers tools/resources/prompts
    tools/<tool>.*         # one file per tool: input schema, handler, output schema
    core/                  # domain logic, no SDK import
    adapters/              # upstream APIs, files, db
  tests/
    unit/                  # core + handlers with fakes
    integration/           # in-memory or stdio client from the same SDK calling the server
```

### Dependency direction
- `main -> server -> tools -> core <- adapters`. Only `main`, `server` and `tools` import the SDK.
- Tool handlers parse input with the declared schema, call core, and map results and errors to MCP
  results (`isError` for tool failures, protocol errors only for protocol misuse).

### Transport rules
- stdio: newline-delimited JSON-RPC on stdin/stdout; write logs to stderr only, never stdout [M4].
- Streamable HTTP: each message is a POST to one endpoint; replies are JSON or a request-scoped SSE
  stream [M4]. 2026-07-28 is per-request: protocol version and capabilities travel in each request's
  `_meta`; earlier revisions used an `initialize` session, and servers that must serve older clients
  follow the spec's backward-compatibility matrix [M1] [M4].
- Bind local HTTP servers to `127.0.0.1`, validate `Origin`, require auth for remote servers.

### Lint, format, type-check
- Stack defaults (quality-tooling.md). Strict typing matters: schemas are the contract.
- Generate tool input/output schemas from one typed definition (Zod/Pydantic/serde+schemars); never
  hand-write the JSON Schema next to the type.

### Tests
- Unit: core and handlers directly.
- Integration: SDK client over an in-memory or stdio transport; assert `tools/list` names, schemas
  and one call per tool. Run MCP Inspector manually for debugging.
- Snapshot the tool list (names, descriptions, schemas): a changed description changes model behaviour.

### Publishing and distribution
- npm package with a `bin` (run by `npx`), PyPI package with a console script (run by `uvx`), crate
  binary, or JVM fat jar. Version once, tag in CI.
- Desktop hosts: `.mcpb` bundle (`mcpb pack`). Claude Code plugins can reference `.mcpb` files or URLs
  in `mcpServers` [M5].
- Inside a P-A1 plugin: `.mcp.json` entry with `${CLAUDE_PLUGIN_ROOT}` paths and secrets via
  `${user_config.KEY}` [M5].

### Security
- Tools are arbitrary code execution; hosts must get user consent before calls; tool annotations from
  untrusted servers are untrusted [M1]. Write descriptions that state side effects.
- Least privilege: read-only tools by default; separate write tools; scoped upstream tokens.
- Validate every argument (paths inside an allowed root, URL allow-list, size limits). Return no secrets
  in results or errors.
- Remote servers: OAuth 2.1 per the spec's authorization section; check token audience; no token passthrough.

### Anti-patterns
- `console.log`/`print` to stdout in a stdio server (corrupts the stream).
- One "do anything" tool (`run_sql`, `exec`) instead of narrow tools.
- SDK types leaking into core; hand-maintained JSON Schemas drifting from code.
- New TS servers on the v1 `@modelcontextprotocol/sdk` package.

### Stack matrix

| Concern | TypeScript | Python | Rust | Java | Kotlin |
| --- | --- | --- | --- | --- | --- |
| SDK | `@modelcontextprotocol/server` 2.x | `mcp` 2.x (FastMCP-style decorators) | `rmcp` | `io.modelcontextprotocol.sdk:mcp` (Spring AI integration optional) | `kotlin-sdk` (Tier 3, check spec support) |
| Schema source | Zod v4 / Valibot | Pydantic / type hints | `schemars` | Jackson + JSON Schema | kotlinx.serialization |
| Run | `npx <pkg>` | `uvx <pkg>` | binary | `java -jar` | `java -jar` |
| Tests | Vitest + SDK client | pytest + SDK client | `#[tokio::test]` + client | JUnit 6 | JUnit 6 / kotest |

### Sources
- [M1] https://modelcontextprotocol.io/specification/latest (revision 2026-07-28), accessed 2026-12-15
- [M2] https://modelcontextprotocol.io/docs/sdk (SDK tiers), accessed 2026-12-15
- [M3] https://github.com/modelcontextprotocol/typescript-sdk (v2 README), accessed 2026-12-15
- [M4] https://modelcontextprotocol.io/specification/2026-07-28/basic/transports, accessed 2026-12-15
- [M5] https://code.claude.com/docs/en/plugins-reference (mcpServers, bundles), accessed 2026-12-15
- Versions: `npm view`, PyPI JSON, crates.io API, Maven Central metadata, run 2026-12-15

### Applicability
Spec 2026-07-28 and SDKs that implement it. For servers that must serve pre-2026-07-28 clients, keep
the initialize-based fallback the SDK provides.

### Review by
2027-06-15

### Refresh trigger
A new MCP spec revision. TS v1 SDK end of support. Python `mcp` 3.0. Java SDK reaching Tier 1 or
Kotlin SDK tier change. MCPB format 3.

## Related Documents

- [Repo Bootstrap](../../SKILL.md)
- [Reference Index](../README.md)
- [Quality Tooling Policy](../quality-tooling.md)
- [Reference Refresh Procedure](../REFRESH.md)
- [Environment Readiness](../../../../../docs/00.workspace/05.environment/0002-environment-readiness.md)
