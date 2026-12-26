# Timing, review and audio

The scripts need Python 3 with NumPy and Pillow, and FFmpeg 7 or newer on the PATH. Rendering needs Node.js. Run the commands from the video project; `<skill>` is this skill's folder.

## Generated narration

`tts.py` reads a text file aloud and writes the word timestamps in the format used below. It needs one more package:

```bash
python -m pip install edge-tts
python <skill>/scripts/tts.py narration.txt public/voice.wav captions.json --voice en-US-AriaNeural --rate=-5%
```

- `edge-tts --list-voices` lists the voices, in many languages. Let the user choose from two or three short samples.
- It needs no key and costs nothing, but it is an unofficial client of Microsoft's online service. The whole text is sent there, so ask before using it for private material. It can stop working, and it comes with no license for publishing. Tell the user this before using it in a published video, and offer a recorded voice or a licensed service instead.
- On an error it stops and writes nothing. It never replaces the voice with silence.
- To change a word, edit the text and run it again. Then run `cues.py` again, because all times may move.
- If a name is spoken wrongly, spell it as it sounds in the text file, and correct it in the captions shown on screen.

## Cues: from spoken phrase to frame

`cues.py` reads word timestamps in Remotion's `Caption` format, a JSON list of `{"text", "startMs", "endMs", ...}`. The `remotion:remotion-captions` skill explains how to make it. Write `cues.request.json`:

```json
{
  "fps": 30,
  "cues": [
    {"id": "moon", "phrase": "the moon", "lead": 0.2},
    {"id": "moon2", "phrase": "the moon", "nth": 2, "offset": 0.5}
  ]
}
```

```bash
python <skill>/scripts/cues.py captions.json cues.request.json src/cues.json
```

The output maps each id to `{"frame", "seconds"}`. Import it in the composition. `lead` (default 0.2 s) starts the motion before the word, and `offset` moves it later. Case, spaces and punctuation are ignored, and phrases may cross caption entries. A phrase that is missing stops the script, so a changed script cannot silently break the timing.

If the captions hold whole phrases rather than words, the position inside an entry is estimated from its length. Use word timestamps when accuracy matters.

## Stills and contact sheets

List the review frames in `keyframes.json` as `[["label", frame], ...]`. Bundle once, then render each frame as `f_<frame>.png`:

```bash
npx remotion bundle
npx remotion still build Main stills/f_00120.png --frame=120
python <skill>/scripts/sheet.py stills keyframes.json --fps 30
```

The script fails if a listed frame was not rendered.

## Sound mix

`mix_audio.py` reads `mix.json`. Times are in seconds, and paths are relative to that file:

```json
{
  "duration": 62.5,
  "voice": [{"src": "public/voice.wav", "start": 0}],
  "music": [{"src": "public/bed.mp3", "start": 0, "end": 62.5, "under_voice_db": -14, "alone_db": -6}],
  "sfx": [{"name": "whoosh", "at": 3.2}, {"src": "public/click.wav", "at": 7.0, "gain_db": -26}]
}
```

- Cue times count from the start of the voice file. Keep `start` at 0, or add the same delay in the composition, in the captions and to the effects.
- Each voice file is leveled to -20 dBFS RMS. Music levels are relative to the voice, and music is lowered automatically while someone speaks. It loops when it is too short.
- Built-in effects: `whoosh`, `swish`, `pop`, `ding`, `marker`, `buzz`, `click`, `key`, `tick`, `paper`, `shutter`, `stamp`, `impact`, `riser`. A riser ends at its `at` time; the others start there or just before it.
- Built-in music: use `"name"` instead of `"src"`, with `calm`, `warm`, `pulse` or `drone`. It is simple background sound, good for drafts and quiet videos. Use a licensed track when the music matters.
- Built-in effects and music are synthesized, so there is nothing to license.
- Effects are timed to the cue. Take the times from `src/cues.json`.

## Finish

```bash
npx remotion render build Main video.mp4 --muted
python <skill>/scripts/mix_audio.py mix.json mix.wav
python <skill>/scripts/finalize.py video.mp4 mix.wav final.mp4
python <skill>/scripts/audit.py video.mp4 stills
```

- `finalize.py` sets the loudness in two passes, then decodes the whole file and measures it again. It fails if the picture and sound differ in length by more than 0.25 s.
- `audit.py` compares each `f_<frame>.png` with the same frame of the video and exits with an error if any block of the image differs strongly. Besides the review frames, render an extra still about every 3 seconds for it. It also lists black parts, and parts where nothing moves for 4 seconds (`--hold` changes this). These do not count as errors, but look at each one.
