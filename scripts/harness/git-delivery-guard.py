#!/usr/bin/env python3
"""PreToolUse guard for shell commands: the user's Git delivery limits.

Usage: git-delivery-guard.py [--provider claude|codex|antigravity]

One decision for every provider; only the input read and the refusal printed
differ. Claude and Codex (the default is claude) read `tool_input.command` and
print `hookSpecificOutput`. Antigravity reads `toolCall` and prints
`{"decision": ...}`; it always exits 0 (any other exit lets the call through),
and a payload of a shape it does not know is refused. An unknown provider is
refused.

The guard enforces the Git limits the user set (Approval Boundaries R10 and
R11, Git Workflow section 4):

- deny a forced merge: `gh pr merge` with `--admin`;
- deny a direct push to `main` or `dev`: a destination `main`, `dev`,
  `refs/heads/main|dev`, `<src>:main|dev` or a refspec glob that can match
  either (a deletion included), the matching refspec `:`, `--all`,
  `--branches` or `--mirror` (or a prefix of them), and a bare `git push` or
  `git push <remote>` while the current branch, its upstream, the push
  remote's configured refspecs or `push.default=matching` reach `main` or
  `dev`;
- deny a `git send-pack` that can reach either: `--all`, `--mirror`,
  `--stdin`, a protected or resolving ref, or no ref (the matching refs).

Force pushes (`-f`, `--force*`, a `+` refspec), ref deletions (`--delete`,
`-d`, `--prune`, a `:ref` refspec) and a `gh api` or GraphQL call that writes a ref,
merges or commits, or whose GraphQL query it cannot read, are denied
(scripts/lib/delivery_commands.py). What changes a tag or a release (R24) is held for a person:
Claude asks, Antigravity asks whatever was allowed before (`force_ask`), and Codex
denies. A denial on the same line wins. Everything else returns no decision.

The guard is required (Claude `onFailure: "block"`; Codex has no such setting,
so its command wrapper exits 2 on a crash), so it fails closed: it denies, and
does not ask, on hook input that is not a JSON object or exceeds 1 MiB, on a
skipped heredoc body line holding a push or a merge, on a push line whose
branch it cannot resolve (a `cd` it cannot follow, a `checkout` or `switch`
earlier on the line, an unknown git global option, git failing or the
deadline), and on a line it cannot parse that holds `gh pr merge`, `git push`
or `git send-pack`. A command with none of those words passes a guard defect.

Residuals, not read here: `eval`, `if`/`then` and `{ }` bodies, variable and
expansion forms, shell aliases and git config file aliases,
`nocorrect`/`noglob`, scripts, the dashed programs (`git-push`,
`git-send-pack`), a branch that is a symbolic ref to `main` or `dev`, and
the further forms Provider Support lists; the guard reads plain forms only.
The native pre-push hook is the backstop for pushes; send-pack runs no
pre-push hook, so its unread forms and a forced merge in those forms are
conduct rules only.
"""

from typing import Any
import fnmatch
import importlib.util
import json
import os
import re
import shlex
import subprocess
import sys
import threading
import time
from pathlib import Path

DOC = "docs/00.workspace/03.process/0006-git-workflow.md"
DEADLINE = 10  # seconds; past it the guard denies a risky line
MAX_INPUT = 1 << 20  # bytes of hook input read; more is unreadable input
PROVIDERS = ("claude", "codex", "antigravity")
# Antigravity's `run_command` carries the line in `CommandLine` (observed in 22
# native transcripts, 2026-12-22); any other key, or a missing one, is refused.
ANTIGRAVITY_COMMAND = ("run_command", "CommandLine")
# The arguments seen beside it; beside another one the directory is a guess.
ANTIGRAVITY_ARGS = frozenset({"CommandLine", "WaitMsBeforeAsync", "toolSummary"})
HERE = Path(__file__).resolve().parent
try:  # the one protected-branch answer the pre-push hook reads too
    sys.path.insert(0, str(HERE.parent / "lib"))
    from protected_branches import branch_names

    _more = branch_names()
