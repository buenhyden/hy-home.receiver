---
title: "Provider Support Matrix"
version: "8.9.10"
type: "governance/provider"
status: "active"
owner: "Governance Architect"
updated: "2026-12-31"
scope: {"subject": "Project-Template provider support", "layer": "provider"}
---
# Provider Support Matrix

## Purpose

Separate product support, repository adoption and execution evidence for common
governance capabilities in Claude, Codex and Antigravity.

## Runtime Surface

This matrix covers `.claude/**`, `.codex/**`, Antigravity's native files in
`.agents/` (`hooks.json`, `rules/`, `agents/`), the root routes, and common
validation through the checks the project's selected stack provides.

The adopted Codex surface is `.codex/README.md`, the authored
`.codex/role-projections.json`, generated `.codex/agents/*.toml` and
`.codex/config.toml`. That config contains only `[memories]` with
`generate_memories = false` and `use_memories = false`, so native Codex memory
never becomes a second, provider-private context store; it holds no other
key. It declares no main-session model,
reasoning effort, sandbox or other native feature through repository settings.
Codex applies a project config only in a trusted project, and user or managed
configuration can still override it; the static check does not prove the
effective session setting. User and external runtime
configuration remains outside this surface and must be preserved.

`AGENTS.md` is the concise workspace entrypoint, and `CLAUDE.md` is a provider
overlay, not a second policy tree. `.claude/**` and `.codex/**` contain
authored native metadata and generated adapters; they link to the common
owners instead of copying role or common policy bodies. Native hooks and
provider-specific metadata may differ by runtime: hooks stay provider-local,
while authorization and evidence boundaries remain common. MCP and other
executable integrations are explicit approved opt-ins; no tracked default
server establishes common authority. A provider adapter may contain
provider-specific syntax or metadata when the runtime requires it. It may not
weaken approval, security, lifecycle, role, or evidence rules, and a new
authority surface requires an approved Architecture Decision and matching
validation. Confirm that the
runtime projections resolve to the canonical roles and Skills.

## Provider Mapping

| Capability | Claude | Codex/GPT | Antigravity | Common authority |
| --- | --- | --- | --- | --- |
| Root instruction | native `CLAUDE.md` imports the common `AGENTS.md` | native `AGENTS.md` hierarchy | native `AGENTS.md` at the root, plus `always_on` rules in `.agents/rules/` | Stage 00 bootstrap and policies |
| Folder instruction | the folder `CLAUDE.md` imports the folder `AGENTS.md` when a file there is read | native only from the root to the working directory; below it the advisory folder-router hook delivers it | not loaded below the workspace folder; the `antigravity-workspace` rule routes to the closest folder `AGENTS.md` | folder routers; links only to owners |
| Role adapter | generated native `.claude/agents/*.md`; static contract checked | generated native `.codex/agents/*.toml`; static contract checked | generated native `.agents/agents/*.md` from `.agents/providers/antigravity/role-projections.json`; the file format takes no model name, so a configured manifest puts the model the caller passes in `Model` into each description; static contract checked | common role/class manifest, native sources, canonical roles and model policy |
| Role permission | `tools` allowlist on every role; `code-reviewer` has Read, Grep and Glob | inherits the parent session sandbox and approvals; role files declare no session permissions | `tools` list per role from the closed set `read_file`, `write_file`, `edit_file` and `run_command` | canonical `Allowed Changes`, projected through native sources |
| Hooks | adopted advisory SessionStart with the weekly notice of template feedback, Git delivery guard (`onFailure: block`: a crash, timeout or invalid JSON blocks), session capture, separate native request intake on UserPromptSubmit, the question and first-write admission at `PreToolUse`, and the advisory notice of quick checks after an edit (`scripts/harness/post-edit-notice.py`); folder routers arrive through folder `CLAUDE.md` imports | adopted folder router, session capture, SessionStart notices of the analysis and of template feedback, the advisory notice after an edit on `apply_patch`, separate native request intake on UserPromptSubmit and the two required `PreToolUse` guards (`scripts/harness/git-delivery-guard.py --provider codex` on Bash and `workspace-admission.py` on `apply_patch\|Bash`, each with an exit-2 fallback, blocking by the supported `hookSpecificOutput` deny form; `continue:false`, `ask`, `stopReason` and `suppressOutput` are never a block) in `.codex/hooks.json`; project and exact hook trust still apply | intake on the first model call of a turn, the Git delivery guard at `PreToolUse` on `run_command`, and admission at `PreToolUse` and `PostToolUse` in `.agents/hooks.json`; a hook that crashes or times out lets the tool through; only `PreToolUse` `decision: deny` blocks, `Stop` ends one response and never the task, and the brief answers with `injectSteps` on `PreInvocation` | native events route to the common [intake procedure](../prompts/request-intake.md); context delivery is not user display or authorization |
| Skills | generated `.claude/skills/*/SKILL.md` routes; explicit invocation requested | common `.agents/skills/*/SKILL.md`; implicit invocation disabled in generated metadata | common `.agents/skills/*/SKILL.md`, discovered natively; loading needs separate evidence | common body and provenance under `.agents/skills/`; native loading and enforcement require separate evidence |
| Provider context | transient and non-authoritative | transient and non-authoritative | transient and non-authoritative | no provider context ownership |
| Common validation | the checks the project's selected stack provides | the checks the project's selected stack provides | the checks the project's selected stack provides | the selected stack's check tools |
| MCP | explicit approved opt-in | explicit approved opt-in | explicit approved opt-in | no tracked default server |

