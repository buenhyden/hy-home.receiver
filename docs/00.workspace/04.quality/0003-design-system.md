---
title: "Design System Governance"
version: "4.4.0"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2026-12-31"
artifact_id: "WS-QUA-0003"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-quality-standard"
created: "2026-04-30"
---
# Design System Governance

## Purpose

Gives every project that has a user interface one owner of its tokens, components, themes, motion and visual constraints: the design system the project chose, or the project itself. The default choice is `buenhyden/hy.design-system`. Keeps design files out of every place that has no user interface.

This rule defines the frontend/mobile/app design-system check for AI agents.

## Scope

Applies to a derived project's intake, its `DESIGN.md`, the settings or values file its
choice brings, UI-bearing Spec Packages,
frontend/mobile/app implementation, generated visual assets, and the design or
accessibility evidence used to approve those changes.

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | UI and frontend visual design decisions | Authority | none | none |
| R2 | New projects using this repository as a template | Authority | bootstrap, from the intake | the intake record |
| R3 | Frontend, mobile, app, or UI implementation is in scope | Authority | none | each UI-bearing spec contains a topic-specific `Frontend Design Contract` |
| R4 | A design deviation that the design system cannot express | Authority | none | the ADR |
| R5 | Frontend Spec Tasks | Authority | none | the captured evidence |
| R6 | Before writing any frontend/mobile/app code | Constraints | none | none |
| R7 | A project with a user interface lacks a valid `DESIGN.md`, or the consumer settings where hy.design-system is used | Constraints | bootstrap and the generated project checks | none |
| R8 | Frontend code | Token Requirements | none | none |
| R9 | Hardcoded visual values | Token Requirements | none | the ADR and the feature spec link |
| R10 | Frontend specs | Spec Contract | none | the spec record |
| R11 | Design-system templates | Update Rules | manual review | none |
| R12 | A token or component the design system lacks | Update Rules | none | none |
| R13 | A breaking design-system change | Update Rules | none | none |
| R14 | Frontend work is complete | Update Rules | none | the owning Spec Task record |
| R15 | Creating or approving frontend/mobile/app Stage 03 Specs | Update Rules | bootstrap and the generated project checks | none |
| R16 | Changed components | Verification | none | visual, responsive, and accessibility evidence |
| R17 | A project or folder with no user-interface surface | Exceptions | bootstrap and the generated project checks | the intake record |
| R18 | Frontend, mobile, app or UI implementation starts | Constraints | none | the owning Spec's `Frontend Design Contract` |

The text is canonical; `Where` names the item or section that states each rule.

#### Authority

- Each project with a user interface names its design system at intake, in `project.design.system`: `hy`, `other` or `none`. No answer means `hy`. A new project says at intake whether it has a user interface; that answer is never inferred from its stack.
- `DESIGN.md` at the root says which one it is. The owner it names decides every UI and frontend visual design question, and nothing else does.
- `buenhyden/hy.design-system` is the single source of truth here. This repository copies none of its rules or values. The consumer settings `design-system-consumer.json` in `.agents/config/` record the platform, theme, motion and UI folders under `docs/99.templates/01.contracts/design-system-consumer-contract.json`.
- It is a private repository. A person or a workflow without read access to its packages cannot install or check the project.
- The template itself carries no design file.
- To change the choice later, make one reviewed change with an ADR that takes all of this along:
  - `project.design` in the intake record `project-intake.json` in `.agents/config/`, and `DESIGN.md`;
  - the packages, and the consumer settings or the file of design values: the new choice's in, the old one's out;
  - this policy, the Frontend Engineer role and the form of `DESIGN.md`, whose text for the other choices left at bootstrap: bring it back from the template release this project started from;
  - `DESIGN_GUARD` in `scripts/project/checks.py` and `packages: read` in the generated workflow, which belong to `hy.design-system` alone: without it the first is `None` and the second goes. For a change to it, take both from a new project bootstrapped with that choice;
  - what else names the old system: the lint configuration, `.npmrc`, the ignored packages in `dependabot.yml`, the package registry and token of the workflow's install step, and the row in `README.md`.

  Compare the result with a new project bootstrapped with the new choice; what still differs because of the choice belongs to the change.
- The owning Spec must include the frontend design contract stated under Spec Contract
  when frontend, mobile, app, or UI implementation is in scope.
- Frontend Spec Tasks must capture evidence that implementation
  uses the tokens and components of the design's owner.
