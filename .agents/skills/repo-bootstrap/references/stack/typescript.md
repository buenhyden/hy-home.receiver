---
title: "Stack Reference: TypeScript and JavaScript"
version: "1.0.7"
type: "governance/skill-reference"
status: "active"
owner: "Platform Engineer"
updated: "2026-12-30"
scope: {"subject": "Project-Template agent execution", "layer": "agent"}
---
# Stack Reference: TypeScript and JavaScript

## Purpose

The [Repo Bootstrap](../../SKILL.md) Skill sends a reader here at step 2 of the initial setup, when intake selects a JavaScript or TypeScript recipe (`node-backend`, `web-frontend`, `expo-mobile` or the `tauri-application` frontend). This reference carries the researched, source-recorded detail that the procedure deliberately leaves out: current versions, folder layouts, configuration defaults and the reasons behind each choice. It records what the generated configuration follows; the procedure, not this reference, decides what runs.

## Reference

Researched and accessed 2026-12-15.
Pin the versions below when you scaffold. Re-check them with REFRESH.md before you rely on them.

### Version snapshot (npm registry, 2026-12-15)

| Tool | Version | Note |
| --- | --- | --- |
| typescript | 7.0.2 | Go-native compiler. Stable since 2026-07-08. No programmatic API in 7.0 [S2]. 7.1.2 on 2026-12-30 |
| typescript-eslint | 8.76.0 | Needs the TS 6 compiler API. See "TS 7 caveat" [S5] [S6] |
| eslint | 10.17.0 | Flat config only (`eslint.config.*`) [S3] |
| oxlint | 1.99.0 | Observed 2026-12-30 |
| oxlint-tsgolint | 7.1.2000 | Type-aware rules, built on TS 7. Observed 2026-12-30 [S15] |
| oxfmt | 0.84.0 | Before 1.0: read the release notes at each 0.x step. Default width 100, so state `printWidth`. Observed 2026-12-30 [S16] |
| `@biomejs/biome` | 2.6.11 | v2.6 released 2026-10-15. Over 500 rules [S7] |
| prettier | 3.10.3 | |
| vitest | 5.1.2 | Requires Vite >= 6.4 and Node >= 22.12 [S9] |
| jest | 30.5.2 | |
| vite | 8.4.3 | |
| next | 16.5.1 | `next lint` was removed in 16.0 [S6] |
| expo | 58.1.3 | SDK 53+ generates a flat ESLint config [S10] |
| `@tauri-apps/cli` | 2.13.1 | |

### tsconfig policy

TypeScript 6.0 changed these defaults [S1]: `strict: true`, `module: esnext`,
`target` = latest ES (es2025), `types: []`, and `rootDir` = the directory that holds the tsconfig.
6.0 deprecated `moduleResolution: node`/`node10` and `baseUrl`, and removed `classic`.
TypeScript 7.0 removes the deprecated options [S1].

- Every recipe writes `target: "ES2025"` out, so a newer compiler does not move it; where a recipe
  names `lib`, it names `ES2025` too. TypeScript 6.0 is the first that knows the value [S1].
- Baseline for every project: `strict: true` (now the default, but write it out),
  `noUncheckedIndexedAccess: true`, `verbatimModuleSyntax: true`, `isolatedModules: true`
  (needed by esbuild, SWC and Vite transpilers), `skipLibCheck: true`.
- Strict option: add `exactOptionalPropertyTypes: true` (TS marks it "Recommended" [S4]),
  `noImplicitOverride`, `noFallthroughCasesInSwitch`, `noPropertyAccessFromIndexSignature`.
- Module mode:
  - Node, run directly: `module: nodenext` (this implies `moduleResolution: nodenext`) [S4].
  - Bundled (Vite, Next, Expo, Tauri frontend): `module: preserve`, which implies `moduleResolution: bundler` [S4].
- Set `types` explicitly, for example `["node"]` or `["vite/client"]`, because the default is now `[]` [S1].
- Do not use `baseUrl`. Use `paths` only when a framework needs it.
  In a monorepo, prefer `package.json` `imports`/`exports` [S12].

### Lint and format: ESLint (+ Prettier) vs Biome

| Aspect | ESLint 10 + typescript-eslint + Prettier | Biome 2.6 |
| --- | --- | --- |
| Config | `eslint.config.mjs` with `defineConfig`, `globalIgnores` [S3], plus `.prettierrc` | single `biome.json` |
| Type-aware rules | yes, through `projectService` (`recommendedTypeChecked`/`strictTypeChecked`) [S5] | partial. Biome is building its own type inference. Treat it as weaker than tseslint |
| Framework plugins | first-party for Next (`eslint-config-next`) [S6] and Expo (`eslint-config-expo`) [S10] | generic React, Next and a11y rules. No official Next or Expo preset |
| Speed and deps | slower; many packages | one binary; fast |
| Monorepo | one root flat config with `files` globs, or one per package | root `biome.json` plus nested configs with `"extends": "//"` [S8] |

