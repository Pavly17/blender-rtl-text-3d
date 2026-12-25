# SPDX-License-Identifier: GPL-3.0-or-later
"""Keeps the language table of the readme complete and in neutral order."""

import re
import sys
import unicodedata
import unittest
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from languages import SAMPLES  # noqa: E402


class LanguageTable(unittest.TestCase):
    def test_samples_are_alphabetical(self):
        names = [name for name, _, _ in SAMPLES]
        self.assertEqual(names, sorted(names, key=lambda name: (name == "mixed", name)))

    def test_readme_shows_every_sample_in_the_same_order(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8").split("\n## Languages\n")[1]
        for state in ("before", "after"):
            shown = re.findall(r'src="docs/images/([a-z-]+)-%s\.jpg" width' % state, readme)
            self.assertEqual(shown, [name for name, _, _ in SAMPLES])
            for name in shown:
                self.assertTrue((ROOT / "docs" / "images" / f"{name}-{state}.jpg").exists(), name)

    def test_every_picture_exists_and_is_used(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        used = set(re.findall(r"docs/images/([\w-]+\.\w+)", readme))
        self.assertEqual(used, {path.name for path in (ROOT / "docs" / "images").iterdir()})

    def test_every_picture_has_a_before_and_an_after(self):
        names = {path.stem for path in (ROOT / "docs" / "images").iterdir()}
        for state, other in (("before", "after"), ("after", "before")):
            for name in names:
                if name.endswith("-" + state):
                    self.assertIn(name.removesuffix(state) + other, names)
        self.assertTrue(all(name.endswith(("-before", "-after")) for name in names), names)

    def test_readme_is_in_english(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertEqual([c for c in readme if unicodedata.bidirectional(c) in ("R", "AL")], [])


if __name__ == "__main__":
    unittest.main()
