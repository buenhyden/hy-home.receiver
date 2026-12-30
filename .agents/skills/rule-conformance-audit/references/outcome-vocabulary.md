---
title: "Conformance Outcome Vocabulary"
version: "3.0.2"
type: "governance/skill-reference"
status: "active"
owner: "QA Inspector"
updated: "2026-12-22"
scope: {"subject": "Project-Template agent execution", "layer": "agent"}
---
# Conformance Outcome Vocabulary

## Purpose

Step 4 of [Rule Conformance Audit](../SKILL.md) asks which of four outcomes a
rule landed in, and the whole audit reduces to that one word. The procedure
names the four and stops there on purpose: choosing between them is a reading,
and a reading needs worked cases rather than definitions. Those cases are here
so the procedure stays short and the auditor still has something to compare
against mid-task.

The distinction that goes wrong most often is `enforced` against
`narrower_than_claimed`. Both show a green check. Only one of them means the
rule holds.

## Reference

### enforced

The predicate was measured over the population the rule's owner declares,
derived independently of what the check reads; the check's reach covers that
population; the population conforms; and a deliberate break was seen to report
while an adjacent valid case passed.

All three conditions are load-bearing. A population copied from the check's own
selector measures the check against itself; an independently derived one may
equal the check's reach, which is the healthy case. Without the seeded break the
check has never been observed to fail, and a check that only ever passes is
indistinguishable from a check that reads nothing.

*Worked case.* Commit messages were required to follow a configured grammar and
the hook reported green. The population was every commit of the change under
review, derived from the rule's scope rather than the hook's own view; a deliberately malformed message was rejected and a
conforming one accepted. Both directions were seen, so the outcome was
`enforced`.

### unenforced

The rule is stated and the predicate is measurable, but no check enforces it: no check reads the predicate, the check reads nothing (an empty input), or a check that reads the violating items still reports green over them, as SKILL step 4 states.

This is the easiest outcome to reach and the least interesting. Record the rule
owner and the absent check; the repair is separate named work.

### narrower_than_claimed

A check exists and passes, and its reach is smaller than the predicate the rule
states. The green result is true about what the check reads and says nothing
about the rule.

This outcome is what the audit exists for. A check whose reach is never compared
against the predicate accumulates belief with every passing run.

*Worked case one.* A Skill's verification table said one command settled that no
governed Skill republishes a form or an inventory another source owns. Reading
the check's source showed it examines fenced blocks whose info string names a
document dialect and table headers whose column matches an owned inventory.
Prose was outside both, and a Skill holding a prose copy of Registry targets had
passed every run.

*Worked case two.* Another row credited a command with adapter-set agreement and
hand-edit detection. A rendered adapter was deleted and the command passed; the
adapter was hand-edited and it passed again. Two different commands reported
both states. The row was not merely narrow, it was attached to the wrong
command, and only running it in the seeded state showed that.

The lesson both cases carry: reach is measured by running the check against a
state the rule forbids, never by reading the check's name or its documentation.

### unmeasurable

The rule cannot be stated as a predicate over tracked evidence, so no population
exists to measure and no outcome above can be reached.

Recording this is a result, not a failure to produce one. The alternative is an
approximate predicate that produces a violation count nobody can act on.

*Worked case.* A rule required a document's declared date to reflect its last
substantive change. "Substantive" has no representation in tracked evidence: the
commits touching those files were repository-wide sweeps of 256 and 44 files, so
any date-versus-commit predicate would report every document in such a sweep as
violating. Measuring it would have produced roughly fifty findings that were
artefacts of the predicate. The outcome was recorded as `unmeasurable`, which
prevented both the false report and a check that would fail on every future
refactor.

### Choosing between them

Read the rows in order; the first that matches is the outcome.

| Observation | Outcome |
| --- | --- |
| The predicate has no representation in tracked evidence | `unmeasurable` |
| No check reads the predicate, or the check reads an empty input | `unenforced` |
| Violations exist among the items the check reads and it reports green | `unenforced` |
| The check reads a non-empty part of the population and leaves a part unread; any violations lie only there | `narrower_than_claimed` |
| Reach covers the declared population (equal is fine), no violations, a seeded break reported and an adjacent valid case passed | `enforced` |
| Reach covers the population and no break was seeded | not yet an outcome; seed one |

The last row is the one to hold. An audit that stops at a green run has
recorded a belief.

## Related Documents

- [Rule Conformance Audit](../SKILL.md)
- [Quality Standards](../../../../docs/00.workspace/04.quality/0006-quality-standards.md)
- [CI Quality Check](../../ci-quality-check/SKILL.md)
- [QA Inspector](../../../roles/qa-inspector.md)
