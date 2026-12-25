# RTL Text 3D: Arabic, Hebrew, Persian and Urdu text for Blender

**Blender add-on for right-to-left 3D text.** Blender shows Arabic letters
disconnected and backwards, and Hebrew backwards. This add-on joins the letters
and puts them in the right order, and the result is still a normal Blender text
object.

[![Latest release](https://img.shields.io/github/v/release/Pavly17/blender-rtl-text-3d?label=Release&color=0b6b4f)](https://github.com/Pavly17/blender-rtl-text-3d/releases/latest)
[![Blender 4.2 or newer](https://img.shields.io/badge/Blender-4.2%2B-e87d0d?logo=blender&logoColor=white)](https://www.blender.org/download/)
[![Linux, macOS and Windows](https://img.shields.io/badge/Platform-Linux%20%7C%20macOS%20%7C%20Windows-0078d4)](#install)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/License-GPL--3.0--or--later-c9a227)](LICENSE)

[Changelog](CHANGELOG.md) · [Development](#development)

| Blender on its own | With RTL Text 3D |
|---|---|
| <img src="docs/images/bottle-before.jpg" width="420" alt="Glass bottle of rose water whose Kurdish name is broken into separate letters in the wrong order"> | <img src="docs/images/bottle-after.jpg" width="420" alt="The same bottle with its Kurdish name joined and in the right order, in raised gold letters"> |

*The same Kurdish text, "rose water", in the same font and scene.*

## What you can make

**Shop signs** in Arabic

| Blender on its own | With RTL Text 3D |
|---|---|
| <img src="docs/images/cafe-sign-before.jpg" width="420" alt="Backlit brass sign on a plaster wall whose letters are separate and in the wrong order"> | <img src="docs/images/cafe-sign-after.jpg" width="420" alt="The same sign with joined letters, reading the garden café"> |

**Wayfinding** in Arabic, Hebrew, Persian and Urdu

| Blender on its own | With RTL Text 3D |
|---|---|
| <img src="docs/images/exit-sign-before.jpg" width="420" alt="Hanging airport sign with disconnected or reversed letters"> | <img src="docs/images/exit-sign-after.jpg" width="420" alt="The same sign showing the way out in four languages"> |

**Film titles** in Urdu Nastaliq

| Blender on its own | With RTL Text 3D |
|---|---|
| <img src="docs/images/film-title-before.jpg" width="420" alt="Film title in gold whose letters are separate and in the wrong order"> | <img src="docs/images/film-title-after.jpg" width="420" alt="The same title, the word for story, joined in Nastaliq"> |

Every scene was modelled and rendered in Blender by
[tools/scenes.py](tools/scenes.py).

## Languages

Every picture is rendered in Blender 5.2. Languages are in alphabetical order.

| Language | Before | After |
|---|---|---|
| Adlam | <img src="docs/images/adlam-before.jpg" width="320" alt="Adlam text in Blender without the add-on"> | <img src="docs/images/adlam-after.jpg" width="320" alt="Adlam text in Blender with the add-on"> |
| Arabic | <img src="docs/images/arabic-before.jpg" width="320" alt="Arabic text in Blender without the add-on"> | <img src="docs/images/arabic-after.jpg" width="320" alt="Arabic text in Blender with the add-on"> |
| Arabic with vowel marks | <img src="docs/images/arabic-marks-before.jpg" width="320" alt="Arabic with vowel marks text in Blender without the add-on"> | <img src="docs/images/arabic-marks-after.jpg" width="320" alt="Arabic with vowel marks text in Blender with the add-on"> |
| Dhivehi (Thaana) | <img src="docs/images/dhivehi-before.jpg" width="320" alt="Dhivehi (Thaana) text in Blender without the add-on"> | <img src="docs/images/dhivehi-after.jpg" width="320" alt="Dhivehi (Thaana) text in Blender with the add-on"> |
| Hebrew | <img src="docs/images/hebrew-before.jpg" width="320" alt="Hebrew text in Blender without the add-on"> | <img src="docs/images/hebrew-after.jpg" width="320" alt="Hebrew text in Blender with the add-on"> |
| Kashmiri | <img src="docs/images/kashmiri-before.jpg" width="320" alt="Kashmiri text in Blender without the add-on"> | <img src="docs/images/kashmiri-after.jpg" width="320" alt="Kashmiri text in Blender with the add-on"> |
| Kurdish (Sorani) | <img src="docs/images/kurdish-before.jpg" width="320" alt="Kurdish (Sorani) text in Blender without the add-on"> | <img src="docs/images/kurdish-after.jpg" width="320" alt="Kurdish (Sorani) text in Blender with the add-on"> |
| Malay (Jawi) | <img src="docs/images/malay-jawi-before.jpg" width="320" alt="Malay (Jawi) text in Blender without the add-on"> | <img src="docs/images/malay-jawi-after.jpg" width="320" alt="Malay (Jawi) text in Blender with the add-on"> |
| N'Ko | <img src="docs/images/nko-before.jpg" width="320" alt="N'Ko text in Blender without the add-on"> | <img src="docs/images/nko-after.jpg" width="320" alt="N'Ko text in Blender with the add-on"> |
| Pashto | <img src="docs/images/pashto-before.jpg" width="320" alt="Pashto text in Blender without the add-on"> | <img src="docs/images/pashto-after.jpg" width="320" alt="Pashto text in Blender with the add-on"> |
| Persian (Farsi) | <img src="docs/images/persian-before.jpg" width="320" alt="Persian (Farsi) text in Blender without the add-on"> | <img src="docs/images/persian-after.jpg" width="320" alt="Persian (Farsi) text in Blender with the add-on"> |
| Punjabi (Shahmukhi) | <img src="docs/images/punjabi-before.jpg" width="320" alt="Punjabi (Shahmukhi) text in Blender without the add-on"> | <img src="docs/images/punjabi-after.jpg" width="320" alt="Punjabi (Shahmukhi) text in Blender with the add-on"> |
| Sindhi | <img src="docs/images/sindhi-before.jpg" width="320" alt="Sindhi text in Blender without the add-on"> | <img src="docs/images/sindhi-after.jpg" width="320" alt="Sindhi text in Blender with the add-on"> |
| Syriac | <img src="docs/images/syriac-before.jpg" width="320" alt="Syriac text in Blender without the add-on"> | <img src="docs/images/syriac-after.jpg" width="320" alt="Syriac text in Blender with the add-on"> |
| Urdu | <img src="docs/images/urdu-before.jpg" width="320" alt="Urdu text in Blender without the add-on"> | <img src="docs/images/urdu-after.jpg" width="320" alt="Urdu text in Blender with the add-on"> |
| Uyghur | <img src="docs/images/uyghur-before.jpg" width="320" alt="Uyghur text in Blender without the add-on"> | <img src="docs/images/uyghur-after.jpg" width="320" alt="Uyghur text in Blender with the add-on"> |
| Yiddish | <img src="docs/images/yiddish-before.jpg" width="320" alt="Yiddish text in Blender without the add-on"> | <img src="docs/images/yiddish-after.jpg" width="320" alt="Yiddish text in Blender with the add-on"> |
| Mixed with English and numbers | <img src="docs/images/mixed-before.jpg" width="320" alt="Mixed with English and numbers text in Blender without the add-on"> | <img src="docs/images/mixed-after.jpg" width="320" alt="Mixed with English and numbers text in Blender with the add-on"> |

Letters are joined with [HarfBuzz](https://harfbuzz.github.io/), using the rules
inside your font. Other right-to-left scripts work the same way if the font
supports them, but have not been tested. The font used for Adlam above does not
join its letters.

## Install

Requires Blender 4.2 or newer, on one of these systems:

- Linux, 64-bit Intel or AMD
- macOS, Apple silicon or Intel
- Windows, 64-bit Intel or AMD

1. Download the zip from the
   [latest release](https://github.com/Pavly17/blender-rtl-text-3d/releases/latest).
2. In Blender, open `Edit > Preferences > Add-ons`, then choose
   **Install from Disk** in the menu at the top right.
3. Select the zip.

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
- Before Blender 5.2, Blender's built-in font cannot show vowel marks in the
  right place, so they are left out. Choose any other font that has them.
- The text field in the panel shows letters disconnected, because Blender's own
  interface does. The text in the scene is correct.
- The add-on stores the letters you use in a small font inside your `.blend`
  file, so the text also shows on computers without the add-on or the font.
  Check that your font's license allows this before you share the file.
- Do not wrap text with text boxes, which reverses the order of the lines. Use
  `\n`.

## Development

The unit tests need only Python. The other commands need Blender, where
`blender` is its executable. The pictures need Blender 5.2 and Windows fonts.

```
python -m unittest discover tests
blender -b --factory-startup --python-exit-code 1 -P tests/blender_smoke.py
blender -b --factory-startup --python-exit-code 1 -P tools/render_docs.py
blender --factory-startup --command extension build --source-dir rtl_text_3d --output-dir dist
```

## License

Copyright (C) 2026 Pavly17. [GPL-3.0-or-later](LICENSE).

Bundles [uharfbuzz](https://github.com/harfbuzz/uharfbuzz), Apache License 2.0.
