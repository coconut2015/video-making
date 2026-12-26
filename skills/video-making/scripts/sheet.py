#!/usr/bin/env python3
"""Build labelled contact sheets from review stills named f_<frame>.png.

    python sheet.py <stills_dir> <keyframes.json> [--fps 30] [--per-sheet 6]

keyframes.json is [["label", frame], ...]. Writes <stills_dir>/sheet_<n>.jpg.
Adapted from howoneai/xiaolin-explainer-packaging (MIT); see THIRD_PARTY_NOTICES.md.
"""
import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

TILE, LABEL, GAP = 960, 44, 10
# Fonts that cover Chinese as well as Latin come first.
FONTS = ["msyh.ttc", "PingFang.ttc", "STHeiti Medium.ttc", "NotoSansCJK-Regular.ttc", "arial.ttf", "DejaVuSans.ttf"]


def load_font():
    for name in FONTS:
        try:
            return ImageFont.truetype(name, 28)
        except OSError:
            continue
    return ImageFont.load_default(28)


def index_stills(folder):
    return {int(p.stem[2:]): p for p in Path(folder).glob("f_*.png") if p.stem[2:].isdigit()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stills")
    ap.add_argument("keyframes")
    ap.add_argument("--fps", type=float, default=30)
    ap.add_argument("--per-sheet", type=int, default=6)
    a = ap.parse_args()

    with open(a.keyframes, encoding="utf-8") as f:
        keyframes = json.load(f)
    stills = index_stills(a.stills)
    missing = [f"{label} (frame {frame})" for label, frame in keyframes if frame not in stills]
    if missing:
        sys.exit("error: not rendered: " + ", ".join(missing))
    if not keyframes:
        sys.exit("error: no keyframes listed")

    font = load_font()
    for old in Path(a.stills).glob("sheet_*.jpg"):
        old.unlink()
    for start in range(0, len(keyframes), a.per_sheet):
        chunk = keyframes[start:start + a.per_sheet]
        images = []
        for _, frame in chunk:
            im = Image.open(stills[frame]).convert("RGB")
            # Fit in a square tile, so vertical video works too.
            im.thumbnail((TILE, TILE), Image.LANCZOS)
            images.append(im)
        cell_w, cell_h = max(i.width for i in images), max(i.height for i in images) + LABEL
        rows = (len(chunk) + 1) // 2
        sheet = Image.new("RGB", (2 * cell_w + 3 * GAP, rows * (cell_h + GAP) + GAP), (24, 24, 28))
        draw = ImageDraw.Draw(sheet)
        for i, ((label, frame), im) in enumerate(zip(chunk, images)):
            x, y = GAP + i % 2 * (cell_w + GAP), GAP + i // 2 * (cell_h + GAP)
            draw.text((x + 6, y + 4), f"{label}  f{frame}  {frame / a.fps:.1f}s", fill=(240, 230, 160), font=font)
            sheet.paste(im, (x, y + LABEL))
        out = Path(a.stills) / f"sheet_{start // a.per_sheet}.jpg"
        sheet.save(out, quality=88)
        print(out)


if __name__ == "__main__":
    main()
