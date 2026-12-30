---
title: "Purpose Reference: App Host Plugin"
version: "1.0.2"
type: "governance/skill-reference"
status: "active"
owner: "Platform Engineer"
updated: "2026-12-22"
scope: {"subject": "Project-Template agent execution", "layer": "agent"}
---
# Purpose Reference: App Host Plugin

## Purpose

The [Repo Bootstrap](../../SKILL.md) Skill sends a reader here at step 2 of the initial setup, when the plugin kind is `app-host-plugin`. This reference carries the researched, source-recorded detail that the procedure deliberately leaves out: current versions, folder layouts, configuration defaults and the reasons behind each choice. It records what the generated configuration follows; the procedure, not this reference, decides what runs.

## Reference

Researched and accessed 2026-12-15.
Shared rules: plugin.md. Example host: Obsidian (Electron, community plugins in TypeScript).
Other app hosts with a JS plugin API and a GitHub-release channel follow the same shape.

### Version snapshot (npm, 2026-12-15)
`obsidian` (API typings) 1.16.0, `esbuild` 0.28.2, `eslint-plugin-obsidianmd` 0.6.0, `typescript` 7.0.2.

### Recommended tree
```
<root>/
  manifest.json            # id, name, version, minAppVersion, description, author, isDesktopOnly
  versions.json            # plugin version -> minAppVersion; update when minAppVersion changes [O1]
  package.json             # host typings as devDependency; scripts: build, dev, test, lint
  esbuild.config.mjs       # bundle src/main.ts -> main.js (cjs), host modules external
  tsconfig.json  eslint.config.mjs
  styles.css               # optional release asset
  src/
    main.ts                # Plugin subclass: onload/onunload, register views, commands, settings
    settings.ts            # settings tab + typed defaults
    ui/                    # views, modals (host classes)
    core/                  # pure logic, no host import (unit-testable in Node)
    adapters/              # network, child process, file system
  tests/
    unit/                  # core
    smoke/                 # loads built main.js with a stubbed host module
  main.js                  # build output, git-ignored, release asset only
```

### Manifest and packaging
- Release = GitHub Release whose tag equals `manifest.json` `version` exactly (`x.y.z`, no `v`), with
  `main.js`, `manifest.json` and optional `styles.css` as assets [O1] [O2].
- The directory reads `manifest.json` from the default branch HEAD for the latest version [O1].
- `id` unique, no "obsidian"; command IDs do not repeat the plugin id; description <= 250 chars,
  action-first, ends with a period [O1] [O3].
- `isDesktopOnly: true` when using Node or Electron APIs (`fs`, `crypto`, `child_process`) [O3].
- Bundler externals: the host module, `electron`, `@codemirror/*`, `@lezer/*`, Node builtins. Format
  `cjs`. No inline source maps in release builds.

### Dependency direction
- `main.ts -> ui -> core`; `core` never imports the host. Wrap host services (vault, workspace,
  secret storage) behind small interfaces passed into core.
- Register every listener, interval and DOM event through the host's `register*` helpers so
  `onunload` cleans up.

### Lint, format, type-check
- `tsc --noEmit` strict; `module: preserve`/bundler or `nodenext` with `.ts` imports (stack/typescript.md).
- ESLint flat config with typescript-eslint typed rules plus the host's lint plugin where one exists
  (`eslint-plugin-obsidianmd`). Biome alone misses host-specific rules.
- Formatting: Biome or Prettier (one).

### Tests
- Unit: core with Node's test runner or Vitest, no host.
- Smoke: require the built `main.js` with a stub host module to catch bundling errors.
- Manual: a throwaway test vault; never a personal vault.

### Publishing
- CI on tag: check tag == `manifest.json` == `package.json`; tag commit is on the main branch; lint,
  type-check, test; build; create the release with exactly the three assets; verify the uploaded
  assets equal the built files before un-drafting.
- First listing: submit through the community directory; automated review must pass before install [O2].
- Beta channel: BRAT reads the same release assets.

### Security
- Desktop plugins run with full Node access; declare network use and files outside the vault in the
  README (the host's developer policies require disclosure).
- Secrets: host secret storage or user environment, never in `data.json` (synced with the vault).
- No `innerHTML` with note or network content; create elements via host DOM helpers.
- No telemetry, remote code or self-update.

### Anti-patterns
- Committing `main.js` to the default branch; tags with `v` prefix; manifest and package versions out of sync.
- Host imports in core, so tests need the app.
- Leaking listeners (not using `register*`), heavy work in `onload`.
- Storing credentials or private URLs in plugin settings that sync.

### Stack matrix

| Concern | TypeScript (primary) | Rust |
| --- | --- | --- |
| Entry | `src/main.ts` Plugin subclass | via WASM module called from TS |
| Bundle | esbuild `cjs`, host externals | `wasm-pack` + esbuild loader |
| Lint | ESLint + typescript-eslint + host plugin | clippy for the WASM crate |
| Tests | node:test or Vitest on core; smoke on main.js | `cargo test` on the crate |

### Sources
- [O1] https://docs.obsidian.md/plugins/releasing/submit-plugin (Submit your plugin), accessed 2026-12-15
- [O2] https://raw.githubusercontent.com/obsidianmd/obsidian-releases/master/README.md (release tag rule; via search result, secondary), not re-fetched this pass
- [O3] https://docs.obsidian.md/community-directory/submission-requirements-for-plugins, accessed 2026-12-15
- Developer policies page moved (old `Developer+policies` URL returns 404); disclosure rules not re-verified this pass
- Versions: `npm view`, run 2026-12-15

### Applicability
Obsidian API 1.5+ community plugins; other app hosts with a manifest + bundled JS release model.

### Review by
2027-06-15

### Refresh trigger
The host moving its developer-policy pages again, a new submission flow, an official lint plugin
reaching 1.0 or being required in automated review, `versions.json` retirement.

## Related Documents

- [Repo Bootstrap](../../SKILL.md)
- [Reference Index](../README.md)
- [Quality Tooling Policy](../quality-tooling.md)
- [Reference Refresh Procedure](../REFRESH.md)
- [Environment Readiness](../../../../../docs/00.workspace/05.environment/0002-environment-readiness.md)
