---
name: "request-codification-review"
description: "Periodically (weekly cadence) analyze accumulated request-briefs, review findings, and hook traces to codify recurring patterns along 0-token code -> skill -> rule -> governance and prune 30-day stale rules."
metadata:
  title: "Request Codification Review"
  version: "1.0.0"
  type: "governance/skill"
  status: "active"
  owner: "Governance Architect"
  updated: "2027-01-02"
---

# Request Codification Review

## Trigger

### When to Use

Run on the repository's configured weekly cadence (`workspace-profile.yaml` `periodic_request_codification.cadence: "weekly"`) or on demand to promote repeated operational lessons into deterministic harness checks and prune stale rules inactive for `>= 30` days.

### When Not to Use

- Do not promote one-off exceptions below `min_recurrence_threshold: 2` unless driven by a critical security incident.

## Procedure

### Steps

1. Run `node .agents/skills/request-codification-review/scripts/codify-requests.mjs --dry-run`.
2. Evaluate promotion candidates strictly in order from [references/codification-policy.md](./references/codification-policy.md): `zero-token-native-code` -> `on-demand-skill` (merging into similar existing skills first) -> `conditional-rule` -> `governance-adr`.
3. Review rules flagged inactive `>= 30` days for pruning or consolidation using [assets/codification-report.template.md](./assets/codification-report.template.md) and [examples/weekly-review-example.md](./examples/weekly-review-example.md).
4. Verify any promoted change against `npm run eval:run` and `npm run verify:fast`.

## Outputs

### Artifacts

Codification review report and scoped native guard, skill, rule, or governance updates.

## Verification

### Checks

- `node .agents/skills/request-codification-review/scripts/codify-requests.mjs --dry-run` exits `0`.
- `node --test .agents/skills/request-codification-review/scripts/codify-requests.test.mjs` passes.
