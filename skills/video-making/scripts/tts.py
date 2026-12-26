#!/usr/bin/env python3
"""Read a script aloud with a generated voice, and write word timestamps for cues.py and Remotion.

    python tts.py narration.txt voice.wav captions.json [--voice en-US-AriaNeural] [--rate +5%]

Needs the edge-tts package and a network connection: the text is sent to Microsoft's online speech service.
List the voices with: edge-tts --list-voices
Based on an idea from doorlessai/explainer-video (MIT); see THIRD_PARTY_NOTICES.md.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path


def speak(text, voice, rate):
    """Return the MP3 data and a list of (word, start ms, end ms)."""
    try:
        import edge_tts
    except ImportError:
        sys.exit("error: edge-tts is not installed; run: python -m pip install edge-tts")
    sound, words = bytearray(), []
    for chunk in edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary").stream_sync():
        if chunk["type"] == "audio":
            sound += chunk["data"]
        elif chunk["type"] == "WordBoundary":  # times are in units of 100 ns
            words.append((chunk["text"], chunk["offset"] / 10000, (chunk["offset"] + chunk["duration"]) / 10000))
    return bytes(sound), words


def to_captions(text, words):
    """Make Remotion captions, with the punctuation and spacing of the script put back around the words."""
    text = " ".join(text.split())
    captions, pos = [], 0
    for word, start, end in words:
        at = text.find(word, pos)
        if at < 0:
            raise ValueError(f"the voice service reported {word!r}, which is not in the rest of the script")
        gap, pos = text[pos:at], at + len(word)
        # What follows a word without a space (a comma) belongs to it. The rest (space, opening quote) belongs to the next.
        cut = gap.find(" ") if " " in gap else len(gap)
        if captions:
            captions[-1]["text"] += gap[:cut]
            gap = gap[cut:]
        captions.append({"text": gap + word, "startMs": round(start), "endMs": round(end),
                         "timestampMs": round((start + end) / 2), "confidence": None})
    if captions:
        captions[-1]["text"] += text[pos:]
    return captions


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("audio")
    ap.add_argument("captions")
    ap.add_argument("--voice", default="en-US-AriaNeural")
    ap.add_argument("--rate", default="+0%", help="speed change; write a slower one as --rate=-10%%")
    a = ap.parse_args()

    text = Path(a.script).read_text(encoding="utf-8-sig").strip()
    if not text:
        sys.exit(f"error: {a.script} is empty")
    try:
        sound, words = speak(text, a.voice, a.rate)
        captions = to_captions(text, words)
    except Exception as e:  # network, service and voice name errors all end here; never continue without a voice
        sys.exit(f"error: no narration was made: {type(e).__name__}: {e}")
    if not sound or not captions:
        sys.exit("error: the voice service returned no speech")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "-", "-ar", "48000", a.audio], input=sound, check=True)
    with open(a.captions, "w", encoding="utf-8") as f:
        json.dump(captions, f, ensure_ascii=False, indent=2)
    print(f"wrote {a.audio} and {len(captions)} words to {a.captions}, last word ends at {captions[-1]['endMs'] / 1000:.2f} s")


if __name__ == "__main__":
    main()
