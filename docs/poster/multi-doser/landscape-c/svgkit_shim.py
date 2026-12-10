"""Lets make_poster.py measure text with ../panels/svgkit.py (the poster's own font) without a sys.path edit there."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "panels"))
from svgkit import text_width  # noqa: E402,F401
