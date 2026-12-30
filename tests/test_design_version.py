"""The design system command can start npm on every system."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "setup" / "lib"))
import design_version


class DesignVersionTest(unittest.TestCase):
    def test_npm_starts_although_windows_names_it_npm_cmd(self) -> None:
        asked = design_version._run(["npm", "--version"], ROOT)
        self.assertEqual(asked.returncode, 0, asked.stderr)


if __name__ == "__main__":
    unittest.main()
