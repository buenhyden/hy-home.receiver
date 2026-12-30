"""JSON text in the layout of the project's formatter.

Bootstrap and the release preview write JSON before any package is installed, so
they cannot call the formatter. They write its layout instead: a list of plain
values stays on one line when the line fits.

Stdlib only.
"""

import json
import re

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

PLAIN_LIST = re.compile(
    r"^(?P<head>[^\n]*)\[\n"
    r'(?P<body>(?: +(?:"(?:[^"\\]|\\.)*"|[-0-9.eE+]+|true|false|null),?\n)+)'
    r" *\](?P<tail>,?)$",
    re.MULTILINE,
)


def layout(value: object, width: int = 80) -> str:
    """The JSON text of `value`, with a final newline.

    ponytail: covers objects and lists of ASCII scalars; a formatter also fills long
    lists of numbers and measures wide characters. Call the formatter for those.
    """

    def join(found: re.Match[str]) -> str:
        items = [line.strip().rstrip(",") for line in found["body"].splitlines()]
        line = f"{found['head']}[{', '.join(items)}]{found['tail']}"
        return line if len(line) <= width else found[0]

    text = json.dumps(value, indent=2, ensure_ascii=False)
    return PLAIN_LIST.sub(join, text) + "\n"
