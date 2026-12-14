# The whole process

## 1. Plan and film
- Write short scripts with a question as the hook, on your own expertise. Use them as a guide, not a teleprompter.
- A simple setup: phone on a stand at eye level, vertical, 4K, 30 fps; one main light; a small light to fill shadows; a warm light behind you; an uncluttered background with one thing that never moves (useful if you need to correct a zoom).
- Don't move the camera or zoom during a take. Pause between takes.
- Copy the files into `footage/`.

## 2. Choose the lines
Transcribe, make preview copies and open the cut editor (see the README). Drag lines into order, play the whole cut, press **Copy my cuts** and paste it to Claude. Changes left in the browser and not copied can be lost.

## 3. Edit
- `edit.json` lists the pieces as `["clip", start, end]`. A fourth value is a reference time for a take where the phone zoomed; set `TEMPLATE` in `tools/rough_cut.py` to something in your frame that never moves.
- Cut on the sound, leaving a small margin so word endings aren't clipped.
- Check sync and background jumps with `check_cut.py`, then re-transcribe to make sure no words were lost.
- Proofread `words.json`, especially names and numbers.

## 4. Style and review
Make two versions. Watch each one all the way through, say what is wrong in plain words, and have Claude log each correction in `log/edit-notes.md`.

Editing choices worth trying: keep your face on screen most of the time; cut as little as possible; no needless zooms or reframing; one clean caption style, clear of your face and the app buttons; cutaways only where they match what is being said.

## 5. Music, cover, subtitles
- Choose tracks licensed for your platform (for example [Mixkit](https://mixkit.co/free-stock-music/), [license](https://mixkit.co/license/)). Audition them in the music picker and keep your voice clearly on top.
- Add music to one version only, so you have something to compare.
- Pick a calm frame for the thumbnail and keep the hook large.
- Make `subtitles.srt` for upload.

## 6. Before publishing
Watch the final file, verify every claim, check rights for any covers, photos and music, then publish it yourself.

## 7. Rhythm
Two or three posts a week beats four at once. Reply to comments in the first hour. After two weeks, use each platform's analytics to choose hook style, length and look.
