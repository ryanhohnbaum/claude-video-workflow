# Claude video workflow

Turn raw phone takes into finished vertical videos (YouTube Shorts, Instagram Reels) with [Claude Code](https://claude.com/product/claude-code) doing the editing: transcripts, a drag-and-drop cut editor, rough cuts, captions, a music picker, thumbnails and subtitles.

**Created by Ryan Hohnbaum** ([@ryanhohnbaum](https://github.com/ryanhohnbaum)). MIT licensed: use it, change it, and keep the credit.

Everything runs on your computer. You review and publish.

## What you need

| Required | Why | Get it |
|---|---|---|
| Claude Code (paid Claude plan or API credits) | Runs the workflow | [Setup guide](https://code.claude.com/docs/en/setup), [desktop app](https://claude.com/download) |
| Python 3.10 or newer | Runs the tools | [python.org](https://www.python.org/downloads/) |
| FFmpeg (includes ffprobe) | Video and audio | [ffmpeg.org](https://ffmpeg.org/download.html) |
| Git | To download this repo | [git-scm.com](https://git-scm.com/downloads) |

Python packages (installed below, listed in `requirements.txt`): [faster-whisper](https://github.com/SYSTRAN/faster-whisper), [NumPy](https://numpy.org), [Pillow](https://pillow.readthedocs.io/), [OpenCV](https://github.com/opencv/opencv-python).

### Skills and plugins

| Plugin | Used for | Install |
|---|---|---|
| [social-media-skills](https://github.com/social-media-skills/skills) by Frank Heijdenrijk (MIT, third party) | Advice on music, hooks, thumbnails and posting | Listed in `.claude/settings.json`, so Claude Code offers it when you trust the folder. Or install it yourself (below). |

```text
/plugin marketplace add social-media-skills/skills
/plugin install social-media-skills@social-media-skills
```

The skills most relevant here: `ai-music-and-sound`, `hook-writer`, `short-form-video-script`, `thumbnail-design`, `youtube-publishing-and-metadata`, `youtube-shorts`, `instagram-reels-publishing`, `caption-writer`. The editing tools work without the plugin. Read a third-party plugin before you install it.

## Install

Windows (PowerShell):

```powershell
winget install Gyan.FFmpeg
```

```powershell
git clone https://github.com/ryanhohnbaum/claude-video-workflow
```

```powershell
cd claude-video-workflow
```

```powershell
py -m venv .venv
```

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

macOS or Linux:

```bash
git clone https://github.com/ryanhohnbaum/claude-video-workflow
cd claude-video-workflow
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Install FFmpeg with your package manager (for example `brew install ffmpeg`). On macOS and Linux, change `python` to `python3` in `.claude/launch.json` if needed. The tools were built and used on Windows; macOS and Linux are untested.

## Use it

Put your takes in `footage/`, open the folder in Claude Code and say:

> Follow CLAUDE.md. My takes are in footage/. Ask me what you need to know, then help me make my first video.

Claude runs these for you. To run them yourself, activate the virtual environment first:

| Step | Command |
|---|---|
| Transcribe all takes | `python tools/transcribe.py` |
| Build the cut editor | `python tools/make_proxies.py` then `python tools/cut_picker.py` |
| Open it | `python tools/serve.py` then http://localhost:8765/cut-picker.html |
| Find filler words | `python tools/fillers.py <clip>` |
| Rough cut and check | `python tools/rough_cut.py videos/<folder>` then `python tools/check_cut.py videos/<folder>` |
| Caption words (then proofread) | `python tools/make_words.py videos/<folder>` |
| Two looks | `python tools/style.py videos/<folder> a` (or `b`) |
| Music | `python tools/music_picker.py` then `python tools/add_music.py videos/<folder>` |
| Thumbnail and subtitles | `python tools/thumbnail.py videos/<folder>` and `python tools/make_srt.py videos/<folder>` |

The first transcription downloads a speech model (over 1 GB).

## Guides
- [The whole process](docs/workflow.md)
- [YouTube: new channel to first upload](docs/youtube.md)
- [Instagram Reels](docs/instagram.md)

## Keep your work private
`.gitignore` leaves out your footage, renders, transcripts, music and images. Check `git status` before you push a fork, because `brand/`, `log/` and each video's `video.json` and `edit.json` can contain your own material.