except BaseException:  # noqa: BLE001 - the floor below still holds
    _more = ()
# A floor of main and dev that no file can remove (Approval Boundaries R10); the
# shared function may only add to it. The pre-push hook alone follows its
# narrowing for a derived project.
PROTECTED = ("main", "dev") + tuple(
    n
    for n in (_more if isinstance(_more, (tuple, list, frozenset, set)) else ())
    if isinstance(n, str) and n not in ("main", "dev")
)
delivery: Any
try:
    import delivery_commands as delivery
except BaseException:  # noqa: BLE001 - every delivery line is then denied
    delivery = None
# Words of a held command, for a line that cannot be parsed or a missing part.
HELD = re.compile(
    r"\bgit\b.*\b(?:tag|update-ref)\b|\bgh\b.*\b(?:release|workflow|api)\b"
    r"|\bversioned-release\.py\b",
    re.S,
)
END = [None]  # monotonic time the deadline passes; set while check() runs
OPS = set(";&|()<>")
REDIRECT = re.compile(r"[0-9]*(&>>?|[<>]&|<<<|<<-?|<>|>>|>\|?|<)")
WRAPPER_VALUES = {
    "env": {"-u", "--unset", "-C", "--chdir", "-S", "--split-string"},
    "sudo": {"-u", "--user", "-g", "--group", "-h", "--host", "-p", "--prompt",
             "-C", "--close-from", "-D", "--chdir", "-r", "--role", "-t", "--type"},
    "nice": {"-n", "--adjustment"},
    "timeout": {"-s", "--signal", "-k", "--kill-after"},
    "stdbuf": {"-i", "-o", "-e", "--input", "--output", "--error"},
}  # fmt: skip
WRAPPERS = set(WRAPPER_VALUES) | {
    "rtk", "proxy", "command", "builtin", "exec", "nohup", "time", "xargs",
    "then", "do", "else", "!",
}  # fmt: skip
ASSIGN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
env_git = []  # --git-dir/--work-tree from GIT_DIR/GIT_WORK_TREE prefixes
GIT_VALUE_OPTS = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}
GIT_FLAGS = {
    "-P", "-p", "--paginate", "--no-pager", "--bare", "--no-replace-objects",
    "--literal-pathspecs", "--glob-pathspecs", "--noglob-pathspecs",
    "--icase-pathspecs", "--no-optional-locks",
}  # fmt: skip
PUSH_VALUE_OPTS = {"-o", "--push-option", "--repo", "--receive-pack", "--exec"}
EVERYTHING = ("--all", "--branches", "--mirror")
# Git never expands an alias named after a builtin; these are the ones read.
BUILTINS = ("push", "send-pack", "checkout", "switch", "tag", "update-ref")
RISKY = re.compile(r"\bgh\b.*\bmerge|\bgit\b.*\b(?:push|send-pack)", re.S)


class Ask(Exception):
    """A push line whose branch or destination cannot be resolved."""


def git_out(cwd, gopts, *args):
    """A git query's stdout; Ask when git cannot answer."""
    # Each call ends (the child is killed) by the deadline, and none starts
    # after it, so no git outlives the answer.
    left = 5 if END[0] is None else min(5, END[0] - time.monotonic())
    if left <= 0:
        raise Ask("the guard deadline passed")
    try:
        r = subprocess.run(
            ["git", "-C", cwd, *gopts, *args],
            capture_output=True,
            text=True,
            timeout=left,
        )
    except (OSError, subprocess.SubprocessError) as e:
        raise Ask(f"git cannot answer ({e.__class__.__name__})") from None
    return r.returncode, r.stdout.strip()


def git_value(cwd, gopts, *args):
    rc, out = git_out(cwd, gopts, *args)
    return out if rc == 0 else ""


