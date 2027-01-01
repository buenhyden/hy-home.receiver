---
title: "Formatting and Linting Ownership"
version: "3.1.9"
type: "governance/rule"
status: "active"
owner: "Governance Architect"
updated: "2027-01-01"
scope: {"subject": "hy-home.receiver agent execution", "layer": "agent"}
---
# Formatting and Linting Ownership

## Purpose

State which tool owns the shape of each tracked file type, what happens to a
type no tool claims, and how a declaration that cannot take effect is
recognized.

## Scope

Applies to the hook configuration, the tool configurations it and the
validation profiles read, and any file that declares formatting or linting
behavior for this workspace. It governs ownership and boundaries.

### Exclusions

It does not govern the rule sets inside a linter's own configuration, which each
tool owns.

## Rules

### Requirements

| Rule ID | Condition | Where | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| R1 | Formatter and linter execution | 1. One tool contract, distinct execution boundaries | The local final-index hooks, the canonical worktree and server checks | Check results |
| R2 | Hosted check blocking and local hook results | 1. One tool contract, distinct execution boundaries | `bash scripts/ws.sh setup` reports hook configuration | The Stage 90 Data record; the local hook result |
| R3 | Commit-stage evidence | 1. One tool contract, distinct execution boundaries | The commit hook | The selected plan's reported input scope and check results |
| R4 | Hook file filters and exclusions | 1. One tool contract, distinct execution boundaries | The secret scan the repository has selected; manual review | none |
| R5 | Hook stages and installation | 1. One tool contract, distinct execution boundaries | `bash scripts/ws.sh setup` | The setup report |
| R7 | Each tracked file type | 2. A type is formatted, linted, or neither | manual review | none |
| R8 | A formatter supports a type the enforcement point does not give it | 3. An unclaimed type is refused, not left open | Verification formatter scope checks | none |
| R9 | A configuration file that only excludes | 4. Refusing a tool is not adopting it | manual review | none |
| R10 | A configuration file naming a tool with no hook, no dependency, and no job | 5. A declaration that cannot take effect is removed | manual review | none |
| R11 | A tool runs through both the enforcement point and a validation profile, or a list restates another declaration | 6. Two declarations of one tool answer to one check | A pin-agreement or binding check | none |
| R12 | A check did not run | 7. A skip is not a pass | manual review | The run's report |
| R13 | Verifying this policy | Verification | the checks the project's selected stack provides | The command results |
| R14 | A tool's two declarations use different numbering schemes and no promised relation joins them | Exceptions | manual review | The exclusion's statement |

The text is canonical; `Where` names the item or section that states each rule.

#### 1. One tool contract, distinct execution boundaries

The hook configuration owns formatter and linter versions and file scopes.
Local final-index hooks provide read-only lint and format feedback on staged
bytes and staged configuration. Formatting/fixing is an explicitly invoked
writer, followed by review, restaging and checks of changed inputs. Hooks do
not silently correct the candidate. Canonical worktree and server checks consume the same
tool contracts for their selected corpus in read-only mode.
[Validation Lifecycle](../../docs/00.workspace/04.quality/0007-validation-lifecycle.md) owns when PR, build, deployment and publication
checks run; the repository's check list owns their applicable leaves. Server checks
provide a final defense on their actual candidate and report violations without
rewriting it. Ordinary-document PRs retain common style and document-content
checks; they do not activate application tests or coverage. A tool configuration
outside these adopted consumers binds only its explicit invocations. Every
current declaration agrees with its consumer or is corrected.

CI configuration selects checks for eligible events. An actual hosted run
records which checks executed. Server settings determine whether a failing
hosted check blocks integration. Record the observed setting and its date
in the Stage 90 Data family (`docs/90.references/03.data/README.md`).

A failing active Git hook can reject its local operation. A developer's
`core.hooksPath` may divert hooks away from this repository, and an expected
hook may be absent or reference a missing script. The report-only
`bash scripts/ws.sh setup` describes that user-owned configuration. Use a
local hook result as evidence for its own invocation and input.

A local hook can also be emptied by the configuration's own file filters, which
is a different failure from a diverted hook. A hook that passes no filenames
receives an empty file list when a commit stages only excluded paths, and exits 0
without a check. Do not exclude a tracked root globally, and let the document and
governance check run regardless of the filtered file set, because it observes the
whole workspace rather than the staged files.

The commit hook executes the check of the commit stage.
It selects and checks the final index candidate with its staged configuration.
Authoring worktree observation is a separate explicit stage. Unstaged bytes or
configuration cannot stand in for final-index evidence. General current
Markdown uses document profiles, relations, links and status; authority,
implementation or unknown scope expands within the commit stage. It consumes no
prior local verdict. Its exact input scope is reported by the selected plan. Evidence
validity follows [Quality Standards](../../docs/00.workspace/04.quality/0006-quality-standards.md). A formatter's
changed bytes invalidate earlier evidence; rerun the affected checks against
the resulting tree before claiming completion.

A formatter that must not rewrite a generated adapter names that path in its own
hook, where the reason is visible next to the tool it constrains.

