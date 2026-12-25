# SPDX-License-Identifier: GPL-3.0-or-later
"""Write a small OpenType (CFF) font from outlines. Units per em is always 1000."""

import struct

UNITS_PER_EM = 1000


def _index(items):
    if not items:
        return b"\0\0"
    offsets = [1]
    for item in items:
        offsets.append(offsets[-1] + len(item))
    return struct.pack(">HB", len(items), 4) + struct.pack(">%dI" % len(offsets), *offsets) + b"".join(items)


def _dict_int(value):
    # Fixed width, so that offsets do not change the size of the dictionary.
    return b"\x1d" + struct.pack(">i", value)


def _fixed(value):
    return b"\xff" + struct.pack(">i", value)


def _charstring(advance, path):
    """`path` holds ("M", x, y), ("L", x, y) and ("C", x1, y1, x2, y2, x, y)."""
    operators = {"M": b"\x15", "L": b"\x05", "C": b"\x08"}
    out = [_fixed(round(advance * 65536))]
    x = y = 0
    for command, *points in path:
        for px, py in zip(points[::2], points[1::2]):
            px, py = round(px * 65536), round(py * 65536)
            out.append(_fixed(px - x) + _fixed(py - y))
            x, y = px, py
        out.append(operators[command])
    out.append(b"\x0e")
    return b"".join(out)


def _cff(name, bbox, glyphs):
    names = [b"g%d" % i for i in range(1, len(glyphs))]
    charset = b"\x02" + struct.pack(">HH", 391, len(names) - 1) if names else b"\x00"
    charstrings = _index([_charstring(advance, path) for _, advance, path in glyphs])
    header = b"\x01\x00\x04\x04"

    def top_dict(charset_at, charstrings_at, private_at):
        data = b"".join(_dict_int(v) for v in bbox) + b"\x05"
        data += _dict_int(charset_at) + b"\x0f" + _dict_int(charstrings_at) + b"\x11"
        return data + _dict_int(0) + _dict_int(private_at) + b"\x12"

    def before(dictionary):
        return header + _index([name]) + _index([dictionary]) + _index(names) + _index([])

    charset_at = len(before(top_dict(0, 0, 0)))
    charstrings_at = charset_at + len(charset)
    private_at = charstrings_at + len(charstrings)
    return before(top_dict(charset_at, charstrings_at, private_at)) + charset + charstrings


def _cmap(glyphs):
    codes = sorted((code, i) for i, (code, _, _) in enumerate(glyphs) if code is not None)
    groups = b"".join(struct.pack(">III", code, code, i) for code, i in codes)
    return struct.pack(">HHHHI", 0, 1, 3, 10, 12) \
        + struct.pack(">HHIII", 12, 0, 16 + len(groups), 0, len(codes)) + groups


def _name(family):
    records = []
    storage = b""
    for name_id, value in ((1, family), (2, "Regular"), (4, family), (6, "RTLText")):
        data = value.encode("utf-16-be")
        records.append(struct.pack(">HHHHHH", 3, 1, 0x409, name_id, len(data), len(storage)))
        storage += data
    return struct.pack(">HHH", 0, len(records), 6 + 12 * len(records)) + b"".join(records) + storage


def _checksum(data):
    data += b"\0" * (-len(data) % 4)
    return sum(struct.unpack(">%dI" % (len(data) // 4), data)) & 0xFFFFFFFF


def build(family, glyphs, bbox, ascender, descender):
    """Return the font as bytes.

    `glyphs` is a list of (code point or None, advance, path); the first one is
    the glyph for missing characters. `bbox` is (x min, y min, x max, y max).
    """
    bbox = tuple(round(v) for v in bbox)
    ascender, descender = round(ascender), round(descender)
    advances = [max(0, round(advance)) for _, advance, _ in glyphs]
    codes = [code for code, _, _ in glyphs if code is not None] or [0]
    first, last = min(min(codes), 0xFFFF), min(max(codes), 0xFFFF)

    tables = {
        b"CFF ": _cff(b"RTLText", bbox, glyphs),
        b"OS/2": struct.pack(
            ">HhHHH10hh10B4I4sHHHhhhHH2IhhHHH", 3, sum(advances) // len(advances), 400, 5, 0,
            650, 600, 0, 75, 650, 600, 0, 350, 50, 300, 0, *([0] * 10), 0, 0, 0, 0, b"NONE",
            0x40, first, last, ascender, descender, 0, max(0, ascender), max(0, -descender),
            0, 0, 500, 700, 0, 32, 1),
        b"cmap": _cmap(glyphs),
        b"head": struct.pack(
            ">IIIIHHQQhhhhHHhhh", 0x00010000, 0x00010000, 0, 0x5F0F3CF5, 3, UNITS_PER_EM, 0, 0,
            *bbox, 0, 8, 2, 0, 0),
        b"hhea": struct.pack(
            ">IhhhHhhhhhhhhhhhH", 0x00010000, ascender, descender, 0, max(advances), 0, 0, bbox[2],
            1, 0, 0, 0, 0, 0, 0, 0, len(glyphs)),
        b"hmtx": b"".join(struct.pack(">Hh", advance, 0) for advance in advances),
        b"maxp": struct.pack(">IH", 0x00005000, len(glyphs)),
        b"name": _name(family),
        b"post": struct.pack(">IIhhIIIII", 0x00030000, 0, -75, 50, 0, 0, 0, 0, 0),
    }

    power = len(tables).bit_length() - 1
    header = struct.pack(">4sHHHH", b"OTTO", len(tables), 16 << power, power, (len(tables) - (1 << power)) * 16)
    offset = len(header) + 16 * len(tables)
    directory = body = b""
    head_at = 0
    for tag, data in sorted(tables.items()):
        if tag == b"head":
            head_at = offset + len(body)
        directory += struct.pack(">4sIII", tag, _checksum(data), offset + len(body), len(data))
        body += data + b"\0" * (-len(data) % 4)
    font = bytearray(header + directory + body)
    struct.pack_into(">I", font, head_at + 8, (0xB1B0AFBA - _checksum(bytes(font))) & 0xFFFFFFFF)
    return bytes(font)
