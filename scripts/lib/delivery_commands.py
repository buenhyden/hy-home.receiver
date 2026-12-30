"""What a `git` or `gh` command line would do to a delivery, read from its words.

The delivery guard (scripts/harness/git-delivery-guard.py) imports it and denies
every delivery command when it cannot. A forced merge, a forced push and a
deletion are refused (Approval Boundaries R10, R11). What creates, changes or
deletes a tag or a release waits for a person (R24); reads, and a workflow that makes no release, pass. A function returns
why, or "", and holds a command it cannot tell apart from a held one.
"""

import fnmatch
import os
import re

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

RELEASE_READS = frozenset(
    {"", "list", "ls", "view", "download", "verify", "verify-asset", "help"}
)
# It opens the pull request that delivers `main`; it makes no tag and no release.
DELIVERY_WORKFLOWS = frozenset({"release-template-pr", "release template pr"})
GH_VALUE_OPTS = frozenset(
    "-R --repo --hostname -f --raw-field -F --field -r --ref".split()
)
API_VALUE_OPTS = GH_VALUE_OPTS | frozenset(
    "-X --method -H --header --input -q --jq -t --template -p --preview --cache".split()
)
QUERY_FIELD = re.compile(
    r"(?:-[A-Za-z]*[fF]=?|--(?:raw-)?field=)?query=(.*)", re.DOTALL
)
BRANCH_MUTATION = re.compile(
    r"\b(merge(PullRequest|Branch)|(enablePullRequestAuto|enqueuePullRequest)\w*"
    r"|(create|update|delete)Refs?|createCommitOnBranch)\b"
)
# Merges, commits and the update of a fork; a file or a label may carry the same word.
BRANCH_ENDPOINT = (
    r"(?:repos/[^/\s]+/[^/\s]+|repositories/[^/\s]+|\$\w+|\$\{[^{}\s]*\})/"
    r"(?:(?:merges|merge-upstream|pulls/[^/\s]+/merge)/?(?=[?#]|$)|contents(?=[/?#]|$))"
)
TAG_LISTS = re.compile(
    r"-[il]*l[il]*(n\d*)?|-n\d*|-v"
    r"|--(list|verify|contains|no-contains|merged|no-merged|points-at)(=.*)?"
)
TAG_LAYOUT = re.compile(r"-i|--(sort|format|column|no-column|color|ignore-case)(=.*)?")
PYTHON_VALUE_OPTS = frozenset({"-W", "-X", "--check-hash-based-pycs"})
UV_VALUE_OPTS = frozenset(
    "--group --only-group --no-group --extra --no-extra --with --with-requirements"
    " --with-editable --python -p --project --directory --package --env-file --index"
    " --default-index --index-url --cache-dir --config-file --color".split()
)
# A shell that reads its script from a heredoc: it stands where a command starts and
# names no script file, or the heredoc is piped into it. Each part takes a word in one
# way only, and a pipe belongs to the nearest `<<`, so the time grows with the line.
_WORD = r"[^\s;&|()]*"
_SHELL = (
    rf"[^\S\n]*(?:(?:\w+={_WORD}|rtk|sudo|env|exec|command|nohup|time)[^\S\n]+)*"
    rf"(?:{_WORD}/)?(?:ba|z|da|k)?sh(?:[^\S\n]+-(?!s\b)\S+(?:[^\S\n]+pipefail\b)?)*"
    r"(?:[^\S\n]+-s\b[^;&|\n]*)?[^\S\n]*"
)
SHELL_BODY = re.compile(
    rf"(?:^|[;&|(\n]){_SHELL}<<|<<(?:(?!<<)[^\n])*\|{_SHELL}(?:$|[;&|)\n])"
)
HELPER = "versioned-release.py"
FORCE_LONG = ("--force", "--force-with-lease", "--force-if-includes")
DELETE_LONG = ("--delete", "--prune")


def takes_next(word: str, valued: frozenset) -> bool:
    """Whether an option's value is the next word; `-iX` takes it, `-XPUT` does not."""
    if word.startswith("--"):
        return word in valued
    letters = [i for i, c in enumerate(word[1:], 1) if f"-{c}" in valued]
    return bool(letters) and letters[0] == len(word) - 1


