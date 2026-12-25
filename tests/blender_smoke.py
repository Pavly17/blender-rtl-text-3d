# SPDX-License-Identifier: GPL-3.0-or-later
"""Checks the add-on inside Blender. The readme gives the command."""

import sys
import tempfile
import traceback
from pathlib import Path

import bpy

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
import support  # noqa: E402

HAS_HARFBUZZ = support.load_harfbuzz()
import rtl_text_3d as addon  # noqa: E402


def generated_fonts():
    return [font for font in bpy.data.fonts if addon._is_generated(font)]


def check_presentation_forms():
    """Without a font file, the letter forms of Unicode are used."""
    bpy.ops.object.text_add()
    obj = bpy.context.active_object
    obj.data.body = "שלום"
    assert bpy.ops.object.rtl_text_from_body() == {"FINISHED"}
    assert obj.data.body == "םולש"

    settings = obj.rtl_text
    settings.source = "אב\\nגד"
    assert obj.data.body == "בא\nדג", "lines"
    settings.source = "אָ"
    settings.marks = "REMOVE"
    assert obj.data.body == "א", "marks"
    settings.source = "ab!"
    settings.direction = "RTL"
    assert obj.data.body == "!ab", "direction"

    bpy.ops.object.mode_set(mode="EDIT")
    settings.source = "changed"
    bpy.ops.object.mode_set(mode="OBJECT")
    assert obj.data.body == "!ab", "text must not change in Edit Mode"


def check_font_shaping():
    assert bpy.ops.object.rtl_text_add() == {"FINISHED"}
    obj = bpy.context.active_object
    settings = obj.rtl_text
    assert obj.data.align_x == "RIGHT"
    if not (HAS_HARFBUZZ and settings.font):
        print("SKIPPED font shaping: no HarfBuzz or no default font")
        return
    original = settings.font
    assert addon._is_generated(obj.data.font) and obj.data.font.packed_file
    assert obj.data.body.startswith("\ue000")

    for text in ("كوردستان", "پښتو", "سلام"):
        settings.source = text
    assert len(generated_fonts()) == 1, "replaced fonts must be removed"

    # The same text shares one font, and removing one object keeps it.
    bpy.ops.object.rtl_text_add(text="سلام")
    assert len(generated_fonts()) == 1
    bpy.data.objects.remove(bpy.context.active_object)
    settings.source = settings.source
    assert obj.data.font.packed_file

    # A font set on the text object itself is adopted.
    bpy.ops.object.text_add()
    adopted = bpy.context.active_object
    adopted.data.font = original
    adopted.data.body = "שלום"
    bpy.ops.object.rtl_text_from_body()
    assert adopted.rtl_text.font == original and addon._is_generated(adopted.data.font)

    # Clearing the font goes back to Blender's own.
    adopted.rtl_text.font = None
    assert not addon._is_generated(adopted.data.font), adopted.data.font

    # A saved file must not need the font, the temporary file or the add-on.
    body = obj.data.body
    size = tuple(obj.dimensions)
    with tempfile.TemporaryDirectory() as folder:
        path = folder + "/test.blend"
        name = obj.name
        bpy.ops.wm.save_as_mainfile(filepath=path)
        bpy.ops.wm.open_mainfile(filepath=path)
        obj = bpy.data.objects[name]
        assert obj.data.body == body and obj.data.font.packed_file
        assert all(abs(a - b) < 1e-4 for a, b in zip(obj.dimensions, size)), "size after reload"
        obj.rtl_text.source = "دنیا"
        assert addon._is_generated(obj.data.font)


def check():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon.register()
    check_presentation_forms()
    check_font_shaping()
    addon.unregister()
    addon.register()
    addon.unregister()


try:
    check()
except Exception:
    traceback.print_exc()
    sys.exit(1)
print("BLENDER SMOKE TEST OK")
