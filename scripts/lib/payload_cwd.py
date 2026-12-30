"""The working directory a hook acts in: the payload's `cwd`, kept inside the repository.

The process cwd is where the hook was started; `payload.cwd` is where the
session works. A payload cwd is used only when it lies inside the Git root of
the process cwd (ValueError otherwise, never a silent fallback); a payload with
none falls back to the process cwd.
"""

import json
import select
import subprocess
import sys
from pathlib import Path

MAX_CWD = 4096


def resolve(data: bytes | dict, cwd: Path) -> Path:
    try:
        payload = json.loads(data) if isinstance(data, bytes) else data
    except ValueError:
        return cwd  # the caller reports the bad input itself
    reported = payload.get("cwd") if isinstance(payload, dict) else None
    if reported is None:
        return cwd
    if not isinstance(reported, str) or not reported.strip() or len(reported) > MAX_CWD:
        raise ValueError("payload working directory is invalid")
    top = subprocess.run(
        ["git", "-C", str(cwd), "rev-parse", "--show-toplevel"],
        capture_output=True, text=True, check=True, timeout=5,
    ).stdout.strip()  # fmt: skip
    path = (cwd / reported).resolve()  # an absolute `reported` wins over `cwd`
    if not path.is_relative_to(Path(top).resolve()) or not path.is_dir():
        raise ValueError("payload working directory is outside the repository")
    return path


def from_stdin(cwd: Path) -> Path:
    """For a hook that ignores its payload otherwise; never blocks, never raises."""
    try:
        if sys.stdin.isatty() or not select.select([sys.stdin], [], [], 0.2)[0]:
            return cwd
        return resolve(sys.stdin.buffer.read(1 << 20), cwd)
    except OSError, ValueError, subprocess.SubprocessError:
        return cwd


if __name__ == "__main__":
    print("payload_cwd: import helper; no command")
