# Periodic Request Codification Policy

- **Cadence**: `weekly` (configured in `workspace-profile.yaml` `periodic_request_codification.cadence`; switchable to `daily` without code changes).
- **Recurrence Threshold**: `min_recurrence_threshold: 2` across `RB-*.md` briefs, review findings, and failure logs.
- **Promotion Hierarchy**:
  1. `zero-token-native-code`: deterministic Node 26 ESM guard or `verify:fast` check (preferred whenever enforceable in code).
  2. `on-demand-skill`: merge into an existing skill first (`merge_similar_skills_first: true`) to avoid skill sprawl.
  3. `conditional-rule`: path-scoped rule loaded only for affected subfolders.
  4. `governance-adr`: durable architectural or policy decision under `docs/00.workspace/`.
- **Stale Rule Pruning**: Rules/hooks inactive for `>= 30` days (`stale_rule_prune_days: 30`) are flagged for review and removal.
- **Eval Regression Gate**: Every promoted artifact must pass `npm run eval:run` and `npm run verify:fast`.
