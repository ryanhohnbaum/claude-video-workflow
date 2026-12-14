"""Word timings for a rough cut, one piece at a time. Proofread the result before using it.

Usage: python tools/make_words.py videos/<folder>
Writes <folder>/words.json. It will not overwrite a file you have proofread unless you add --force.
"""
import json
import sys
from pathlib import Path

from faster_whisper import WhisperModel
from faster_whisper.audio import decode_audio

from rough_cut import FPS, ROOT

folder = Path(sys.argv[1]).resolve()
target = folder / "words.json"
if target.exists() and "--force" not in sys.argv:
    raise SystemExit(f"{target} exists; add --force to replace it")
model = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", download_root=str(ROOT / "tools" / "models"))
audio = decode_audio(str(folder / "out" / "rough-cut.mp4"), sampling_rate=16000)
words, start = [], 0.0
for clip, a, b, *_ in json.loads((folder / "edit.json").read_text(encoding="utf-8"))["segments"]:
    length = round((b - a) * FPS) / FPS
    segments, _ = model.transcribe(audio[int(start * 16000):int((start + length) * 16000)],
                                   word_timestamps=True, condition_on_previous_text=False)
    for s in segments:
        for w in s.words:
            words.append({"word": w.word.strip(), "start": round(start + min(w.start, length), 2),
                          "end": round(start + min(w.end, length), 2)})
    start += length
target.write_text(json.dumps(words, indent=0), encoding="utf-8")
print(" ".join(w["word"] for w in words))