def positionals(args: list[str], valued: frozenset = GH_VALUE_OPTS) -> list[str]:
    found, skip = [], False
    for word in args:
        if skip:
            skip = False
        elif word.startswith("-"):
            skip = takes_next(word, valued)
        else:
            found.append(word)
    return found


def asks_help(args: list[str]) -> bool:
    """A last `--help` or `-h` that no option before it takes as its value."""
    before = args[-2] if len(args) > 1 else ""
    return bool(args) and args[-1] in ("--help", "-h") and not before.startswith("-")


def api_write(args: list[str], path: str) -> str:
    """The `gh api` path matching `path` in a call with any sign of a write.

    Fail closed: every method named anywhere must be GET, and a field or input
    flag (which makes the call a POST) passes only beside an explicit GET.
    Short-option clusters such as `-iXDELETE` are read too.
    """
    rest = args[1:]
    named = [a for a in rest if re.search(path, a)]
    if args[:1] != ["api"] or not named:
        return ""
    methods, fields = [], False
    for i, a in enumerate(rest):
        if a in ("-X", "--method"):
            methods.append(rest[i + 1].upper() if i + 1 < len(rest) else "")
        elif a.startswith("--method="):
            methods.append(a.partition("=")[2].upper())
        elif a.startswith(("--field", "--raw-field", "--input")):
            fields = True
        elif a.startswith("-") and not a.startswith("--"):
            cluster = a[1:]
            if "X" in cluster:
                methods.append(cluster.split("X", 1)[1].upper() or "")
            elif "f" in cluster or "F" in cluster:
                fields = True
    writes = any(m != "GET" for m in methods) or (fields and not methods)
    return named[0] if writes else ""


def endpoint_write(args: list[str], path: str) -> str:
    """The endpoint of a `gh api` write when it matches; a comment's text does not."""
    endpoint = positionals(args, API_VALUE_OPTS)[1:2]
    fields = [a for a in args[1:] if a not in endpoint]
    # A substitution stands for one part of the path, whatever it holds.
    read = endpoint
    for _ in range(4):  # nested ones, from the inside
        read = [re.sub(r"\$\([^()]*\)|`[^`]*`", "$X", a) for a in read]
    written = api_write(["api", *read, *fields], rf"^(?!-)\S*{path}")
    return written if read and written == read[0] else ""


def graphql(args: list[str]) -> str:
    """Why a GraphQL call is denied: it moves a branch, or its query cannot be read."""
    endpoint = "".join(positionals(args, API_VALUE_OPTS)[1:2])
    if not re.fullmatch(r"(\S*/)?graphql", endpoint) or asks_help(args):
        return ""
    queries = [m[1] for a in args if (m := QUERY_FIELD.fullmatch(a))]
    for query in queries:
        if "mutation" in query and (named := BRANCH_MUTATION.search(query)):
            return f"the GraphQL mutation {named[0]} moves a branch"
    query = queries[0] if len(queries) == 1 else ""
    # GraphQL declares its own `$names`; any other `$` belongs to the shell.
    declared = set(re.findall(r"\$(\w+)\s*:", query))
    if (
        not query.strip()
        or query.startswith("@")
        or not declared.issuperset(re.findall(r"\$(\w*)", query))
        or "`" in query
        or any(a.startswith("--input") for a in args)
    ):
        return (
            "the GraphQL query is not in the command; write it there as one quoted"
            " -f query='…' without shell expansions, and pass values as other fields"
        )
    return ""


def api_denied(args: list[str]) -> str:
    """Why a `gh api` call is denied: it moves a branch past the hooks and checks."""
    if args[:1] != ["api"]:
        return ""
    if api_write(args, "git/refs"):
        return "gh api writes a Git ref outside the pre-push hook"
    if written := endpoint_write(args, BRANCH_ENDPOINT):
        return f"gh api moves a branch through {written}; use git push or gh pr merge"
    return graphql(args)


def workflow(name: str) -> str:
    known = re.sub(r"\.ya?ml$", "", os.path.basename(name).lower())
    if not known or known.isdigit() or "$" in known:
        return "the workflow it starts cannot be told and may publish a release"
    if "release" in known and known not in DELIVERY_WORKFLOWS:
        return f"the workflow {name!r} publishes a tag and a release"
    return ""


