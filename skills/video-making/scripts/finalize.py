#!/usr/bin/env python3
"""Join picture and sound, set the loudness, and check the result.

    python finalize.py <video.mp4> <mix.wav> <out.mp4> [--lufs -16] [--peak -1.5]
"""
import argparse
import json
import subprocess
import sys


def loudness(path, target):
    """Measure loudness with FFmpeg's loudnorm filter."""
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", target + ":print_format=json",
                          "-f", "null", "-"], stderr=subprocess.PIPE, check=True, encoding="utf-8", errors="replace").stderr
    return json.loads(log[log.rindex("{"):log.rindex("}") + 1])


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         stdout=subprocess.PIPE, check=True, encoding="utf-8").stdout
    return float(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("audio")
    ap.add_argument("out")
    ap.add_argument("--lufs", type=float, default=-16)
    ap.add_argument("--peak", type=float, default=-1.5)
    a = ap.parse_args()

    v, s = duration(a.video), duration(a.audio)
    if abs(v - s) > 0.25:
        sys.exit(f"error: the picture is {v:.2f} s but the sound is {s:.2f} s")

    target = f"loudnorm=I={a.lufs}:TP={a.peak}:LRA=11"
    m = loudness(a.audio, target)
    if m["input_i"] == "-inf":
        sys.exit("error: the sound is silent")
    second = (f"{target}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
              f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-i", a.audio, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", second, "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out], check=True)

    errors = subprocess.run(["ffmpeg", "-v", "error", "-i", a.out, "-f", "null", "-"],
                            stderr=subprocess.PIPE, check=True, encoding="utf-8", errors="replace").stderr.strip()
    if errors:
        sys.exit(f"error: {a.out} does not decode cleanly:\n{errors}")
    r = loudness(a.out, target)
    print(f"wrote {a.out}: {duration(a.out):.2f} s, {r['input_i']} LUFS, true peak {r['input_tp']} dBTP")
    if abs(float(r["input_i"]) - a.lufs) > 1:
        print(f"warning: the loudness is more than 1 LU away from {a.lufs}")


if __name__ == "__main__":
    main()
