# SPDX-License-Identifier: GPL-3.0-or-later
"""RTL Text 3D: Arabic, Persian, Urdu, Hebrew and other right-to-left text objects."""

import os
import sys

import bpy
from bpy.props import EnumProperty, PointerProperty, StringProperty
from bpy.types import Object, Operator, Panel, PropertyGroup

from . import fontcheck, shaping

# Fonts that contain the joined letter forms, best first.
_FONT_FILES = {
    "win32": ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/tahoma.ttf"),
    "darwin": ("/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial Unicode.ttf"),
    "linux": ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf",
              "/usr/share/fonts/TTF/DejaVuSans.ttf"),
}


def _source_text(settings):
    # A text field holds a single line, so "\n" is typed for a new one.
    return settings.source.replace("\\n", "\n")


def _apply(settings, _context=None):
    obj = settings.id_data
    if obj.type != "FONT" or obj.mode == "EDIT":
        return
    obj.data.body = shaping.shape(_source_text(settings), settings.direction, settings.marks == "KEEP")


class RTLTextSettings(PropertyGroup):
    source: StringProperty(
        name="Text",
        description="Text as you normally write it. Type \\n to start a new line",
        update=_apply,
    )
    direction: EnumProperty(
        name="Direction",
        items=(
            ("AUTO", "Auto", "Use the first letter of each line"),
            ("RTL", "Right to Left", "Lay out every line from right to left"),
            ("LTR", "Left to Right", "Lay out every line from left to right"),
        ),
        default="AUTO",
        update=_apply,
    )
    marks: EnumProperty(
        name="Vowel Marks",
        description="Arabic tashkeel and Hebrew niqqud",
        items=(
            ("KEEP", "Keep", "Draw vowel marks. Their position is approximate"),
            ("REMOVE", "Remove", "Leave vowel marks out"),
        ),
        default="KEEP",
        update=_apply,
    )


def _load_default_font():
    platform = "linux" if sys.platform.startswith("linux") else sys.platform
    for path in _FONT_FILES.get(platform, ()):
        if os.path.exists(path):
            return bpy.data.fonts.load(path, check_existing=True)
    return None


def _is_text_object(context):
    obj = context.active_object
    return obj is not None and obj.type == "FONT" and obj.mode == "OBJECT" and obj.is_editable


class OBJECT_OT_rtl_text_add(Operator):
    bl_idname = "object.rtl_text_add"
    bl_label = "RTL Text"
    bl_description = "Add a text object for Arabic, Persian, Urdu, Hebrew and other right-to-left text"
    bl_options = {"REGISTER", "UNDO"}

    text: StringProperty(name="Text", default="مرحبا بالعالم")

    @classmethod
    def poll(cls, context):
        return context.mode == "OBJECT"

    def execute(self, context):
        bpy.ops.object.text_add(location=context.scene.cursor.location)
        obj = context.active_object
        font = _load_default_font()
        if font:
            obj.data.font = font
        obj.rtl_text.source = self.text
        obj.data.align_x = "RIGHT" if shaping.is_rtl(_source_text(obj.rtl_text)) else "LEFT"
        return {"FINISHED"}


class OBJECT_OT_rtl_text_paste(Operator):
    bl_idname = "object.rtl_text_paste"
    bl_label = "Paste"
    bl_description = "Replace the text with the clipboard"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return _is_text_object(context)

    def execute(self, context):
        text = context.window_manager.clipboard.strip()
        if not text:
            self.report({"WARNING"}, "The clipboard has no text")
            return {"CANCELLED"}
        context.active_object.rtl_text.source = "\\n".join(text.splitlines())
        return {"FINISHED"}


class OBJECT_OT_rtl_text_from_body(Operator):
    bl_idname = "object.rtl_text_from_body"
    bl_label = "Fix Current Text"
    bl_description = "Take the text already in this object and lay it out correctly"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return _is_text_object(context) and not context.active_object.rtl_text.source

    def execute(self, context):
        obj = context.active_object
        obj.rtl_text.source = obj.data.body.replace("\n", "\\n")
        return {"FINISHED"}


class VIEW3D_PT_rtl_text(Panel):
    bl_label = "RTL Text"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "RTL Text"

    def draw(self, context):
        layout = self.layout
        obj = context.active_object
        if obj is None or obj.type != "FONT":
            layout.operator(OBJECT_OT_rtl_text_add.bl_idname, text="Add RTL Text", icon="ADD")
            return
        if obj.mode == "EDIT":
            layout.label(text="Leave Edit Mode to change the text", icon="INFO")
            return

        settings = obj.rtl_text
        row = layout.row(align=True)
        row.prop(settings, "source", text="")
        row.operator(OBJECT_OT_rtl_text_paste.bl_idname, text="", icon="PASTEDOWN")
        if not settings.source:
            layout.operator(OBJECT_OT_rtl_text_from_body.bl_idname, icon="FILE_REFRESH")

        column = layout.column()
        column.use_property_split = True
        column.use_property_decorate = False
        column.prop(settings, "direction")
        column.prop(settings, "marks")
        column.prop(obj.data, "align_x", text="Alignment")

        layout.template_ID(obj.data, "font", open="font.open", unlink="font.unlink")
        self._draw_warnings(layout, obj)

    @staticmethod
    def _draw_warnings(layout, obj):
        settings = obj.rtl_text
        if not settings.source:
            return
        unjoinable = shaping.unjoinable_letters(_source_text(settings))
        if unjoinable:
            layout.label(text="Cannot be joined: " + " ".join(unjoinable), icon="ERROR")
        font = obj.data.font
        if font and font.filepath != "<builtin>" and not font.packed_file:
            missing = fontcheck.missing(bpy.path.abspath(font.filepath, library=font.library), obj.data.body)
            if missing:
                layout.label(text="Font lacks %d of these letters" % len(missing), icon="ERROR")


def _draw_add_menu(self, _context):
    self.layout.operator(OBJECT_OT_rtl_text_add.bl_idname, icon="FONT_DATA")


_classes = (
    RTLTextSettings,
    OBJECT_OT_rtl_text_add,
    OBJECT_OT_rtl_text_paste,
    OBJECT_OT_rtl_text_from_body,
    VIEW3D_PT_rtl_text,
)


def register():
    for cls in _classes:
        bpy.utils.register_class(cls)
    Object.rtl_text = PointerProperty(type=RTLTextSettings)
    bpy.types.VIEW3D_MT_add.append(_draw_add_menu)


def unregister():
    bpy.types.VIEW3D_MT_add.remove(_draw_add_menu)
    del Object.rtl_text
    for cls in reversed(_classes):
        bpy.utils.unregister_class(cls)
