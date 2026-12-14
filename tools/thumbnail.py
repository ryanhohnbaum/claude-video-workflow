"""A 1080x1920 cover: a chosen frame with the hook in large type.

Usage: python tools/thumbnail.py videos/<folder> [seconds]
Reads <folder>/video.json. Writes <folder>/final-candidates/thumbnail.jpg
"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

import strips

folder = Path(sys.argv[1]).resolve()
video = json.loads((folder / "video.json").read_text(encoding="utf-8"))
at = float(sys.argv[2]) if len(sys.argv) > 2 else video.get("thumbnail_at", 1.0)
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(at), "-i", str(folder / "out" / "rough-cut.mp4"),
                      "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                     check=True, capture_output=True).stdout
image = Image.frombytes("RGB", (1080, 1920), raw)
strips.draw(image, video["hook"])
out = folder / "final-candidates" / "thumbnail.jpg"
out.parent.mkdir(exist_ok=True)
image.save(out, quality=93)
print(out)