HEREDOC = re.compile(r"(?<!<)<<(?!<)-?\s*(['\"]?)([^\s;&|()<>'\"]+)\1")


def heredoc_word(line, quote=None):
    """The delimiter of a heredoc the line opens as shell syntax, or None.

    A stack follows quotes, command substitution, which is shell again even
    inside double quotes, and arithmetic, where `<<` is a shift.
    """
    stack, i = ([quote] if quote else []), 0
    while i < len(line):
        c, top = line[i], stack[-1] if stack else None
        if top == "'":
            stack.pop() if c == "'" else None
        elif top in ("((", "("):
            if top == "((" and line.startswith("))", i):
                stack.pop()
                i += 1
            elif c == "(":
                stack.append("(")
            elif c == ")" and top == "(":
                stack.pop()
        elif top == "$[":
            stack.pop() if c == "]" else None
        elif c == "\\":
            i += 1  # the escaped character is literal
        elif line.startswith("$((", i) or (top != '"' and line.startswith("((", i)):
            stack.append("((")
            i += 2 if c == "$" else 1
        elif line.startswith("$[", i):
            stack.append("$[")
            i += 1
        elif line.startswith("$(", i):
            stack.append("$(")
            i += 1
        elif top == '"':
            stack.pop() if c == '"' else None
        elif c in "'\"":
            stack.append(c)
        elif c == ")" and top == "$(":
            stack.pop()
        elif c == "<":
            m = HEREDOC.match(line, i)
            if m:
                return m.group(2)
            while i + 1 < len(line) and line[i + 1] == "<":
                i += 1
        i += 1
    return None


def split_heredocs(command, exact=False):
    """The command lines outside heredoc bodies, and the skipped body lines."""
    if exact:
        lines, cut = iter(command.split("\n")), delivery.Reader().cut  # ty: ignore[missing-union-attribute]
    else:
        lines = iter(command.replace("\\\n", "").split("\n"))
    out, skipped, heredoc, quote = [], [], None, None
    for line in lines:
        if heredoc is not None:
            if line.strip() == heredoc:
                heredoc = None
            else:
                skipped.append(line)
            continue
        # A quoted string can span lines, so its quote state carries over.
        text, after = cut(line, lines) if exact else strip_comment(line, quote)
        if quote and out:
            # Still inside a quoted argument: keep the real newline so an
            # inner `bash -c` script is split into its own lines again.
            out[-1] += "\n" + text
        else:
            out.append(text)
        heredoc = heredoc_word(text, quote)
        quote = after
    return out, skipped


def prepare(command, exact=False):
    """The command text without continuations, comments and heredoc bodies."""
    return " ; ".join(split_heredocs(command, exact)[0])


def strip_comment(line, quote=None):
    """Cut a `#` comment that starts a word outside quotes.

    Returns the kept text and the quote still open at the end of the line.
    """
    escaped = False
    for i, c in enumerate(line):
        if escaped:
            escaped = False
        elif c == "\\" and quote != "'":
            escaped = True
        elif quote:
            if c == quote:
                quote = None
        elif c in "'\"":
            quote = c
        elif c == "#" and (i == 0 or line[i - 1] in " \t;&|()<>"):
            return line[:i], quote
    return line, quote


def tokens(command, exact=False):
    lex = shlex.shlex(prepare(command, exact), posix=True, punctuation_chars=";&|()<>")
    lex.whitespace_split = True
    lex.commenters = ""
    return list(lex)


def segments(command, exact=False):
    """(simple command words, depth) with redirects and their targets dropped."""
    seg, depth, drop = [], 0, False
    for tok in tokens(command, exact):
        if set(tok) <= OPS and (tok or not exact):
            if REDIRECT.fullmatch(tok) or (tok[-1:] in "<>" and set(tok) <= set("<>&")):
                drop = True  # the next word is the redirect target
                if seg and seg[-1].isdigit():
                    seg.pop()  # its file descriptor
                continue
            if seg:
                yield seg, depth
            seg = []
            depth += tok.count("(") - tok.count(")")
        elif drop:
            drop = False
        else:
            seg.append(delivery.plain(tok) if exact else tok)  # ty: ignore[missing-union-attribute]
    if seg:
        yield seg, depth


