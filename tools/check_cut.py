"""Measure a rough cut: sound and picture offset per piece, and background movement at joins.

Usage: python tools/check_cut.py videos/<folder>   (run from the project root)
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

import rough_cut as r


def audio(path, ss=None, dur=None):
    trim = [] if ss is None else ["-ss", ss, "-t", dur]
    raw = r.ffmpeg(*trim, "-i", path, "-vn", "-ac", 1, "-ar", 8000, "-f", "s16le", "-")
    return np.frombuffer(raw, np.int16).astype(float)


def video(path):
    raw = r.ffmpeg("-i", path, "-an", "-vf", "scale=270:480", "-f", "rawvideo", "-pix_fmt", "gray", "-")
    return np.frombuffer(raw, np.uint8).reshape(-1, 480, 270)


folder = Path(sys.argv[1]).resolve()
segments = json.loads((folder / "edit.json").read_text(encoding="utf-8"))["segments"]
sound, picture = audio(folder / "out" / "rough-cut.mp4"), video(folder / "out" / "rough-cut.mp4")
start = 0
for i, (clip, a, b, *_) in enumerate(segments):
    frames = round((b - a) * r.FPS)
    src = audio(r.source(clip), a, frames / r.FPS)[:-800]
    at = start * 8000 // r.FPS
    scores = {lag: np.dot(src, sound[at + lag:at + lag + len(src)])
              for lag in range(-2400, 2401, 8) if 0 <= at + lag and at + lag + len(src) <= len(sound)}
    offset = max(scores, key=scores.get) / 8
    line = f"piece {i + 1}: {clip} {a}-{b}  sound offset {offset:.0f} ms"
    if start:
        # The top quarter is usually background, so any shift there is a visible jump.
        top = lambda f: np.float32(picture[f][:120])
        (dx, dy), _ = cv2.phaseCorrelate(top(start - 1), top(start))
        line += f"  | join at {start / r.FPS:.1f}s moves background {np.hypot(dx, dy) / 270 * 100:.1f}% of width"
    print(line)
    start += frames
print(f"{len(picture)} frames, expected {start}")
