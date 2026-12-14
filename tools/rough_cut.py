"""Render a rough cut from <video folder>/edit.json (segments of [clip, in, out]).

Usage: python tools/rough_cut.py videos/<folder>   (needs ffmpeg on PATH)
A fourth value is a reference time, for takes where the phone zoomed mid-take: every
frame of that segment is resized to match the framing at that time.
The frame is otherwise never zoomed or moved: on a still camera any change makes the
background jump at a join. Picture and sound are assembled separately, with
exactly 1600 samples per frame, so they cannot drift apart.
"""
import json
import subprocess
import sys
import wave
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
FPS, RATE = 30, 48000
VIDEO_TYPES = {".mov", ".mp4", ".m4v", ".mkv", ".webm"}


def source(clip):
    """The footage file with this name (without extension). On iPhones, IMG_E<n> is the edited copy and wins."""
    files = [f for f in (ROOT / "footage").rglob("*") if f.suffix.lower() in VIDEO_TYPES]
    for name in (clip.replace("IMG_", "IMG_E"), clip):
        for f in files:
            if f.stem == name:
                return f
    raise SystemExit(f"no footage file named {clip}")


def ffmpeg(*args):
    return subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)],
                          check=True, capture_output=True).stdout


ANCHORS = {}
# Zoom correction lines frames up on something that never moves. Set this to the part of a
# 540x960 frame (left, top, right, bottom) that holds it, for example a picture on the wall.
TEMPLATE = (90, 0, 510, 200)


def read_frames(name, seek, count, w=2160, h=3840):
    import numpy as np
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(seek), "-i", str(source(name)),
                             "-vf", f"scale={w}:{h},fps={FPS}:start_time=0", "-frames:v", str(count),
                             "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    for _ in range(count):
        raw = proc.stdout.read(w * h * 3)
        if len(raw) < w * h * 3:
            break
        yield np.frombuffer(raw, np.uint8).reshape(h, w, 3)
    proc.stdout.close()
    proc.wait()


