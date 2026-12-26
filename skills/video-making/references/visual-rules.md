# Visual rules

Numbers assume 1920x1080. Scale them for other sizes. They are starting points; break one on purpose, not by accident.

## One spoken idea, one visual action

The picture is a camera moving through a space while someone talks. It is not a slide deck.

- A scene stays for several sentences. Within it, each noun, number or comparison causes one change: something enters, lights up, gets crossed out, or the camera moves to it.
- The change lands on the word.
- The focus shifts about every 2 to 4 seconds. Movement eases in and out and stops on the new subject.
- Abstract ideas get a concrete object. A line of text alone on screen is rare.

## Six composition rules

1. **Big.** The subject fills at least 60% of the width or 55% of the height. In about a third of the graphic scenes it is cropped by the edge.
2. **Alternate light and dark.** Put one light scene after every two or three dark ones. One mood throughout feels heavy.
3. **Place the presenter window on purpose.** A circle in a bottom corner suits full pages. A tall rounded rectangle on one side suits panels. It never covers data.
4. **At most two small labels per frame.**
5. **One focus.** The current item is bright. Others are dimmed and slightly blurred.
6. **Stay close.** Pan from item to item rather than returning to the full view. Pull back when the relationship between all items is the point.

## Motion

- Vary entrances: slide with a slight overshoot, card flip, hard slam, fly in from outside. Never fade everything in together.
- Numbers count up in about 0.8 seconds.
- Highlighter strokes sweep left to right, line by line. Underlines and circles draw themselves.
- Reveal a chart line only as far as the narration has got.
- Keep a very slight drift so that a held frame is not dead. Title cards stay still.
- All motion comes from the frame number. No CSS animations or random values that change between renders.

## Transitions

Default to a hard cut. Animate roughly one change in seven, where the subject really changes:

| Transition | Length | Use |
|---|---|---|
| Whip pan | 0.35 s | Between two scenes of equal weight |
| Zoom through | 0.5 s | From presenter or title into a scene |
| Push | 0.45 s | From a scene back to the presenter |
| Light flash | 0.55 s | Into or out of real footage |
| Glitch | 0.3 s | A reversal or "that was wrong" |

## Vertical video

Compose vertical video again. Never crop or letterbox the wide version.

| Size | Keep text and subjects within | Arrangement |
|---|---|---|
| 1920x1080 | x 96 to 1824, y 72 to 988 | Side by side, wide timelines and maps |
| 1080x1920 | x 72 to 1008, y 140 to 1700 | Stacked: headline, subject, detail, captions |

- Turn wide bar charts into horizontal bars, and lay long objects diagonally.
- The platform's own buttons cover the bottom and the right edge. Put captions above y = 1700.
- When both sizes are needed, make one composition for each, sharing the data and the cues, and review both.

## Color and type

- Choose the look from the tone of the story, not from the industry: playful, documentary, investigative, technical, classroom.
- One look sets background, material, fonts, colors and motion together. Fix it before building, and compare two or three candidates with real scenes when unsure.
- One background family, one accent for "look here", one heavy display font, one readable text font, and a narrow bold font for numbers.
- Check that the fonts cover the language, and that their license allows the use.

## Captions

- Bottom center, high contrast, one line where possible: about 19 characters for Chinese, about 42 for English.
- Break at punctuation or between phrases.
- In wide video, reserve the band from y = 900 to 970. No subject, label or source line goes there.

## Sound

- Voice about -20 dBFS RMS. Music 12 to 16 dB below the voice while someone speaks, higher in pauses. Effects at least 20 dB below the voice on average.
- An effect marks a visible event. Not every movement needs one.
- Match the sound to the material: `paper` for a page, `marker` for a highlight, `key` for typing, `stamp` for a verdict, `impact` for a large reveal, `riser` for the second before it.
- Finished file: -16 LUFS, true peak -1.5 dBTP. Use the platform's own target if it has one, for example `--lufs -14` for YouTube.
