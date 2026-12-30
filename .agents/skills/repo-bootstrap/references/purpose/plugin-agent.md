---
title: "Purpose Reference: AI Agent Plugin"
version: "1.0.2"
type: "governance/skill-reference"
status: "active"
owner: "Platform Engineer"
updated: "2026-12-22"
scope: {"subject": "Project-Template agent execution", "layer": "agent"}
---
# Purpose Reference: AI Agent Plugin

## Purpose

The [Repo Bootstrap](../../SKILL.md) Skill sends a reader here at step 2 of the initial setup, when the plugin kind is `agent-plugin`. This reference carries the researched, source-recorded detail that the procedure deliberately leaves out: current versions, folder layouts, configuration defaults and the reasons behind each choice. It records what the generated configuration follows; the procedure, not this reference, decides what runs.

## Reference

Researched and accessed 2026-12-15.
Shared rules: plugin.md. MCP servers (P-A2): plugin-mcp.md.

### P-A1 Declarative plugin bundles (Claude Code, Codex)

#### Recommended tree (one plugin, optional marketplace in the same repo)
```
<root>/
  .claude-plugin/
    plugin.json            # Claude Code manifest; only `name` required [A1]
    marketplace.json       # optional: makes this repo a marketplace [A2]
  plugin.json              # portable manifest read by Codex ($schema agent-plugins.org 1.0.0) [A3]
  .codex-plugin/plugin.json  # Codex fallback overlay; omit when root plugin.json has extensions.com.openai [A3]
  skills/<name>/SKILL.md   # preferred over commands/ for new plugins [A1]
  agents/<name>.md
  commands/<name>.md       # legacy flat commands
  hooks/hooks.json         # {"hooks": {...}} wrapper required [A1]
  .mcp.json                # Claude Code MCP servers; Codex reads mcp.json (not a drop-in rename) [A1] [A3]
  .lsp.json  output-styles/  monitors/monitors.json
  bin/                     # on the Bash PATH while enabled; claude.ai/Cowork refuse plugins with bin/ [A1]
  scripts/                 # hook and monitor scripts
  servers/<mcp-server>/    # optional bundled MCP server source (see plugin-mcp.md)
  tests/                   # hook script tests, eval cases (evals/)
```
Multi-plugin repo: `plugins/<name>/` per plugin, and one `.claude-plugin/marketplace.json`
(Claude Code) plus `marketplace.json` in the repository's `.agents` plugins folder (Codex) at the root [A2] [A3].

#### Manifest and packaging
- Claude Code: `name` (kebab-case, namespaces components as `name:component`), `version`,
  `description`, `author`, `license`, `engines.claude-code` (semver range), `dependencies`,
  `userConfig` (with `sensitive: true` for tokens), `network.hosts` (declares, does not enforce) [A1].
- Every component path starts with `./` and must stay inside the plugin root. `..` fails validation [A1].
- Setting `version` pins users to it until you bump it. Without it, the git commit is the version [A1].
- A `CLAUDE.md` in the plugin root is not loaded; put instructions in a skill [A1].
- Codex: kebab-case `name`, `version`, `description`; OpenAI-only settings in `extensions.com.openai`
  (`apps`, `hooks`, `interface`). Hooks are not eligible for the public directory [A3].
- Names reserved by the host (`claude-*`, `anthropic-*`, official marketplace names) fail validation [A1] [A2].

#### Dependency direction
- Markdown components (skills, agents, commands) hold no code imports. Code lives in `scripts/`,
  `bin/` or a bundled server, referenced through `${CLAUDE_PLUGIN_ROOT}`.
- State goes to `${CLAUDE_PLUGIN_DATA}` (kept across updates), never to the plugin root (replaced on update) [A1].
- Read options from `${user_config.KEY}` or `CLAUDE_PLUGIN_OPTION_<KEY>`; shell-form hooks reject
  `${user_config.*}`, so use exec form with `args` [A1].

#### Lint, format, type-check, tests
- `claude plugin validate --strict <dir>` in CI for the plugin and the marketplace file [A1] [A2].
- Hook scripts: stack linters (ShellCheck for shell, Ruff for Python, Biome/ESLint for TS).
  Markdown lint for skills and agents. JSON Schema check for `plugin.json` (Codex `$schema`).
- Tests: unit tests for hook scripts (feed the hook JSON on stdin, assert exit code and stdout);
  eval cases in `evals/` run by `claude plugin eval` where used [A1].

#### Publishing
- Git marketplace (GitHub `owner/repo`, `git-subdir`, npm or HTTPS archive with `sha256`) [A2].
- Pin reviewed commits with `sha` (plugin source) or a full-SHA `ref` (marketplace source) [A2].
- Codex: repo marketplace `marketplace.json` in the repository's `.agents` plugins folder; entries need `name`, `source`,
  `policy.installation`, `category`; enable per project in `.codex/config.toml` [A3].