def track(clip, start, frames, ref):
    """Per-frame (scale, x shift, y shift) that maps each frame onto the framing at ref, at 540x960."""
    ref = ref if isinstance(ref, list) else [clip, ref]
    import cv2
    import numpy as np
    read = lambda name, seek, count: read_frames(name, seek, count, 540, 960)   # noqa: E731
    left, top, right, bottom = TEMPLATE

    def grey(frame):
        return cv2.cvtColor(cv2.resize(frame, (540, 960), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)

    if tuple(ref) not in ANCHORS:
        ANCHORS[tuple(ref)] = grey(next(read(*ref, 1)))[top:bottom, left:right]
    template = ANCHORS[tuple(ref)]
    smaller = {}

    def search(picture, scales):
        """Best (score, scale, x, y) of the template, shrunk by each scale, in the picture."""
        best = (-1.0, 1.0, 0.0, 0.0)
        for scale in scales:
            key = round(float(scale), 3)
            if key not in smaller:
                size = (round((right - left) / key), round((bottom - top) / key))
                smaller[key] = cv2.resize(template, size, interpolation=cv2.INTER_AREA)
            score = cv2.matchTemplate(picture, smaller[key], cv2.TM_CCOEFF_NORMED)
            _, value, _, (x, y) = cv2.minMaxLoc(score)
            if value > best[0]:
                fine = [x, y]                       # sub-pixel position from a parabola through the peak
                for axis, (i, n) in enumerate(((x, score.shape[1]), (y, score.shape[0]))):
                    if 0 < i < n - 1:
                        a, b, c = (score[y, i - 1:i + 2] if axis == 0 else score[i - 1:i + 2, x])
                        if a - 2 * b + c < 0:
                            fine[axis] += 0.5 * (a - c) / (a - 2 * b + c)
                best = (value, key, *fine)
        return best

    found, last = [], None
    for frame in read(clip, start, frames):
        picture = grey(frame)
        match = search(picture, last + np.arange(-0.04, 0.041, 0.01)) if last else (-1.0,)
        if match[0] < 0.8:                          # lost it, or first frame: look at every size
            coarse = search(picture, np.arange(1.0, 2.61, 0.05))
            match = search(picture, coarse[1] + np.arange(-0.04, 0.041, 0.01))
        score, scale, x, y = match
        if score < 0.6:
            found.append([np.nan] * 3)
            continue
        last = max(scale, 1.0)
        found.append([scale, (left - scale * x), (top - scale * y)])
    found = np.array(found, dtype=float)
    good = ~np.isnan(found[:, 0])
    if not good.any():
        raise SystemExit(f"unzoom: could not match {clip} at {start} to the reference")
    print(f"matched {good.sum()}/{len(found)} frames")
    index = np.arange(len(found))
    found = np.stack([np.interp(index, index[good], found[good, i]) for i in range(3)], axis=1)
    def median(values, half):
        padded = np.pad(values, ((half, half), (0, 0)), mode="edge")
        return np.median(np.stack([padded[i:i + len(values)] for i in range(2 * half + 1)]), axis=0)

    # While the zoom holds still, half a second of median stops any trembling. While it moves, a long
    # median flattens the movement and throws the picture off, so there only single stray frames go.
    quick, steady = median(found, 1), median(found, 7)
    moving = np.abs(quick[:, 0] - steady[:, 0]) > 0.015
    moving = np.convolve(moving, np.ones(9), mode="same") > 0
    path = np.where(moving[:, None], quick, steady)
    scale = np.maximum(path[:, 0], 1.0)
    # Where the zoom was widest the anchor needs the picture pushed past its edge; the edge row is repeated
    # for those few frames. (Clamping instead shoves the whole picture off the anchor: a visible jolt.)
    return np.stack([scale, path[:, 1], path[:, 2]], axis=1)


def unzoom(clip, start, frames, ref, part):
    """Write a segment with each frame mapped onto the framing at ref (a time in this clip, or [clip, time])."""
    import cv2
    import numpy as np
    w, h = 2160, 3840
    path = track(clip, start, frames, ref)
    print(f"unzoom {clip}: scale {path[:, 0].max():.2f} to {path[:, 0].min():.2f}", flush=True)
    read = read_frames
    sink = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920",
                             "-r", str(FPS), "-i", "-", "-vf", "format=yuv420p", "-c:v", "libx264", "-preset",
                             "veryfast", "-crf", "18", "-bf", "0", "-video_track_timescale", "15360", str(part)],
                            stdin=subprocess.PIPE)
    for frame, (a, tx, ty) in zip(read(clip, start, frames), path):
        matrix = np.float32([[a, 0, tx * 4], [0, a, ty * 4]])
        full = cv2.warpAffine(frame, matrix, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        sink.stdin.write(cv2.resize(full, (1080, 1920), interpolation=cv2.INTER_AREA).tobytes())
    sink.stdin.close()
    sink.wait()


def main():
    folder = Path(sys.argv[1]).resolve()
    work, out = folder / "work", folder / "out"
    work.mkdir(parents=True, exist_ok=True)
    out.mkdir(exist_ok=True)
    segments = json.loads((folder / "edit.json").read_text(encoding="utf-8"))["segments"]

    parts, sound = [], bytearray()
    for i, (clip, start, end, *ref) in enumerate(segments):
        frames = round((end - start) * FPS)
        length = frames / FPS
        video = f"setpts=PTS-STARTPTS,scale=1080:1920,fps={FPS}:start_time=0,format=yuv420p,setsar=1"
        part = work / f"{i:03}.mp4"
        if ref:
            unzoom(clip, start, frames, ref[0], part)
        else:
            ffmpeg("-ss", start, "-i", source(clip), "-an", "-vf", video, "-frames:v", frames,
                   "-c:v", "libx264", "-preset", "veryfast", "-crf", 18, "-bf", 0,
                   "-video_track_timescale", 15360, part)
        parts.append(part)

        samples = frames * RATE // FPS
        audio = (f"aresample={RATE},apad,atrim=end_sample={samples},"
                 f"afade=t=in:d=0.015,afade=t=out:st={length - 0.02:.4f}:d=0.02")
        pcm = ffmpeg("-ss", start, "-i", source(clip), "-vn", "-ac", 1, "-af", audio, "-f", "s16le", "-")
        assert len(pcm) == samples * 2, f"segment {i}: {len(pcm) // 2} samples, wanted {samples}"
        sound += pcm
        print(f"{i + 1}/{len(segments)}", flush=True)

    listing = work / "parts.txt"
    listing.write_text("".join(f"file '{p.name}'\n" for p in parts), encoding="utf-8")
    with wave.open(str(work / "sound.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(bytes(sound))
    ffmpeg("-f", "concat", "-safe", 0, "-i", listing, "-i", work / "sound.wav",
           "-map", "0:v", "-map", "1:a", "-c:v", "copy",
           "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", RATE,
           "-movflags", "+faststart", out / "rough-cut.mp4")
    print(out / "rough-cut.mp4")


if __name__ == "__main__":
    main()
