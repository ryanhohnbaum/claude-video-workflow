"""Transcribe takes so that ums and restarts are kept, and show where there is sound.

Usage: python tools/fillers.py <clip name> [...]
Writes videos/transcripts/verbatim/<n>.json: words and loud spans.
"""
import json
import sys
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel
from faster_whisper.audio import decode_audio

from rough_cut import source

ROOT = Path(__file__).resolve().parent.parent
RATE, HOP = 16000, 160  # 10 ms steps


def loud_spans(audio):
    """Stretches louder than the room, with gaps under 60 ms joined."""
    frames = audio[: len(audio) // HOP * HOP].reshape(-1, HOP)
    db = 20 * np.log10(np.sqrt((frames ** 2).mean(axis=1)) + 1e-9)
    threshold = np.percentile(db, 10) + 12
    spans = []
    for i in np.flatnonzero(db > threshold):
        t = i * HOP / RATE
        if spans and t - spans[-1][1] < 0.06:
            spans[-1][1] = t + 0.01
        else:
            spans.append([t, t + 0.01])
    return [[round(a, 2), round(b, 2)] for a, b in spans if b - a >= 0.04], float(threshold)


def main():
    out = ROOT / "videos" / "transcripts" / "verbatim"
    out.mkdir(parents=True, exist_ok=True)
    model = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8",
                         download_root=str(ROOT / "tools" / "models"))
    for n in sys.argv[1:]:
        audio = decode_audio(str(source(n)), sampling_rate=RATE)
        segments, _ = model.transcribe(
            audio, language="en", word_timestamps=True, condition_on_previous_text=False,
            initial_prompt="Um, so, uh, I, I think, um, you know, it's, it's, uh, like, um...")
        words = [[w.word.strip(), round(w.start, 2), round(w.end, 2), round(w.probability, 2)]
                 for s in segments for w in s.words]
        spans, threshold = loud_spans(audio)
        (out / f"{n}.json").write_text(json.dumps({"words": words, "loud": spans}), encoding="utf-8")
        print(f"== {n} (sound threshold {threshold:.0f} dB)")
        print("words:", " ".join(f"{w}[{a}-{b}]" for w, a, b, _ in words))
        print("loud: ", " ".join(f"{a}-{b}" for a, b in spans))


if __name__ == "__main__":
    main()
