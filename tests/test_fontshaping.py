# SPDX-License-Identifier: GPL-3.0-or-later
"""Tests with the fonts that come with Windows; skipped where they are missing."""

import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent))
import support  # noqa: E402

if "rtl_text_3d" not in sys.modules:
    package = types.ModuleType("rtl_text_3d")
    package.__path__ = [str(support.ROOT / "rtl_text_3d")]
    sys.modules["rtl_text_3d"] = package

HAS_HARFBUZZ = support.load_harfbuzz()
from rtl_text_3d import fontcheck, fontshaping  # noqa: E402

FONTS = Path("C:/Windows/Fonts")


def shape(text, font="arial.ttf", **options):
    path = FONTS / font
    if not HAS_HARFBUZZ or not path.exists():
        raise unittest.SkipTest("needs HarfBuzz and " + font)
    return fontshaping.shaper(path.read_bytes()).shape(text, **options)


def extents(font, char):
    hb = fontshaping.hb
    font = hb.Font(hb.Face(font))
    glyph = font.get_nominal_glyph(ord(char))
    box = font.get_glyph_extents(glyph)
    return font.get_glyph_h_advance(glyph), box.x_bearing, box.y_bearing, box.width, box.height


class FontShaping(unittest.TestCase):
    def test_letters_change_shape_when_joined(self):
        # Arabic beh, Pashto sheen, Kurdish lam, Syriac beth, N'Ko ba. Unicode
        # has joined forms only for the first.
        for letter, font in (("\u0628", "arial.ttf"), ("\u069a", "arial.ttf"), ("\u06b5", "arial.ttf"),
                             ("\u0712", "seguihis.ttf"), ("\u07d3", "ebrima.ttf")):
            with self.subTest(letter=ascii(letter)):
                alone = extents(*reversed(shape(letter, font)))
                body, joined = shape(letter * 4, font)
                self.assertEqual(len(body), 4)
                self.assertEqual(body[1], body[2])
                self.assertNotEqual(extents(joined, body[1]), alone)
                self.assertNotEqual(extents(joined, body[0]), extents(joined, body[1]))

    def test_order(self):
        left, _ = shape("\u05d0\u05d1")
        self.assertEqual(shape("\u05d1\u05d0")[0], left)  # Codes are given in display order.
        body, _ = shape("\u05d0b\u05d0 \u05d2")
        self.assertEqual([body[0], body[1]], ["\ue000", " "])
        self.assertEqual(body[2], body[4])

    def test_mark_is_part_of_its_letter(self):
        plain, plain_font = shape("\u0628")
        marked, marked_font = shape("\u0628\u064e")
        self.assertEqual(len(marked), 1)
        self.assertGreater(extents(marked_font, marked)[4] * -1, extents(plain_font, plain)[4] * -1)
        self.assertEqual(extents(marked_font, marked)[0], extents(plain_font, plain)[0])
        self.assertEqual(shape("\u0628\u064e", keep_marks=False), (plain, plain_font))

    def test_outline_matches_the_original_font(self):
        body, font = shape("H")
        scale = 1000 / 2048
        original = extents((FONTS / "arial.ttf").read_bytes(), "H")
        for new, old in zip(extents(font, body), original):
            self.assertAlmostEqual(new, old * scale, delta=1.01)

    def test_letters_missing_from_the_font(self):
        # Ebrima has no Arabic, so those letters use Unicode's joined forms.
        body, font = shape("\u0628\u062a", "ebrima.ttf")
        self.assertEqual(body, "\ufe96\ufe91")
        body, _ = shape("\u0628\u064e(\u062a", "ebrima.ttf", direction="RTL")
        self.assertIn("\ufe8f\u064e", body)

    def test_invisible_controls_leave_nothing(self):
        self.assertEqual(len(shape("a\u200eb\u200c\u2067c\u2069")[0]), 3)
        self.assertEqual(shape("")[0], "")

    def test_lines(self):
        self.assertEqual(shape("\u05d0\r\n\n\u05d0")[0], "\ue000\n\n\ue000")

    def test_generated_font_contains_the_text(self):
        body, font = shape("مرحبا Blender 5.2")
        self.assertEqual(fontcheck.missing(font, body), "")

    def test_incomplete_harfbuzz_is_not_used(self):
        # Windows cannot delete a library in use, so removing the extension can
        # leave a folder that imports but is empty.
        spec = importlib.util.spec_from_file_location("rtl_text_3d.fontshaping_copy", fontshaping.__file__)
        module = importlib.util.module_from_spec(spec)
        with mock.patch.dict(sys.modules, {"uharfbuzz": types.ModuleType("uharfbuzz")}):
            spec.loader.exec_module(module)
        self.assertIsNone(module.hb)

    def test_unusable_font(self):
        if not HAS_HARFBUZZ:
            self.skipTest("needs HarfBuzz")
        with self.assertRaises(ValueError):
            fontshaping.Shaper(b"not a font")


if __name__ == "__main__":
    unittest.main()
