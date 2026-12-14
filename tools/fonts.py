"""Pick the caption font. Change FONT_FILES to use your own."""
from pathlib import Path

from PIL import ImageFont

FONT_FILES = [
    "C:/Windows/Fonts/arialbd.ttf",                              # Windows
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",         # macOS
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",      # Linux
]


def font(size):
    for path in FONT_FILES:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    raise SystemExit("no font found: add one to FONT_FILES in tools/fonts.py")