def gh(args: list[str]) -> str:
    if asks_help(args):
        return ""
    words = positionals(args)
    if words[:1] == ["release"]:
        verb = words[1] if len(words) > 1 else ""
        return "" if verb in RELEASE_READS else f"gh release {verb} changes a release"
    if words[:2] == ["workflow", "run"]:
        return workflow(words[2] if len(words) > 2 else "")
    if words[:1] != ["api"]:
        return ""
    # The endpoint alone decides: a comment's text may name a release.
    written = endpoint_write(args, r"(/dispatches|/releases|/git/tags)\b")
    if not written:
        return ""
    started = re.search(r"workflows/([^/]+)/dispatches", written)
    if started or written.endswith("/dispatches"):
        return workflow(started.group(1)) if started else ""
    return f"gh api writes {written}"


def git_tag(args: list[str]) -> str:
    """`git tag` lists only with a listing flag, or with no name at all."""
    if asks_help(args):
        return ""
    # The value of a layout option may be a word of its own, even `-creatordate`.
    args = [
        a
        for i, a in enumerate(args)
        if not i or args[i - 1] not in ("--sort", "--format")
    ]
    flags = [a for a in args if a.startswith("-")]
    unread = [
        a for a in flags if not (TAG_LISTS.fullmatch(a) or TAG_LAYOUT.fullmatch(a))
    ]
    names = [a for a in args if not a.startswith("-")]
    listing = any(TAG_LISTS.fullmatch(a) for a in flags) or not names
    return "" if listing and not unread else "git tag creates, moves or deletes a tag"


def git_push(args: list[str], refs: list[str], is_tag, follows: bool) -> str:
    """`refs` are the refspecs; `is_tag(name)` says whether a bare name is a tag."""
    for a in args:
        if len(a) > 3 and any(o.startswith(a) for o in ("--tags", "--follow-tags")):
            return f"git push {a} publishes tags"
    if "tag" in refs:
        return "git push publishes a tag"
    for ref in refs:
        source, _, target = ref.removeprefix("+").rpartition(":")
        target = re.sub("/+", "/", target)
        reaches = "*" in target and fnmatch.fnmatchcase("refs/tags/v", target)
        if (
            reaches
            or target.startswith(("refs/tags/", "tags/"))
            or (not target.startswith("refs/heads/") and is_tag(source or target))
        ):
            return f"git push of {ref!r} publishes a tag"
    return "push.followTags publishes tags" if follows else ""


def helper(words: list[str]) -> str:
    """The versioned release helper, started directly or through an interpreter."""
    if asks_help(words):
        return ""
    if os.path.basename(words[0]) == "uv":
        started = positionals(words[1:], UV_VALUE_OPTS)
        words = started[1:] if started[:1] == ["run"] else []
    if words and os.path.basename(words[0]).startswith("python"):
        module = "-m" in words or "-c" in words
        words = [] if module else positionals(words[1:], PYTHON_VALUE_OPTS)
    started = words and os.path.basename(words[0]) == HELPER
    return f"{HELPER} makes a versioned release" if started else ""


def merge_admin(args):
    """`gh pr merge` with --admin, flags and -R values anywhere."""
    pos, i = [], 0
    while i < len(args):
        a = args[i]
        i += 1
        if a in ("-R", "--repo", "--hostname"):
            i += 1
        elif not a.startswith("-"):
            pos.append(a)
    return pos[:2] == ["pr", "merge"] and any(
        a == "--admin" or a.startswith("--admin=") for a in args
    )


def rewriting_flags(args):
    """Why the options force or delete, or ''."""
    for a in args:
        if a == "--":
            break
        name = a.partition("=")[0]
        if a.startswith("--"):
            if len(name) > 4 and any(o.startswith(name) for o in FORCE_LONG):
                return f"{name} forces the update"
            if len(name) > 3 and any(o.startswith(name) for o in DELETE_LONG):
                return f"{name} deletes remote refs"
        elif a.startswith("-") and any(c in a[1:] for c in "fd"):
            return "-f forces and -d deletes"
    return ""


