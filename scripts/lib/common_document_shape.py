"""Section titles and the outer-less shape of the common document (edition 2.0.0)."""

import re
import unicodedata

try:
    from .commonmark_blocks import _project_commonmark_blocks
except ImportError:  # pragma: no cover - direct script imports
    from commonmark_blocks import _project_commonmark_blocks

HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$")
_HANGUL = "\u3131-\u318e\uac00-\ud7a3"
_BILINGUAL = re.compile(
    rf"(?P<korean>[^()]*[{_HANGUL}][^()]*?) \((?P<english>[^()]*[A-Za-z][^()]*)\)"
)
_PARENTHESIS_HEADING = re.compile(r"(?m)^ {0,3}#{1,6}[ \t].*[(\uff08\[\uff3b]")
_SETEXT = re.compile(r"(?m)^ {0,3}([^\s#>|`~*+\-=][^\n]*)\n {0,3}(=+|-+)[ \t]*$")
_COMMON_METADATA = re.compile(r"(?m)^(?:scope|lifecycle)[ \t]*:")


def visible_lines(text: str) -> list[str]:
    return _project_commonmark_blocks(text, for_sections=True).splitlines()


def english_title(title: str) -> str:
    """Read `한글 제목 (English Title)` as its English title; others are unchanged."""
    match = _BILINGUAL.fullmatch(title.strip())
    return match["english"].strip() if match else title


def title_pattern(title: str) -> str:
    """Regex source of a heading title in either notation (for physical readers)."""
    return rf"(?:{re.escape(title)}|[^\n(]*[{_HANGUL}][^\n(]* \({re.escape(title)}\))"


def normalize_titles(text: str) -> str:
    """Replace bilingual heading titles by their English title, line for line."""
    if not _PARENTHESIS_HEADING.search(text):
        return text
    raw = text.splitlines(keepends=True)
    visible = visible_lines(text)
    for index, line in enumerate(visible[: len(raw)]):
        match = HEADING.fullmatch(line)
        if match and english_title(match[2]) != match[2]:
            raw[index] = re.sub(
                r"^( {0,3}#{1,6}[ \t]+).*?((?:[ \t]+#+)?[ \t]*)(\r?\n?)$",
                lambda m: m[1] + english_title(match[2]) + m[2] + m[3],  # ty: ignore[not-subscriptable]  # noqa: B023
                raw[index],
                count=1,
            )
    return "".join(raw)


def has_common_metadata(text: str) -> bool:
    """A document whose front matter carries `scope` or `lifecycle`."""
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return False
    end = next((i for i, line in enumerate(lines[1:], 1) if line.strip() == "---"), 0)
    return bool(_COMMON_METADATA.search("\n".join(lines[1:end])))


def near_miss(title: str, role_names: frozenset[str]) -> str | None:
    """Say why a title mixes Korean with a known role name in the wrong form.

    A title with an invisible character, or with any non-ASCII character and
    the English name of a known role, is accepted only as `Korean (English)`:
    Korean text, one space, the English title in ASCII parentheses, nothing
    after. A plain ASCII title and a Korean title without a role name are
    never near misses, so a normal title with a parenthesis is not refused.
    """
    if any(unicodedata.category(char) == "Cf" for char in title):
        return "contains an invisible character"
    if title.isascii() or _BILINGUAL.fullmatch(title):
        return None
    lowered = title.casefold()
    for name in role_names:
        if re.search(rf"(?<![a-z]){re.escape(name)}(?![a-z])", lowered):
            return f'mixes Korean with the role name "{name}"'
    return None


def _headings(text: str) -> list[tuple[int, str]]:
    """ATX and setext headings of the visible text, without the front matter."""
    lines = text.split("\n")
    if lines and lines[0].strip() == "---":
        end = next((i for i, x in enumerate(lines[1:], 1) if x.strip() == "---"), 0)
        text = "\n".join(lines[end + 1 :])
    visible = "\n".join(visible_lines(text))
    found = [
        (len(match[1]), match[2])
        for line in visible.split("\n")
        if (match := HEADING.fullmatch(line))
    ]
    found += [
        (1 if mark[0] == "=" else 2, title.strip())
        for title, mark in _SETEXT.findall(visible)
    ]
    return found


def flat_findings(text: str, contract: dict) -> list[str]:
    """Findings of the outer-less shape: no envelope title, one section per role."""
    retired = {
        title
        for parent, children in contract["retired_envelope_titles"].items()
        for title in (parent, *children)
    }
    roles = {
        title.casefold(): role
        for role, titles in contract["section_roles"].items()
        for title in titles
    }
    role_names = frozenset(name for name in roles)
    findings: list[str] = []
    seen: dict[str, str] = {}
    for level, title in _headings(text):
        korean = title.split(" (")[0]
        if title in retired or korean in contract["retired_envelope_titles"]:
            findings.append(f"envelope heading inside the outer-less shape: {title}")
        if reason := near_miss(title, role_names):
            findings.append(
                f'title "{title}" {reason}; write Korean text, one space and the '
                'English title in parentheses, such as "목적 (Purpose)"'
            )
        role = roles.get(english_title(title).casefold()) if level in {2, 3} else None
        if role is None:
            continue
        if role in seen:
            findings.append(
                f"two sections with the same role ({role}): {seen[role]}, {title}"
            )
        else:
            seen[role] = title
    return findings
