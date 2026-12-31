"""Check when a project is told to report improvements of its template."""

import contextlib
import io
import json
import os
import subprocess
import tempfile
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path

import feedback

# A Git hook passes the real repository in these, and the tests make their own.
for name in [name for name in os.environ if name.startswith("GIT_")]:
    del os.environ[name]


class Feedback(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.git("init", "--quiet")
        self.write("shared.txt", "1")
        self.write(feedback.MODE, json.dumps({"workspace_mode": "derived"}))
        self.commit("start", days_ago=8)

    def write(self, name: str, text: str) -> None:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def git(self, *args: str, days_ago: int = 0) -> None:
        own = ("-c", "user.name=t", "-c", "user.email=t@example.invalid")
        off = ("-c", "commit.gpgsign=false", "-c", "core.hooksPath=")
        day = datetime.now(UTC) - timedelta(days=days_ago)
        env = os.environ | {"GIT_COMMITTER_DATE": day.isoformat()}
        subprocess.run(["git", *own, *off, *args], cwd=self.root, env=env, check=True)

    def git_out(self, *args: str) -> str:
        done = subprocess.run(
            ["git", *args], cwd=self.root, check=True, capture_output=True, text=True
        )
        return done.stdout.strip()

    def commit(self, subject: str, days_ago: int = 0) -> None:
        self.git("add", "-A")
        self.git("commit", "--quiet", "-m", subject, days_ago=days_ago)

    def run_it(self, command: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = feedback.main([command, "--root", str(self.root)])
        return code, out.getvalue().strip(), err.getvalue().strip()

    def state(self) -> dict[str, object]:
        return json.loads((self.root / feedback.STATE).read_text(encoding="utf-8"))

    def reported(self, days_ago: int) -> None:
        day = datetime.now(UTC).date() - timedelta(days=days_ago)
        state = self.state() | {"reported": day.isoformat()}
        self.write(feedback.STATE, json.dumps(state))

    def test_an_undecided_project_is_asked_after_a_week(self) -> None:
        self.assertIn("ask the user", self.run_it("notice")[1])

    def test_a_young_undecided_project_hears_nothing(self) -> None:
        self.git("commit", "--quiet", "--amend", "--no-edit", days_ago=6)
        self.assertEqual(self.run_it("notice"), (0, "", ""))

    def test_a_repository_that_no_template_made_hears_nothing(self) -> None:
        self.write(feedback.MODE, "{}")
        self.assertEqual(self.run_it("notice"), (0, "", ""))

    def test_it_speaks_a_week_after_the_last_report(self) -> None:
        self.run_it("on")
        # Nothing was reported yet, so the first report is due.
        self.assertIn(feedback.SKILL, self.run_it("notice")[1])
        self.run_it("record")
        for days, speaks in ((0, False), (6, False), (7, True)):
            self.reported(days)
            self.assertEqual(bool(self.run_it("notice")[1]), speaks, days)

    def test_off_is_silent_and_keeps_the_last_report(self) -> None:
        self.run_it("on")
        self.run_it("record")
        self.reported(30)
        before = self.state()
        self.run_it("off")
        self.assertEqual(self.run_it("notice"), (0, "", ""))
        code, _, error = self.run_it("record")
        self.assertEqual((code, "off" in error), (1, True))
        self.assertEqual(self.state(), before | {"enabled": False})
        self.run_it("on")
        self.assertEqual(self.state(), before)

    def test_the_state_names_no_template(self) -> None:
        self.run_it("on")
        self.run_it("record")
        keys = {"schema_version", "enabled", "reported", "commit_id"}
        self.assertEqual(set(self.state()), keys)

    def test_a_broken_state_is_no_consent(self) -> None:
        good = {"enabled": True, "reported": None, "commit_id": None}
        future = (datetime.now(UTC).date() + timedelta(days=9)).isoformat()
        for wrong in (
            {"enabled": "yes"},
            {"enabled": 1},
            {"reported": future, "commit_id": "0" * 40},
            {"reported": "2026-12-01", "commit_id": "--output=x"},
            {"reported": "2026-12-01"},
            None,
        ):
            text = "{" if wrong is None else json.dumps(good | wrong)
            self.write(feedback.STATE, text)
            self.assertIn("cannot be read", self.run_it("notice")[1], wrong)
            self.assertEqual(self.run_it("record")[0], 1, wrong)
            # Repairing it would drop the last report without a word.
            self.assertEqual(self.run_it("on")[0], 1, wrong)

    def test_it_lists_only_what_came_after_the_report(self) -> None:
        self.run_it("on")
        self.write("shared.txt", "2")
        self.write("own.txt", "1")
        self.commit("change what was received")
        said = self.run_it("status")[1]
        self.assertIn("change what was received\n  shared.txt", said)
        self.assertNotIn("own.txt", said)
        self.run_it("record")
        self.assertTrue(self.run_it("status")[1].endswith(" none"))

    def test_it_follows_a_new_name_and_skips_what_every_project_fills(self) -> None:
        self.write("README.md", "1")
        self.write("docs/99.templates/registry.json", "{}")
        self.git("add", "-A")
        self.git("commit", "--quiet", "--amend", "--no-edit", days_ago=8)
        self.git("mv", "shared.txt", "moved.txt")
        self.write("README.md", "2")
        self.write("docs/99.templates/registry.json", "{ }")
        self.commit("move")
        self.write("moved.txt", "2")
        self.commit("change")
        said = self.run_it("status")[1]
        self.assertEqual(said.count("  moved.txt"), 2)
        self.assertNotIn("README", said)
        self.assertNotIn("registry", said)

    def test_a_cut_history_is_no_list(self) -> None:
        head = self.git_out("rev-parse", "HEAD")
        (self.root / ".git/shallow").write_text(head + "\n", encoding="utf-8")
        code, _, error = self.run_it("status")
        self.assertEqual((code, "unshallow" in error), (1, True))
        self.run_it("off")
        self.assertIn("off", self.run_it("status")[1])

    def test_a_reported_commit_that_is_gone_starts_from_the_beginning(self) -> None:
        self.write("shared.txt", "2")
        self.commit("change what was received")
        state = {"enabled": True, "reported": "2026-12-01", "commit_id": "0" * 40}
        self.write(feedback.STATE, json.dumps(state))
        self.assertIn("shared.txt", self.run_it("status")[1])

    def test_a_slow_git_does_not_hold_a_session(self) -> None:
        limit = feedback.SECONDS
        self.addCleanup(setattr, feedback, "SECONDS", limit)
        feedback.SECONDS = 0
        self.assertEqual(self.run_it("notice"), (0, "", ""))
        self.assertEqual(limit, 5)


if __name__ == "__main__":
    unittest.main()
