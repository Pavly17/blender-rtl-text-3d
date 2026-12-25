# SPDX-License-Identifier: GPL-3.0-or-later
"""Checks the add-on inside Blender. The readme gives the command."""

import os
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

    settings = obj.data.rtl_text
    settings.source = "אב\\nגד"
    assert obj.data.body == "בא\nדג", "lines"
    settings.source = "אָ"
    settings.marks = "REMOVE"
    assert obj.data.body == "א", "marks"
    settings.marks = "KEEP"
    settings.source = "\u05e9\u05c1\u05b8"  # Shin with its dot, and a vowel.
    placed = "\u05b8" if bpy.app.version >= (5, 2, 0) else ""
    assert obj.data.body == "\ufb2a" + placed, "marks that Blender cannot place"
    settings.marks = "REMOVE"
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
    settings = obj.data.rtl_text
    assert obj.data.align_x == "RIGHT"
    if not (HAS_HARFBUZZ and settings.font):
        assert "CI" not in os.environ, "font shaping was not tested"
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

    # Objects that share their text must show the same text in the panel.
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.ops.object.duplicate(linked=True)
    twin = bpy.context.active_object
    assert twin != obj and twin.data == obj.data
    twin.data.rtl_text.source = "دنیا"
    assert obj.data.rtl_text.source == "دنیا"
    bpy.data.objects.remove(twin)

    # A font set on the text object itself is adopted.
    bpy.ops.object.text_add()
    adopted = bpy.context.active_object
    adopted.data.font = original
    adopted.data.body = "שלום"
    bpy.ops.object.rtl_text_from_body()
    assert adopted.data.rtl_text.font == original and addon._is_generated(adopted.data.font)

    # Private codes must not be taken for text.
    copy = adopted.data.copy()
    copy.property_unset("rtl_text")
    adopted.data, kept = copy, adopted.data
    assert not copy.rtl_text.source and not bpy.ops.object.rtl_text_from_body.poll()
    adopted.data = kept

    # Clearing the font goes back to Blender's own.
    adopted.data.rtl_text.font = None
    assert not addon._is_generated(adopted.data.font), adopted.data.font

    # A saved file must not need the font, the temporary file or the add-on.
    body = obj.data.body
    size = tuple(obj.dimensions)
    with tempfile.TemporaryDirectory() as folder:
        path = folder + "/test.blend"
        if sys.platform != "win32":  # The font must also be found from a linked folder.
            os.makedirs(folder + "/a/b/c")
            os.symlink(folder + "/a/b/c", folder + "/link")
            path = folder + "/link/test.blend"
        name = obj.name
        bpy.ops.wm.save_as_mainfile(filepath=path)
        bpy.ops.wm.open_mainfile(filepath=path)
        obj = bpy.data.objects[name]
        assert obj.data.body == body and obj.data.font.packed_file
        assert all(abs(a - b) < 1e-4 for a, b in zip(obj.dimensions, size)), "size after reload"
        obj.data.rtl_text.source = "دنیا"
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
print("BLENDER SMOKE TEST OK", bpy.app.version_string)
