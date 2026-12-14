"""Build videos/music-picker.html to audition tracks under each video.

Usage: python tools/music_picker.py
Reads every videos/*/video.json that has "music_options": [{"name", "url"}], where url is a
direct link to the track, or a file path inside videos/ (the server only serves that folder).
"""
import json

from rough_cut import ROOT

videos = []
for spec in sorted((ROOT / "videos").glob("*/video.json")):
    data = json.loads(spec.read_text(encoding="utf-8"))
    finals = sorted(spec.parent.glob("final-candidates/version-?.mp4"))
    if data.get("music_options") and finals:
        videos.append({"title": data["title"], "file": finals[-1].relative_to(ROOT / "videos").as_posix(),
                       "tracks": data["music_options"]})
if not videos:
    raise SystemExit('add "music_options" to a video.json and render the video first')
page = (ROOT / "tools" / "music_picker.html").read_text(encoding="utf-8")
(ROOT / "videos" / "music-picker.html").write_text(
    page.replace("__DATA__", json.dumps(videos).replace("</", "<\\/")), encoding="utf-8")
print(f"videos/music-picker.html: {len(videos)} video(s)")
