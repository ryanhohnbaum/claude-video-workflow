r"""Write out/subtitles.srt for a video folder from its proofread words.json.

Lines break at sentence ends, or at about 42 characters.
Usage: .venv\Scripts\python.exe tools\make_srt.py videos\<folder> [...]
"""
import json
import sys
from pathlib import Path

MAX_CHARS = 42


def stamp(t):
    ms = round(t * 1000)
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def sentences(words):
    s = []
    for w in words:
        s.append(w)
        if w["word"].strip().endswith((".", "?", "!")):
            yield s
            s = []
    if s:
        yield s


def cues(words):
    """Each sentence, split into the fewest lines of even length."""
    for s in sentences(words):
        total = len(" ".join(w["word"].strip() for w in s))
        parts = -(-total // MAX_CHARS)
        target = total / parts
        line, width = [], 0
        for w in s:
            n = len(w["word"].strip()) + 1
            if line and width + n / 2 > target and len(line) < len(s):
                yield line
                line, width = [], 0
            line.append(w)
            width += n
        if line:
            yield line


def main(folder):
    folder = Path(folder)
    words = json.loads((folder / "words.json").read_text(encoding="utf-8"))
    out = []
    for i, c in enumerate(cues(words), 1):
        text = " ".join(w["word"].strip() for w in c)
        out.append(f"{i}\n{stamp(c[0]['start'])} --> {stamp(c[-1]['end'])}\n{text}\n")
    path = folder / "out" / "subtitles.srt"
    path.write_text("\n".join(out), encoding="utf-8")
    print(path, len(out), "cues")


if __name__ == "__main__":
    for f in sys.argv[1:]:
        main(f)