Decision rule:
- Next.js or Expo app: use ESLint with the framework config. It is the path the vendor supports.
- Tauri frontend: Oxlint with `options.typeAware` and `oxlint-tsgolint`, which reads types through TS 7 [S15], and
  Oxfmt as the formatter. Keep a test on wrong code: a linter that stopped reading types still
  passes clean code.
- Vite SPA, Node service or library: Biome by default. Pick ESLint +
  typescript-eslint `strictTypeChecked` if type-aware bug rules matter
  (`no-floating-promises`, `no-misused-promises`).
- Pick one formatter per repo, never both. With ESLint, add `eslint-config-prettier/flat`
  to turn off conflicting rules [S6] [S11]. Prettier discourages `eslint-plugin-prettier`
  (it is slower and adds editor noise) [S11]. Expo's guide still shows that plugin [S10].
  Prefer the Prettier recommendation.

#### TS 7 caveat (as of 2026-12-15)

typescript-eslint does not yet run on the TS 7 native compiler. The Next.js docs tell you
to alias `typescript` to `@typescript/typescript6@6.0.2` and install
`@typescript/native` (TS 7) next to it [S6]. If you use typed ESLint, pin TS 6 for
linting until typescript-eslint issue #10940 is resolved. Projects on Biome or Oxlint can use TS 7 directly.

#### Typed ESLint skeleton

```js
// eslint.config.mjs
import js from '@eslint/js';
import { defineConfig, globalIgnores } from 'eslint/config';
import tseslint from 'typescript-eslint';
import prettier from 'eslint-config-prettier/flat';

export default defineConfig([
  globalIgnores(['dist/**', 'coverage/**']),
  {
    files: ['**/*.{ts,tsx}'],
    extends: [js.configs.recommended, tseslint.configs.strictTypeChecked, tseslint.configs.stylisticTypeChecked],
    languageOptions: { parserOptions: { projectService: true } },
  },
  prettier,
]);
```

### Layouts by target

#### Node backend (service or CLI)
```
package.json  tsconfig.json  eslint.config.mjs|biome.json
src/
  index.ts            # composition root / entry
  <feature>/...       # see the template's purpose/service.md for layering
test/ or co-located *.test.ts
```
`"type": "module"`, `module: nodenext`. Run with `node --env-file`, or use tsx in dev only.

#### Vite SPA
```
index.html  vite.config.ts  tsconfig.json (+ tsconfig.node.json for config files)
public/
src/main.tsx  src/App.tsx  src/components/  src/features/<name>/  src/lib/
```

#### Next.js App Router [S6] [S13]
```
next.config.ts  eslint.config.mjs  tsconfig.json  proxy.ts (was middleware)  instrumentation.ts
public/
src/                  # optional; keeps config at root
  app/                # routing only: layout.tsx, page.tsx, route.ts, loading/error
    (marketing)/      # route group, not part of the URL
    blog/_components/ # private folder, not routable
  components/  lib/  server/   # shared code outside app/ (one documented strategy)
```
Next is unopinionated. Choose one strategy and keep it consistent across the project [S13].
`next-env.d.ts` is not tracked in git [S13], nor is `*.tsbuildinfo`, which `incremental` makes
`tsc --noEmit` write; bootstrap ignores both.
`next build` adds what it needs to a `tsconfig.json` that lacks it, so the first build changes a
tracked file. The recipe's file holds what it adds; a file you write yourself needs it from the start: `jsx: "react-jsx"`, `lib: ["dom", "dom.iterable", "ES2025"]`,
`allowJs: true`, `incremental: true`, `noEmit: true`, `plugins: [{ "name": "next" }]`, `include` with
`next-env.d.ts`, `.next/types/**/*.ts` and `.next/dev/types/**/*.ts`, and `exclude: ["node_modules"]`. Seen with Next.js
16.5 on 2026-12-24. The design system's starter holds them already.
`next dev` adds two blocks of its own to `AGENTS.md`, rules and upgrade reminders. The recipe's `next.config.ts`
turns them off with `agentRules: false` and, in the dev server only, `experimental: { agentUpgrade: false }`.
The second is also Next.js's reminder of security advisories, so `next build` keeps it; a config you write
yourself should do the same. Seen with Next.js 16.5.3 on 2026-12-25.

