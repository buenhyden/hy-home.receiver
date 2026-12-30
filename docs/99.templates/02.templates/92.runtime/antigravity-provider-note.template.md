---
title: "Antigravity Provider Note Template Definition"
version: "1.0.0"
kind: "native-asset"
owner: "Docs Governance"
updated: "2026-12-12"
scope: {"subject": "Project-Template template definitions", "layer": "template"}
lifecycle: "active"
---
# Antigravity Provider Note Template Definition

<!-- Author prompt: Record the Antigravity provider's installed surfaces and observed events as an internal adapter note. Internal note for the antigravity provider; grants no authority and owns no policy, which stays in governance/provider-support.md. Record the installed surfaces, the observed events and their fail-open behavior. Leave out an optional section that does not apply. Never state an unchecked value as fact. -->

<!-- native-payload:start -->
```markdown
# Antigravity provider note

Internal note for the `antigravity` provider. It is not a native discovery surface and grants no authority; policy lives in `.agents/governance/provider-support.md`.

## Installed surfaces

| Surface | Path |
| --- | --- |
| Always-on rule | `.agents/rules/antigravity-workspace.md` |
| Hooks | `.agents/hooks.json` |
| Role agents | `.agents/agents/<role>.md` |
| Projection manifest | `.agents/providers/antigravity/role-projections.json` |
```
<!-- native-payload:end -->
