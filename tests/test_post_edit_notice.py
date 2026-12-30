"""Check that the notice after an edit really asks the project's formatter."""

import importlib.util
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/harness/post-edit-notice.py"
spec = importlib.util.spec_from_file_location("post_edit_notice", SCRIPT)
notice = importlib.util.module_from_spec(spec)
spec.loader.exec_module(notice)


@unittest.skipUnless(
    (ROOT / "frontend" / notice.OXFMT_BIN).is_file(), "the packages are not installed"
)
class PostEditNotice(unittest.TestCase):
    def told(self, name: str, text: str) -> list[str]:
        """The notices for a file in another checkout with hostile settings."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            (root / "frontend").mkdir()
            (root / "frontend" / notice.OXFMT).write_text("not the settings in use")
            path = root / name
            path.write_bytes(text.encode())
            return notice.notices(path, root, time.monotonic() + 30)

    def test_it_names_a_badly_formatted_file_of_the_package(self):
        found = self.told("frontend/a.ts", "export const a = {b:1}\n")
        self.assertEqual(len(found), 1)
        self.assertIn("oxfmt --check (frontend/a.ts)", found[0])

    def test_it_is_silent_on_a_good_file_and_outside_the_package(self):
        self.assertEqual(self.told("frontend/a.ts", "export const a = { b: 1 };\n"), [])
        self.assertEqual(self.told("a.json", '{"a":\n1}\n'), [])


if __name__ == "__main__":
    unittest.main()