Each provider path still needs an owner for the observation a staged hook cannot
make, because a hook only ever reads the files one commit touches. Where the
repository has selected them, a staged scanner covers secrets at the commit and a
repository-wide scan covers the rest.
Provider TOML in the adopted `.codex/agents/*.toml` role adapters
has to parse.
[Provider Support](./provider-support.md) owns that adoption boundary.

The rule is general: a global exclusion must not match a path that a stage itself
supplies. Git hands the commit message to its hook as `.git/COMMIT_EDITMSG`, so an
exclusion that matches `.git/` leaves the message check an empty file list, and it
reports `Skipped` with a zero exit. An entry for `.git/` is not needed either, because
`pre-commit` takes its files from `git ls-files` and so never reaches that directory at
any other stage.

Installation is part of the same question. A bare `pre-commit install` installs
only the hook types the configuration names, so a stage declared here with no
hook type installing it is a check that cannot run on any clone that followed
the documented step. Every stage the configuration uses is named in its install
list, and `bash scripts/ws.sh setup` states a disposition for each of those
types rather than for the first one.


#### 2. A type is formatted, linted, or neither

Each tracked file type is claimed by at most one formatter and by any number of
linters. A type that no formatter claims is not unformatted by oversight; it is
linted or left alone by decision. Adopting a formatter for a type that has none
reformats the existing corpus and is a change of its own, not a side effect of
another change.

#### 3. An unclaimed type is refused, not left open

A formatter that supports a type the enforcement point does not give it must be
refused in that formatter's own ignore or exclude file, so an invocation from an
editor, a hook, or an agent tool is a no-op rather than a silent rewrite. The
refused set is the complement of the claimed set, computed from the enforcement
point's own declaration.

#### 4. Refusing a tool is not adopting it

A configuration file that only excludes is a refusal, not an activation, and the
intake boundary in [Environment Readiness](../../docs/00.workspace/05.environment/0002-environment-readiness.md) does not
treat it as adding a linter, formatter, or stack manifest. A refusal declares no
rule, enables no check, and installs no dependency; removing it would let an
external tool rewrite files this repository never claimed. An activation is the
opposite in every respect: it declares rules, runs in the enforcement point, and
obliges the corpus to conform. A file that does both is an activation.

#### 5. A declaration that cannot take effect is removed

A configuration file naming a tool with no hook, no dependency, and no job here
is removed rather than kept as a statement of intent, unless it would take
effect after an intake activates its profile. A dormant declaration that an
intake would activate is kept and says what would activate it.

#### 6. Two declarations of one tool answer to one check

When a tool runs through both the enforcement point and a validation profile,
its version is pinned once or a check requires the two pins to agree. The same
holds for a list that restates another declaration's contents: it is derived
from that declaration, or a check binds it to the declaration.

#### 7. A skip is not a pass

A check that did not run is recorded as skipped, unavailable, or not-applicable,
never as a pass. A selected required tool that is unavailable or has the wrong
required version fails its check; a declared installation recipe supplies no
execution evidence. Where [Environment Readiness](../../docs/00.workspace/05.environment/0002-environment-readiness.md)
allows a missing optional tool to downgrade a check, the run names what it did
not execute; the downgrade governs the exit status, not the report.

### Exceptions

A tool may be excluded from a pin-agreement check when its two declarations use
different numbering schemes and no promised relation joins them. The exclusion
states which schemes and why.

## Enforcement

### Mechanisms

#### Verification

Run the checks the project's selected stack provides.
Check each formatter against its declared scope:
Oxfmt claims the `frontend/` files its check names and refuses Markdown,
Ruff claims every Python script and ty checks their types, both at the version the
binding pins, rustfmt claims Rust, ShellCheck, yamllint, actionlint
and zizmor read the shell scripts, YAML files and workflows, and `checks.py format` writes what the checks ask for.
The notice after an agent's edit runs the same tools read-only. Confirm that claimed
types reach a formatting fixed point and that fixture exclusions resolve to
current files. A formatter run over the selected hooks attempts every one and
returns nonzero when any hook reports a change or failure. A run missing an
optional linter names it rather than reporting an unqualified pass.

### Limits

A local hook result is evidence only for its own invocation and input: a
developer's `core.hooksPath` may divert hooks, and an expected hook may be
absent or reference a missing script (section 1). Whether a failing hosted
check blocks integration is determined by server settings (section 1). A
declared installation recipe supplies no execution evidence, and a check that
did not run is never a pass (section 7).

## Ownership

### Owner

Governance Architect writes this policy. Amending it is a Stage 00 policy change under
[Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md).

#### Related Documents

- [Quality Standards](../../docs/00.workspace/04.quality/0006-quality-standards.md)
- [Environment Readiness](../../docs/00.workspace/05.environment/0002-environment-readiness.md)
- [CI/CD Workflow](../../docs/00.workspace/03.process/0001-ci-cd-workflow.md)
- [Standards](../../docs/00.workspace/01.project/0001-standards.md)
- [CI Quality Check](../skills/ci-quality-check/SKILL.md)
