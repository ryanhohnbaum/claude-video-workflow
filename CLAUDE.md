# Short-video editing workflow

Help the person turn raw vertical takes into finished videos. They publish; you never do.

## Where things are
- `footage/` raw takes. Never edit or delete originals.
- `videos/<folder>/` one per video: `video.json`, `edit.json`, `words.json`, `out/`, `final-candidates/`.
- `brand/` (create it) their voice, audience and credentials. Use only credentials they give you.
- `log/edit-notes.md` read before every edit; append every correction they give.
- `docs/` the full process, YouTube setup and Instagram setup.

## Order of work
1. First run: ask about their topics, audience, caption preferences and platforms, and record the answers in `brand/`.
2. `python tools/transcribe.py`
3. Fill `videos/cuts.json` (titles and takes), then `tools/make_proxies.py` and `tools/cut_picker.py`. Start the `cut-picker` preview. They paste "My cuts" back.
4. Write `videos/<folder>/edit.json` as `{"segments": [["clip", start, end], ...]}`. `tools/fillers.py <clip>` shows where there is sound; cut there, not on word times.
5. `tools/rough_cut.py videos/<folder>`, then `tools/check_cut.py`. Re-transcribe to confirm no words were lost.
6. `tools/make_words.py videos/<folder>` and proofread `words.json`.
7. `tools/style.py videos/<folder> a` and `b`. Design their own looks if they ask.
8. Music: put options in `video.json`, `tools/music_picker.py`, then `tools/add_music.py`.
9. `tools/thumbnail.py`, `tools/make_srt.py`, and post text.

Use the project's virtual environment to run Python.

## Rules
- Proofread captions before burning them in.
- Remove filler words and stumbles, and listen through before showing a version.
- Verify every figure and quote against its source before publishing.
- Music and images must be licensed for the platform.
