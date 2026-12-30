---
title: "Purpose Reference: Web Application"
version: "1.0.2"
type: "governance/skill-reference"
status: "active"
owner: "Platform Engineer"
updated: "2026-12-22"
scope: {"subject": "Project-Template agent execution", "layer": "agent"}
---
# Purpose Reference: Web Application

## Purpose

A browser-delivered UI: a SPA (Vite) or a server-rendered, full-stack app (Next.js App Router).
Its contract is user flows, accessibility and performance budgets.

The [Repo Bootstrap](../../SKILL.md) Skill sends a reader here at step 2 of the initial setup, when intake records the purpose `web-app`. This reference carries the researched, source-recorded detail that the procedure deliberately leaves out: current versions, folder layouts, configuration defaults and the reasons behind each choice. It records what the generated configuration follows; the procedure, not this reference, decides what runs.

## Reference

Researched and accessed 2026-12-15.

### Recommended tree (SPA, feature-sliced)
```
<root>/
  index.html  vite.config.ts  tsconfig.json  <lint config>
  public/                       # static assets served as-is
  src/
    main.tsx  app/              # app shell: providers, router, global styles
    features/<feature>/         # components, hooks, api calls, state, tests for one feature
    components/ (or ui/)        # shared presentational components, no business logic
    lib/                        # framework-free helpers, api client, utils
  tests/e2e/                    # Playwright
```

### Next.js App Router variant [W1] [W2]
- `app/` is the routing tree. A folder becomes public only when it has `page`/`route`.
  Colocated files are not routable. `_private` folders and `(group)` folders organise code
  without changing URLs [W1].
- Next is unopinionated. Choose one documented strategy and keep it everywhere [W1]:
  (a) code outside `app/` (`src/components`, `src/lib`), (b) top-level folders inside `app/`,
  or (c) split by feature or route. Default recommendation: (a) with `src/`, plus a `src/server/`
  folder for server-only code (data access, `import 'server-only'`).
- Root files: `next.config.ts`, `proxy.ts`, `instrumentation.ts`, `eslint.config.mjs` [W1].

### Layering and dependency direction
- `app/routes -> features -> components/ui -> lib`. Features do not import each other's internals.
  Shared things move down into `components` or `lib`.
- Server-only code (secrets, DB) is never imported by client components.
  In Next, keep it under `server/` and mark it `server-only`.
- API calls live in the feature layer or in `lib/api`, not inside presentational components.

### Tests
- Unit/component: Vitest + Testing Library, colocated `*.test.tsx`.
- E2E: Playwright in `tests/e2e`. Run against a production build in CI.
- Accessibility: an axe check in component or e2e tests. Lint a11y rules (jsx-a11y or Biome a11y).

### Config, lint, format
- Next.js: ESLint flat config with `eslint-config-next/core-web-vitals` (+ `/typescript`).
  `next lint` was removed in 16. Run `eslint .` directly [W2]. Add `eslint-config-prettier/flat`
  if you use Prettier [W2].
- Vite SPA: Biome (lint + format) or ESLint + React hooks plugin. See stack/typescript.md.
- `tsconfig`: `module: preserve` / bundler resolution, `types: ["vite/client"]` for Vite.

### Anti-patterns
- Business logic inside page or route files. Prop-drilling global state instead of using feature boundaries.
- A `utils/` dumping ground. Circular imports between features.
- Leaking env secrets into client bundles (only `NEXT_PUBLIC_*` or `VITE_*` belong there).
- Committing `next-env.d.ts` or build outputs (`.next/`, `dist/`) [W1].

### Stack matrix

| Concern | TypeScript (Vite / Next) | Python | Rust |
| --- | --- | --- | --- |
| Fit | primary | server-rendered via FastAPI + Jinja/HTMX, or an API backend for a TS frontend (see service.md) | WASM frontends (Leptos, Yew, Dioxus) are niche. Usually an API backend |
| Layout | trees above | `templates/`, `static/` under the service package | `src/` + `Trunk.toml` (WASM) or service layout |
| Lint/format | ESLint (Next) / Biome (Vite) | Ruff; djLint for templates (optional) | rustfmt + clippy |
| Tests | Vitest + Playwright | pytest + Playwright (python) | wasm-bindgen-test / Playwright |

#### JVM note (Java, Kotlin)
Server-rendered Spring MVC with Thymeleaf (or htmx on top) is the JVM web-app path: templates in
`src/main/resources/templates/`, static assets in `src/main/resources/static/`, controllers in feature packages
as in service.md. Ktor can serve HTML with its HTML DSL. Rich client UIs stay TypeScript (above), with the JVM
service as API backend. Kotlin/Wasm (stable in Kotlin 2.5) with Compose Multiplatform `webApp` is possible but niche.
Lint/format and tests follow stack/java.md and stack/kotlin.md (MockMvc/WebTestClient + Playwright for e2e).

### Sources
- [W1] https://nextjs.org/docs/app/getting-started/project-structure (Next 16.x, updated 2026-07-21), accessed 2026-12-15
- [W2] https://nextjs.org/docs/app/api-reference/config/eslint (Next 16.x, updated 2026-11-06), accessed 2026-12-15
- [W3] https://vitest.dev/guide/ (Vitest 5.1.2), accessed 2026-12-15
- Kotlin/Wasm stable: https://kotlinlang.org/docs/releases.html (Kotlin 2.5.0), accessed 2026-12-15

### Applicability
React-based SPAs on Vite 7 to 8 and Next.js 16 App Router. Pages Router and other frameworks
(Nuxt, SvelteKit, Astro) follow the same layering but use their own routing folders.

### Review by
2027-06-15

### Refresh trigger
Next.js 17, a Vite major, a React major, or a change in Next's recommended organisation or lint integration. Spring Framework / Thymeleaf majors.

## Related Documents

- [Repo Bootstrap](../../SKILL.md)
- [Reference Index](../README.md)
- [Quality Tooling Policy](../quality-tooling.md)
- [Reference Refresh Procedure](../REFRESH.md)
- [Environment Readiness](../../../../../docs/00.workspace/05.environment/0002-environment-readiness.md)