- Design deviations that the design system cannot express require an ADR in `docs/02.architecture/02.decisions/`;
  once implemented, the decision moves as
  [Document Lifecycle](../03.process/0003-document-lifecycle.md) section 7 states.

#### Constraints

Before writing any frontend/mobile/app code, read `DESIGN.md` and what it names. Stop
immediately when a project with a user interface lacks it.

Stop as well when the consumer settings are missing or do not satisfy their contract.

The agent must ask the product owner to settle the platform, theme and motion before frontend implementation proceeds.

Before the first UI file of a Spec is written, run `bash scripts/ws.sh design status`:

- A newer release of the same major exists: ask the user whether to take it first. If so,
  run `bash scripts/ws.sh design upgrade` on a work branch, review the diff and commit it
  apart from the feature. If not, go on with the release in use.
- Only another major is newer: say so. It is taken only when the user names it, after its
  migration notes are read.
- The check could not be made: say that. It is not a sign of being current, and the user
  decides whether to go on.

Record the release in use, the answer and the user's choice in the Spec.

#### Token Requirements

Frontend code must use the design system's tokens and components for:

- colors
- typography
- spacing
- radius
- component styling and states

Hardcoded visual values are forbidden unless an ADR records the exception and the feature spec links that ADR.

#### Spec Contract

Under the heading `Frontend Design Contract`, frontend specs must record:

- `DESIGN.md` link using `../../../DESIGN.md` from the feature spec package
- tokens and components used by the feature
- deviations or the absence of deviations
- the platform, theme and design system version from the consumer settings
- the newest published release that `ws design status` named, and the user's choice
- components the design system lacks

#### Update Rules

- Stage 99 registers one form of `DESIGN.md`, which holds no value. Do not create another.
- Record implementation evidence in the owning Spec Task after
  frontend work is complete.
- Keep `DESIGN.md` and what it names valid before creating or approving frontend/mobile/app Stage 03 Specs.
- Request a missing token or component from the design system; do not add it locally.
- Raise the design system only with `ws design upgrade`: it moves both packages, the consumer
  settings and the lockfile together, runs the new guard, and puts those back when a step
  fails or the run is stopped, naming whatever else changed. Take a breaking change by naming its release with `--to`, in a reviewed change.

### Exceptions

A project, or a folder of a mixed repository, with no user-interface surface holds no
design document, consumer settings or UI source file. A shipped interface
cannot waive its accessibility and token-consistency obligations through that
classification.

#### Approval and Review

A hardcoded visual value needs an ADR that records the exception and that the feature
spec links, as Token Requirements states.

## Enforcement

### Mechanisms

#### Verification

Confirm that the generated project checks pass and that each UI-bearing spec contains a topic-specific `Frontend Design Contract`, and retain visual, responsive, and accessibility evidence for changed components. Accessibility is judged at WCAG 2.2 level AA. Follow [Quality Standards](0006-quality-standards.md) and [Postflight](0005-postflight.md) for final-input evidence and any broader verification needed before handoff.
A target size of 44 units is this workspace's own rule, equal to the level AAA value and not an AA requirement.

### Limits

A generated check finds no hardcoded value; review does that.

The design system's own guard runs in the generated commit and pull request checks of a
Next.js, Electron or Expo project, which bootstrap starts from the design system's
starter. A project that could not get the starter yet passes a commit with a notice and
fails the pull request checks. Every other stack with a user interface, Tauri and Vite
among them, has no starter and no guard; record the guard as not run there.

The checks confirm that `DESIGN.md` exists and, where hy.design-system is used, that the
settings satisfy their contract; they do not read the text of `DESIGN.md`, which review owns. A project that
selected neither a stack nor a secret scan has no generated checks, so only bootstrap
checks it. A UI source file means a `.tsx`, `.jsx`, `.vue` or `.svelte` file, a
stylesheet outside `docs/`, or a package manifest that depends on the design system;
HTML, native Kotlin, Swift and Dart screens and files inside a submodule are not
recognized.

## Ownership

### Owner

Governance Architect writes this policy. Amending it is a Stage 00 policy change under
[Approval Boundaries](0001-approval-boundaries.md).

#### Related Documents

- [Agent Governance](../../../.agents/README.md)
- [Project Initialization Intake](../03.process/0008-project-initialization-intake.md)
- [Documentation Protocol](../03.process/0005-documentation-protocol.md)
- [Quality Standards](0006-quality-standards.md)
- [SDLC Gates](../03.process/0011-sdlc-gates.md)