### Native File Support

Product support below comes from the official
[Claude Code](https://code.claude.com/docs/en/) and
[Codex](https://learn.chatgpt.com/docs/) documentation read on 2026-10-27.
A listed path proves neither loading nor enforcement; those need the native
evidence named in Gaps and Fallbacks.

| Provider | Path | Product support | Repository adoption |
| --- | --- | --- | --- |
| Claude | `CLAUDE.md` with `@path` imports | managed, user and project files concatenated from broadest to closest | adopted as the thin root shim importing `AGENTS.md`, and as a folder `CLAUDE.md` holding only a heading and `@AGENTS.md` beside each folder router |
| Claude | `.claude/settings.json` | shared project settings: permissions, hooks, env | adopted |
| Claude | `.claude/settings.local.json` | personal local overrides above project and user settings | ignored by Git; never authored here |
| Claude | `.claude/rules/*.md` | modular instructions; only the `paths` frontmatter key is read | not adopted |
| Claude | `.claude/skills/*/SKILL.md` | Skills; managed beats user beats project on a name clash | generated routes to `.agents/skills/` |
| Claude | `.claude/agents/*.md` | subagents; `name` and `description` required | generated role adapters |
| Claude | `.claude/commands/*.md` | legacy commands merged into Skills; a Skill wins on a name clash | not adopted |
| Claude | hooks in settings | events merge across levels with no strict override order | advisory `SessionStart` (`.claude/hooks/session-start.sh`), the `PreToolUse` Bash guard `scripts/harness/git-delivery-guard.py` with `onFailure: "block"` (its crash or timeout blocks; unreadable or over-1 MiB input is denied; observed in the 2.1.346 schema, and a Claude Code that does not honor the field leaves the guard fail-open), `scripts/harness/session-capture.py` on `SessionStart`, `UserPromptSubmit`, `Stop`, `StopFailure`, `PostToolUseFailure` (failed tool calls only), `SubagentStop`, `PreCompact` and `SessionEnd`, plus separate `native-request-brief.py hook --provider claude` on `UserPromptSubmit`, and `scripts/harness/workspace-admission.py` on `PreToolUse` (`AskUserQuestion`, `Edit`, `Write`, `MultiEdit`, `NotebookEdit`, `Bash`) and `PostToolUse` (`AskUserQuestion`), and `scripts/harness/post-edit-notice.py` on `PostToolUse` (`Edit`, `Write`, `MultiEdit`; a file a `Bash` command changes gets no notice) |
| Claude | `.claude/output-styles/` | custom response styles chosen by `outputStyle` | not adopted |
| Claude | `.claude/agent-memory/`, `.claude/agent-memory-local/` | per-subagent memory selected by the `memory` field | not adopted; the shared memory store is the only memory |
| Codex | `AGENTS.md` hierarchy | `AGENTS.override.md`, then `AGENTS.md`, per directory from root to working directory | adopted as the common entrypoint and the folder routers; `AGENTS.override.md` not adopted |
| Codex | `.codex/config.toml` | project config, loaded only in a trusted project | adopted with `[memories]` off only |
| Codex | `.codex/agents/*.toml` | one subagent per file; `name`, `description`, `developer_instructions` required | generated role adapters |
| Codex | `.codex/rules/*.rules` | experimental Starlark command rules; most restrictive decision wins | not adopted |
| Codex | `.codex/hooks.json` or `[hooks]` | hooks need review and trust; all matching hooks load | `.codex/hooks.json` adopted with the two required `PreToolUse` guards, the folder-router `PreToolUse`, `PostCompact` and `SubagentStart`, `scripts/harness/session-capture.py` on `SessionStart`, `UserPromptSubmit`, `Stop`, `SubagentStop`, `PreCompact`, `PostCompact`, `SessionEnd` and `PostToolUse` matching `Bash` (a non-zero exit is stored as `PostToolUseFailure`, a success stores nothing, an unreadable response only a textless `unclassified` marker naming its shape; Codex 0.172 in code mode sends only the raw command output with no exit status, so its failures stay `unclassified` and are not captured, a provider limit observed natively on 2026-12-02), the `SessionStart` notices of the analysis and of template feedback, `scripts/harness/post-edit-notice.py` on `PostToolUse` matching `apply_patch`, plus separate `native-request-brief.py hook --provider codex` on `UserPromptSubmit`; `[hooks]` in config not adopted |
| Codex | `hooks/*.py` | not documented as a hook location | not adopted |
| Codex | `.agents/skills/*/SKILL.md` | Skills read from `.agents/skills` up to the repository root | adopted as the common Skill source |
| Codex | `agents/openai.yaml` in a Skill | display and `allow_implicit_invocation` metadata | generated; implicit invocation off |

The root `AGENTS.md` router holds at most 90 lines and at most 25 non-empty lines
under each H2; the root `CLAUDE.md` shim holds at most 40 lines and at most 20
non-empty lines under each H2. A folder `AGENTS.md` router also holds at most 90
lines. Count the lines when a router changes.

Each native adapter routes to one canonical `roles/<id>.md` file. The closed
[common manifest](../roles/role-projections.json) assigns descriptions and abstract
model classes to the canonical role filenames. Each provider owns its native
source: [Claude](../../.claude/role-projections.json) and
[Codex](../../.codex/role-projections.json). Those sources own concrete models,
effort, permissions, Skill metadata and eligibility restrictions. The Antigravity
source (`.agents/providers/antigravity/role-projections.json`) owns only its class
models and tool lists. The renderer
combines them through registered Stage 99 forms. Common model policy owns
selection intent; validation compares source sets and deterministic bytes
without treating either provider's generated adapter as the other's source.

Maintenance sources are configured. Generated release and derived intake
retain native discovery and permission metadata with `model_selection: intake`,
four empty class mappings and an empty native model policy. Actual runtime
inheritance and destination account/model selection require separate intake
evidence; an absent model field proves no concrete model or account access.

## Gaps and Fallbacks

**Restricted review routes.**

Environment Readiness owns the common boundary and resource contract. The
[Codex](../../.codex/README.md#restricted-native-review-invocation) and
[Claude](../../.claude/README.md#restricted-native-review-invocation) notes provide
supported invocation mechanics. Select a restricted native parent and a new
review context, not another role label inside a writable implementation parent.
CLI model authentication may use the current account's backend while task tools
remain unable to read its stores or perform arbitrary network operations.

Observe source reads, actual denied writes and the necessary separate review on
isolated dummy/source snapshots. Record enforced/failed/unobserved/unsupported,
source-write outcome and actual tool/shell/MCP/hook surface separately. The
existing Tool and Config markers owned by Independent Review reject explicit
contradictions but authenticate neither identity nor OS enforcement. Historical
unannotated evidence remains scoped to its original observation. A successful
CLI route does not repair or prove Desktop/SSH/Cloud routes. Representative
provider capability observations are reused while their relevant inputs match;
no multiple-provider review is added to ordinary changes or CI events.

- Repository checks establish syntax, routing and generated bytes. Report
  product support, repository adoption, account access, native invocation and
  observed enforcement separately in the owning Task. A static pass cannot
  establish the latter three. Historical runtime/account readings remain in
  their evidence records and Git history, not current authority in this matrix.
- Claude's advisory SessionStart script reports branch, changed-path count,
  the paths of the authorities and the notices that are due on each invocation. It performs no quality suite or authorization decision
  and ignores stdin. Direct tests cover root/error, repeated invocation and
  caller deadline behavior; they do not prove native event delivery or that a
  provider invokes it exactly once. The configured hook timeout requires
  separate runtime evidence of enforcement.
- Neither provider loads a folder `AGENTS.md` below its working directory by
  itself in this repository: Codex reads the root-to-working-directory chain,
  and a headless Claude session with default settings did not receive a
  folder router after a Read. Claude therefore reads each router through a
  folder `CLAUDE.md` holding only a heading and `@AGENTS.md`; nested memory loads on a
  Read, Write, Edit or single-file Bash read in that folder and again after
  compaction; a Glob or Grep alone does not load it. Codex runs two required `PreToolUse` guards (Git delivery and admission) and one advisory `PreToolUse` hook,
  `scripts/harness/folder-router-context.py`, that returns the nearest tracked
  folder `AGENTS.md` of each touched path as `additionalContext` when first
  seen or when its contents change. Path discovery includes bounded literal
  `bash` and `sh` command strings and uses the reported working directory.
  The hook performs no shell expansion or permission decision. It keeps
  its delivery record under ignored
  `.workspace/diagnostics/hooks/folder-routers/`; a `PostCompact` entry clears
  that record so routers arrive again after compaction,
  and a `SubagentStart` entry clears it because a subagent's hooks report the
  parent's session. Of parallel subagents only the first to touch a folder gets
  its router. Codex runs
  these hooks only in a trusted project after the operator trusts them with
  `/hooks`; otherwise the root `AGENTS.md` closest-folder rule is its only
  route. Apart from these, the guards above and the session hooks below
  (the event table under Native File Support is the one list), the project adopts
  no other hook in either provider and adds no duplicate hook store.
- Codex's adopted Skill source is `.agents/skills/`; the Claude Skill routes
  are generated from it. Explicit-only invocation is the repository policy.
  Metadata or a discovered package alone proves neither activation nor native
  enforcement. The adapters preload no Skill; read its common body before use.
- Confirm repository trust, loaded configuration layers and installed runtime
  behavior when observing native delegation. Codex delegation names the
  canonical `agent_type` with `fork_turns="none"` as the
  [Codex surface](../../.codex/README.md) states; the common `AGENTS.md` carries
  no provider syntax. Avoid call-level model overrides that replace the
  approved adapter route. A full-history fork is not evidence of that route.
  User-level roles, overrides and account settings remain outside repository
  ownership; do not modify them to make a check pass.
- Each native source declares role model classes and effort. Claude also
  projects its role tool allowlists. Codex role files carry no session
  permission settings. Subagents inherit the parent's actual sandbox and
  approvals. Preserve configured role policy and mappings unless the approved
  operation prepares intake output under Model Policy. Read the resolved
  main-session values, configuration layers and feature activation from an
  authorized runtime observation before claiming that they applied.
  The [model policy](./model-policy.md) owns prospective Task profiles and
  approved fallback conditions. An unavailable route stays unavailable without
  that approval; a static alternative is not automatic substitution.
- Role write paths remain a contract and review boundary. Claude's
  `code-reviewer` receives Read, Grep and Glob. The caller supplies the diff,
  changed-path inventory and verification evidence from the current candidate.
  If required evidence is missing, return to the caller for that input. The
  role allowlist constrains provider tools and grants no OS isolation or file
  path confinement. Other roles can have a different tool set. When a Codex
  review requires enforced read-only access, select and verify a restrictive
  parent session before delegating. Its effective restrictions must include
  any sensitive paths the reviewer cannot read. A role label neither changes
  the parent's sandbox nor enforces a named file scope.
  A Claude subagent `permissionMode` is ignored while the parent session runs
  in auto, acceptEdits or bypass mode, and plan mode does not make Bash
  read-only, so the projection sets none. The project `deny` and `ask` rules
  below also bind subagents. Claude's enforcing PreToolUse hook remains the
  Git delivery guard. The Codex folder-router PreToolUse hook stays advisory. When
  a Codex reviewer session cannot confirm an effective read-only sandbox, its
  native permission outcome stays unverified. A handoff or role label does not
  supply that permission. Record native enforcement separately from projection.
- `.claude/settings.json` denies destructive commands and reading or editing
  secret files (the gitignored `.env` files and `secrets/`, key files, SSH,
  cloud and CLI credentials),
  allows by default the Git delivery actions of the Git row in
  [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md) (commit, push, PR create,
  view, checks, list, status, diff, review and merge, workflow, run and the reads
  of tags and releases; an allow rule is not consent), asks before remote changes, hard reset, clean and
  repository edit, asks before the plain forms
  of a tag or release change (R24), and denies only
  the two actions no delegation covers: an `--admin` merge and a push to `main`
  or `dev`. It disables bypass-permissions mode and sets
  `autoMemoryEnabled: false`, so native auto memory never becomes a second,
  provider-private context store; confirm
  those declarations when the settings change. Read and Edit rules cover Claude's file tools,
  the file commands Claude Code recognizes in Bash and redirection targets,
  not a script that opens files itself; Bash rules match command text, so a
  reworded command is not caught; only the sandbox enforces at the OS level.
  For the two exclusions [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
  R10 names, `scripts/harness/git-delivery-guard.py`, a PreToolUse hook on each provider's shell tool (`Bash`, Antigravity's
  `run_command`), enforces those two limits and
  refuses force pushes and ref deletions with no exception. It denies, never
  asks, where it cannot decide a push or a merge. It strips comments, continuation lines and heredoc
  bodies, splits each command into simple commands, drops redirects, looks
  past variable prefixes and the wrappers `env`, `sudo`, `nice`, `timeout`,
  `stdbuf`, `rtk` and the like (with their option values), into `bash -c`
  (and `-lc`, `-ic`), and follows a literal `cd`, `env -C`, `-C`,
  `--git-dir`, `--work-tree` and `GIT_DIR`. It denies `gh pr merge` with
  `--admin` (flags and `-R` anywhere) and a `git push` (or `git send-pack`,
  or a `-c alias.*` push or send-pack) that reaches `main` or `dev`: a destination, a
  deletion, a glob that can match either, the matching refspec `:`,
  `--all`, `--branches` or `--mirror` (or a prefix of them), and a bare push
  whose branch, upstream, `pushRemote`/`remote.pushDefault` refspecs or
  `push.default=matching` reaches either; a `git send-pack` with no ref,
  which sends the matching refs, with `--stdin`, whose refs it cannot read,
  or with `HEAD` or `@` on a protected branch is denied too. It denies a `gh api` write to `git/refs`, `merges`,
  `merge-upstream`, `contents` or the merge of a pull request, and a GraphQL
  mutation that merges, commits or writes a ref, or a GraphQL query that the
  command does not show. It denies a push line when it
  cannot resolve the branch (an unfollowable `cd`, a `checkout` or `switch`
  earlier on the line, an unknown git global option, git failing or its
  10-second deadline), on an unparseable line holding `gh pr merge`,
  `git push`, `git send-pack` or a tag, release, workflow or `gh api` word,
  and on a skipped heredoc body line holding a push or a merge
  when no other line decided. It holds a tag or release change
  (R24) for a person: `ask` for Claude, `force_ask` for Antigravity, whose plain
  `ask` respects an earlier "Always allow", and `deny` for Codex, which cannot
  ask. Everything else gets no decision. It does not read, and so does not refuse: the dashed programs
  (`git-push`, `git-send-pack`), a branch that is a symbolic ref to `main`
  or `dev`, `eval`, `if`/`then`/`while` and `{ }` bodies, text behind a `#` inside
  the pattern of `[[ =~ ]]`, an array, arithmetic or a case arm (cut off as a comment), variable,
  expansion and substitution forms (`$x`, `$'…'`, `{a,b}`, `$(…)`), shell
  aliases (`gp`, `gpf!`), git config file aliases and `!` shell aliases
  (`-c alias.x='!…'`), `nocorrect`/`noglob`, commands in a script run by
  file or in another interpreter's string, commands run through another
  program's option (`sort --compress-program`, `--receive-pack`),
  unlisted or shell-acting wrappers (`doas`, `su -c`, `script -c`,
  `env -S`) and abbreviated wrapper long options, `git` reached under
  another name (`hash`, `PATH`), a numeric word before a separated
  redirect, a redirect glued to a control operator, HEAD moves other than
  `checkout` and `switch`, an unknown global option in front of a
  `checkout`, other clients, the GitHub web interface, and
  other calls to its API. The guard reads plain forms only, so this list is not exhaustive. `git send-pack` runs no
  pre-push hook, so its unread forms have no backstop. For pushes the native
  pre-push guard is the backstop once each clone runs
  `bash scripts/harness/install-push-guard.sh`. Check the effective hook chain
  for the actual checkout before claiming it protects a push. Merges have no backstop: a forced merge in a form the guard does
  not read is a conduct rule only. Server-side protection alone covers a
  client that skips hooks, the web interface and the API. The Read denies cover Claude's
  file tools, not a file another command reads: `gh release upload` of a key
  file or a commit message taken from a secret path with `-F` is not refused
  by them; Data Handling's scanning and review stay the control for that. Deny and ask rules outrank any allow, so a user or local allow cannot
  override these project deny and ask rules, but managed settings can;
  the static check does not prove the effective session setting. This is
  a safety permission surface, separate from resource budgets and the advisory
  SessionStart hook. Static checks do not prove native refusal or Codex parity.
  An approved document describing a command does not execute it or change a
  deny setting. Classify the actual operation under
  [Approval Boundaries](../../docs/00.workspace/04.quality/0001-approval-boundaries.md); preserve native sandbox and
  deny decisions without command variants or wrapper evasion.
- Native hook evidence includes the installed version, event, effective trust
  and the follow-up tool result. A process exit or hook response marked
  successful does not establish a decision. Verify that the intended action
  was denied using the provider's decision fields and the resulting tool
  behavior. Treat a malformed hook response as an error and check whether
  the provider continued the tool.
- Native request briefing enters through one separate `UserPromptSubmit`
  intake per provider, registered alongside unchanged session capture. It supplies a private
  current-request reference and the common intake route, not an automatic
  interpretation, display receipt or approval. The assistant compares the
  actual request and source, displays its understanding before mutation, and
  uses the same explicit Task-backed checker for start/resume/delegation.
  Hook trust, actual invocation/context, user-visible message and first change
  are separate observations. A representative local CLI observation never
  proves Desktop, SSH or Cloud. Unobserved/unsupported routes use the
  fallback of the Request Intake Contract; they do not inherit CLI automation success.
  The private intake state named by the common intake prompt is excluded
  by existing release projection and is neither a history database nor a new
  authority store. Raw prompt content remains with the separately governed
  capture path; no second briefing archive is created.
  Memory access enters through the governed shared store. Session capture
  enters through the provider hooks that call `scripts/harness/session-capture.py`
  under [Memory and Context](./memory-and-context.md) Requirements item 11; it
  takes the visible text from the hook input and never parses a transcript. A
  missing, delayed or private transcript provides no completeness evidence.
  Scheduled analysis of that archive runs from the host's user scheduler, which calls
  `scripts/harness/session-analysis.py` under Requirements item 12; its one
  model path is headless Claude Code with no tools, and the session start of Claude and
  Codex only reads its one-line notice.
- Unsupported or unobserved behavior remains a named gap with owner and resume
  condition. A script approximation is not native parity. Enabling an
  executable integration requires approval and a rollback route; return
  failures, not-run checks and required decisions even in a concise output.

Product format references: [Codex Skills](https://learn.chatgpt.com/docs/build-skills),
[Codex Hooks](https://learn.chatgpt.com/docs/hooks),
[Codex Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents),
[Codex Plugins](https://learn.chatgpt.com/docs/build-plugins),
[Claude Subagents](https://code.claude.com/docs/en/sub-agents), and
[Claude Hooks](https://code.claude.com/docs/en/hooks). Product documentation is
not repository activation or execution evidence.


## Related Documents

- [Claude](../../.claude/README.md)
- [Codex/GPT](../../.codex/README.md)
- [Common role manifest](../roles/role-projections.json)
- [Role routing](./role-routing.md)
- [Model policy](./model-policy.md)
- [Harness governance](./harness-library.md)
- Projection manifest schema (`docs/99.templates/01.contracts/provider-role-projections.schema.json`)
