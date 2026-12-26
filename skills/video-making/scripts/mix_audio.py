#!/usr/bin/env python3
"""Mix voice, music and sound effects into a WAV file.

    python mix_audio.py mix.json mix.wav

See references/timing-and-audio.md for the format of mix.json.
Adapted from howoneai/xiaolin-explainer-packaging and doorlessai/explainer-video (both MIT);
see THIRD_PARTY_NOTICES.md.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

SR = 48000
VOICE_DB = -20.0


def gain(db):
    return 10 ** (db / 20)


def load(path):
    """Decode any audio or video file to float stereo."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         stdout=subprocess.PIPE, check=True).stdout
    audio = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    if not len(audio) or not np.any(audio):
        sys.exit(f"error: {path} is silent or empty")
    return audio


def active(audio, window=0.02, below_peak_db=-35):
    """True for each sample where the signal is present, so that pauses do not count as sound."""
    size = int(window * SR)
    count = -(-len(audio) // size)
    mono = np.pad(np.abs(audio).max(1), (0, count * size - len(audio)))
    level = np.sqrt((mono.reshape(count, size) ** 2).mean(1))
    return np.repeat(level > level.max() * gain(below_peak_db), size)[:len(audio)]


def rms(audio):
    return float(np.sqrt(np.mean(audio[active(audio)] ** 2)))


def fade(audio, fade_in, fade_out):
    """Fade the ends in place, and return the same array."""
    n = min(int(fade_in * SR), len(audio))
    audio[:n] *= np.linspace(0, 1, n, dtype=np.float32)[:, None]
    n = min(int(fade_out * SR), len(audio))
    audio[len(audio) - n:] *= np.linspace(1, 0, n, dtype=np.float32)[:, None]
    return audio


def add(track, audio, start):
    """Add audio at a time in seconds, cutting off what falls outside the track."""
    i = round(start * SR)
    if i < 0:
        audio, i = audio[-i:], 0
    n = min(len(audio), len(track) - i)
    if n > 0:
        track[i:i + n] += audio[:n]


def loop(audio, length, crossfade=1.5):
    """Repeat audio to the given number of samples, with a crossfade at each join."""
    out = np.zeros((length, 2), np.float32)
    x = min(int(crossfade * SR), len(audio) // 4)
    pos = 0
    while pos < length:
        piece = audio.copy()
        if pos:
            piece[:x] *= np.linspace(0, 1, x, dtype=np.float32)[:, None]
        if pos + len(audio) < length:
            piece[len(piece) - x:] *= np.linspace(1, 0, x, dtype=np.float32)[:, None]
        n = min(len(piece), length - pos)
        out[pos:pos + n] += piece[:n]
        pos += len(audio) - x
    return out


# Synthesized effects. Each returns a mono signal; levels are set by the caller.

def _noise(seconds):
    return np.random.default_rng(7).standard_normal(int(seconds * SR))


def _smooth(x, n):
    return np.convolve(x, np.ones(n) / n, "same")


def _decay(n, tau):
    return np.exp(-np.arange(n) / (tau * SR))


def whoosh(seconds=0.42):
    x = _noise(seconds)
    rise = np.linspace(0, 1, len(x))
    return (_smooth(x, 60) * 4 * (1 - rise) + _smooth(x, 8) * rise) * np.sin(np.pi * rise) ** 2


def swish():
    return whoosh(0.28)


def pop():
    n = int(0.09 * SR)
    return np.sin(2 * np.pi * np.cumsum(np.linspace(380, 980, n)) / SR) * _decay(n, 0.025)


def ding():
    n = int(0.7 * SR)
    t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * t) * 0.6 ** i for i, f in enumerate((1318.5, 1975.5, 2637))) * _decay(n, 0.22)


def marker():
    x = _noise(0.5)
    p = np.linspace(0, 1, len(x))
    return _smooth(x, 6) * (0.6 + 0.4 * np.sin(2 * np.pi * 4.5 * p)) * np.sin(np.pi * p)


def buzz():
    n = int(0.32 * SR)
    return np.sign(np.sin(2 * np.pi * 150 * np.arange(n) / SR)) * _decay(n, 0.15)


