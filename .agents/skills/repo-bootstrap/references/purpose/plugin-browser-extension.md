---
title: "Purpose Reference: Browser Extension"
version: "1.0.2"
type: "governance/skill-reference"
status: "active"
owner: "Platform Engineer"
updated: "2026-12-22"
scope: {"subject": "Project-Template agent execution", "layer": "agent"}
---
# Purpose Reference: Browser Extension

## Purpose

The [Repo Bootstrap](../../SKILL.md) Skill sends a reader here at step 2 of the initial setup, when the plugin kind is `browser-extension`. This reference carries the researched, source-recorded detail that the procedure deliberately leaves out: current versions, folder layouts, configuration defaults and the reasons behind each choice. It records what the generated configuration follows; the procedure, not this reference, decides what runs.

## Reference

Researched and accessed 2026-12-15.
Shared rules: plugin.md.

### Version snapshot (npm, 2026-12-15)
`wxt` 0.21.5, `vite` 8.4.3, `web-ext` 10.10.0, `@types/chrome` 0.3.10, `webextension-polyfill` 0.12.0,
`@crxjs/vite-plugin` 3.0.0 (alternative to WXT).

### Platform facts
- Chrome: MV2 is gone. Chrome 139+ runs no MV2 extensions; the Web Store removed all MV2 items on
  2026-08-31 [B1]. Build MV3 only for Chromium.
- MV3: background service worker (Chromium), no remotely hosted code, `declarativeNetRequest` instead
  of blocking `webRequest` [B2].
- Firefox: MV3 since 109; background as event page (`background.scripts`), non-persistent;
  from 127 host permissions show at install, but users can revoke any host permission later, so check
  and request at runtime; CSP under `content_security_policy.extension_pages` with only `'self'` and
  `'wasm-unsafe-eval'` [B3].
- Firefox: new extensions must declare `browser_specific_settings.gecko.data_collection_permissions`
  (`none` when collecting nothing); missing it blocks signing [B4]. The same `gecko` block holds the add-on `id`.
- WXT defaults: MV3 for Chromium, MV2 for Firefox and Safari unless `--mv3` [B5]. Build Firefox with
  `--mv3` unless you need old Firefox.

### Recommended tree (WXT, `srcDir: 'src'`)
```
<root>/
  wxt.config.ts            # manifest fields (name, permissions, host_permissions, gecko settings)
  web-ext.config.ts        # dev browser startup
  package.json  tsconfig.json  eslint.config.mjs | biome.json
  src/
    entrypoints/
      background.ts        # service worker / event page: privileged work, message router
      content/index.ts     # content script: DOM only, no secrets
      popup/  options/     # UI pages (index.html + main.ts)
    core/                  # pure logic shared by entrypoints, no `browser.*` import
    messaging/             # typed message contracts + sender validation
    adapters/              # storage, fetch to declared hosts
  public/                  # static assets copied as-is (icons)
  tests/unit/  tests/e2e/
  .output/                 # build output, git-ignored
```
WXT generates `manifest.json` from `wxt.config.ts` and the entrypoints [B6]. Without WXT, keep a
hand-written `manifest.json` in `src/` and build per browser with Vite.

### Dependency direction
- `entrypoints -> messaging -> core`; `adapters` implement storage/network for core.
- Content scripts are untrusted: they send typed requests; the background validates sender and
  payload and does the privileged call [B7].
- Use the `browser` namespace (WXT or polyfill) so one code base serves Chrome and Firefox.

### Lint, format, type-check
- `tsc --noEmit` strict (WXT generates `.wxt/tsconfig.json` to extend). ESLint+typescript-eslint or Biome.
- `web-ext lint` on the Firefox build in CI (manifest and AMO policy checks).
- `wxt prepare` before type-check in CI so generated types exist.

### Tests
- Unit: core and messaging with Vitest (WXT ships a Vitest plugin that fakes the `browser` API).
- E2E: Playwright with the built extension loaded in Chromium (persistent context); Firefox smoke via `web-ext run`.

### Publishing
- `wxt zip` per target (`-b firefox` also produces a sources zip for AMO review); upload to the Chrome
  Web Store and AMO, or `wxt submit` with store credentials held as CI secrets.
- One version in `package.json`; WXT writes it into the manifest. Tag-driven CI build.
- Store review needs a single-purpose description and a permission justification per permission.

### Security
- Minimum `permissions`; narrow `host_permissions` match patterns; prefer `activeTab` and
  `optional_host_permissions` requested at the moment of use [B7].
- Keep `web_accessible_resources` and `externally_connectable` minimal [B7].
- Explicit CSP (`default-src 'self'`); no `eval`, no `innerHTML` with page data [B7].
- HTTPS only. No secrets in content scripts or in `storage.sync`. Validate `sender.id` and message shape [B7].
- Declare Firefox data collection honestly; consent is shown at install from Firefox 140 [B4].

### Anti-patterns
- `<all_urls>` host permission by default; requesting permissions "for later".
- Business logic in content scripts; trusting messages from content scripts.
- Remote scripts or `eval` (rejected in MV3 stores).
- Separate code bases per browser; MV2 builds for Chromium.
- Global state in the service worker (it is terminated when idle); keep state in `storage`.

### Stack matrix

| Concern | TypeScript (primary) | Rust |
| --- | --- | --- |
| Framework | WXT (Vite 8) or Vite + `@crxjs/vite-plugin` | WASM module (`wasm-pack`), loaded by the TS shell; CSP needs `'wasm-unsafe-eval'` |
| Lint | ESLint+tseslint or Biome; `web-ext lint` | clippy |
| Tests | Vitest (WXT plugin), Playwright | `wasm-bindgen-test` |

### Sources
- [B1] https://developer.chrome.com/docs/extensions/develop/migrate/mv2-deprecation-timeline (latest entry 2026-08-31), accessed 2026-12-15
- [B2] https://developer.chrome.com/docs/extensions/develop/migrate/what-is-mv3, accessed 2026-12-15
- [B3] https://extensionworkshop.com/documentation/develop/manifest-v3-migration-guide/, accessed 2026-12-15
- [B4] https://blog.mozilla.org/addons/2025/10/23/data-collection-consent-changes-for-new-firefox-extensions/ (via search result), not re-fetched this pass
- [B5] https://wxt.dev/guide/essentials/target-different-browsers.html (WXT 0.21.5), accessed 2026-12-15
- [B6] https://wxt.dev/guide/essentials/project-structure.html (WXT 0.21.5), accessed 2026-12-15
- [B7] https://developer.chrome.com/docs/extensions/develop/security-privacy/stay-secure, accessed 2026-12-15
- WXT zip/submit and Vitest plugin: wxt.dev publishing and unit-testing guides, not re-fetched this pass
- Versions: `npm view`, run 2026-12-15

### Applicability
MV3 extensions for Chromium browsers and Firefox 128+. Safari Web Extensions need Xcode packaging
and are out of scope here.

### Review by
2027-06-15

### Refresh trigger
WXT 1.0. Firefox adding MV3 `service_worker` support or changing the WXT default. A Chrome Web Store
policy change on permissions or remote code. AMO policy changes to data collection.

## Related Documents

- [Repo Bootstrap](../../SKILL.md)
- [Reference Index](../README.md)
- [Quality Tooling Policy](../quality-tooling.md)
- [Reference Refresh Procedure](../REFRESH.md)
- [Environment Readiness](../../../../../docs/00.workspace/05.environment/0002-environment-readiness.md)
