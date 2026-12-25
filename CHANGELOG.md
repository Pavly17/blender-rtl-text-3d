# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
versions follow [Semantic Versioning](https://semver.org/).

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
