"""The current Task's identity and declared state, for the shipped runtime.

Session analysis and other runtime code need only a Task's ID, parent, scope
and declared `status`. This reads them from the front matter and judges
nothing: evidence, acceptance and completion proofs belong to the document
checks, which this module never imports.
"""

from dataclasses import dataclass
from pathlib import Path

FRONT_MATTER = "---"


@dataclass(frozen=True)
class TaskContext:
    artifact_id: str
    status: str
    parent_ids: tuple[str, ...]
    scope: str

    @property
    def declared_complete(self) -> bool:
        return self.status == "completed"


def _scalar(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] == '"':
        return value[1:-1]
    return value


def read_task_context(path: Path) -> TaskContext:
    """Read the Task's front matter; raise ValueError when it is not a Task."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != FRONT_MATTER or FRONT_MATTER not in lines[1:]:
        raise ValueError("the file has no front matter")
    fields: dict[str, str] = {}
    for line in lines[1 : lines.index(FRONT_MATTER, 1)]:
        key, sep, value = line.partition(":")
        if sep and key and not key.startswith(" "):
            fields[key.strip()] = value
    if _scalar(fields.get("type", "")) != "sdlc/task":
        raise ValueError("the file is not a Task")
    parents = fields.get("parent_ids", "").strip().strip("[]")
    return TaskContext(
        artifact_id=_scalar(fields.get("artifact_id", "")),
        status=_scalar(fields.get("status", "")),
        parent_ids=tuple(_scalar(item) for item in parents.split(",") if item.strip()),
        scope=fields.get("scope", "").strip(),
    )
