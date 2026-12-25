# SPDX-License-Identifier: GPL-3.0-or-later
"""Checks the add-on inside Blender. The readme gives the command."""

import sys
import traceback
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).parent.parent))
import rtl_text_3d as addon  # noqa: E402


def check():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon.register()

    assert bpy.ops.object.rtl_text_add() == {"FINISHED"}
    obj = bpy.context.active_object
    assert obj.data.align_x == "RIGHT"
    assert obj.data.body == addon.shaping.shape("مرحبا بالعالم")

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

    bpy.ops.object.text_add()
    obj = bpy.context.active_object
    obj.data.body = "שלום"
    assert bpy.ops.object.rtl_text_from_body() == {"FINISHED"}
    assert obj.data.body == "םולש"

    addon.unregister()
    addon.register()
    addon.unregister()


try:
    check()
except Exception:
    traceback.print_exc()
    sys.exit(1)
print("BLENDER SMOKE TEST OK")
