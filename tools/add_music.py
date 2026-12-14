"""Lay the chosen track under a finished video. The original is left as it is.

Usage: python tools/add_music.py videos/<folder> [a|b]     (default b)
Reads "music" (a file name in assets/music/) and "music_level" (default 0.1) from <folder>/video.json.
Writes final-candidates/version-<a|b>-music.mp4
"""
import json
import subprocess
import sys
from pathlib import Path

from rough_cut import ROOT

OVERLAP = 3   # seconds of crossfade where a short track has to start again


def seconds(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         check=True, capture_output=True, text=True).stdout
    return float(out)


def main():
    folder = Path(sys.argv[1]).resolve()
    look = sys.argv[2] if len(sys.argv) > 2 else "b"
    spec = json.loads((folder / "video.json").read_text(encoding="utf-8"))
    video = folder / "final-candidates" / f"version-{look}.mp4"
    music = ROOT / "assets" / "music" / spec["music"]
    result = video.with_name(f"version-{look}-music.mp4")
    length = seconds(video)
    copies = 1
    while copies * seconds(music) - (copies - 1) * OVERLAP < length:
        copies += 1

    inputs, chain, bed = ["-i", video], [], "[1:a]"
    for _ in range(copies):
        inputs += ["-i", music]
    for n in range(2, copies + 1):
        chain.append(f"{bed}[{n}:a]acrossfade=d={OVERLAP}[loop{n}]")
        bed = f"[loop{n}]"
    chain += [
        f"{bed}aresample=48000,atrim=end={length:.3f},volume={spec.get('music_level', 0.1)},"
        f"afade=t=out:st={max(length - 2, 0):.3f}:d=2[bed]",
        "[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0[voice]",
        # normalize=0 keeps the voice exactly as loud as before; the limiter only catches stray peaks
        "[voice][bed]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.84:level=0:latency=1[mix]",
    ]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, inputs), "-filter_complex", ";".join(chain),
                    "-map", "0:v", "-map", "[mix]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-movflags", "+faststart", str(result)], check=True)
    print(result)


if __name__ == "__main__":
    main()
