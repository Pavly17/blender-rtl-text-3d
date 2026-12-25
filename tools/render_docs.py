# SPDX-License-Identifier: GPL-3.0-or-later
"""Render the pictures in docs/images. Needs the Windows fonts, better with a GPU.

blender -b --factory-startup --python-exit-code 1 -P tools/render_docs.py
blender -b --factory-startup --python-exit-code 1 -P tools/render_docs.py -- bottle arabic

Names after `--` render only those scenes or languages.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import scenes  # noqa: E402
import studio  # noqa: E402
from languages import SAMPLES  # noqa: E402

IMAGES = studio.ROOT / "docs" / "images"
SCENES = {
    "bottle": (scenes.bottle, 1200, 800),
    "cafe-sign": (scenes.cafe_sign, 1200, 800),
    "exit-sign": (scenes.exit_sign, 1200, 800),
    "film-title": (scenes.film_title, 1200, 800),
}
STATES = {"before": False, "after": True}


def main():
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    unknown = set(names) - set(SCENES) - {name for name, _, _ in SAMPLES}
    if unknown:
        sys.exit(f"Unknown pictures: {', '.join(sorted(unknown))}")
    IMAGES.mkdir(parents=True, exist_ok=True)
    count = 0
    for name, (build, width, height) in SCENES.items():
        if not names or name in names:
            for state, fixed in STATES.items():
                build(fixed)
                studio.render(IMAGES / f"{name}-{state}.jpg", width, height)
                count += 1
    samples = [sample for sample in SAMPLES if not names or sample[0] in names]
    if samples:
        specimens = scenes.Specimens()
        for name, text, font in samples:
            for state, fixed in STATES.items():
                specimens.render(IMAGES / f"{name}-{state}.jpg", text, font, fixed, 640, 200)
                count += 1
    print("PICTURES OK", count)


main()
