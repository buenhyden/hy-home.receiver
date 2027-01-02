---
paths:
  - "frontend/**"
---
# Frontend Scoped Rule (`hy-home.receiver`)

- Follow `frontend/AGENTS.md` and `DESIGN.md` (`@buenhyden/design-system` `console` archetype; never hardcode raw colors).
- Keep `frontend/tests/worker.test.mjs` fast (direct import); keep built-worker checks in `frontend/tests/worker.build.test.mjs`.
- Run `npm --prefix frontend run verify:fast` after edits.