def click():
    n = int(0.045 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1850 * t) * 0.65 + np.sin(2 * np.pi * 3400 * t) * 0.35) * _decay(n, 0.008)


def key():
    x = _noise(0.055)
    return (_smooth(x, 5) - _smooth(x, 40)) * _decay(len(x), 0.006)


def tick():
    n = int(0.032 * SR)
    return np.sin(2 * np.pi * 2450 * np.arange(n) / SR) * _decay(n, 0.005)


def paper():
    x = _noise(0.19)
    p = np.linspace(0, 1, len(x))
    return (_smooth(x, 4) - _smooth(x, 30)) * np.exp(-(p - 0.22) ** 2 / 0.035)


def shutter():
    x = _noise(0.12)
    late = int(0.042 * SR)
    out = x * _decay(len(x), 0.006)
    out[late:] += x[late:] * _decay(len(x) - late, 0.006)
    return out


def stamp():
    x = _noise(0.26)
    t = np.arange(len(x)) / SR
    pitch = np.cumsum(65 + 180 * np.exp(-t * 38)) / SR
    return np.tanh(1.4 * (np.sin(2 * np.pi * pitch) * _decay(len(x), 0.06) + x * _decay(len(x), 0.01) * 0.3))


def impact():
    x = _noise(0.6)
    t = np.arange(len(x)) / SR
    pitch = np.cumsum(44 + 125 * np.exp(-t * 19)) / SR
    return np.tanh(1.3 * (np.sin(2 * np.pi * pitch) * _decay(len(x), 0.16) + x * _decay(len(x), 0.012) * 0.2))


def riser():
    x = _noise(0.9)
    p = np.linspace(0, 1, len(x))
    tone = np.sin(2 * np.pi * np.cumsum(140 * 4.2 ** p ** 1.7) / SR)
    return (tone * 0.55 + _smooth(x, 8) * 0.5 * p) * p ** 1.8


# name: (function, peak level in dBFS, seconds before the cue at which the sound starts)
SFX = {"whoosh": (whoosh, -16, 0.15), "swish": (swish, -20, 0.1), "pop": (pop, -17, 0), "ding": (ding, -19, 0),
       "marker": (marker, -24, 0), "buzz": (buzz, -22, 0), "click": (click, -20, 0), "key": (key, -22, 0),
       "tick": (tick, -24, 0), "paper": (paper, -20, 0.04), "shutter": (shutter, -20, 0), "stamp": (stamp, -14, 0),
       "impact": (impact, -12, 0), "riser": (riser, -18, 0.9)}

# Synthesized music. name: (seconds per chord, level of the plucked notes, chords in Hz)
BEDS = {
    "calm": (4.8, 0, [(130.81, 196.0, 246.94, 293.66), (110.0, 164.81, 220.0, 261.63)]),
    "warm": (3.2, 0.3, [(261.63, 329.63, 392.0, 493.88), (220.0, 261.63, 329.63, 392.0),
                        (174.61, 220.0, 261.63, 329.63), (196.0, 246.94, 293.66, 392.0)]),
    "pulse": (3.2, 0.5, [(110.0, 164.81, 220.0, 246.94), (87.31, 130.81, 174.61, 220.0), (98.0, 146.83, 196.0, 246.94)]),
    "drone": (4.8, 0, [(73.42, 110.0, 146.83, 220.0), (65.41, 98.0, 146.83, 196.0)]),
}


def bed(name, length):
    """Synthesize quiet background music with the given number of samples."""
    if name not in BEDS:
        sys.exit(f"error: unknown music {name!r}; use one of {', '.join(BEDS)}")
    seconds, pluck, chords = BEDS[name]
    bar, blend = int(seconds * SR), int(0.8 * SR)
    t = np.arange(bar + blend) / SR
    # Each chord fades in while the one before it fades out.
    shape = np.minimum(1, np.minimum(np.arange(len(t)), np.arange(len(t))[::-1]) / blend)
    out = np.zeros((length + len(t), 2), np.float32)
    bars = []
    for chord in chords:
        left = sum(np.sin(2 * np.pi * f * t) for f in chord) / 4 * shape
        right = sum(np.sin(2 * np.pi * f * (1.0025 if i % 2 else 0.9975) * t) for i, f in enumerate(chord)) / 4 * shape
        for step in range(8 if pluck else 0):
            at = step * bar // 8
            n = bar // 8
            note = np.sin(2 * np.pi * chord[step % 4] * 2 * t[:n]) * _decay(n, 0.1) * np.minimum(1, t[:n] / 0.004) * pluck
            left[at:at + n] += note * (1 if step % 2 else 0.6)
            right[at:at + n] += note * (0.6 if step % 2 else 1)
        bars.append(np.stack([left, right], 1).astype(np.float32))
    for i, start in enumerate(range(0, length, bar)):
        out[start:start + len(t)] += bars[i % len(bars)]
    return out[:length]


