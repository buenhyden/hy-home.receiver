---
trigger: always_on
---

# Antigravity workspace

Antigravity does not automatically load nested folder `AGENTS.md` files below the repository root. Before editing any path, read the closest folder `AGENTS.md` on that path (`frontend/AGENTS.md`, `src-tauri/AGENTS.md`, `modules/AGENTS.md`, etc.) and follow the root `AGENTS.md`.

When invoking a role from `.agents/agents/`, pass the 2027.01.01 `Model` named in `.agents/config/harness-routing.json` (`Gemini Carbon (High)` / `Gemini Neon (High)` / `Gemini Helium (Medium)` / `Gemini Hydrogen (Low)`). Never create `.agent/`, `.gemini/`, `GEMINI.md`, or foreign `.py`/`.sh` scripts.

- Profile: `workspace-profile.yaml`
- Routing: `.agents/config/harness-routing.json`
- Bootstrap: `.agents/governance/bootstrap.md`
- Approval boundaries: `docs/00.workspace/04.quality/0001-approval-boundaries.md`
- Request intake: `docs/00.workspace/03.process/0009-request-intake.md`