def strip(seg):
    """(the command after prefixes and wrappers, env -C directory or None)."""
    i, chdir = 0, None
    env_git.clear()
    while i < len(seg):
        word = os.path.basename(seg[i])
        if ASSIGN.match(seg[i]):
            name, _, value = seg[i].partition("=")
            if name in ("GIT_DIR", "GIT_WORK_TREE"):
                flag = "--git-dir" if name == "GIT_DIR" else "--work-tree"
                env_git.append(f"{flag}={value}")
            i += 1
        elif word in WRAPPERS:
            values = WRAPPER_VALUES.get(word, set())
            i += 1
            while i < len(seg) and seg[i].startswith("-") and seg[i] != "-":
                name = seg[i].partition("=")[0]
                if word == "env" and name in ("-C", "--chdir"):
                    chdir = seg[i].partition("=")[2] or (
                        seg[i + 1] if i + 1 < len(seg) else ""
                    )
                i += 2 if name in values and "=" not in seg[i] else 1
            if word == "timeout" and i < len(seg):
                i += 1  # the duration
        else:
            break
    return seg[i:], chdir


def protected(ref):
    """A refspec destination (or glob) that can name main or dev."""
    if ref.removeprefix("+") == ":":
        return True  # the matching refspec `:`
    dest = ref.removeprefix("+").rpartition(":")[2]
    dest = re.sub("/+", "/", dest).strip("/").lower()  # git normalizes these
    for name in PROTECTED:
        for form in (name, f"refs/heads/{name}", f"heads/{name}"):
            if dest == form or (
                any(c in dest for c in "*?[") and fnmatch.fnmatch(form, dest)
            ):
                return True
    return False


def held_push(args, refs, cwd, gopts, unsure, over):
    """("ask", reason) for a push that publishes a tag, or None."""

    def known(ref):
        return git_out(cwd, gopts, "show-ref", "--verify", "-q", ref)[0] == 0

    def is_tag(name):
        # A checkout moves HEAD and no tag; only an unknown directory hides the tags.
        lost = unsure and not unsure.endswith("moves HEAD")
        tag = known(f"refs/tags/{name}") and not known(f"refs/heads/{name}")
        return tag or bool(lost and re.match(r"v?\d+(\.\d|$)", name))

    follows = over.get("push.followtags")
    if follows is None:
        follows = git_value(cwd, gopts, "config", "--get", "push.followTags") or "no"
    on = follows.lower() in ("", "true", "yes", "on", "1")  # a bare `-c key` is true
    why = delivery.git_push(args, refs, is_tag, on)  # ty: ignore[missing-union-attribute]
    return ("ask", why) if why else None


