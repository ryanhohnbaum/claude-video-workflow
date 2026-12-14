"""Finish a rough cut in one of two starter looks. Sound is copied unchanged.

Usage: python tools/style.py videos/<folder> a|b
  a: captions only     b: captions plus a hook card for the first seconds
Reads <folder>/video.json and the proofread <folder>/words.json.
Writes <folder>/final-candidates/version-<a|b>.mp4

These looks are a starting point. Ask Claude Code to design your own.
"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

import strips
from captions import Captions

W, H, FPS = 1080, 1920, 30
HOOK_SECONDS = 3.0


def main():
    folder, look = Path(sys.argv[1]).resolve(), sys.argv[2].lower()
    if look not in ("a", "b"):
        raise SystemExit("look must be a or b")
    video = json.loads((folder / "video.json").read_text(encoding="utf-8"))
    captions = Captions(json.loads((folder / "words.json").read_text(encoding="utf-8")))
    base = folder / "out" / "rough-cut.mp4"
    out = folder / "final-candidates" / f"version-{look}.mp4"
    out.parent.mkdir(exist_ok=True)

    reader = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(base), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                              stdout=subprocess.PIPE)
    writer = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-i", str(base), "-map", "0:v", "-map", "1:a", "-vf", "format=yuv420p", "-c:v", "libx264",
         "-crf", "19", "-c:a", "copy", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    n = 0
    while len(raw := reader.stdout.read(W * H * 3)) == W * H * 3:
        frame = Image.frombytes("RGB", (W, H), raw)
        if look == "b" and n / FPS < HOOK_SECONDS:
            strips.draw(frame, video["hook"])
        captions.draw(frame, n / FPS)
        writer.stdin.write(frame.tobytes())
        n += 1
    writer.stdin.close()
    if writer.wait() or reader.wait():
        sys.exit("ffmpeg failed")
    print(f"{n} frames -> {out}")


if __name__ == "__main__":
    main()
