"""Transcribe every take in footage/ to word timings.

Usage: python tools/transcribe.py [clip name ...]     (no names = every take)
Writes videos/transcripts/<clip>.json: [{"word", "start", "end"}]
"""
import json
import sys

from faster_whisper import WhisperModel

from rough_cut import ROOT, VIDEO_TYPES, source

MODEL = "large-v3-turbo"   # use "small" on a slow computer


def main():
    names = sys.argv[1:] or sorted(
        {f.stem.replace("IMG_E", "IMG_") for f in (ROOT / "footage").rglob("*") if f.suffix.lower() in VIDEO_TYPES})
    if not names:
        raise SystemExit("put your takes in footage/ first")
    out = ROOT / "videos" / "transcripts"
    out.mkdir(parents=True, exist_ok=True)
    model = WhisperModel(MODEL, device="cpu", compute_type="int8", download_root=str(ROOT / "tools" / "models"))
    for name in names:
        segments, _ = model.transcribe(str(source(name)), word_timestamps=True)
        words = [{"word": w.word.strip(), "start": w.start, "end": w.end} for s in segments for w in s.words]
        (out / f"{name}.json").write_text(json.dumps(words, indent=1), encoding="utf-8")
        print(f"{name}: {' '.join(w['word'] for w in words)}", flush=True)


if __name__ == "__main__":
    main()