SEND_PACK_EVERYTHING = ("--all", "--mirror", "--stdin")
SEND_PACK_VALUE_OPTS = ("--receive-pack", "--exec", "--remote", "--push-option")


def send_pack(args, protected):
    """(the operands, why it is refused or "") of `git send-pack`.

    It runs no pre-push hook, so every form that can reach main or dev is refused:
    --all, --mirror, --stdin (refs the guard cannot read), a protected ref and no ref
    at all (the matching refs). The caller resolves `HEAD` and `@` as for a push.
    """
    pos, i = [], 0
    while i < len(args):
        a, i = args[i], i + 1
        name = a.partition("=")[0]
        prefix = a.startswith("--") and len(name) > 2
        if prefix and any(e.startswith(name) for e in SEND_PACK_EVERYTHING):
            return pos, f"git send-pack {a} can reach main or dev"
        if (
            prefix
            and "=" not in a
            and any(v.startswith(name) for v in SEND_PACK_VALUE_OPTS)
        ):
            i += 1
        elif not a.startswith("-"):
            pos.append(a)
    if len(pos) < 2 or any(protected(r) for r in pos[1:]):
        return pos, "git send-pack reaches main or dev"
    if rewriting_flags(args) or any(r[:1] in "+:" for r in pos[1:]):
        return pos, "git send-pack forces or deletes a ref"
    return pos, ""


# Stand-ins for a parenthesis that is text, so that shlex does not read a subshell.
QUOTED = str.maketrans("()", "\ue000\ue001")
PLAIN = str.maketrans("\ue000\ue001", "()")


def plain(word):
    """A word of the exact reading with its own parentheses back."""
    return word.translate(PLAIN)


class Reader:
    """Reads the lines of one command in order: cuts comments, marks quoted parens.

    `open` holds the quotes, `${`, `$(`, `(` and backticks that are open, as the shell
    nests them. `quote` is the quote as shlex, which splits the words later, sees it.
    """

    def __init__(self):
        self.open, self.quote = [], None

    def cut(self, line, rest):
        """(the line without its comment, the quote open at its end).

        A line that a backslash continues takes its next lines from `rest`.
        """
        out, word_start = "", True
        while line is not None:
            text, word_start, more = self._cut(line, word_start)
            out += text
            line = next(rest, None) if more else None
        return out, self.quote

    def _in_double_quotes(self):
        for kind in reversed(self.open):
            if kind in ("$(", "(", "`"):
                return False
            if kind == '"':
                return True
        return False

    def _cut(self, line, word_start):
        """(text, whether a word starts next, whether the next line continues it)."""
        out, i, prev = [], 0, ""  # prev: the character before, "" once it is spent
        while i < len(line):
            c, top = line[i], self.open[-1] if self.open else None
            code = top in (None, "$(", "(")
            if c == "\\" and top != "'":
                if i + 1 == len(line):
                    return "".join(out), word_start, True
                pair = line[i : i + 2]
                out.append(pair if self.quote == "'" else pair.translate(QUOTED))
                i, word_start, prev = i + 2, False, ""
                continue
            if c == "#" and word_start and code and "`" not in self.open:
                break
            out.append(c.translate(QUOTED) if self.quote else c)
            if self.quote == c:
                self.quote = None
            elif c in "'\"" and not self.quote:
                self.quote = c
            word_start = c in " \t;&|()<>"
            if top == "'":
                self.open.pop() if c == "'" else None
            elif c == "$" and line[i + 1 : i + 2] == "{":
                self.open.append("${")
                out.append("{")
                i += 1
            elif c == "`":
                if c in self.open:
                    while self.open.pop() != c:
                        pass
                else:
                    self.open.append(c)
            elif c == '"':
                self.open.pop() if top == '"' else self.open.append(c)
            elif c == "'" and not self._in_double_quotes():
                self.open.append(c)
            elif c == "}" and top == "${":
                self.open.pop()
            elif c == "(" and prev == "$":
                self.open.append("$(")
            elif c == "(" and (code or top == "`"):
                self.open.append("$(" if prev in ("<", ">") else "(")
            elif c == ")" and top in ("$(", "("):
                word_start = self.open.pop() == "("
            prev = "" if c == prev == "$" else c
            i += 1
        return "".join(out), word_start, False
