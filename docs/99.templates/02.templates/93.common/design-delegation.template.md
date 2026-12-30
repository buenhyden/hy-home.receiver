---
title: "Design Delegation Template Definition"
version: "1.1.2"
kind: "native-asset"
owner: "Docs Governance"
updated: "2026-12-30"
scope: {"subject": "Project-Template template definitions", "layer": "template"}
lifecycle: "active"
---
# Design Delegation Template Definition

<!-- Author prompt: Say who owns the design of a project that has a user interface: the default design system, another one, or the project itself under six principles. Bootstrap keeps the text of the choice and writes this file only for such a project. It holds no token, color, font or size, and copies no rule of a design system. Leave out an optional section that does not apply. Never state an unchecked value as fact. -->

<!-- native-payload:start -->
```markdown
# Design

This project defines no design of its own. The design system `buenhyden/hy.design-system` owns the tokens, components, themes and motion.

- Platform: `__PLATFORM__`
- Theme: `__ARCHETYPE__`
- Motion: `__PARALLAX_PROFILE__`
- User interface folders: `__WORKSPACE_PATHS__`

`.agents/config/design-system-consumer.json` holds these values for tools; change them there first. `docs/00.workspace/04.quality/0003-design-system.md` states the rules. Before building a screen, run `bash scripts/ws.sh design status` and ask the user when a newer release exists. Never write a token value here.
```
<!-- native-payload:end -->
