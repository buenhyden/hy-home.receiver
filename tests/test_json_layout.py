"""Check that JSON written before the formatter is installed has its layout."""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/lib"))
import json_layout  # noqa: E402 - scripts/lib module


class JsonLayout(unittest.TestCase):
    def test_short_lists_share_a_line_and_long_ones_do_not(self):
        text = json_layout.layout({"a": ["x", "y"], "b": ["z" * 40, "z" * 40], "c": []})
        self.assertIn('  "a": ["x", "y"],\n', text)
        self.assertIn('  "b": [\n    "zzz', text)
        self.assertTrue(text.endswith('  "c": []\n}\n'))

    def test_the_width_counts_the_comma(self):
        fits = {"a": ["x" * 68], "b": 1}  # 80 characters with the comma
        self.assertIn('  "a": ["' + "x" * 68, json_layout.layout(fits))
        self.assertIn('  "a": [\n', json_layout.layout({**fits, "a": ["x" * 69]}))

    def test_the_formatter_settings_are_a_fixed_point(self):
        for name in (".oxfmtrc.json", ".oxlintrc.json", "tsconfig.json"):
            text = (ROOT / "frontend" / name).read_text(encoding="utf-8")
            self.assertEqual(json_layout.layout(json.loads(text)), text, name)


if __name__ == "__main__":
    unittest.main()
