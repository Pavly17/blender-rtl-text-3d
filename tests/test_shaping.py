# SPDX-License-Identifier: GPL-3.0-or-later
"""Run with: python -m unittest discover tests   (Blender is not needed)"""

import sys
import types
import unicodedata
import unittest
from pathlib import Path

# Load the package without running its __init__, which needs Blender.
package = types.ModuleType("rtl_text_3d")
package.__path__ = [str(Path(__file__).parent.parent / "rtl_text_3d")]
sys.modules["rtl_text_3d"] = package

from rtl_text_3d import bidi, shaping  # noqa: E402


def forms(text, **options):
    """Shape and describe as (letter, form) pairs, read from right to left."""
    result = []
    for char in reversed(shaping.shape(text, **options)):
        parts = unicodedata.decomposition(char).split()
        if parts and parts[0].startswith("<"):
            result.append(("".join(chr(int(p, 16)) for p in parts[1:]), parts[0].strip("<>")))
        else:
            result.append((char, None))
    return result


class Joining(unittest.TestCase):
    def test_arabic_word(self):
        self.assertEqual(forms("بيت"), [("ب", "initial"), ("ي", "medial"), ("ت", "final")])

    def test_letter_that_does_not_join_forward(self):
        self.assertEqual(forms("دار"), [("د", "isolated"), ("ا", "isolated"), ("ر", "isolated")])

    def test_lam_alef(self):
        self.assertEqual(shaping.shape("لا"), "\ufefb")
        self.assertEqual(shaping.shape("بلا"), "\ufefc\ufe91")
        for alef, ligature in zip("آأإ", "\ufef5\ufef7\ufef9"):
            self.assertEqual(shaping.shape("ل" + alef), ligature)

    def test_marks_do_not_break_joining(self):
        self.assertEqual(shaping.shape("بَت"), "\ufe96\ufe91\u064e")
        self.assertEqual(shaping.shape("بَت", keep_marks=False), "\ufe96\ufe91")
        self.assertEqual(shaping.shape("لَا"), "\ufefb\u064e")

    def test_shadda_comes_before_its_vowel(self):
        for typed in ("ب\u0651\u064e", "ب\u064e\u0651"):
            self.assertEqual(shaping.shape(typed), "\ufe8f\u0651\u064e")

    def test_hebrew_dots_are_part_of_the_letter(self):
        self.assertEqual(shaping.shape("ש\u05c1"), "\ufb2a")
        self.assertEqual(shaping.shape("ש\u05c2"), "\ufb2b")
        self.assertEqual(shaping.shape("ש\u05c1\u05b8\u05bc"), "\ufb2c\u05b8")
        self.assertEqual(shaping.shape("ש\u05c1", keep_marks=False), "ש")

    def test_persian_letters(self):
        self.assertEqual(forms("پچژگ"), [("پ", "initial"), ("چ", "medial"), ("ژ", "final"), ("گ", "isolated")])
        self.assertEqual(forms("یک"), [("ی", "initial"), ("ک", "final")])

    def test_persian_zero_width_non_joiner(self):
        shaped = shaping.shape("می‌روم")
        self.assertNotIn("\u200c", shaped)
        self.assertEqual(forms("می‌روم")[:3], [("م", "initial"), ("ی", "final"), ("ر", "isolated")])

    def test_urdu_letters(self):
        self.assertEqual(forms("ٹھے"), [("ٹ", "initial"), ("ھ", "medial"), ("ے", "final")])
        self.assertEqual(forms("ہں"), [("ہ", "initial"), ("ں", "final")])

    def test_end_of_ayah_is_visible_and_does_not_join(self):
        for sign in "\u06dd\u08e2":
            self.assertEqual(shaping.shape("ب" + sign + "ب"), "\ufe8f" + sign + "\ufe8f")

    def test_uyghur_ae(self):
        self.assertEqual(shaping.shape("بە"), "\ufeea\ufe91")

    def test_reports_letters_without_joined_forms(self):
        self.assertEqual(shaping.unjoinable_letters("کوردی"), "")
        self.assertEqual(shaping.unjoinable_letters("گوڵ"), "ڵ")
        self.assertEqual(shaping.unjoinable_letters("ܫܠܡܐ"), "ܫܠܡܐ")
        self.assertEqual(shaping.unjoinable_letters("\U0001e900\U0001e922"), "\U0001e900\U0001e922")
        self.assertEqual(shaping.unjoinable_letters("שלום Hello ۱۲۳ مرحبًا"), "")


class Order(unittest.TestCase):
    def test_hebrew(self):
        self.assertEqual(shaping.shape("שלום"), "םולש")

    def test_thaana(self):
        self.assertEqual(shaping.shape("ދިވެހި"), "ހިވެދި")

    def test_numbers_keep_their_order(self):
        self.assertEqual(shaping.shape("שלום 123"), "123 םולש")
        self.assertEqual(shaping.shape("ד ۱۲۳"), "۱۲۳ ד")
        self.assertEqual(shaping.shape("ד ١٢٣"), "١٢٣ ד")

    def test_english_inside_hebrew(self):
        self.assertEqual(shaping.shape("אב Blender 5.2 גד"), "דג Blender 5.2 בא")

    def test_hebrew_inside_english(self):
        self.assertEqual(shaping.shape("Hello אבג!"), "Hello גבא!")

    def test_brackets_are_mirrored(self):
        self.assertEqual(shaping.shape("אב (גד)"), "(דג) בא")
        self.assertEqual(shaping.shape("אב «גד»"), "«דג» בא")
        self.assertEqual(shaping.shape("א\u2329ב\u232a", "LTR"), "\u3008ב\u3009א")

    def test_bracket_pair_rule(self):
        # Example from UAX #9, rule N0.
        self.assertEqual(shaping.shape("א(b)ג", "RTL"), "ג(b)א")
        self.assertEqual(shaping.shape("smith (fabrikam א) ב", "LTR"), "smith (fabrikam א) ב")

    def test_direction(self):
        self.assertEqual(shaping.shape("abc!", "RTL"), "!abc")
        self.assertEqual(shaping.shape("אב!", "LTR"), "בא!")

    def test_lines_are_independent(self):
        self.assertEqual(shaping.shape("אב\r\nab\n\nגד"), "בא\nab\n\nדג")

    def test_invisible_controls_are_dropped(self):
        self.assertEqual(shaping.shape("a\u200e\u202bb\u202c\u2067c\u2069\ufeff"), "abc")

    def test_tab_goes_back_to_the_paragraph_level(self):  # L1
        self.assertEqual(shaping.shape("B\ta", "RTL"), "a\tB")

    def test_without_loose_marks(self):
        # Dots inside a letter and marks the script needs have to stay.
        for text, expected in (("\u05e9\u05c1\u05b8", "\ufb2a"), ("\u0628\u0651\u064e", "\ufe8f"),
                               ("\u0780\u07a8", "\u0780\u07a8")):
            shaped = shaping.shape(text)
            self.assertTrue(shaping.loose_marks(shaped), ascii(text))
            self.assertEqual(shaping.without_loose_marks(shaped), expected)
        self.assertFalse(shaping.loose_marks(shaping.shape("\u05e9\u05c1")))

    def test_plain_english_is_untouched(self):
        self.assertEqual(shaping.shape("Hello (world) [1] < 2"), "Hello (world) [1] < 2")
        self.assertEqual(shaping.shape(""), "")

    def test_deep_nesting(self):
        for opener in "\u202b\u2067(":
            shaping.shape(opener * 500 + "אa")


if __name__ == "__main__":
    unittest.main()
