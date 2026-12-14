"""Two to three word captions drawn onto frames: white, a soft shadow below the letters, no motion."""
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFilter

from fonts import font

SIZE, MAX_CHARS, Y = 84, 18, 1540


def groups(words, most=3):
    """Split at punctuation, then into short runs of words."""
    clauses, clause = [], []
    for w in words:
        clause.append(w)
        if w["word"][-1] in ".?!,":
            clauses.append(clause)
            clause = []
    if clause:
        clauses.append(clause)
    out = []
    for c in clauses:
        while c:
            n = 2 if len(c) == 4 and most == 3 else min(most, len(c))
            while n > 1 and len(" ".join(w["word"] for w in c[:n])) > MAX_CHARS:
                n -= 1
            out.append(c[:n])
            c = c[n:]
    return out


@lru_cache(None)
def _image(line):
    size = SIZE
    while font(size).getlength(line) > 960:
        size -= 2
    f, pad = font(size), 30
    box = (int(f.getlength(line)) + 2 * pad, int(size * 1.4) + 2 * pad)
    img = Image.new("RGBA", box, (0, 0, 0, 0))
    for drop, blur, alpha in ((9, 9, 170), (5, 2, 210)):
        shadow = Image.new("RGBA", box, (0, 0, 0, 0))
        ImageDraw.Draw(shadow).text((pad, pad + drop), line, font=f, fill=(0, 0, 0, alpha))
        img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(img).text((pad, pad), line, font=f, fill=(255, 255, 255, 255))
    return img


class Captions:
    def __init__(self, words, most=3, y=Y):
        self.groups = groups(words, most)
        self.y = y

    def draw(self, frame, t):
        for i, g in enumerate(self.groups):
            after = self.groups[i + 1][0]["start"] if i + 1 < len(self.groups) else 1e9
            if g[0]["start"] - 0.05 <= t < min(after - 0.05, g[-1]["end"] + 0.8):
                img = _image(" ".join(w["word"] for w in g))
                frame.paste(img, (540 - img.width // 2, self.y - img.height // 2), img)
                return
