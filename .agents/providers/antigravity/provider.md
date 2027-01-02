# Antigravity provider note

Internal note for the `antigravity` provider (configured in `.agents/config/harness-routing.json`). It is not a native discovery surface and grants no authority; policy lives in `.agents/governance/provider-support.md`.

## Installed surfaces

| Surface | Path |
| --- | --- |
| Always-on rule | `.agents/rules/antigravity-workspace.md` |
| Hooks | `.agents/hooks.json` (`session-runtime`, `pre-tool-use-guard`, `post-tool-use`, `pre-compact`, `stop-self-heal` via `scripts/hooks/*.mjs`) |
| Role agents | `.agents/agents/<role>.md`, rendered by `scripts/render-projections.mjs` |
| Projection manifest | `.agents/providers/antigravity/role-projections.json` |

## Observed events

- `PreInvocation` with `invocationNum` 0 starts a request; later invocations and `SessionStart` store nothing.
- `PreToolUse` carries `toolCall` (`id`, `name`, `args`); observed tool names: `run_command` (args `CommandLine`, `WaitMsBeforeAsync`, `toolSummary`), `write_file` (args `Path`, `Content`, `Overwrite`), `read_file` (`Path`) and `ask_question` (args `questions`: a list of items with `question`, `options` and `is_multi_select`); documented but not observed: `edit_file`.
- In headless `agy -p`, `ask_question` returns `User Skipped`; a question refused at `PreToolUse` reaches the model with the refusal reason.
- Hook stdin is camelCase; `injectSteps` system messages reach the model.

## Native memory

Checked 2026-12-29 against the settings and `/learn` pages of antigravity.google/docs, with agy 1.6.2.

- The documentation says that agents do not remember conversations, and lists no setting for a memory, so there is nothing to turn off. This workspace uses the shared memory store only.
- The settings page names knowledge items among the files of the IDE's data folder, and says neither how they arise nor how to stop them. They are no source for work here.
- `/learn` writes a rule or a Skill after the user approves its proposal. One in the repository is an ordinary change under its owner. One in the global scope (`~/.gemini/`) reaches every project of that computer, so facts of this workspace do not go there.

## Models

Checked 2026-12-22 with agy 1.6.1.

- An agent file's `model` accepts only the tiers `inherit`, `flash_lite`, `flash` and `pro`; `agy plugin validate` reports a named model as `Invalid model tier` and the loader skips that agent.
- `invoke_subagent` accepts a named model in `Model`, and a `model` line in the file overrides it (google-antigravity/antigravity-cli issue 2716). The rendered files therefore have no `model` line, and each description names the model of its class while the manifest is `configured`.
- The manifest holds the names as `agy models` prints them. No live invocation has confirmed the mapping yet.

## Fail-open behavior

A crashed, non-JSON or timed-out hook does not block. Handlers print valid JSON on every input and never rely on a crash to deny.

## Not Antigravity

Gemini CLI is a different runtime. `require("gemini")`, `gemini-cli` and model names are refused.

Nested folder `AGENTS.md` files are not loaded; the always-on rule tells the agent to read them.
