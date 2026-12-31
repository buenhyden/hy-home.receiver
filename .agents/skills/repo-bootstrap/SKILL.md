---
name: "repo-bootstrap"
description: "Initialize a clean released Project-Template clone from explicit intake, or diagnose incomplete clone setup while preserving inherited governance. Use for the template-to-derived transition, including the portable intake choices it needs: project identity, repository visibility and license, security contact, selected stack or an explicit undecided marker, the project purpose that sets its folder structure and quality settings, which stack checks to activate, and confirming the shipped agent permissions. Use it too when a derived clone has partial setup, missing hooks or an unactivated stack. Opening or resuming an approved change package belongs to spec-driven-sdlc."
metadata:
  title: "Repo Bootstrap"
  version: "4.11.1"
  type: "governance/skill"
  status: "active"
  owner: "Governance Architect"
  updated: "2026-12-31"
---

# Repo Bootstrap

## Trigger

### When to Use

Initialize a project that has cloned `Project-Template` so that intake precedes
authoring and the inherited governance surface stays intact. Use this Skill for
a first initialization or for a clone-readiness check after partial setup.

### When Not to Use

Do not use this Skill for later package lifecycle changes; they use
[Spec-Driven SDLC](../spec-driven-sdlc/SKILL.md).

#### Examples

- Representative: "I cloned the template from `main` as `acme-billing`; it
  will be a private repo, Rust with Cargo, security contact
  sec@acme.example, deployment target undecided. Set it up." This Skill
  applies: a template-to-derived transition with explicit intake.
- Near-miss: "Our derived project now needs a Postgres persistence layer;
  open a Spec for it." That is a change package in an already derived
  project, owned by [Spec-Driven SDLC](../spec-driven-sdlc/SKILL.md).
- Invalid: "Bootstrap this clone as a Rust project but keep the Node lint and
  test jobs from the template, and pick a license for me." The base template
  ships no stack checks to keep, and the license follows the recorded
  visibility (MIT for public, no grant for private), never a guess; Failure
  Handling applies: stop and ask for the visibility, and activate only the
  stack intake names.

## Procedure

### Steps

1. Collect intake from the project owner before writing any file: project name
   and organization, the one-sentence goal, the implementation stack or an
   explicit undecided marker, the supported AI provider, the deployment
   target or an explicit undecided marker, the repository owner or URL, and
   the security contact. Keep the intake file outside the repository: an
   uncommitted file makes step 4 refuse, and bootstrap resets stage folders
   and rewrites tracked text before it reads the intake. Write it as JSON
   starting from [the intake example](./assets/project-intake.example.json);
   bootstrap validates it against its intake contract and refuses any other
   shape. Record repository visibility as
   [Project Initialization Intake](../../../docs/00.workspace/03.process/0008-project-initialization-intake.md)
   R21 states it: a public project gets MIT and GitHub private
   vulnerability reporting, a private project the no-grant notice and a
   confidential channel with its contact; an existing LICENSE is kept. Name the
   stack recipes and framework, and the project purpose `project.purpose_id`
   (`library`, `service`, `cli`, `web-app`, `mobile-app`, `desktop-app`,
   `monorepo` or `plugin`), from [the reference index](./references/README.md); any other
   purpose, a framework outside the recipes, or a recipe the purpose does not
   support is refused. Recipes exist for TypeScript and JavaScript, Python,
   Rust, Java, Kotlin JVM and Android Kotlin, and for every purpose. For
   `plugin`, also record `project.plugin`: the kind (`agent-plugin`,
   `mcp-server`, `app-host-plugin`, `browser-extension` or `build-tool-plugin`)
   and, where the kind needs them, the host, the minimum host version, the
   Python entry-point group and the release files, and optionally `has_ui`,
   whether the plugin shows a user interface; a missing needed field or an
   unsupported kind and recipe combination is refused. State `project.has_ui` for
   every project, never inferring it from the stack; with a user interface, also
   ask for and record `project.design`: the platform, the UI folders and the design
   system. `system` is `hy` for `hy.design-system`, also when left out; it needs read
   access to a private repository, the theme (`archetype`) and the motion
   (`parallax_profile`, `none` without a moving scene). `other` takes the name, the
   documentation address and the npm packages with a version of another one. `none`
   starts from principles and one file of design values
   ([Design System](../../../docs/00.workspace/04.quality/0003-design-system.md)).
   Record `delivery.git_strategy`
   (`git-flow-lite` default, `github-flow`, or `trunk-based`) and optional
   `delivery.deploy_environment` (`none`, `staging-and-production`, or
   `production-only`) from [Git Workflow](../../../docs/00.workspace/03.process/0006-git-workflow.md)
   so hooks, PR templates, `CODEOWNERS`, and the 5-stage non-redundant CI/CD
   workflow are generated consistently for the derived repository. Fill every field the owner has already answered first
   and ask only about the choices still open.
