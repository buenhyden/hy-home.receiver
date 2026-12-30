---
title: "Antigravity Rule Adapter Template Definition"
version: "1.0.0"
kind: "native-asset"
owner: "Docs Governance"
updated: "2026-12-12"
scope: {"subject": "Project-Template template definitions", "layer": "template"}
lifecycle: "active"
---
# Antigravity Rule Adapter Template Definition

<!-- Author prompt: Describe the always-on Antigravity rule file that points the agent at the common routes. Hand-authored native rule for Antigravity; owns no policy meaning, which stays with the Stage 00 policies it routes to. Leave out an optional section that does not apply. Never state an unchecked value as fact. -->

<!-- native-payload:start -->
```markdown
---
trigger: always_on
---

# Antigravity workspace

Antigravity does not load folder `AGENTS.md` files below the workspace folder. Before editing a path, read the closest folder `AGENTS.md` on that path, and follow the routes in the root `AGENTS.md`.
```
<!-- native-payload:end -->
