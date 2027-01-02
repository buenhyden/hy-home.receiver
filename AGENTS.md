# AGENTS.md

> Vendor-neutral AI agent entrypoint and static index for `hy-home.receiver`.

`hy-home.receiver` is a public Windows 11 desktop application built with **Rust 1.100.1 / Tauri 2** (`src-tauri/`, `modules/{https-client,vault-receiver,wiki}`) and **React 19 / TypeScript 7.1 / Vite 8 / Tailwind CSS 4 / Node 26 ESM** (`frontend/`, `scripts/`).

## Repository Map & Core Commands

- **Product surfaces (preserve 100%) & root folder indexes:**
  - `frontend/` — React 19 UI (`@buenhyden/design-system` `console` archetype, `DESIGN.md`); read [frontend/README.md](frontend/README.md) and [frontend/AGENTS.md](frontend/AGENTS.md).
  - `src-tauri/` — Tauri 2 desktop host, tray/window, Windows Credential Store, IPC; read [src-tauri/README.md](src-tauri/README.md) and [src-tauri/AGENTS.md](src-tauri/AGENTS.md).
  - `modules/` — Pure Rust crates (`https-client`, `vault-receiver` golden vectors, `wiki`); read [modules/README.md](modules/README.md) and [modules/AGENTS.md](modules/AGENTS.md).
  - Support surfaces: [.github/README.md](.github/README.md), [docs/README.md](docs/README.md), [scripts/README.md](scripts/README.md), [tests/README.md](tests/README.md).
- **Single fast verification gate:**
  - Root fast gate (layout, root READMEs/whitelist, routers, links, secrets, sandbox self-test, design isolation, projections, impacted checks): `npm run verify:fast`
  - 4-layer AI Agent Sandbox self-test: `npm run sandbox:check`
  - Template manifest 3-way drift check: `npm run manifest:check`
  - Full harness & skill unit tests: `npm run test:harness`
  - Document hygiene audit: `npm run docs:hygiene`
  - Deterministic Continuous Evals: `npm run eval:run`
  - Weekly codification dry-run: `npm run codify:review`
  - Rust workspace tests: `cargo test --locked -q` (in `src-tauri/`)

## Conventions & Hard Boundaries

- **Directory & instruction file cap (enforced `exit 2`):**
  - Only `.agents/`, `.claude/`, `.codex/` agent directories are permitted. `.agent/`, `.gemini/`, `.cursor/`, `.windsurf/`, `.workspace/`, and `docs/02.architecture/` are strictly forbidden.
  - Only `AGENTS.md` and `CLAUDE.md` instruction files are permitted. `GEMINI.md`, `AGENTS.override.md`, `CLAUDE.local.md`, and `CODEX.md` are strictly forbidden.
- **100% native language rule:** All product, harness, hook, skill, CI, and test scripts use **Rust** or **Node 26 ESM** only; foreign `.py`/`.sh` runtime scripts are prohibited.
- **Runtime 3-folder layout & 4-layer Sandbox:** Ephemeral scratch goes in `.workspace-tmp/{session-id}/` (deleted completely on Stop); durable shared memory in `.workspace-memory/` (`facts/contracts.json`); session logs/briefs (`RB-{seq}.md`)/traces/locks in `.workspace-sessions/`. All `.worktrees/<id>` bind to the top-level canonical root via `git-common-dir`; see [runtime & sandbox governance](docs/00.workspace/workspace-runtime-and-sandbox.md).
- **Language separation:** Human-facing docs (`docs/00.workspace/`, Stages `01`/`03` Spec·Design·Plan/`05`/`90`) default to Korean (technical terms/commands/IDs in English); AI-consumed surfaces (`.agents/**`, `.claude/**`, `.codex/**`, `AGENTS.md`, `CLAUDE.md`, `tasks.md`) are pure English.
- **Forbidden paths & secrets:** Never read, print, or commit `.env`/`.env.*` (except `.env.example`), `secrets/**`, `*.pem`, `*.key`, `*credentials*`, or private endpoints/tokens. Preserve `SCAN_ACCEPTED` golden vector hashes byte-for-byte.
- **High-Autonomy & Guarded Merge:** Routine edits, `verify:fast`, `.worktrees/` branches, `git commit`, non-force `git push`, PR create/edit/review, and 4-condition Guarded Autonomous Merge (`verify:fast` PASS + `independent-evaluator` `VERDICT: PASS` + remote CI PASS + 0 conflicts) run autonomously. Force push, direct push to `main`, `--admin` merge, destructive `rm -rf`, and secret access are Hard Denied (`exit 2`). Untracked/bulk (`>10`) deletes, guardrail self-modification, and production/external irreversible changes stop for explicit approval (`Tier 3 Hold`).
- **Review feedback loop:** Any defect found twice in code review is codified immediately into a 0-token native check, skill, or rule (`request-codification-review` weekly cadence).

## Instruction Precedence & `.agents/` Index

- Profile & routing SSOT: [workspace-profile.yaml](workspace-profile.yaml), [harness-routing.json](.agents/config/harness-routing.json), [interaction-policy.json](.agents/config/interaction-policy.json).
- Governance & boundaries: [bootstrap](.agents/governance/bootstrap.md), [approval boundaries](docs/00.workspace/04.quality/0001-approval-boundaries.md), [standards](docs/00.workspace/01.project/0001-standards.md).
- Roles & skills: [canonical roles](.agents/roles/README.md) (including [independent-evaluator](.agents/roles/independent-evaluator.md)), [common skills](.agents/skills/README.md) (`doc-hygiene-auditor`, `template-feedback`, `request-codification-review`), [local skills/rules](.agents/local/README.md).
- Templates & registry: [Stage 99 Registry](docs/99.templates/registry.json); unimplemented design lives in `docs/03.specs/####-*/design.md` ([WS-ADR-0002](docs/00.workspace/02.architecture/02.decisions/0002-design-in-the-spec-package.md)).
- Provider surfaces: [Claude](.claude/README.md), [Codex](.codex/README.md), [Antigravity note](.agents/providers/antigravity/provider.md). Subfolder `AGENTS.md` files extend this router (`MODE: EXTENDS /AGENTS.md`) and may never weaken root security invariants.