def effect(item, base):
    """Return the stereo effect and the time at which it starts."""
    if "src" in item:
        return load(base / item["src"]) * gain(item.get("gain_db", -20)), item["at"]
    if item["name"] not in SFX:
        sys.exit(f"error: unknown effect {item['name']!r}; use one of {', '.join(SFX)}")
    make, peak_db, early = SFX[item["name"]]
    mono = make()
    mono = (mono / np.abs(mono).max() * gain(peak_db + item.get("gain_db", 0))).astype(np.float32)
    return fade(np.stack([mono, mono], 1), 0.002, 0.005), item["at"] - early


def mix(config, base):
    length = round(config["duration"] * SR)
    voice, music, sfx = (np.zeros((length, 2), np.float32) for _ in range(3))

    for item in config.get("voice", []):
        audio = load(base / item["src"])
        audio *= gain(VOICE_DB + item.get("gain_db", 0)) / rms(audio)
        add(voice, fade(audio, 0.01, 0.02), item["start"])
    speaking = active(voice) if np.any(voice) else np.zeros(length, bool)

    # Hold through short pauses, then smooth, so the music does not pump between words.
    hold = int(0.6 * SR)
    count = np.cumsum(np.pad(speaking.astype(np.int64), (hold, hold)))
    near = (count[2 * hold:] - count[:-2 * hold]) > 0
    ramp = int(0.25 * SR)
    total = np.cumsum(np.pad(near.astype(np.float64), (ramp + 1, ramp), mode="edge"))
    duck = ((total[2 * ramp + 1:] - total[:-2 * ramp - 1]) / (2 * ramp + 1)).astype(np.float32)[:length]
    duck = np.pad(duck, (0, length - len(duck)), mode="edge")

    for item in config.get("music", []):
        start, end = round(item["start"] * SR), min(length, round(item["end"] * SR))
        if not 0 <= start < end:
            sys.exit(f"error: music {item.get('src') or item['name']} has no length inside the video")
        audio = load(base / item["src"]) if "src" in item else bed(item["name"], end - start)
        audio = loop(audio * (gain(VOICE_DB) / rms(audio)), end - start)
        under, alone = item.get("under_voice_db", -14), item.get("alone_db", -6)
        audio *= 10 ** ((alone + (under - alone) * duck[start:end]) / 20)[:, None]
        music[start:end] += fade(audio, item.get("fade_in", 0.6), item.get("fade_out", 0.8))

    for item in config.get("sfx", []):
        add(sfx, *effect(item, base))

    if speaking.any():
        level = lambda x: 20 * np.log10(np.sqrt(np.mean(x[speaking] ** 2)) + 1e-9)
        print(f"dBFS RMS while speaking: voice {level(voice):.1f}, music {level(music):.1f}, effects {level(sfx):.1f}")
    out = voice + music + sfx
    peak = float(np.abs(out).max())
    if peak > 0.95:
        out *= 0.95 / peak
        print(f"peak was {peak:.2f}, lowered the whole mix to 0.95")
    return out


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    path = Path(sys.argv[1])
    with open(path, encoding="utf-8") as f:
        config = json.load(f)
    out = mix(config, path.resolve().parent)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-",
                    "-c:a", "pcm_s24le", sys.argv[2]], input=out.astype(np.float32).tobytes(), check=True)
    print(f"wrote {sys.argv[2]}, {len(out) / SR:.2f} s")


if __name__ == "__main__":
    main()