def push_finding(args, cwd, gopts, unsure, over, tags=True):
    """("deny"|"deny", reason) for a push that reaches main or dev, or None."""
    pos, i = [], 0
    while i < len(args):
        a = args[i]
        i += 1
        if a == "--":
            pos += args[i:]
            break
        name = a.partition("=")[0]
        if (
            a.startswith("--")
            and len(name) > 2
            and any(o.startswith(name) for o in EVERYTHING)
        ):
            return "deny", f"git push {a} pushes main and dev"
        if a.startswith("--"):
            i += name in PUSH_VALUE_OPTS and "=" not in a
        elif a.startswith("-"):
            i += a in PUSH_VALUE_OPTS
        else:
            pos.append(a)
    repo = any(a.startswith("--repo") for a in args)
    flagged = delivery.rewriting_flags(args)  # ty: ignore[missing-union-attribute]
    refspecs, skip = [], False
    for r in pos if repo else pos[1:]:
        if skip:
            skip = False
        elif r == "tag" and tags:
            skip = True  # `tag <name>` names a tag; send-pack has no such word
        else:
            refspecs.append(r)
    for r in refspecs:
        if protected(r):
            return "deny", f"git push of {r!r} reaches main or dev"
        if r.startswith("+"):
            flagged = flagged or "a + refspec forces the update"
        elif r.startswith(":"):
            flagged = flagged or "a :ref refspec deletes the remote ref"
    if flagged:
        return "deny", f"git push is refused: {flagged}"
    named = [r for r in (pos if repo else pos[1:]) if tags or r != "tag"]
    held = held_push(args, named, cwd, gopts, unsure, over)
    head = [
        r for r in refspecs if r.removeprefix("+").rpartition(":")[2] in ("HEAD", "@")
    ]
    if refspecs and not head:
        return held
    if unsure:
        return "deny", unsure
    rc, branch = git_out(cwd, gopts, "rev-parse", "--abbrev-ref", "HEAD")
    if rc != 0:
        return "deny", "the current branch cannot be resolved"
    if branch in PROTECTED:
        return "deny", f"git push from {branch!r} reaches main or dev"
    if head:
        return held
    merge = git_value(cwd, gopts, "config", "--get", f"branch.{branch}.merge")
    if protected(merge):
        return "deny", f"a bare git push tracking {merge!r} reaches main or dev"
    remote = (pos[:1] or [""])[0] or (
        git_value(cwd, gopts, "config", "--get", f"branch.{branch}.pushRemote")
        or git_value(cwd, gopts, "config", "--get", "remote.pushDefault")
        or git_value(cwd, gopts, "config", "--get", f"branch.{branch}.remote")
        or "origin"
    )
    pushes = git_value(
        cwd, gopts, "config", "--get-all", f"remote.{remote}.push"
    ).split("\n")
    pushes.append(over.get(f"remote.{remote}.push", ""))
    if any(protected(r) for r in pushes if r):
        return "deny", f"remote.{remote}.push reaches main or dev"
    pushes = [r for r in pushes if r]
    held = held or held_push([], pushes, cwd, gopts, unsure, over)
    default = over.get("push.default") or git_value(
        cwd, gopts, "config", "--get", "push.default"
    )
    if default == "matching":
        return "deny", "push.default=matching pushes main and dev"
    return held


# A config override through the environment is not modeled; on a push line it
# can reroute the push (remote.*.push, push.default), so the line is refused.
CONFIG_ENV = re.compile(r"(?<![A-Za-z0-9_])GIT_CONFIG\w*=")

READERS = frozenset({"grep", "cat", "head", "tail", "wc", "less", "ruff", "diff"})


def check(command, cwd, unsure=None):
    """The decision for a command: ("deny"|"deny", reason) or None.

    `unsure` says why the directory or branch is a guess before the first word.
    """
    if delivery is None and (
        RISKY.search(command) or HELD.search(command) or re.search(r"\bgh\b", command)
    ):
        return "deny", "scripts/lib/delivery_commands.py cannot be read"
    found = check_lines(command, cwd, unsure)
    mild = found is None or found[0] == "ask"
    if mild and CONFIG_ENV.search(command) and re.search(r"\bgit\b", command):
        return "deny", "a GIT_CONFIG environment override applies to git"
    # A misread heredoc start could hide a real command in a skipped body, so
    # a risky body line is denied unless another line already decided.
    bodies = split_heredocs(command)[1]
    if mild and any(RISKY.search(x) for x in bodies):
        return "deny", (
            "a skipped heredoc line holds a push or a merge; write the text to a file "
            "with the file tool and pass that file (--body-file, -F)"
        )
    if mild and bodies and delivery and delivery.SHELL_BODY.search(command):
        inner = check_lines("\n".join(bodies), cwd, unsure)
        found = inner if inner and (inner[0] == "deny" or not found) else found
    return found


