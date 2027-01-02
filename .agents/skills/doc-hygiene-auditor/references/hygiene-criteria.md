# 7-Axis Document Hygiene Criteria

| Axis | Meaning | Action |
| --- | --- | --- |
| `bloated` | Active document exceeds line budget and hides key rules | Split into focused reference or move history to archive |
| `stale` | Cites retired paths (`docs/02.architecture/`, `.agent/`, `GEMINI.md`) or pruned roles (`SRE Ops`, `Ops Manager`) | Update to current owner or delete stale section |
| `thin` | Missing YAML frontmatter or H1 heading | Restore Stage 99 required header and sections |
| `ssot` | Contradictory `status`/`lifecycle` or duplicate policy text | Consolidate into single authoritative owner |
| `code-conflict` | Active doc omits live crate/module or references removed scripts | Sync with current repository tree |
| `doc-conflict` | Broken relative links or missing `README.md` index entries | Repair link or update index row |
| `undocumented` | Invalid Mermaid header or unindexed `.mmd` diagram | Fix Mermaid syntax and link from `03.diagrams/README.md` |
