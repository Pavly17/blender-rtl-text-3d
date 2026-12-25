# RTL Text 3D: Arabic, Hebrew, Persian and Urdu text for Blender

**Blender add-on for right-to-left 3D text.** Blender shows Arabic letters
disconnected and backwards, and Hebrew backwards. This add-on joins the letters
and puts them in the right order, and the result is still a normal Blender text
object.

[Changelog](CHANGELOG.md)

## Languages

Tested with Adlam, Arabic, Dhivehi, Hebrew, Kashmiri, Kurdish (Sorani), Malay (Jawi),
N'Ko, Pashto, Persian, Punjabi (Shahmukhi), Sindhi, Syriac, Urdu, Uyghur and Yiddish.

Letters are joined with [HarfBuzz](https://harfbuzz.github.io/), using the rules
inside your font. Other right-to-left scripts work the same way if the font
supports them, but have not been tested.

## Install

Requires Blender 5.2 or newer on 64-bit Windows.

1. In Blender, open `Edit > Preferences > Add-ons`, then choose
   **Install from Disk** in the menu at the top right.
2. Select `rtl_text_3d-0.2.0.zip`.

## Use

1. In the 3D view press `N` and open the **RTL Text** tab.
2. Click **Add RTL Text**.
3. Type your text, or copy it from any program and click the paste button. Type
   `\n` for a new line.

To repair a text object you already have, select it and click **Fix Current
Text**. Always edit the text in the panel, not in Edit Mode.

## Good to know

- Choose the font in the **RTL Text** panel. The panel warns you when the font
  lacks letters you typed.
- The text field in the panel shows letters disconnected, because Blender's own
  interface does. The text in the scene is correct.
- The add-on stores the letters you use in a small font inside your `.blend`
  file, so the text also shows on computers without the add-on or the font.
  Check that your font's license allows this before you share the file.
- Do not wrap text with text boxes, which reverses the order of the lines. Use
  `\n`.

## License

Copyright (C) 2026 Pavly17. [GPL-3.0-or-later](LICENSE).

Bundles [uharfbuzz](https://github.com/harfbuzz/uharfbuzz), Apache License 2.0.
