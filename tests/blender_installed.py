# SPDX-License-Identifier: GPL-3.0-or-later
"""Checks the installed extension, with the HarfBuzz that came in its zip.

blender --command extension install-file -r user_default --enable <zip>
blender -b --python-exit-code 1 -P tests/blender_installed.py
"""

import sys
from pathlib import Path

import bpy

addon = sys.modules.get("bl_ext.user_default.rtl_text_3d")
assert addon, "the extension is not enabled"
hb = addon.fontshaping.hb
assert hb, "HarfBuzz was not loaded"
assert Path(hb.__file__).is_relative_to(bpy.utils.user_resource("EXTENSIONS")), hb.__file__

bpy.ops.object.rtl_text_add()
curve = bpy.context.active_object.data
assert curve.rtl_text.font, "no default font on this system"
assert addon._is_generated(curve.font) and curve.body.startswith("\ue000"), ascii(curve.body)
assert bpy.context.active_object.dimensions.x > 1, "the text has no shape"
print("INSTALLED TEST OK", bpy.app.version_string, sys.platform, "HarfBuzz", hb.version_string())
