"""Strict JSON reading for the shipped runtime.

Memory, session and setup code read JSON through this module: UTF-8 only, a
duplicate object key and a non-finite constant are refused. It imports nothing
from validation or QA code, so it ships on `main` with the runtime.
"""

from typing import Any
import json


def unique_json_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Build an object, refusing a duplicate key."""
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load_strict_json_bytes(raw: bytes) -> Any:
    """Decode strict UTF-8 JSON while rejecting duplicates and constants."""

    def reject_constant(value: str) -> object:
        raise ValueError(f"non-finite JSON constant: {value}")

    return json.loads(
        raw.decode("utf-8"),
        object_pairs_hook=unique_json_object,
        parse_constant=reject_constant,
    )