# Commands that take the word `case` as a plain argument.
TAKES_WORDS = READERS | {"echo", "printf", "git", "gh"}


def check_lines(command, cwd, unsure=None):
    """The stricter decision of two readings of the lines outside heredoc bodies.

    The plain reading knows no `${ }`, `$( )`, quoted parenthesis or empty word and joins
    every line that ends in a backslash; the exact one follows them. Neither reads
    arithmetic, arrays or the pattern of `[[ =~ ]]`.
    """
    found = read_lines(command, cwd, unsure)
    if (found and found[0] == "deny") or delivery is None:
        return found
    if list(segments(command, True)) == list(segments(command)):
        return found
    exact = read_lines(command, cwd, unsure, True)
    return exact if exact and (exact[0] == "deny" or not found) else found


def read_lines(command, cwd, unsure=None, exact=False):
    """The decision of one reading."""
    stack, found = [cwd], None
    # Which arm of a case runs is unknown, and an arm or a quoted parenthesis shifts
    # the depth. Several signs are read, because each one alone has been missed: zsh
    # closes a case with a brace, and shlex drops quotes.
    words, level = tokens(command, exact), 0
    for char in "".join(word for word in words if set(word) <= OPS):
        level += (char == "(") - (char == ")")
        if level < 0:
            break
    whole = command.replace("\\\n", "")  # what the scan cuts off as a comment included
    if level or "esac" in whole or ";;" in whole:
        unsure = unsure or "a case or an unpaired parenthesis hides the directory"
    for seg, depth in segments(command, exact):
        if "case" in seg and seg[0] not in TAKES_WORDS:
            unsure = unsure or "a case hides the directory"
        depth = max(depth, 0)
        while len(stack) > depth + 1:
            stack.pop()
        while len(stack) < depth + 1:
            stack.append(stack[-1])
        cmd, chdir = strip(seg)
        if not cmd:
            continue
        name = os.path.basename(cmd[0])
        here = stack[-1]
        if chdir is not None:
            here = os.path.join(here, chdir)
        if name in ("cd", "pushd"):
            target = cmd[1] if len(cmd) > 1 else os.path.expanduser("~")
            path = os.path.join(stack[-1], os.path.expanduser(target))
            if "$" in target or not os.path.isdir(path):
                unsure = f"cd {target} cannot be followed"
            else:
                stack[-1] = os.path.normpath(path)
        elif name == "gh" and delivery.merge_admin(cmd[1:]):  # ty: ignore[missing-union-attribute]
            return "deny", "gh pr merge --admin is a forced merge"
        elif name == "gh":
            if delivery.api_denied(cmd[1:]):  # ty: ignore[missing-union-attribute]
                return "deny", delivery.api_denied(cmd[1:])  # ty: ignore[missing-union-attribute]
            why = delivery.gh(cmd[1:])  # ty: ignore[missing-union-attribute]
            found = found or (("ask", why) if why else None)
        elif delivery and delivery.helper(cmd):
            found = found or ("ask", delivery.helper(cmd))
        elif name == "git":
            result = git_command(cmd[1:], here, unsure)
            if result and result[0] == "deny":
                return result
            if result and result[0] == "switch":
                unsure = unsure or result[1]
            elif result:
                found = found or result
        elif name in ("bash", "sh", "zsh", "dash", "ksh"):
            for j, a in enumerate(cmd[1:], 1):
                if re.fullmatch(r"-[A-Za-z]*c[A-Za-z]*", a) and j + 1 < len(cmd):
                    # env_git holds a GIT_DIR in front of this shell, which it inherits.
                    doubt = unsure or (
                        "GIT_DIR moves a nested shell" if env_git else None
                    )
                    inner = check(cmd[j + 1], here, doubt)
                    if re.search(r"\b(?:checkout|switch)\b", cmd[j + 1]):
                        unsure = unsure or "a nested checkout or switch moves HEAD"
                    if inner and inner[0] == "deny":
                        return inner
                    found = found or inner
                    break
    return found


