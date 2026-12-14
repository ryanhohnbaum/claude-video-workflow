"""Build videos/cut-picker.html: play every spoken line and assemble each video's cut.

Usage: python tools/cut_picker.py   (run tools/transcribe.py and tools/make_proxies.py first)
Reads videos/transcripts/*.json and videos/cuts.json.
"""
import json
from pathlib import Path

VIDEOS = Path(__file__).resolve().parent.parent / "videos"

# Words the transcriber gets wrong for you (names, jargon): ("heard", "meant")
FIXES = ((" -", "-"), (" %", "%"))


def lines(words):
    """Split at sentence ends and pauses, or at a comma once a line runs long."""
    cur = []
    for i, w in enumerate(words):
        cur.append(w)
        pause = words[i + 1]["start"] - w["end"] if i + 1 < len(words) else 99
        end = w["word"][-1:]
        if end in ".?!" or pause > 0.6 or (end == "," and len(cur) >= 14) or len(cur) >= 30:
            text = " ".join(c["word"] for c in cur)
            for old, new in FIXES:
                text = text.replace(old, new)
            yield round(cur[0]["start"], 2), round(cur[-1]["end"], 2), text
            cur = []


def main():
    spec = json.loads((VIDEOS / "cuts.json").read_text(encoding="utf-8"))
    takes = {}
    for f in sorted(VIDEOS.glob("transcripts/*.json")):
        words = json.loads(f.read_text(encoding="utf-8"))
        if words and (VIDEOS / "proxies" / f"{f.stem}.mp4").exists():
            takes[f.stem] = [
                {"id": f"{f.stem}@{a}", "clip": f.stem, "a": a, "b": b, "text": t,
                 "flag": spec.get("flags", {}).get(f"{f.stem}@{a}") or spec.get("flags", {}).get(f.stem, "")}
                for a, b, t in lines(words)
                if not t.startswith(("There are no", "There's no", "There are min"))
            ]

    for video in spec["videos"]:
        picked = []
        for clip, start, end in video.pop("segments"):
            picked += [l["id"] for l in takes.get(clip, []) if start <= (l["a"] + l["b"]) / 2 <= end]
        video["cut"] = picked

    data = json.dumps({"takes": takes, "videos": spec["videos"]}).replace("</", "<\\/")
    page = (Path(__file__).parent / "cut_picker.html").read_text(encoding="utf-8")
    (VIDEOS / "cut-picker.html").write_text(page.replace("__DATA__", data), encoding="utf-8")
    for v in spec["videos"]:
        lookup = {l["id"]: l for t in takes.values() for l in t}
        print(v["title"], len(v["cut"]), "lines", round(sum(lookup[i]["b"] - lookup[i]["a"] for i in v["cut"])), "s")


if __name__ == "__main__":
    main()
