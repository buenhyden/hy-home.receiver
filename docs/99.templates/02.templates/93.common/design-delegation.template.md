---
title: "Design Delegation Template Definition"
version: "1.1.1"
kind: "native-asset"
owner: "Docs Governance"
updated: "2026-12-25"
scope: {"subject": "Project-Template template definitions", "layer": "template"}
lifecycle: "active"
---
# Design Delegation Template Definition

<!-- Author prompt: Say who owns the design of a project that has a user interface: the default design system, another one, or the project itself under six principles. Bootstrap keeps the text of the choice and writes this file only for such a project. It holds no token, color, font or size, and copies no rule of a design system. Leave out an optional section that does not apply. Never state an unchecked value as fact. -->

<!-- native-payload:start -->
```markdown
# Design

<!-- only:hy:start -->
This project defines no design of its own. The design system `buenhyden/hy.design-system` owns the tokens, components, themes and motion.
<!-- only:hy:end -->
<!-- only:other-design:start -->
This project defines no design of its own. The design system __SYSTEM_NAME__ owns the tokens, components, themes and motion. Its documentation is <__SYSTEM_DOCUMENTATION__>.
<!-- only:other-design:end -->
<!-- only:no-design:start -->
This project uses no design system. Every screen follows these principles:

1. Values live in one place, named under Design values below. A screen uses a name and never writes a color, size or font itself.
2. A name says the purpose, such as `text`, `surface` or `accent`, not the look, such as `blue`.
3. The platform comes first: its font, its controls and its behavior. Build a control only when the platform has none that fits.
4. WCAG 2.2 level AA is the floor: a contrast of 4.5:1 for text and 3:1 for large text, borders of controls and icons that carry meaning; a target of at least 24 by 24 CSS pixels, or the spacing the guideline allows instead; a visible focus; everything reachable by keyboard.
5. A light and a dark scheme both work, and motion stops when the person asks the system for less of it.
6. Each screen draws its states: loading, empty, error, focused and disabled. Color alone never carries a meaning.
<!-- only:no-design:end -->

- Platform: `__PLATFORM__`
- Theme: `__ARCHETYPE__` <!-- only:hy -->
- Motion: `__PARALLAX_PROFILE__` <!-- only:hy -->
- Packages: __SYSTEM_PACKAGES__ <!-- only:other-design -->
- Design values: __DESIGN_VALUES__ <!-- only:no-design -->
- User interface folders: `__WORKSPACE_PATHS__`

<!-- only:hy:start -->
`.agents/config/design-system-consumer.json` holds these values for tools; change them there first. `docs/00.workspace/04.quality/0003-design-system.md` states the rules. Before building a screen, run `bash scripts/ws.sh design status` and ask the user when a newer release exists. Never write a token value here.
<!-- only:hy:end -->
<!-- only:other-design:start -->
`docs/00.workspace/04.quality/0003-design-system.md` states the rules. Before building a screen, read the documentation of the release in use. Never write a token value here.
<!-- only:other-design:end -->
<!-- only:no-design:start -->
`docs/00.workspace/04.quality/0003-design-system.md` states the rules. Write a new value in the file of design values, not here.
<!-- only:no-design:end -->
```
<!-- native-payload:end -->