#### Security
- Hooks and `bin/` run with the user's rights. Keep hooks small, exec-form, quoted paths.
- `userConfig.sensitive` stores secrets in the host credential store, not `settings.json` [A1].
- Declare `network.hosts`. Avoid `http://` MCP URLs to non-loopback hosts (validator warns) [A1].
- Do not commit `.claude/settings.local.json` or host caches.

### P-A3 In-process agent-host plugins (Python runtime with `register(ctx)`)

Example host: Hermes Agent. A plugin is a directory with `plugin.yaml` and `__init__.py` whose
`register(ctx)` calls `ctx.register_tool`, `ctx.register_hook`, `ctx.register_command`,
`ctx.register_skill` [A4]. Other Python agent hosts with entry-point plugins follow the same shape.

#### Recommended tree
```
<root>/
  pyproject.toml           # [project.entry-points."<host group>"] e.g. "hermes_agent.plugins" [A4]
  src/<pkg>/
    plugin.yaml            # name, version, description, provides_tools, provides_hooks,
                           # requires_env, capabilities; v2 adds manifest_version, api_version [A4]
    __init__.py            # register(ctx): wiring only
    schemas.py             # tool JSON schemas (the model reads `description`)
    tools.py               # handlers: parse args -> call core -> return string/JSON
    core/                  # pure logic, no host import
    adapters/              # HTTP, files, subprocess
  tests/unit/  tests/integration/   # integration uses a fake ctx recording registrations
```

#### Rules
- `register(ctx)` only registers. Do not keep `ctx` in a module global; pass it to handlers via closures.
- Handlers validate arguments against the schema again (the model may send anything) and return
  bounded output.
- Install through the host (`hermes plugins install`, pip entry point, or `~/.hermes/plugins/`);
  enable explicitly (`plugins.enabled`) [A4]. Do not ship a custom installer that writes into host
  directories unless the host has no install path; if you must, make it idempotent with a verify step.
- Version in `plugin.yaml` equals `pyproject.toml` and the tag.

#### Lint, type-check, tests
- Ruff (default + `S`, `ASYNC`), mypy or ty strict, pytest (stack/python.md). Type the `ctx` as a
  `Protocol` you own so tests use a fake.
- Integration: a fake `ctx` that records `register_tool` calls; one test that imports the package
  through its entry point.

#### Security
- Host runs plugins in-process; capabilities are consent and audit, not a sandbox [A4]. Request only
  needed `capabilities`; adding one in an update needs fresh user consent [A4].
- Secrets via `requires_env` or the host secret store; never in `plugin.yaml` or logs.
- Outbound calls only to an allow-list of URLs; refuse redirects to other hosts.
- Pin installs to a full commit SHA where the host supports it [A4].

### Anti-patterns
- Putting components inside `.claude-plugin/` (only manifests belong there) [A1].
- Hooks that write into `${CLAUDE_PLUGIN_ROOT}`; shell-form hooks with unquoted paths.
- One giant skill instead of focused skills; CLAUDE.md in the plugin expecting it to load.
- Python host plugins as loose modules at the repo root, without a package or entry point.
- Tool handlers that trust model-supplied arguments, URLs or file paths.

### Stack matrix

| Concern | TypeScript | Python | Rust |
| --- | --- | --- | --- |
| Hook/script | Node script, exec form, Biome/ESLint | `uv run` script, Ruff | binary in `bin/` (cargo build in CI) |
| Bundled MCP | see plugin-mcp.md | see plugin-mcp.md | see plugin-mcp.md |
| P-A3 plugin | n/a | primary: `src/<pkg>` + entry point, pytest | n/a |
| Validate | `claude plugin validate --strict` | same | same |

### Sources
- [A1] https://code.claude.com/docs/en/plugins-reference (Plugin manifest reference, Claude Code v2.1.3xx), accessed 2026-12-15
- [A2] https://code.claude.com/docs/en/plugins/marketplace-reference (Marketplace reference), accessed 2026-12-15
- [A3] https://developers.openai.com/plugins/build/plugins (Codex plugin packaging; overview at https://learn.chatgpt.com/docs/plugins), accessed 2026-12-15
- [A4] https://hermesagent.com/docs/user-guide/features/plugins (Hermes Agent plugins; old URL hermes-agent.nousresearch.com redirects), accessed 2026-12-15

### Applicability
Claude Code v2.1.28x and later (validator MCP checks need v2.1.281; `engines` needs v2.1.323).
Codex with the portable `plugin.json` schema 1.0.0. Hermes Agent plugin manifest v1 and v2.

### Review by
2027-06-15

### Refresh trigger
A Claude Code manifest change (new required field, `experimental` keys graduating). Codex dropping
`.codex-plugin/` or changing the marketplace path. The agent-plugins.org schema 2.0. Hermes plugin
manifest v3 or a change to `register(ctx)`.

## Related Documents

- [Repo Bootstrap](../../SKILL.md)
- [Reference Index](../README.md)
- [Quality Tooling Policy](../quality-tooling.md)
- [Reference Refresh Procedure](../REFRESH.md)
- [Environment Readiness](../../../../../docs/00.workspace/05.environment/0002-environment-readiness.md)
