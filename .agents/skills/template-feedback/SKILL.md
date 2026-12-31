---
name: "template-feedback"
description: "Report what a project had to correct in the files of its template back to the template, once a week and only when there is something to report. Use this Skill when the session start says that template feedback is due or not decided, or when the user asks to report improvements or to switch the weekly reports on or off."
metadata:
  title: "Template Feedback"
  version: "1.0.0"
  type: "governance/skill"
  status: "active"
  owner: "Ops Manager"
  updated: "2026-12-31"
---

# Template Feedback

## Trigger

### When to Use

What a project corrected in the files that it received, and what cost its
sessions time, shows what the template should do better. This Skill sends that
back, so that the next project does not repeat the work. It looks once a week,
compares each finding with the newest template and its issues, and registers one
issue for each cause that is left. The template decides and solves.

Use it when the session start says that a report is due or that nothing is
decided yet, or when the user asks for a report or for the switch.

### When Not to Use

- The switch is off. Then nothing is looked for and nothing is sent.
- The finding is only a choice of this project. It belongs to this project.
- A defect of this project, an incident or a review finding: its own owner
  records it.

## Procedure

### Steps

`feedback.py` below stands for
`python3 -B .agents/skills/template-feedback/scripts/feedback.py`. It uses no
network and writes only `.agents/config/template-feedback.json`.

1. Read [the notes of this project](references/project.md) first. They say where
   to look, what to leave out and what must not be written.
2. Start a work branch from the newest default branch, and run
   `feedback.py status` there. When it says "off", stop. When it says "not
   decided", ask the user once whether improvements may be reported every week,
   and run `feedback.py on` or `feedback.py off` after the answer.
3. Collect what the listed changes show, and add what the sessions and records
   since the last report show.
4. Compare each finding with the newest release of the template, and search its
   open and closed issues. Keep only what still holds and is not there. When an
   issue has it already, add only evidence that is new.
5. Write one issue for each cause in [the form](assets/issue.md); an
   [example](examples/issue.md) shows one. Look first whether the template is
   public. Read the text again before `gh issue create`, because GitHub keeps the
   history of an edited issue.
6. Run `feedback.py record` on the commit whose changes step 2 listed, also when
   nothing was found. When the branch has moved since, run `feedback.py status`
   again first and look at what is new. Then bring the state file to the default
   branch as the notes of this project state.
7. Tell the user the numbers of the new issues, or that there was nothing.

#### Inputs

- **The switch.** Only the user of this repository decides `on` and `off`. While
  it is on, the weekly report needs no further question. `off` ends the notices
  and the reports, and keeps the day and the commit of the last one; after `on`
  the search starts from there. Bring the state file to the default branch after
  either command, also after `off`: until then every other worktree and clone
  keeps the earlier answer.
- **The week.** `feedback.py notice` prints one line when seven days have passed
  since the last report. Claude Code and Codex call it at the session start;
  elsewhere run it by hand.
- **The right to register.** Only a person whom the template's owner admitted, or
  a key that the owner issued, registers an issue. A key can write the issues of
  the template and nothing else, lies outside every repository, and is never
  shown.

#### Related Documents

- [Workspace Maintenance](../../../docs/00.workspace/06.maintenance/0001-workspace-maintenance.md)
- [Approval Boundaries](../../../docs/00.workspace/04.quality/0001-approval-boundaries.md)
- [Data Handling](../../../docs/00.workspace/04.quality/0002-data-handling.md)
- [Ops Manager](../../roles/ops-manager.md)

### Failure Handling

- STOP without the right to register. Give the text to the user, and use no other
  account or way.
- STOP when it is unclear whether a text may leave the project. Never write a
  secret, personal data, an internal address or the code of the project, and
  from a private project neither its name nor its commit subjects, branch names
  or links.
- Never copy the text of a private template into a public repository.
- STOP when the state file cannot be read. Say so; do not guess an answer.
- When a search or a registration fails, do not run `record`. The next session
  start reminds again.

## Outputs

### Artifacts

At most one issue for each cause in the repository of the template, and the day
and commit of the report in `.agents/config/template-feedback.json`. That file
names no template.

### Handoff

The template owns the issues. This project keeps its own correction until it
takes over a release of the template that solves the cause.

## Verification

### Checks

The tests of the script stand beside it:
`python -m unittest discover -s .agents/skills/template-feedback/scripts`.

### Limits

The script knows only changes to files that the project started with. It does not
show a correction made while a merge conflict was resolved, and a later takeover
of the template appears as a change of the project. What cost time
without a change stands in the records that the notes of this project name, and
whether a finding is general is a judgment. Read these yourself and say which you
read.
