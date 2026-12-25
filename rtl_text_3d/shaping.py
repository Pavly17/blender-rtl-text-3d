# SPDX-License-Identifier: GPL-3.0-or-later
"""Turn logical right-to-left text into the string a Blender text object needs.

Blender draws a text object one code point at a time, from left to right, with
no joining and no reordering. So letters are replaced by their Unicode
presentation forms (which are already joined) and put in visual order.
"""

import unicodedata

from . import bidi

ZWNJ = "\u200c"
ZWJ = "\u200d"
TATWEEL = "\u0640"
LAM = "\u0644"

ISOLATED, FINAL, INITIAL, MEDIAL = "isolated", "final", "initial", "medial"


def _build_forms():
    """Read the joined forms from the Unicode database that ships with Python."""
    forms = {}
    lam_alef = {}
    for code in (*range(0xFB50, 0xFC00), *range(0xFE80, 0xFEFD)):
        parts = unicodedata.decomposition(chr(code)).split()
        if not parts or parts[0].strip("<>") not in (ISOLATED, FINAL, INITIAL, MEDIAL):
            continue
        form = parts[0].strip("<>")
        letters = "".join(chr(int(p, 16)) for p in parts[1:])
        if len(letters) == 1:
            forms.setdefault(letters, {}).setdefault(form, chr(code))
        elif len(letters) == 2 and letters[0] == LAM and code >= 0xFEF5:
            lam_alef.setdefault(letters[1], {})[form] = chr(code)
    # Uyghur/Kurdish AE is drawn exactly like heh but never joins to the left.
    heh = forms["\u0647"]
    forms["\u06d5"] = {ISOLATED: heh[ISOLATED], FINAL: heh[FINAL]}
    return forms, lam_alef


def _build_hebrew_points():
    """Hebrew letters with a dot that has to sit at an exact place in the letter."""
    composed = {}
    for code in range(0xFB2A, 0xFB4F):
        parts = unicodedata.decomposition(chr(code)).split()
        if len(parts) == 2 and not parts[0].startswith("<"):
            composed["".join(chr(int(p, 16)) for p in parts)] = chr(code)
    return composed


FORMS, LAM_ALEF = _build_forms()
HEBREW_POINTS = _build_hebrew_points()

SHADDA = "\u0651"
# Marks that belong to the letter itself, such as hamza above (UTR #53).
_LETTER_MARKS = set("\u0654\u0655\u0658\u06dc\u06e3\u06e7\u06e8")

# Letters that never join, so they need no joined forms.
_NON_JOINING = {"\u0621", "\u0674"}
# Joining scripts for which Unicode has no presentation forms at all:
# Syriac, N'Ko, Mandaic, Syriac Supplement, Hanifi Rohingya, Adlam.
_FORMLESS_RANGES = ((0x0700, 0x074F), (0x07C0, 0x07FF), (0x0840, 0x085F), (0x0860, 0x086F),
                    (0x10D00, 0x10D3F), (0x1E900, 0x1E95F))
# Format characters that are drawn: number signs, end of ayah and the like.
_VISIBLE_FORMAT = set("\u0600\u0601\u0602\u0603\u0604\u0605\u06dd\u0890\u0891\u08e2")
_ARABIC_RANGES = ((0x0600, 0x06FF), (0x0750, 0x077F), (0x0870, 0x08FF))


def _in_ranges(char, ranges):
    return any(start <= ord(char) <= end for start, end in ranges)


def _is_mark(char):
    return unicodedata.category(char) in ("Mn", "Me")


# Vowel marks and other optional signs of Hebrew, Arabic and Syriac. Marks of
# other scripts, such as Thaana, are needed to read the text.
_OPTIONAL_MARK_RANGES = ((0x0591, 0x05C7), (0x0610, 0x06ED), (0x0730, 0x074A), (0x0897, 0x08FF))


def _is_optional_mark(char):
    return _is_mark(char) and char not in _LETTER_MARKS and _in_ranges(char, _OPTIONAL_MARK_RANGES)


def _is_unjoinable(char):
    if unicodedata.category(char) not in ("Lo", "Lu", "Ll") or char in FORMS or char in _NON_JOINING:
        return False
    return _in_ranges(char, _ARABIC_RANGES) or _in_ranges(char, _FORMLESS_RANGES)


def _joining_type(char):
    """D: both sides, R: only to the letter before, C: joiner, T: transparent, U: none."""
    if char in (ZWJ, TATWEEL):
        return "C"
    if char == ZWNJ or "\u2066" <= char <= "\u2069" or char in _VISIBLE_FORMAT:
        return "U"
    if char in FORMS:
        if INITIAL in FORMS[char]:
            return "D"
        return "R" if FINAL in FORMS[char] else "U"
    if _is_mark(char) or unicodedata.category(char) == "Cf":
        return "T"
    return "U"


