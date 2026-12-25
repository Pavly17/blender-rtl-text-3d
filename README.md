# RTL Text 3D

**Blender add-on for right-to-left 3D text.** It joins the letters of Arabic,
Persian and Urdu, puts them and Hebrew in the right order, and supports text
mixed with English and numbers. The result is still a normal Blender text object.

[Changelog](CHANGELOG.md)

## Install

Requires Blender 5.2 or newer.

1. In Blender, open `Edit > Preferences > Add-ons`, then choose
   **Install from Disk** in the menu at the top right.
2. Select `rtl_text_3d-0.1.0.zip`.

## Use

1. In the 3D view press `N` and open the **RTL Text** tab.
2. Click **Add RTL Text**.
3. Type your text, or copy it from any program and click the paste button. Type
   `\n` for a new line.

To repair a text object you already have, select it and click **Fix Current
Text**. Always edit the text in the panel, not in Edit Mode.

## Good to know

- The font must contain Arabic presentation forms. Arial, Segoe UI and Tahoma do.
  The panel warns you when letters are missing.
- The text field in the panel shows letters disconnected, because Blender's own
  interface does. The text in the scene is correct.
- Do not wrap text with text boxes, which reverses the order of the lines. Use
  `\n`.

## License

Copyright (C) 2026 Pavly17. [GPL-3.0-or-later](LICENSE).
