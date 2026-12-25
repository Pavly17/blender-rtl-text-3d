# SPDX-License-Identifier: GPL-3.0-or-later
"""Find out which characters a TrueType/OpenType font file contains."""

import os
import struct

_cache = {}


def _read_cmap(data):
    offset = 0
    if data[:4] == b"ttcf":
        offset = struct.unpack_from(">I", data, 12)[0]
    table_count = struct.unpack_from(">H", data, offset + 4)[0]
    cmap = None
    for i in range(table_count):
        tag, _, start, _ = struct.unpack_from(">4sIII", data, offset + 12 + i * 16)
        if tag == b"cmap":
            cmap = start
    if cmap is None:
        return None

    codes = set()
    found = False
    for i in range(struct.unpack_from(">H", data, cmap + 2)[0]):
        platform, encoding, start = struct.unpack_from(">HHI", data, cmap + 4 + i * 8)
        if platform != 0 and (platform, encoding) not in ((3, 1), (3, 10)):
            continue
        table = cmap + start
        table_format = struct.unpack_from(">H", data, table)[0]
        if table_format == 4:
            found = True
            count = struct.unpack_from(">H", data, table + 6)[0] // 2
            ends = table + 14
            starts = ends + count * 2 + 2
            deltas = starts + count * 2
            offsets = deltas + count * 2
            for s in range(count):
                last = struct.unpack_from(">H", data, ends + s * 2)[0]
                first = struct.unpack_from(">H", data, starts + s * 2)[0]
                delta = struct.unpack_from(">H", data, deltas + s * 2)[0]
                range_offset = struct.unpack_from(">H", data, offsets + s * 2)[0]
                for code in range(first, last + 1):
                    if code == 0xFFFF:
                        continue
                    glyph = code
                    if range_offset:
                        at = offsets + s * 2 + range_offset + (code - first) * 2
                        if at + 2 > len(data):
                            continue
                        glyph = struct.unpack_from(">H", data, at)[0]
                        if not glyph:
                            continue
                    if (glyph + delta) & 0xFFFF:
                        codes.add(code)
        elif table_format == 12:
            found = True
            for g in range(struct.unpack_from(">I", data, table + 12)[0]):
                first, last, glyph = struct.unpack_from(">III", data, table + 16 + g * 12)
                codes.update(range(first if glyph else first + 1, last + 1))
    return frozenset(codes) if found else None


def characters(path):
    """Set of code points in the font at `path`, or None if it cannot be read."""
    try:
        key = (path, os.path.getmtime(path))
        if key not in _cache:
            with open(path, "rb") as file:
                _cache[key] = _read_cmap(file.read())
        return _cache[key]
    except (OSError, struct.error):
        return None


def missing(path, text):
    """Characters of `text` that the font lacks, or None if the font is unreadable."""
    available = characters(path)
    if available is None:
        return None
    return "".join(dict.fromkeys(c for c in text if not c.isspace() and ord(c) not in available))
