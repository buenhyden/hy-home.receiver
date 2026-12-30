---
trigger: always_on
---

# Antigravity workspace

Antigravity does not load folder `AGENTS.md` files below the workspace folder. Before editing a path, read the closest folder `AGENTS.md` on that path, and follow the routes in the root `AGENTS.md`.

When you invoke a role from `.agents/agents/`, pass the `Model` its description names. Without it the role runs on this session's model. If that model is unavailable, stop and report it, as `.agents/governance/model-policy.md` requires.

- Bootstrap: `.agents/governance/bootstrap.md`
- Approval boundaries: `docs/00.workspace/04.quality/0001-approval-boundaries.md`
- Request intake: `docs/00.workspace/03.process/0009-request-intake.md`
