"""Check that the session start of Claude Code runs only for its own checkout."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOK = ".claude/hooks/session-start.sh"
# A Git hook passes the real repository in these, and the tests make their own.
for name in [name for name in os.environ if name.startswith("GIT_")]:
    del os.environ[name]


def git_bash() -> str | None:
    """Not the first `bash` of Windows, which starts Linux and reads no Windows path."""
    if sys.platform != "win32":
        return shutil.which("bash")
    asked = ["git", "--exec-path"]
    place = subprocess.run(asked, capture_output=True, text=True, check=True).stdout
    bash = Path(place.strip()).parents[2] / "bin/bash.exe"
    return str(bash) if bash.is_file() else None


class SessionStart(unittest.TestCase):
    def start(
        self, project: Path, root: Path = ROOT
    ) -> subprocess.CompletedProcess[str]:
        bash = git_bash()
        if bash is None:
            self.skipTest("Git Bash is not installed")
        return subprocess.run(
            [bash, str(root / HOOK)],
            env=os.environ | {"CLAUDE_PROJECT_DIR": str(project)},
            capture_output=True,
            encoding="utf-8",
            check=False,
        )

    def test_the_hook_runs_in_this_checkout(self):
        done = self.start(ROOT)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Authority: ", done.stdout)

    def test_the_hook_refuses_another_folder(self):
        for project in (ROOT.parent, ROOT / "scripts"):
            done = self.start(project)
            self.assertEqual((done.returncode, done.stdout), (1, ""))

    def test_the_hook_refuses_a_folder_inside_a_repository(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            root = Path(folder)
            subprocess.run(["git", "init", "--quiet", folder], check=True)
            for project, code in ((root / "sub", 1), (root, 0)):
                hook = project / HOOK
                hook.parent.mkdir(parents=True)
                shutil.copy(ROOT / HOOK, hook)
                done = self.start(project, project)
                self.assertEqual(done.returncode, code, done.stderr)
                said = "project directory is not the repository root" in done.stderr
                self.assertEqual(said, code == 1)


if __name__ == "__main__":
    unittest.main()
