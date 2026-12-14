"""Small copies of every transcribed take, for previewing in the cut editor.

Usage: python tools/make_proxies.py
"""
from rough_cut import ROOT, ffmpeg, source

out = ROOT / "videos" / "proxies"
out.mkdir(parents=True, exist_ok=True)
for transcript in sorted((ROOT / "videos" / "transcripts").glob("*.json")):
    target = out / f"{transcript.stem}.mp4"
    if target.exists() or transcript.stat().st_size <= 2:
        continue
    ffmpeg("-i", source(transcript.stem), "-vf", "scale=360:-2,fps=30,format=yuv420p", "-c:v", "libx264",
           "-preset", "veryfast", "-crf", 26, "-g", 15, "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", target)
    print(target.name, flush=True)