#### Expo / React Native (expo-router)
```
app.json|app.config.ts  eslint.config.js  tsconfig.json (extends expo/tsconfig.base)
src/app/              # expo-router file routes (_layout.tsx, index.tsx)
src/components/  src/hooks/  src/lib/
assets/
```
Run `npx expo lint` to generate the flat config with `eslint-config-expo` [S10].

#### Tauri frontend [S14]
The frontend sits at the repo root (`package.json`, `index.html`, `src/`). The Rust app
lives in `src-tauri/`. Use the Vite layout for the frontend. See rust.md for `src-tauri`.

### Tests

- Vitest is the default for Vite, Node, libraries and Tauri. Name files `*.test.ts` or `*.spec.ts` [S9].
  Config lives in `vite.config.ts`, or in `vitest.config.ts` when test settings must differ [S9].
  In a monorepo, use Vitest `projects`.
- Jest 30 for Expo/React Native (`jest-expo` preset) and for existing Jest codebases.
- Put unit tests next to the code (`foo.ts` + `foo.test.ts`). Put integration and e2e tests in a
  top-level `tests/` or `e2e/` (Playwright for web).
- Type-check in CI with `tsc --noEmit` (or `tsc -b` with project references).
  Vitest and Vite do not type-check.

### Anti-patterns

- Running two formatters on the same files. An `.eslintrc*` file (ESLint 10 ignores it).
- `skipLibCheck: false` together with heavy `any` escapes. `// @ts-ignore` where `// @ts-expect-error` would work.
- Relying on `baseUrl` (deprecated in 6.0) [S1]. Deep `../../..` imports across package boundaries [S12].
- Lint, type-check or test only in a pre-commit hook and never in CI.

### Sources
- [S1] https://devblogs.microsoft.com/typescript/announcing-typescript-6-0/ (TS 6.0, 2026-03-23), accessed 2026-12-15
- [S2] https://devblogs.microsoft.com/typescript/announcing-typescript-7-0/ (TS 7.0, 2026-07-08), accessed 2026-12-15
- [S3] https://eslint.org/docs/latest/use/configure/configuration-files (ESLint 10.17.0), accessed 2026-12-15
- [S4] https://www.typescriptlang.org/tsconfig/ (TS 6.0+ reference), accessed 2026-12-15
- [S5] https://typescript-eslint.io/getting-started/typed-linting/ (typescript-eslint 8.76.0), accessed 2026-12-15
- [S6] https://nextjs.org/docs/app/api-reference/config/eslint (Next 16.x, updated 2026-11-06), accessed 2026-12-15
- [S7] https://biomejs.dev/blog/ (Biome v2.4 to v2.6), accessed 2026-12-15
- [S8] https://biomejs.dev/guides/big-projects/ (Biome 2.x), accessed 2026-12-15
- [S9] https://vitest.dev/guide/ (Vitest 5.1.2), accessed 2026-12-15
- [S10] https://docs.expo.dev/guides/using-eslint/ (Expo SDK 53+), accessed 2026-12-15
- [S11] https://prettier.io/docs/integrating-with-linters (Prettier 3.x), accessed 2026-12-15
- [S12] https://turborepo.dev/docs/crafting-your-repository/structuring-a-repository (Turborepo 2.x), accessed 2026-12-15
- [S13] https://nextjs.org/docs/app/getting-started/project-structure (Next 16.x, updated 2026-07-21), accessed 2026-12-15
- [S14] https://v2.tauri.app/start/project-structure/ (Tauri 2, updated 2026-12-06), accessed 2026-12-15
- [S15] https://oxc.rs/blog/2026-07-22-type-aware-linting-stable (Oxlint type-aware linting), accessed 2026-12-30
- [S16] https://oxc.rs/blog/2026-02-24-oxfmt-beta (Oxfmt beta), accessed 2026-12-30
- Versions: `npm view <pkg> version`, run 2026-12-15

### Applicability
TypeScript 6.0 to 7.1, ESLint 9 to 10 (flat config), Biome 2.x, Next 16, Expo SDK 53+,
Vitest 4 to 5, Node >= 22.12. Use with care for TS 5.x or ESLint 8 (eslintrc) projects.

### Review by
2027-06-15

### Refresh trigger
A TypeScript 7.2 release or typescript-eslint support for TS 7. An ESLint 11 release. A Biome 3 release
or official type-aware lint. An Oxfmt 1.0 release. Next 17. An Expo SDK that changes lint or test presets. Vitest 6.

## Related Documents

- [Repo Bootstrap](../../SKILL.md)
- [Reference Index](../README.md)
- [Quality Tooling Policy](../quality-tooling.md)
- [Reference Refresh Procedure](../REFRESH.md)
- [Environment Readiness](../../../../../docs/00.workspace/05.environment/0002-environment-readiness.md)
