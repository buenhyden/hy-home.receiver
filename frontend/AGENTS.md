# AGENTS.md

> Agent route for the Tauri desktop frontend (`frontend/`). Extends `/AGENTS.md` with local verification commands and frontend rules.

## Scope

### Allowed Scope

`frontend/` owns the React 19, TypeScript (~7.1), Vite 8, Tailwind CSS 4, and
`@buenhyden/design-system` (`console` skin) UI, the markdown sanitizer worker
(`src/features/wiki/render.worker.ts`), and Vitest/jsdom tests. The frontend
renders backend decisions and never validates tokens, file paths, or trust
boundaries on its own.

#### Non-goals

Rust core, Tauri commands, Credential Manager I/O, and capabilities belong to
`src-tauri/` (`src-tauri/AGENTS.md`); feature crates belong to `modules/`
(`modules/AGENTS.md`).

### Instruction Precedence

- Owner: [Frontend Engineer](../.agents/roles/frontend-engineer.md)
- Design & Local Rules: [DESIGN.md](../DESIGN.md),
  [Console Theme Rule](../.agents/local/rules/design-system-console-theme.md),
  and [Tauri Desktop Verify](../.agents/local/skills/tauri-desktop-verify/SKILL.md)
- Procedure: [Spec-Driven SDLC](../.agents/skills/spec-driven-sdlc/SKILL.md),
  [Quality Standards](../docs/00.workspace/04.quality/0006-quality-standards.md)
- Claude: [agent](../.claude/agents/frontend-engineer.md) | Codex: [agent](../.codex/agents/frontend-engineer.toml)

## Workflow

### Intake

- Read `DESIGN.md`, `frontend/package.json`, and the owning Spec/Task before
  editing screens, components, or worker code.
- Keep UI labels and status codes aligned with `WS-AD-0007` and WCAG 2.2 AA
  (44px minimum hit targets, full keyboard flow, no color-only status).

### Execution

- Treat wiki documents as untrusted: sanitize HTML/scripts inside
  `render.worker.ts` and never execute or fetch external resources from them.
- Never persist tokens, filesystem paths, wiki URLs, or document text in
  `localStorage`, `sessionStorage`, logs, or error banners.
- Keep unit tests fast (`tests/worker.test.mjs` imports the worker directly;
  bundled verification lives in `tests/worker.build.test.mjs` via
  `vitest.build.config.ts`).
- Keep `frontend/.npmrc` (`ignore-scripts=true`) free of credentials or tokens.

## Boundaries

### Authority

[Frontend Engineer](../.agents/roles/frontend-engineer.md#hard-stops),
[Approval Boundaries](../docs/00.workspace/04.quality/0001-approval-boundaries.md),
and [Postflight](../docs/00.workspace/04.quality/0005-postflight.md) govern
escalation, protected actions, and completion blockers.

### Secrets and External Effects

Never commit tokens, `.npmrc` auth lines, private host URLs, or real user notes
in fixtures. Install packages with `npm ci` (`ignore-scripts=true`).

## Verification

### Checks

Run from `frontend/`:

- Fast verification: `npm run verify:fast` (`oxlint`, `oxfmt --check`, `tsc --noEmit`, `vitest run`)
- Built worker check: `npm run test:build` (or `USE_PREBUILT_WORKER_DIST=1` after `npm run build`)
- Coverage: `npm run test:coverage`

### Reporting

Record commands, exit codes, and results in the owning Spec Task (or PR body
when no Spec Package is required) under
[Postflight](../docs/00.workspace/04.quality/0005-postflight.md).

#### Handoff

Hand work off through the owning Spec Task or PR record, as `/AGENTS.md` requires.
