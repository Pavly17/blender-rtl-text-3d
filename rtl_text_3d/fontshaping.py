# SPDX-License-Identifier: GPL-3.0-or-later
"""Shape text with HarfBuzz, using the rules inside the font.

HarfBuzz returns positioned glyphs, which a Blender text object cannot hold. So
every group of glyphs that belongs together (a letter with its marks, or a
ligature) becomes one glyph of a small new font, under a private code point.
"""

import struct
from functools import lru_cache

from . import bidi, fontbuild, shaping

try:
    import uharfbuzz as hb
except ImportError:
    hb = None
else:
    if not hasattr(hb, "Face"):  # Left over from an incomplete removal.
        hb = None

_PRIVATE_USE = range(0xE000, 0xF900)
# HarfBuzz works in whole numbers, so ask for fractions of a unit.
_PRECISION = 64


class _PathPen:
    """Collects one outline, moved by (dx, dy), as cubic curves."""

    def __init__(self, path, dx, dy):
        self.path, self.dx, self.dy = path, dx, dy
        self.last = (0, 0)

    def _point(self, point):
        return (point[0] / _PRECISION + self.dx, point[1] / _PRECISION + self.dy)

    def moveTo(self, point):
        self.last = self._point(point)
        self.path.append(("M", *self.last))

    def lineTo(self, point):
        self.last = self._point(point)
        self.path.append(("L", *self.last))

    def curveTo(self, *points):
        a, b, end = map(self._point, points)
        self.path.append(("C", *a, *b, *end))
        self.last = end

    def qCurveTo(self, *points):
        control, end = map(self._point, points)
        start = self.last
        a = [s + (c - s) * 2 / 3 for s, c in zip(start, control)]
        b = [e + (c - e) * 2 / 3 for e, c in zip(end, control)]
        self.path.append(("C", *a, *b, *end))
        self.last = end

    def closePath(self):
        pass

    endPath = closePath


@lru_cache(maxsize=4096)
def _script(char):
    """ISO 15924 script of a character, or None if any script may use it."""
    buffer = hb.Buffer()
    buffer.add_str(char)
    buffer.guess_segment_properties()
    return buffer.script if buffer.script not in (None, "Zyyy", "Zinh", "Zzzz") else None


def _runs(text, levels):
    """Split into (start, end, level, script). Shared characters join their neighbours."""
    scripts = [_script(c) for c in text]
    known = None
    for i, script in enumerate(scripts):
        known = scripts[i] = script or known
    known = None
    for i in range(len(scripts) - 1, -1, -1):
        known = scripts[i] = scripts[i] or known
    runs = []
    for i, key in enumerate(zip(levels, scripts)):
        if runs and runs[-1][2:] == key:
            runs[-1] = (runs[-1][0], i + 1, *key)
        else:
            runs.append((i, i + 1, *key))
    return runs


def _fill_removed(levels, paragraph_level):
    """Invisible controls follow the character before them, so they do not split runs."""
    filled = []
    for level in levels:
        filled.append(level if level is not None else filled[-1] if filled else paragraph_level)
    return filled


class Shaper:
    """Shapes text for one font file. Raises ValueError if the font cannot be used."""

    def __init__(self, data):
        if hb is None:
            raise ValueError("HarfBuzz is not available")
        face = hb.Face(data)
        if not face.glyph_count or not face.unicodes:
            raise ValueError("Not a usable TrueType or OpenType font")
        self._font = hb.Font(face)
        self._font.scale = (fontbuild.UNITS_PER_EM * _PRECISION,) * 2
        scale = fontbuild.UNITS_PER_EM / face.upem
        # Blender sizes a font by these values, so the new font keeps them.
        self._bbox = [v * scale for v in struct.unpack_from(">4h", bytes(face.reference_table("head").data), 36)]
        self._ascender, self._descender = (
            v * scale for v in struct.unpack_from(">2h", bytes(face.reference_table("hhea").data), 4))
        self._name = face.get_name(hb.OTNameIdPredefined.FONT_FAMILY) or "Font"

    def _shape_run(self, text, start, end, level, script):
        """Glyph groups of a run, from left to right, as (cluster, advance, glyphs)."""
        buffer = hb.Buffer()
        # The whole line is passed, so that letters join across run borders.
        buffer.add_str(text, start, end - start)
        buffer.direction = "rtl" if level % 2 else "ltr"
        if script:
            buffer.script = script
        buffer.language = "und"
        hb.shape(self._font, buffer)

        groups = []
        for info, position in zip(buffer.glyph_infos, buffer.glyph_positions):
            if not groups or groups[-1][0] != info.cluster:
                groups.append([info.cluster, 0, []])
            group = groups[-1]
            group[2].append((info.codepoint, group[1] + position.x_offset, position.y_offset))
            group[1] += position.x_advance
        return groups

    def _outline(self, glyphs):
        path = []
        for glyph, x, y in glyphs:
            self._font.draw_glyph_with_pen(glyph, _PathPen(path, x / _PRECISION, y / _PRECISION))
        return path

    def _shape_line(self, text, direction, keep_marks, codes):
        if not keep_marks:
            text = shaping.remove_marks(text)
        level = shaping.paragraph_level(text, direction)
        levels = _fill_removed(bidi.resolve_levels(text, level), level)
        runs = _runs(text, levels)
        fallback = None

        out = []
        for i in bidi.visual_order([run[2] for run in runs]):
            run = runs[i]
            groups = self._shape_run(text, *run)
            starts = sorted({group[0] for group in groups}) + [run[1]]
            for cluster, advance, glyphs in groups:
                source = text[cluster:starts[starts.index(cluster) + 1]]
                if any(glyph == 0 for glyph, _, _ in glyphs):
                    # Not in this font. Blender draws it with one of its own.
                    fallback = fallback or shaping.join_letters(text)
                    out.append(shaping.presentation_cluster(
                        source, fallback[cluster:cluster + len(source)], run[2]))
                    continue
                key = (advance, tuple(glyphs))
                if key not in codes:
                    path = self._outline(glyphs)
                    if not path and not advance:
                        codes[key] = ("", path)
                    elif source == " ":
                        codes[key] = (" ", path)
                    else:
                        used = sum(len(char) == 1 and char != " " for char, _ in codes.values())
                        if used >= len(_PRIVATE_USE):
                            raise ValueError("Too many different letters")
                        codes[key] = (chr(_PRIVATE_USE[used]), path)
                out.append(codes[key][0])
        return "".join(out)

    def shape(self, text, direction="AUTO", keep_marks=True):
        """Return (string for the text object, bytes of the font to show it with)."""
        codes = {}
        body = "\n".join(self._shape_line(line, direction, keep_marks, codes)
                         for line in shaping.split_lines(text))
        glyphs = [(None, 500, [])]
        seen = set()
        for (advance, _), (char, path) in codes.items():
            if char and char not in seen:
                seen.add(char)
                glyphs.append((ord(char), advance / _PRECISION, path))
        return body, fontbuild.build(self._name, glyphs, self._bbox, self._ascender, self._descender)


@lru_cache(maxsize=8)
def shaper(data):
    """The Shaper for a font file, kept for the next edit."""
    return Shaper(data)
