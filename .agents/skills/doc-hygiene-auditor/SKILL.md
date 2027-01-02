---
name: "doc-hygiene-auditor"
description: "Audit repository documentation across 7 hygiene axes (bloat, staleness, thinness, SSOT violations, code conflicts, inter-doc conflicts, missing coverage) and SDD traceability using native Node 26 ESM scripts."
metadata:
  title: "Document Hygiene Auditor"
  aliases: ["docs-upkeep"]
  version: "1.0.0"
  type: "governance/skill"
  status: "active"
  owner: "Docs Governance"
  updated: "2027-01-02"
---

# Document Hygiene Auditor

## Trigger

### When to Use

Use this Skill to audit `docs/` and agent instruction routers against 7 deterministic hygiene axes, SDD traceability, Mermaid diagram integrity, and language boundaries, and remediate every finding.

### When Not to Use

- Do not edit frozen historical bundles under `docs/98.archive/`.
- Do not modify application runtime code under `frontend/src/`, `src-tauri/src/`, or `modules/*/src/`.

## Procedure

### Steps

1. Run `node .agents/skills/doc-hygiene-auditor/scripts/audit-docs.mjs` from the repository root.
2. Inspect findings across the 7 criteria in [references/hygiene-criteria.md](./references/hygiene-criteria.md) (`bloated`, `stale`, `thin`, `ssot`, `code-conflict`, `doc-conflict`, `undocumented`).
3. Remediate every error (`doc-conflict`, `stale`, `code-conflict`, `thin`) and consolidate warnings where warranted using [assets/hygiene-report.template.md](./assets/hygiene-report.template.md) and [examples/sample-report.md](./examples/sample-report.md).
4. Re-run the auditor until `errors=0` and exit code `0`.

## Outputs

### Artifacts

Updated active documents, repaired links/indexes, and a hygiene summary report.

## Verification

### Checks

- `node .agents/skills/doc-hygiene-auditor/scripts/audit-docs.mjs` exits `0`.
- `node --test .agents/skills/doc-hygiene-auditor/scripts/audit-docs.test.mjs` passes.