def git_command(args, cwd, unsure):
    gopts, over = list(env_git), {}
    while args and args[0].startswith("-"):
        a = args.pop(0)
        name, _, attached = a.partition("=")
        if name in GIT_VALUE_OPTS:
            value = attached or (args.pop(0) if args else "")
            if name in ("-C", "--git-dir", "--work-tree"):
                gopts += [name, value] if name == "-C" else [f"{name}={value}"]
            if name == "-c":
                key, _, val = value.partition("=")
                over[key.lower()] = val
        elif a not in GIT_FLAGS:
            if any("push" in x or "send-pack" in x for x in [*args, *over.values()]):
                return "deny", f"git global option {a} is not modeled"
    # Expand `-c alias.*` as git does: never for a builtin name, with shell
    # word splitting, and through chained aliases (bounded).
    for _ in range(10):
        if not args or args[0] in BUILTINS:
            break
        words = shlex.split(over.get(f"alias.{args[0].lower()}", ""))
        if not words:
            break
        if words[0].startswith("-"):
            # An alias that leads with a global option is not modeled.
            return "deny", f"alias {args[0]} starts with a git option"
        args = words + args[1:]
    else:
        return "deny", "an alias chain does not end"
    if args[:1] == ["send-pack"]:
        pos, why = delivery.send_pack(args[1:], protected)  # ty: ignore[missing-union-attribute]
        if why:
            return "deny", why
        return push_finding(pos, cwd, gopts, unsure, over, tags=False)
    if args[:1] in (["checkout"], ["switch"]):
        return "switch", "a checkout or switch earlier on the line moves HEAD"
    if args[:1] == ["tag"] and delivery.git_tag(args[1:]):  # ty: ignore[missing-union-attribute]
        return "ask", delivery.git_tag(args[1:])  # ty: ignore[missing-union-attribute]
    if args[:1] == ["update-ref"] and any(
        "refs/tags/" in a or a == "--stdin" for a in args
    ):
        return "ask", "git update-ref writes a tag, or refs that are not shown"
    if args[:1] == ["push"]:
        return push_finding(args[1:], cwd, gopts, unsure, over)
    return None


def emit(level, reason, provider="claude"):
    if level == "ask":
        reason += "; it waits for a person's approval"
        level = {"claude": "ask", "antigravity": "force_ask"}.get(provider, "deny")
        if level == "deny":
            reason += ", which this provider cannot ask for, so a person runs it"
    reason = f"git-delivery-guard: {reason}. See {DOC}."
    if provider == "antigravity":
        try:
            body = load_admission()._render("antigravity", level, reason)
        except BaseException:  # noqa: BLE001 - the refusal is printed all the same
            body = {"decision": level, "reason": reason}
        print(json.dumps(body))
        return
    out = {
        "hookEventName": "PreToolUse",
        "permissionDecision": level,
        "permissionDecisionReason": reason,
    }
    print(json.dumps({"hookSpecificOutput": out}))


def load_admission():
    """The parse and render code of the admission hook, shared with this guard."""
    path = HERE / "workspace-admission.py"
    spec = importlib.util.spec_from_file_location("workspace_admission", path)
    module = importlib.util.module_from_spec(spec)  # ty: ignore[invalid-argument-type]
    spec.loader.exec_module(module)  # ty: ignore[missing-union-attribute]
    return module


