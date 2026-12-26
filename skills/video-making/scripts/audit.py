#!/usr/bin/env python3
"""Compare a rendered video with separately rendered stills named f_<frame>.png.

    python audit.py <video.mp4> <stills_dir> [--threshold 38] [--hold 4]

Finds frames that look right as a still but wrong in the video. Exits with 1 if any frame is flagged,
and writes <stills_dir>/flagged.jpg with video on the left and still on the right.
Also lists stretches where the picture is black or does not change, which may be intended.
Adapted from howoneai/xiaolin-explainer-packaging (MIT); see THIRD_PARTY_NOTICES.md.
"""
import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

BLOCKS = 48  # blocks along the longer side


def extract(video, frames, folder):
    """Write the given frame numbers (sorted) as PNG files. Returns their paths, in order."""
    script = Path(folder) / "select.txt"
    # A filter file avoids the command line length limit when there are many frames.
    script.write_text("select='" + "+".join(f"eq(n,{n})" for n in frames) + "'", encoding="utf-8")
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-/filter:v", str(script), "-fps_mode", "passthrough",
                    str(Path(folder) / "v_%05d.png")], check=True)
    return sorted(Path(folder).glob("v_*.png"))


def still_parts(video, hold):
    """Return the black stretches, and those of at least `hold` seconds without change, as (kind, start, end text)."""
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-an", "-vf",
                          f"blackdetect=d=0.5,freezedetect=n=-60dB:d={hold}", "-f", "null", "-"],
                         stderr=subprocess.PIPE, check=True, encoding="utf-8", errors="replace").stderr
    parts = [("black", float(a), f"{float(b):.1f} s") for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", log)]
    starts, ends = (re.findall(rf"freeze_{x}: ([\d.]+)", log) for x in ("start", "end"))
    ends = [f"{float(e):.1f} s" for e in ends] + ["the end"] * (len(starts) - len(ends))
    return parts + [("no change", float(a), b) for a, b in zip(starts, ends)]


def block_max(a, b):
    """Largest mean difference (0 to 255) of any block between two images."""
    w, h = a.size
    size = max(1, max(w, h) // BLOCKS)
    diff = np.abs(np.asarray(a, np.float32) - np.asarray(b, np.float32)).mean(2)
    diff = diff[:h // size * size, :w // size * size]
    return float(diff.reshape(h // size, size, w // size, size).mean((1, 3)).max())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("stills")
    ap.add_argument("--threshold", type=float, default=38)
    ap.add_argument("--hold", type=float, default=4, help="report a picture that does not change for this many seconds")
    a = ap.parse_args()

    stills = {int(p.stem[2:]): p for p in Path(a.stills).glob("f_*.png") if p.stem[2:].isdigit()}
    if not stills:
        sys.exit(f"error: no f_<frame>.png files in {a.stills}")
    frames = sorted(stills)
    flagged, worst = [], 0.0
    with tempfile.TemporaryDirectory() as tmp:
        extracted = extract(a.video, frames, tmp)
        if len(extracted) != len(frames):
            sys.exit(f"error: the video has only {len(extracted)} of the {len(frames)} requested frames")
        for frame, path in zip(frames, extracted):
            v, s = Image.open(path).convert("RGB"), Image.open(stills[frame]).convert("RGB")
            if v.size != s.size:
                sys.exit(f"error: frame {frame}: video is {v.size}, still is {s.size}")
            score = block_max(v, s)
            worst = max(worst, score)
            if score > a.threshold:
                flagged.append((score, frame, v, s))

    print(f"compared {len(frames)} frames, flagged {len(flagged)}, largest block difference {worst:.1f}")
    for kind, start, end in still_parts(a.video, a.hold):
        print(f"  {kind} from {start:.1f} s to {end}: check that this is intended")
    report = Path(a.stills) / "flagged.jpg"
    report.unlink(missing_ok=True)
    if not flagged:
        return
    flagged.sort(key=lambda r: -r[0])
    for score, frame, _, _ in flagged:
        print(f"  frame {frame}: {score:.1f}")
    rows = []
    for score, frame, v, s in flagged[:8]:
        v.thumbnail((640, 640))
        s.thumbnail((640, 640))
        row = Image.new("RGB", (v.width * 2, v.height + 20))
        row.paste(v, (0, 20))
        row.paste(s, (v.width, 20))
        ImageDraw.Draw(row).text((4, 4), f"frame {frame}: video | still, difference {score:.0f}", fill="yellow")
        rows.append(row)
    out = Image.new("RGB", (rows[0].width, sum(r.height for r in rows)))
    y = 0
    for row in rows:
        out.paste(row, (0, y))
        y += row.height
    out.save(report, quality=88)
    print(f"see {report}")
    sys.exit(1)


if __name__ == "__main__":
    main()