def _normalize(text):
    text = unicodedata.normalize("NFC", text)
    # A letter without forms may still be a letter with forms plus a mark.
    return "".join(
        unicodedata.normalize("NFD", c)
        if _is_unjoinable(c) and unicodedata.normalize("NFD", c)[0] in FORMS else c
        for c in text
    )


def join_letters(text):
    """Replace each letter by its joined form. A merged alef becomes ''."""
    out = list(text)
    types = [_joining_type(c) for c in text]
    solid = [i for i, t in enumerate(types) if t != "T"]
    for n, i in enumerate(solid):
        char = text[i]
        if char not in FORMS or not out[i]:
            continue
        before = types[solid[n - 1]] if n else "U"
        after = types[solid[n + 1]] if n + 1 < len(solid) else "U"
        joins_before = types[i] in "DR" and before in "DC"
        joins_after = types[i] == "D" and after in "DRC"

        if char == LAM and joins_after and text[solid[n + 1]] in LAM_ALEF:
            out[i] = LAM_ALEF[text[solid[n + 1]]][FINAL if joins_before else ISOLATED]
            out[solid[n + 1]] = ""
            continue
        if joins_before:
            form = MEDIAL if joins_after else FINAL
        else:
            form = INITIAL if joins_after else ISOLATED
        out[i] = FORMS[char].get(form, char)
    return out


def _mark_order(mark):
    if mark in _LETTER_MARKS:
        return 0
    return 1 if mark == SHADDA else 2


def _attach_marks(letter, marks):
    """Blender stacks marks outwards in the order given, centred on the letter.

    Shadda has to come before its vowel: a fatha drawn below it reads as kasra.
    Hebrew dots cannot be centred (that would make shin and sin look alike),
    so those use letters that already contain the dot.
    """
    remaining = []
    # Dagesh first: shin with dagesh and dot is composed in that order.
    for mark in sorted(marks, key=lambda m: m != "\u05bc"):
        composed = HEBREW_POINTS.get(letter + mark)
        if composed:
            letter = composed
        else:
            remaining.append(mark)
    return letter + "".join(sorted(remaining, key=_mark_order))


def split_lines(text):
    return text.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def remove_marks(text):
    # Composed first, so that a letter such as alef with madda stays whole.
    return "".join(c for c in unicodedata.normalize("NFC", text) if not _is_optional_mark(c))


def loose_marks(shaped):
    """Marks in the result of `shape` that Blender has to place itself."""
    return "".join(c for c in shaped if _is_mark(c))


def without_loose_marks(shaped):
    """`shaped` without optional marks. Dots that are part of a letter stay."""
    return "".join(c for c in shaped if not _is_optional_mark(c))


def paragraph_level(text, direction):
    if direction == "AUTO":
        return bidi.base_level(text) or 0
    return 1 if direction == "RTL" else 0


def _is_invisible(char):
    return unicodedata.category(char) == "Cf" and char not in _VISIBLE_FORMAT


def presentation_cluster(text, joined, level):
    """One letter with its marks, given the matching part of `join_letters`."""
    letter = ""
    marks = []
    for char, glyph in zip(text, joined):
        if _is_invisible(char):
            continue
        if _is_mark(char):
            marks.append(glyph)
        else:
            letter += bidi.MIRROR.get(glyph, glyph) if level % 2 else glyph
    return _attach_marks(letter, marks)


def _shape_line(text, direction, keep_marks):
    text = _normalize(text if keep_marks else remove_marks(text))
    levels = bidi.resolve_levels(text, paragraph_level(text, direction))
    glyphs = join_letters(text)

    # A cluster is a letter with its marks. Marks stay after their letter in
    # the output (UAX #9 rule L3), which is where Blender expects them.
    clusters = []  # [letter, marks]
    cluster_levels = []
    for char, glyph, char_level in zip(text, glyphs, levels):
        if char_level is None or _is_invisible(char):
            continue  # Invisible controls would be drawn as boxes.
        if _is_mark(char) and clusters:
            clusters[-1][1].append(glyph)
            continue
        if not glyph:
            continue  # Alef already drawn as part of lam-alef.
        if char_level % 2:
            glyph = bidi.MIRROR.get(glyph, glyph)
        clusters.append((glyph, []))
        cluster_levels.append(char_level)

    return "".join(_attach_marks(*clusters[i]) for i in bidi.visual_order(cluster_levels))


def shape(text, direction="AUTO", keep_marks=True):
    """Shape `text`, line by line. `direction` is AUTO, RTL or LTR."""
    return "\n".join(_shape_line(line, direction, keep_marks) for line in split_lines(text))


def visible_characters(text):
    return "".join(c for c in text if not _is_invisible(c))


def is_rtl(text):
    return any((bidi.base_level(line) or 0) for line in text.splitlines())


def unjoinable_letters(text):
    """Letters of `text` that Blender cannot be made to join, in order of use."""
    return "".join(dict.fromkeys(c for c in _normalize(text) if _is_unjoinable(c)))
