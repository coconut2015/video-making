#!/usr/bin/env python3
"""Turn spoken phrases into frame numbers.

    python cues.py captions.json cues.request.json out.json

captions.json is a list of Remotion captions: {"text", "startMs", "endMs", ...}.
See references/timing-and-audio.md for the request format.
"""
import json
import sys
import unicodedata


def normalize(text):
    """Keep only letters, marks and digits, so spacing, case and punctuation do not matter."""
    text = unicodedata.normalize("NFKC", text).casefold()
    return "".join(c for c in text if unicodedata.category(c)[0] in "LMN")


def index_captions(captions):
    """Return the joined spoken text, and the start time in seconds of each character."""
    text, times = [], []
    for cap in captions:
        chars = normalize(cap["text"])
        start, end = cap["startMs"] / 1000, cap["endMs"] / 1000
        for i, char in enumerate(chars):
            text.append(char)
            times.append(start + (end - start) * i / len(chars))
    return "".join(text), times


def find_phrase(text, phrase, nth=1):
    key = normalize(phrase)
    if not key:
        raise ValueError(f"phrase {phrase!r} has no letters or digits")
    if nth < 1:
        raise ValueError(f"nth must be 1 or more, got {nth}")
    pos = -1
    for count in range(nth):
        pos = text.find(key, pos + 1)
        if pos < 0:
            raise ValueError(f"phrase {phrase!r} is spoken {count} time(s), but number {nth} was requested")
    return pos


def resolve(captions, request):
    fps = request["fps"]
    text, times = index_captions(captions)
    out = {}
    for cue in request["cues"]:
        if cue["id"] in out:
            raise ValueError(f"duplicate cue id {cue['id']!r}")
        spoken = times[find_phrase(text, cue["phrase"], cue.get("nth", 1))]
        seconds = max(0.0, spoken - cue.get("lead", 0.2) + cue.get("offset", 0.0))
        out[cue["id"]] = {"frame": round(seconds * fps), "seconds": round(seconds, 3)}
    return out


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as f:
        captions = json.load(f)
    with open(sys.argv[2], encoding="utf-8") as f:
        request = json.load(f)
    try:
        cues = resolve(captions, request)
    except ValueError as e:
        sys.exit(f"error: {e}")
    with open(sys.argv[3], "w", encoding="utf-8") as f:
        json.dump(cues, f, ensure_ascii=False, indent=2)
    print(f"wrote {len(cues)} cues to {sys.argv[3]}")


if __name__ == "__main__":
    main()
