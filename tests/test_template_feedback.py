"""Check when a project is told to report improvements of its template."""

import importlib.util
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "template_feedback", ROOT / "scripts/harness/template-feedback.py"
)
assert SPEC and SPEC.loader
feedback = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(feedback)


class TemplateFeedback(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.git("init", "--quiet")
        (self.root / "shared.txt").write_text("1", encoding="utf-8")
        mode = {"workspace_mode": "derived"}
        (self.root / feedback.MODE).write_text(json.dumps(mode), encoding="utf-8")
        self.commit("start")

    def git(self, *args: str) -> None:
        own = ("-c", "user.name=t", "-c", "user.email=t@example.invalid")
        off = ("-c", "commit.gpgsign=false", "-c", "core.hooksPath=")
        subprocess.run(["git", *own, *off, *args], cwd=self.root, check=True)

    def commit(self, subject: str) -> None:
        self.git("add", "-A")
        self.git("commit", "--quiet", "-m", subject)

    def report(self, days: int) -> None:
        feedback.record(self.root, "owner/template")
        path = self.root / feedback.RECORD
        record = json.loads(path.read_text(encoding="utf-8"))
        day = datetime.now(UTC).date() - timedelta(days=days)
        record["reported"] = day.isoformat()
        path.write_text(json.dumps(record), encoding="utf-8")

    def test_it_speaks_when_a_week_has_passed(self):
        self.assertEqual(feedback.notice(self.root), "")
        self.report(days=6)
        self.assertEqual(feedback.notice(self.root), "")
        self.report(days=7)
        self.assertIn("report them to owner/template", feedback.notice(self.root))
        feedback.record(self.root, None)
        self.assertEqual(feedback.notice(self.root), "")

    def test_it_lists_only_what_came_after_the_report(self):
        (self.root / "shared.txt").write_text("2", encoding="utf-8")
        (self.root / "own.txt").write_text("1", encoding="utf-8")
        self.commit("change what was received")
        said = feedback.status(self.root)
        self.assertIn("change what was received\n  shared.txt", said)
        self.assertNotIn("own.txt", said)
        feedback.record(self.root, "owner/template")
        self.assertTrue(feedback.status(self.root).endswith(" none"))


class SessionStart(unittest.TestCase):
    def test_the_hook_runs_in_this_checkout(self):
        bash = shutil.which("bash")
        if bash is None:
            self.skipTest("bash is not installed")
        done = subprocess.run(
            [bash, str(ROOT / ".claude/hooks/session-start.sh")],
            env=os.environ | {"CLAUDE_PROJECT_DIR": str(ROOT)},
            capture_output=True,
            encoding="utf-8",
            check=False,
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Authority: ", done.stdout)


if __name__ == "__main__":
    unittest.main()