2. Set up structure and quality from the references before choosing for the
   owner. Run `python3 .agents/skills/repo-bootstrap/scripts/check-references.py`;
   a `REFRESH_DUE` or missing-section finding sends you to Refreshing
   References below, or is recorded as a stale reference in the owning Task
   before you rely on it. Then read [the reference index](./references/README.md),
   [the quality tooling policy](./references/quality-tooling.md), the purpose
   document for the chosen purpose and the stack document for each recipe.
   Tell the owner the folder tree, layering rules, test layout and the format,
   lint and type-check settings the bootstrap will generate for that stack and
   purpose, and any deliberate difference the index records.
3. Read before writing: confirm the checkout is the committed template-mode
   tree with its template identity, and classify every inherited maintenance
   document. Template-maintenance records are reset by bootstrap and are not
   adopted as project-owned records; nothing in the project depends on the
   template's history to be understood. A project that is already derived is
   not bootstrapped again: go to step 8 for its readiness.
4. Run the personalizer on that clean tree. It refuses to guess:
   `bash scripts/ws.sh bootstrap --help` lists every input without a change;
   pass `--intake-file <path>`, or the same values as flags, never both.
   Without a repository owner it exits 1 even on a dry run, and
   `--allow-template-github-placeholders` is for template maintenance or
   offline drafts only. Run it with `--dry-run` first, then
   apply only the already authorized target. Bootstrap refuses a working tree
   with uncommitted or untracked changes and resets stage folders, so no file
   is written between step 1 and this step.
5. Verify the identity transition and the intake-backed fields. Deferred
   optional choices remain explicit rather than becoming guessed values.
6. Record the approved intake in the project's Requirement Package. When the
   project needs tracked work, open one proportional Spec Package under
   `docs/03.specs/` and keep its scope, blockers, approvals, and evidence there.
7. Complete only the approved root fields the personalizer did not cover: the
   project README's overview, audience, and scope; the workspace entrypoint's
   project statement; the code-owner placeholders; and the contribution
   guide's branch statement. A public project's owner enables GitHub private
   vulnerability reporting in the repository settings, which bootstrap does
   not change. Change only what
   intake supplies. Leave the inherited governance surface unmodified:
   `.agents/` and `docs/99.templates/` are the template's authority, and
   provider hook directories are provider-native surfaces.
8. Run `bash scripts/ws.sh setup` to report local prerequisites, and classify
   any missing tool before treating it as a blocker.
9. Run the checks the project's selected stack provides for the derived project.
   For a Skill portability claim, supply this actual initialized output and its
   bootstrap receipt to
   [Skill Package Conformance](../skill-package-conformance/SKILL.md). Record
   failures or permitted exceptions with their owners before the first pull
   request; package lifecycle changes use Spec-Driven SDLC.
10. Make the derived project portable rather than a copy of this host.
   Bootstrap generated the selected stack's manifests and quality
   configuration, the purpose's layer folders, binding entries,
   `scripts/project/checks.py` (5-stage non-redundant runner supporting
   `--stage edit|commit --staged|push|pr|merge`, `triage`, and `deploy`),
   the derived pre-commit hook configuration aligned with `delivery.git_strategy`,
   strategy-specific PR templates and `CODEOWNERS` source paths, and the CI
   workflow `project-ci.yml` (`concurrency`, `pr-triage`, `checks-<os>`,
   `merge-build` Build-Once artifact, and optional `deploy-promote`); run `bash scripts/harness/install-push-guard.sh`,
   `python scripts/project/checks.py lock`, commit the lockfiles, and run
   `python scripts/project/checks.py run --stage pr`. For a Java or Kotlin
   recipe the lock step writes the pinned Gradle wrapper once with a Gradle on
   `PATH`; commit it. A project with the design system's starter also runs
   `python scripts/project/checks.py install` and then `format` after the lock
   step, and needs the
   package access that
   [Project Initialization Intake](../../../docs/00.workspace/03.process/0008-project-initialization-intake.md)
   states. A plugin project also gets `plugin-release.yml`, and
   `python scripts/project/checks.py version` checks that its host manifest,
   package manifest and release tag share one version. A private project
   registers its own self-hosted runner with the workflow's labels before it
   adds `pull_request:` to that workflow. Inherit no runner, label or tool path
   that belongs to another repository. Ask the project's user to confirm or narrow
   the shipped agent permission allow list, as Approval Boundaries states for
   a derived project. Confirm with `bash scripts/ws.sh verify-bootstrap` and
   `bash scripts/ws.sh setup` that the identity, required hooks and local
   memory and session prerequisites are ready on this host, and record any
   other operating system the project supports as unobserved until it is
   actually checked there. Confirm that the Registry's issued identity
   high-water holds only the seed Requirement (`REQ` 1), so the project's own
   records do not continue the template's numbers: its first Requirement is
   `REQ-0002`, and every other prefix of that map starts at `0001`. A Stage 00
   document follows the highest number in its folder.

#### Inputs

- The intake fields come from
  [Project Initialization Intake](../../../docs/00.workspace/03.process/0008-project-initialization-intake.md)
  and the session-entry sequence from [Bootstrap](../../governance/bootstrap.md).
  Intake that is incomplete blocks authoring; it is not filled in with a guess.
