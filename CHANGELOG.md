# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
versions follow [Semantic Versioning](https://semver.org/).

## [0.3.0] - 2026-12-25

Tested with Blender 4.2 to 5.2 on Linux, and with Blender 4.2 and 5.2 on Windows
and macOS (4.5 on Intel).

### Added

- Linux and macOS (Apple silicon and Intel).
- Blender 4.2 and newer. Before, the add-on needed Blender 5.2.

### Changed

- Before Blender 5.2, vowel marks are left out with Blender's built-in font,
  which would draw them beside their letters. The panel asks for another font.

### Fixed

- The font is found again after reopening a file saved in a linked folder
  (symbolic link) on Linux and macOS.

## [0.2.1] - 2026-12-25

Tested with Blender 5.2.2 LTS on Windows.

### Added

- Before and after pictures in the readme, for every tested language and for
  packaging, a shop sign, wayfinding and a film title.

### Fixed

- Linked duplicates of a text object show the same text in the panel. The text
  is now stored with the text data instead of the object, so text made with an
  earlier version has to be typed in the panel again before editing it.
- The panel says so when the font file cannot be found.

## [0.2.0] - 2026-12-25

Tested with Blender 5.2.2 LTS on Windows.

### Added

- Letters are joined by HarfBuzz with the rules inside the font. This completes
  Jawi, Kashmiri, Kurdish, Pashto, Punjabi and Sindhi, and adds N'Ko and Syriac.
- Fonts without Arabic presentation forms can be used.
- Vowel marks are placed where the font wants them.
- The text keeps its look without the add-on or the font installed, because the
  letters used are stored in the `.blend` file.

### Changed

- The font is chosen in the RTL Text panel. Objects made with 0.1.0 keep theirs.
- Removing vowel marks no longer removes the vowels of Adlam, N'Ko and Thaana,
  which are needed to read the text.
- The package is for 64-bit Windows only, because it contains HarfBuzz.

### Known limitations

- Joining is not verified for Adlam, Hanifi Rohingya, Mandaic and historical
  scripts, for lack of a font that joins them.
- Automatic wrapping in text boxes puts right-to-left lines in the wrong order.

## [0.1.0] - 2026-12-25

First version. Tested with Blender 5.2.2 LTS on Windows.

### Added

- Text objects for right-to-left text, edited from the **RTL Text** sidebar tab.
- Letter joining for Arabic, Persian, Urdu and Uyghur, including lam-alef and
  the zero-width non-joiner.
- Unicode Bidirectional Algorithm (UAX #9) for text mixed with English, numbers
  and brackets, in every right-to-left script.
- Arabic vowel marks and Hebrew points, kept or removed.
- **Fix Current Text** for existing text objects, and pasting from the clipboard.
- Warnings for letters that cannot be joined and letters the font lacks.

### Known limitations

- Some letters are not joined in Ajami, Jawi, Kashmiri, Pashto, Shahmukhi,
  Sindhi and Sorani Kurdish, because Unicode has no presentation forms for them.
- Adlam, Hanifi Rohingya, Mandaic, N'Ko and Syriac are ordered but not joined.
- Historical joining scripts such as Manichaean and Sogdian are not joined, and
  the panel does not warn about them.
- The position of vowel marks is approximate and depends on the font.
- Automatic wrapping in text boxes puts right-to-left lines in the wrong order.
