"""Stacked strips of large type, used for hook cards and thumbnails."""
from PIL import Image, ImageDraw

from fonts import font

DARK, LIGHT, ACCENT = (22, 22, 22, 255), (250, 248, 245, 255), (255, 210, 60, 255)


def draw(image, lines, top=260):
    """Draw the lines, centred, from height top. The last line is highlighted."""
    y = top
    for i, text in enumerate(lines):
        size = 110
        while font(size).getlength(text) > 960:
            size -= 2
        f = font(size)
        box = f.getbbox(text, anchor="ls")
        above, below = -box[1] + 16, box[3] + 16
        back, ink = (ACCENT, DARK) if i == len(lines) - 1 else (LIGHT, DARK)
        strip = Image.new("RGBA", (int(f.getlength(text)) + 48, above + below), back)
        ImageDraw.Draw(strip).text((24, above), text, font=f, fill=ink, anchor="ls")
        image.paste(strip, ((1080 - strip.width) // 2, y), strip)
        y += strip.height + 8
