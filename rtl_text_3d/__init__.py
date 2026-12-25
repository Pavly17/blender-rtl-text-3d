# SPDX-License-Identifier: GPL-3.0-or-later
"""RTL Text 3D: Arabic, Hebrew, Persian, Urdu and other right-to-left text objects."""

import hashlib
import os
import sys
import tempfile

import bpy
from bpy.props import EnumProperty, PointerProperty, StringProperty
from bpy.types import Operator, Panel, PropertyGroup, TextCurve, VectorFont

from . import fontcheck, fontshaping, shaping

# Marks the fonts this add-on makes, and holds a hash of their contents.
_GENERATED = "rtl_text_generated"

# Older versions draw a vowel mark beside its letter, where it reads as another
# vowel. Text shaped with the rules of a font has the marks inside its letters.
_PLACES_MARKS = bpy.app.version >= (5, 2, 0)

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


def _is_generated(font):
    return font is not None and _GENERATED in font


# The panel asks for the font on every redraw, so recent files are kept.
_font_files = {}


def _font_data(font):
    """Contents of the font file, or None for Blender's built-in font."""
    if font is None or font.filepath == "<builtin>":
        return None
    try:
        if font.packed_file:
            path = None
            key = (font.name_full, font.filepath, font.packed_file.size)
        else:
            # Without "..", which leads elsewhere when the .blend file is in a
            # linked folder. Blender resolves its paths in the same way.
            path = os.path.normpath(bpy.path.abspath(font.filepath, library=font.library))
            key = (path, os.path.getmtime(path))
        if key not in _font_files:
            if len(_font_files) >= 8:
                _font_files.clear()
            if path is None:
                _font_files[key] = font.packed_file.data
            else:
                with open(path, "rb") as file:
                    _font_files[key] = file.read()
        return _font_files[key]
    except OSError:
        return None


def _load_generated(data, original):
    """Load a generated font and store it in the .blend file."""
    key = hashlib.sha256(data).hexdigest()
    for font in bpy.data.fonts:
        if font.get(_GENERATED) == key:
            return font
    handle, path = tempfile.mkstemp(suffix=".otf", prefix="rtl_text_")
    try:
        with os.fdopen(handle, "wb") as file:
            file.write(data)
        font = bpy.data.fonts.load(path, check_existing=False)
        font.pack()
    finally:
        os.remove(path)
    font.name = "RTL " + original.name
    font[_GENERATED] = key
    return font


def _set_font(curve, font):
    previous = curve.font
    if previous == font:
        return
    curve.font = font
    # Not `users`: Blender counts one more for every font it loads from a file.
    if _is_generated(previous) and not bpy.data.user_map(subset={previous})[previous]:
        bpy.data.fonts.remove(previous)


def _apply(settings, _context=None):
    curve = settings.id_data
    if curve.is_editmode:
        return
    if settings.font is None and curve.font.filepath != "<builtin>" and not _is_generated(curve.font):
        settings.font = curve.font  # Runs this function again.
        return

    text = _source_text(settings)
    keep_marks = settings.marks == "KEEP"
    data = _font_data(settings.font)
    if data and text:
        try:
            body, generated = fontshaping.shaper(data).shape(text, settings.direction, keep_marks)
            _set_font(curve, _load_generated(generated, settings.font))
            curve.body = body
            return
        except ValueError:
            pass  # Use the letter forms that Unicode has.
    if settings.font or _is_generated(curve.font):
        _set_font(curve, settings.font)
    body = shaping.shape(text, settings.direction, keep_marks)
    curve.body = body if _PLACES_MARKS else shaping.without_loose_marks(body)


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
            ("KEEP", "Keep", "Draw vowel marks"),
            ("REMOVE", "Remove", "Leave vowel marks out"),
        ),
        default="KEEP",
        update=_apply,
    )
    font: PointerProperty(
        name="Font",
        description="Font to show the text with",
        type=VectorFont,
        poll=lambda _self, font: not _is_generated(font),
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
    bl_description = "Add a text object for Arabic, Hebrew, Persian, Urdu and other right-to-left text"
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
            obj.data.rtl_text.font = font
        obj.data.rtl_text.source = self.text
        obj.data.align_x = "RIGHT" if shaping.is_rtl(_source_text(obj.data.rtl_text)) else "LEFT"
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
        context.active_object.data.rtl_text.source = "\\n".join(text.splitlines())
        return {"FINISHED"}


class OBJECT_OT_rtl_text_from_body(Operator):
    bl_idname = "object.rtl_text_from_body"
    bl_label = "Fix Current Text"
    bl_description = "Take the text already in this object and lay it out correctly"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        if not _is_text_object(context):
            return False
        curve = context.active_object.data
        # With a generated font the text holds private codes, not letters.
        return not curve.rtl_text.source and not _is_generated(curve.font)

    def execute(self, context):
        obj = context.active_object
        obj.data.rtl_text.source = obj.data.body.replace("\n", "\\n")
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

        settings = obj.data.rtl_text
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

        layout.template_ID(settings, "font", open="font.open")
        self._draw_warnings(layout, obj)

    @staticmethod
    def _draw_warnings(layout, obj):
        settings = obj.data.rtl_text
        if not settings.source:
            return
        text = _source_text(settings)
        shaped_by_font = _is_generated(obj.data.font)
        missing = None
        if settings.font and settings.font.filepath != "<builtin>" and not _font_data(settings.font):
            layout.label(text="Font file not found", icon="ERROR")
        elif settings.font:
            # The font's own rules start from the letters as typed.
            needed = shaping.visible_characters(text) if shaped_by_font else obj.data.body
            missing = fontcheck.missing(_font_data(settings.font), needed)
        if missing:
            layout.label(text="Font lacks %d of these letters" % len(missing), icon="ERROR")
        unjoinable = shaping.unjoinable_letters(missing or "" if shaped_by_font else text)
        if unjoinable:
            layout.label(text="Cannot be joined: " + " ".join(unjoinable), icon="ERROR")
        if not (shaped_by_font or _PLACES_MARKS or settings.marks == "REMOVE") and shaping.loose_marks(
                shaping.shape(text, settings.direction)):
            layout.label(text="Choose another font to show vowel marks", icon="ERROR")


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
    TextCurve.rtl_text = PointerProperty(type=RTLTextSettings)
    bpy.types.VIEW3D_MT_add.append(_draw_add_menu)


def unregister():
    _font_files.clear()
    bpy.types.VIEW3D_MT_add.remove(_draw_add_menu)
    del TextCurve.rtl_text
    for cls in reversed(_classes):
        bpy.utils.unregister_class(cls)