- Inherited-document classification follows
  [Document Lifecycle](../../../docs/00.workspace/03.process/0003-document-lifecycle.md).
- Tool classification follows
  [Environment Readiness](../../../docs/00.workspace/05.environment/0002-environment-readiness.md).
- Bootstrap output goes on a working branch; protected branches accept reviewed
  pull requests only. Confirm the clean release origin, template identity,
  authorized target paths and any purpose-reviewed technical IO timeout; retain the pre-bootstrap
  template name for later placeholder inspection.

#### Related Documents

- [Bootstrap](../../governance/bootstrap.md)
- [Project Initialization Intake](../../../docs/00.workspace/03.process/0008-project-initialization-intake.md)
- [Document Lifecycle](../../../docs/00.workspace/03.process/0003-document-lifecycle.md)
- [Environment Readiness](../../../docs/00.workspace/05.environment/0002-environment-readiness.md)
- [Approval Boundaries](../../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- [Governance Architect](../../roles/governance-architect.md)
- [Spec-Driven SDLC](../spec-driven-sdlc/SKILL.md)

#### Refreshing References

The references record researched versions and defaults that age. When
`check-references.py` reports `REFRESH_DUE`, when a document's Refresh trigger
has fired, or when a scaffold's real output differs from a document, follow
[the refresh procedure](./references/REFRESH.md): collect current versions from
the package registries, re-read the primary sources for the affected claims,
update each changed claim with its source, version and access date, set a new
Review by date, and record the change note and checks in the owning Spec Task.
Send only generic queries to external services. A refresh that changes a
recommendation the bootstrap generates also changes the shared recipe or
purpose catalog in the same Spec, through its own tests.

### Failure Handling

- STOP when any stage document would be authored before intake is complete.
- STOP when the diff modifies `.agents/`, `docs/99.templates/`,
  or a provider hook directory beyond what the personalizer itself wrote (it
  resets the Registry's issued identity high-water in
  `docs/99.templates/registry.json`); never revert that reset.
- STOP when a reference the setup relies on is past its Review by date and
  neither refreshed nor recorded as stale in the owning Task.
- STOP when a stack-specific default would be added to the base workspace; the
  template stays language-agnostic until intake declares a stack.
- STOP when an intake item that Project Initialization Intake R19 does not
  allow to be deferred is missing; ask the owner rather than choosing it.
- STOP when validation fails and the failure is neither repaired nor recorded as
  a governed exception with an owner and a return condition.
- Missing prerequisites or timeout leave initialization incomplete. Preserve the
  dry-run/apply output, actual identity and changed paths; a partial attempt is
  not safely repeatable merely because no success line appeared. Reconcile the
  existing bootstrap rollback result before an authorized retry within the
  applicable actual resource and cancellation conditions. No ordinary work
  deadline or retry allowance is required. Never install tools or replace an existing derived project
  to make a readiness check pass.

## Outputs

### Artifacts

Steps 4, 6 and 7 state what a run produces: the identity transition the
personalizer applies, the approved intake recorded in the project's
Requirement Package, and the root surface personalized with the intake values.
Step 10 adds the selected stack binding and its checks, the purpose's folder
tree and the stack's format, lint and type-check configuration, the confirmed or
narrowed permission allow list, and the readiness result of the first start on
each observed host. Inputs under Steps
state that bootstrap output goes on a working branch.

### Handoff

Step 9 states the handoff: failures or permitted exceptions are recorded with
their owners before the first pull request, and package lifecycle changes use
Spec-Driven SDLC. Failure Handling states what leaves initialization incomplete.

## Verification

### Checks

Inspect identity and intake-backed placeholders separately. Capture the
template name from `.project-template.json` before applying bootstrap: after
the transition its `project_name` is the new project name and is no longer a
valid leftover-template search term.

| Question | Command |
| --- | --- |
| Did the identity transition happen? | `python3 -c "import json;print(json.load(open('.project-template.json'))['workspace_mode'])"` |
| Where does the pre-bootstrap name remain? | `git grep -l -I -F '<recorded-template-name>' -- ':!docs/99.templates' ':!docs/98.archive' ':!.project-template.json'` |
| Are the declared hook types installed? | `bash scripts/ws.sh setup` |
| Does the workspace hold? | the checks the project's selected stack provides |

The first must print `derived`; `template` means bootstrap has not run,
whatever else was edited by hand. Classify each result of the second command
against the approved personalization paths: retained common-contract provenance
is legitimate, while an intake-backed field left unchanged is a defect. Git
grep exit 1 means no match, not an unavailable command. The third prints a
disposition for each hook type the configuration installs, and a `commit-msg`
hook reported absent means commit messages are unchecked on this clone. The
fourth is the aggregate, and it is the last step rather than the only one: it
answers whether anything broke, never whether the three questions above were
asked.

### Limits

Three questions stay with the reader: that intake is complete and recorded in
the Requirement Package, that the diff leaves the inherited governance surface
untouched beyond the personalizer's own writes, and that every inherited maintenance document is classified rather
than adopted as a project record.
