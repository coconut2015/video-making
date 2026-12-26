---
name: video-making
description: Use when planning, building, reviewing or rendering an explainer or animated video with Remotion, or when turning a script, narration, talking-head clips or a topic into a finished video. Covers the scene plan, research and sources, animation timed to the narration, art direction, generated narration, sound mix, thumbnails and frame-by-frame quality checks.
---

# Video making

Turn a topic or a script into a finished video. Remotion draws and renders the picture. This skill decides what goes on screen, when it moves, and whether the result is good.

For Remotion code, follow the `remotion:*` skills. They are the authority on the API.

## References

- `references/art-direction.md`: turning an idea into something to see, openings, choosing a look, 3D. Read it before planning scenes.
- `references/visual-rules.md`: composition, focus, camera, transitions, vertical video, captions, sound. Read it before planning scenes.
- `references/scenes.md`: which layout fits which kind of sentence, and how to make it belong to this topic. Read it before planning scenes.
- `references/research.md`: facts, sources, screenshots, photos, logos and rights. Read it before putting any fact or third-party image on screen.
- `references/timing-and-audio.md`: file formats and commands for the scripts. Read it before building.
- `references/thumbnails.md`: thumbnails and covers. Read it only when one is wanted.

## Workflow

### 1. Agree on the brief

Ask in one message, and only for what is not known yet:

- Topic, audience, and the one thing the viewer should remember.
- Length, aspect ratio, language, and where it will be published.
- Voice: recorded narration, talking-head clips, generated voice, or no voice.
- Look: brand colors, fonts, logo, reference videos.
- Material that must appear: recordings, screenshots, photos, quotes.

### 2. Write the script

- Open with the question or the surprise, not with an introduction. The first 3.5 seconds show it.
- One idea per sentence. Write for the ear and read it aloud.
- Prefer sentences that something can happen to on screen: a thing, a number, a comparison, a change.
- Every fact goes into `facts.md` with its source.

### 3. Choose the look and plan the scenes, before any code

Choose the look from `references/art-direction.md` and write it to `look.md`. Then fill in the table:

| Scene | Sentences | Layout | Background | Prop and what it does | Facts needed |
|---|---|---|---|---|---|

Check the table:

- For each scene there is a sentence "the viewer sees [object] do [action] in [place], which shows [idea]".
- A scene covers 2 to 8 sentences. It is not one slide per sentence.
- Every graphic scene has something that belongs to this topic only: a real photo, a screenshot, a real logo, or a prop made for it.
- Every prop carries meaning. If the sentence is just as clear without it, choose another one.
- Neighboring scenes use different layouts and different motion.
- Light and dark scenes alternate.
- With a presenter, the hook, opinions, turning points and the ending stay full screen.

Show the user the look and the table, and wait for agreement before building. Changing a table is cheap. Changing finished scenes is not.

### 4. Research

Collect every item in the "Facts needed" column. If the exact quote, comparable data or usable image cannot be found, change the scene. Never invent it.

### 5. Lock the voice, then build

Final narration comes first, because all timing depends on it. For a generated voice, `scripts/tts.py` writes the sound and the word timestamps. For a recorded one, get word-level timestamps by transcribing it. Then use `scripts/cues.py` to turn spoken phrases into frame numbers. Do not type frame numbers by hand.

Build each scene so that:

- Elements enter 0.15 to 0.3 seconds before their word is spoken.
- After the key word lands, the picture holds for about a second.
- The current item is bright, the rest are dimmed, and the camera goes to the current item.
- At least one review frame is listed, usually 0.3 seconds before the scene ends.

### 6. Review stills, at least two rounds

Render the review frames, build contact sheets with `scripts/sheet.py`, and look at every sheet. Fix, render the changed frames again, and look again. Do not render the full video before the stills pass.

### 7. Render, mix, check

Render the picture, mix with `scripts/mix_audio.py`, join with `scripts/finalize.py`, then compare the video with separately rendered stills using `scripts/audit.py`. Good stills do not prove a good video. Every flagged frame must be explained or fixed.

Watch the motion too: take frames about 0.1 seconds apart across each transition and across the busiest moment of each scene.

## Review checklist

Check every review frame:

1. The subject is large, or cropped by the edge on purpose. There is no small subject in a sea of empty space.
2. The item being spoken about is the brightest, and the camera is near it.
3. There are at most two small labels.
4. Nothing important is behind the captions, the presenter window or a logo.
5. No missing glyphs, bad line breaks or text running out of its box.
6. Numbers, units and quotes match `facts.md`. Sources and required credits are on screen.
7. Cover the props and background. If the frame could now belong to any video, the scene is not finished.
8. Text is readable at phone size.
9. No text overlaps other text or the object it describes, and none touches the edge.
10. With the text hidden, the picture still shows what is going on.

## Honesty

- Numbers and quotes on screen must be traceable to a source.
- Label AI-generated people, voices and realistic scenes as AI-generated.
- Do not imitate a real person's face, voice, name or channel branding. Learn from other creators' techniques, and give the video its own look.
- Say clearly what was not checked.
