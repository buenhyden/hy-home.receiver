---
title: "Template Feedback of This Project"
version: "1.1.0"
type: "governance/skill-reference"
status: "active"
owner: "Ops Manager"
updated: "2026-12-31"
scope: {"subject": "hy-home.receiver", "layer": "agent"}
---
# Template Feedback of This Project

## Purpose

Step 1 of [Template Feedback](../SKILL.md) sends the reader here. The Skill is the same in every project; what is different here stands only in this file, so that a new version of the Skill keeps it. One test differs from the common edition 1.0.0, see the last row.

## Reference

| Question | Answer |
| --- | --- |
| Relation to the template | The project was started from the template. `.agents/config/template-lineage.json` names the release |
| Where to look | `.agents/`, `.claude/`, `.codex/`, `.github/`, `scripts/`, `tests/`, `docs/00.workspace/`, `docs/99.templates/` and the settings in the root |
| Where the evidence stands | The execution logs and evidence rows of the Tasks in `docs/03.specs/`, the texts of the pull requests, and the runs of `project-ci.yml` |
| What to leave out | The app in `src-tauri/`, `modules/` and `frontend/`, its Specs, and choices such as Oxlint, Oxfmt or the design system, unless a file of the template stood in the way |
| Public or private | This repository is public, the template is private. No name, text or link of an issue of the template is written into a file, commit or pull request here. The record therefore names no template: switch on with `on --unnamed`, and ask the user for the name when a report is due and it is not known |
| What an issue must not hold | Names of the private repositories this app works with, their folders, subjects and notes, the addresses and names of computers, tokens, and code of this project |
| What this project adds to the steps | After step 3 run `feedback` again and use only that answer and that list. Stop and ask the user when it is unclear whether a text may leave the project. When a search or a registration fails, do not run `record`. In a clone with a cut history run `git fetch --unshallow` before `on` or `off`, because the first commit that is left would pass for the start of the project |
| How the switch and the day are merged | A work branch from the newest `main`, one commit with `.agents/config/template-feedback.json`, and a pull request that is merged with a merge commit |
| How the tests run | `python -m unittest discover -s .agents/skills/template-feedback/scripts`; the hosted checks run it on Windows |
| What differs from the common edition | `test_a_git_that_hangs_holds_no_session` answers every call of Git itself instead of putting a shell script in its place, which Windows does not start. Keep it until a common edition runs there |

What this project meets before others:

- **Windows.** `python3` and `bash` may start something else, paths are written with `\` or as `/d/…`, texts need UTF-8 by name, and a deleted folder may still be open. Look at every script and hook that was corrected for one of these.
- **Tools through uv.** Python tools run with `uvx` at an exact version and nothing is installed into the project. A script that expects an installed package shows itself here.
- **A desktop app.** Forms and checks that take a server or a deployment for granted fit badly.
- **Several sessions at once.** Work is done in more than one worktree, so a script that takes the main folder for granted shows itself here.

## Related Documents

| Relation | Target | Purpose |
| --- | --- | --- |
| implements | [Template Feedback](../SKILL.md) | The procedure these notes belong to |
| requires | [Data Handling](../../../../docs/00.workspace/04.quality/0002-data-handling.md) | What may leave the project |
| requires | [Approval Boundaries](../../../../docs/00.workspace/04.quality/0001-approval-boundaries.md) | What needs the approval of the user |
| related | [Workspace Maintenance](../../../../docs/00.workspace/06.maintenance/0001-workspace-maintenance.md) | The rule that sends the reader to the Skill |