def command_of(provider, data):
    """The shell command to check, or None for a call that is not one.

    Raises ValueError for an Antigravity payload of a shape not known.
    """
    if provider != "antigravity":
        try:
            command = data["tool_input"]["command"]
        except KeyError, TypeError:
            return None  # not a Bash payload; nothing to guard
        return command if isinstance(command, str) else None
    event, tool, args, _session = load_admission()._event(provider, data)
    if event != "PreToolUse" or not isinstance(data.get("toolCall"), dict) or not tool:
        raise ValueError("the Antigravity payload has an unknown shape")
    if tool != ANTIGRAVITY_COMMAND[0]:
        return None
    command = args.get(ANTIGRAVITY_COMMAND[1]) if isinstance(args, dict) else None
    if not isinstance(command, str):
        raise ValueError("the run_command arguments have an unknown shape")
    return command


def unknown_place(provider, data):
    """Why the directory of this call is a guess, or None."""
    if provider != "antigravity":
        return None
    extra = sorted(map(str, set(data["toolCall"]["args"]) - ANTIGRAVITY_ARGS))
    return f"run_command carries the unknown argument {extra[0]}" if extra else None


def run_with_deadline(command, cwd, unsure=None):
    """check() under DEADLINE seconds, with no signal (Windows has none)."""
    box = {}
    END[0] = time.monotonic() + DEADLINE

    def work():
        try:
            box["found"] = check(command, cwd, unsure)
        except BaseException as e:  # noqa: BLE001 - handed to the caller
            box["error"] = e

    worker = threading.Thread(target=work, daemon=True)
    worker.start()
    worker.join(DEADLINE)
    if worker.is_alive():
        raise TimeoutError("guard deadline passed")
    if "error" in box:
        raise box["error"]
    return box["found"]


def main(provider="claude"):
    if provider not in PROVIDERS:
        emit("deny", f"unknown provider {provider!r}")
        return 0
    try:
        return decide(provider)
    except BaseException as e:  # noqa: BLE001 - never crashes open, SystemExit too
        emit("deny", f"the guard failed ({e.__class__.__name__})", provider)
        return 0


def decide(provider):
    raw = sys.stdin.buffer.read(MAX_INPUT + 1)
    try:
        if len(raw) > MAX_INPUT:
            raise ValueError("oversized")
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError("not an object")
    except ValueError, UnicodeError, RecursionError:
        # Registered on Bash only: unreadable input is a delivery fault, not a
        # non-Bash call, so it is denied rather than passed silently.
        emit("deny", "the hook input is unreadable or exceeds its bound", provider)
        return 0
    try:
        command = command_of(provider, data)
    except ValueError as e:
        emit("deny", str(e), provider)
        return 0
    if command is None:
        if provider == "antigravity":
            print(json.dumps(load_admission()._render(provider, "allow", "")))
        return 0
    cwd = data.get("cwd") or os.getcwd()
    risky = delivery is None or RISKY.search(command) or HELD.search(command)
    try:
        found = run_with_deadline(command, cwd, unknown_place(provider, data))
    except Ask as e:
        found = ("deny", str(e))
    except TimeoutError:
        found = ("deny", "the guard deadline passed") if risky else None
    except ValueError:
        found = ("deny", "the command cannot be parsed") if risky else None
    except Exception as e:  # noqa: BLE001 - fail safe on a guard defect
        found = ("deny", f"guard error {e!r}") if risky else None
    if found:
        emit(*found, provider)
    elif provider == "antigravity":
        print(json.dumps(load_admission()._render(provider, "allow", "")))
    return 0


def provider_arg(argv):
    """The `--provider` value ("claude" when absent), or None when unusable."""
    for i, word in enumerate(argv):
        if word == "--provider":
            return argv[i + 1] if i + 1 < len(argv) else None
        if word.startswith("--provider="):
            return word.partition("=")[2]
    return "claude"


if __name__ == "__main__":
    chosen = provider_arg(sys.argv[1:])
    try:
        status = main(chosen)
    except BaseException as error:  # noqa: BLE001 - never crashes open, SystemExit too
        emit(
            "deny",
            f"the guard failed ({error.__class__.__name__})",
            chosen if chosen in PROVIDERS else "claude",
        )
        status = 0
    sys.exit(status)
