# SPDX-License-Identifier: GPL-3.0-or-later
"""Makes the bundled HarfBuzz importable without installing the extension."""

import importlib.util
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).parent.parent


def load_harfbuzz():
    spec = importlib.util.find_spec("uharfbuzz")
    if spec and spec.origin:  # A folder without __init__.py has no origin.
        return True
    platform = {"win32": "win_amd64", "darwin": "macosx", "linux": "manylinux"}.get(sys.platform, "?")
    for wheel in (ROOT / "rtl_text_3d" / "wheels").glob("*.whl"):
        if platform in wheel.name:
            folder = Path(tempfile.gettempdir()) / "rtl_text_3d_tests" / wheel.stem
            if not folder.exists():
                with zipfile.ZipFile(wheel) as archive:
                    archive.extractall(folder)
            sys.path.insert(0, str(folder))
            return True
    return False
