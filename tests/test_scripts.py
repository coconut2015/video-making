"""Run from the repo root: python -m unittest discover tests"""
import json
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from unittest import mock

import numpy as np
from PIL import Image

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "video-making" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import commons_photo  # noqa: E402
import cues  # noqa: E402
import mix_audio  # noqa: E402

SR = mix_audio.SR


def run(script, *args):
    return subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)], capture_output=True,
                          encoding="utf-8", errors="replace")


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], check=True)


def write_tone(path, seconds, frequency=440, amplitude=0.1):
    t = np.arange(int(seconds * SR)) / SR
    data = (np.sin(2 * np.pi * frequency * t) * amplitude * 32767).astype("<i2")
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes(data.tobytes())


def db(audio):
    return 20 * np.log10(np.sqrt(np.mean(audio ** 2)) + 1e-9)


class TempDirTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)


class CuesTest(unittest.TestCase):
    CAPTIONS = [{"text": "The", "startMs": 1000, "endMs": 1200}, {"text": " Moon,", "startMs": 1200, "endMs": 1600},
                {"text": " and the", "startMs": 2000, "endMs": 2600}, {"text": " moon!", "startMs": 2600, "endMs": 3000}]

    def resolve(self, captions=None, **cue):
        return cues.resolve(captions or self.CAPTIONS, {"fps": 30, "cues": [{"id": "a", **cue}]})["a"]

    def test_phrase_across_entries_ignores_case_and_punctuation(self):
        self.assertEqual(self.resolve(phrase="the moon", lead=0), {"frame": 30, "seconds": 1.0})

    def test_default_lead_and_offset(self):
        self.assertEqual(self.resolve(phrase="moon")["seconds"], 1.0)
        self.assertEqual(self.resolve(phrase="moon", offset=0.5)["seconds"], 1.5)

    def test_second_occurrence(self):
        self.assertEqual(self.resolve(phrase="moon", nth=2, lead=0)["seconds"], 2.6)

    def test_chinese_position_inside_an_entry(self):
        captions = [{"text": "今天，月亮", "startMs": 0, "endMs": 4000}]
        self.assertEqual(self.resolve(captions, phrase="月亮", lead=0)["seconds"], 2.0)

    def test_never_before_the_start(self):
        captions = [{"text": "Hi", "startMs": 50, "endMs": 200}]
        self.assertEqual(self.resolve(captions, phrase="hi")["frame"], 0)

    def test_bad_requests_are_errors(self):
        for cue in ({"phrase": "sun"}, {"phrase": "moon", "nth": 3}, {"phrase": "moon", "nth": 0}, {"phrase": "?!"}):
            with self.subTest(cue), self.assertRaises(ValueError):
                self.resolve(**cue)

    def test_duplicate_id_is_an_error(self):
        with self.assertRaises(ValueError):
            cues.resolve(self.CAPTIONS, {"fps": 30, "cues": [{"id": "a", "phrase": "moon"}] * 2})


class LicenseTest(unittest.TestCase):
    def test_free(self):
        for name in ("Public domain", "CC0", "CC BY 4.0", "CC BY-SA 3.0", "CC BY-SA 2.0 de", "PD-old"):
            self.assertTrue(commons_photo.is_free(name), name)

    def test_not_free(self):
        for name in ("CC BY-NC 4.0", "CC BY-ND 4.0", "CC BY-NC-SA 3.0", "CC BY-SA-NC 3.0", "Fair use", "GFDL", ""):
            self.assertFalse(commons_photo.is_free(name), name)


class CommonsReplyTest(unittest.TestCase):
    GOOD = {"query": {"pages": [{"title": "File:A.jpg"}]}}
    ERROR = {"error": {"code": "ratelimited", "info": "Too many requests"}}

    def query(self, *replies):
        with mock.patch.object(commons_photo, "fetch", side_effect=[json.dumps(r) for r in replies]), \
                mock.patch.object(commons_photo.time, "sleep"):
            return commons_photo.query(800, titles="File:A.jpg")

    def test_bad_reply_is_tried_again(self):
        for bad in ({"batchcomplete": True}, self.ERROR):
            with self.subTest(bad):
                self.assertEqual(self.query(bad, self.GOOD), self.GOOD["query"]["pages"])

    def test_lasting_error_is_not_reported_as_no_results(self):
        with self.assertRaisesRegex(SystemExit, "Too many requests"):
            self.query(self.ERROR, self.ERROR, self.ERROR)

    def test_no_results(self):
        self.assertEqual(self.query({}, {}, {}), [])


class MixTest(TempDirTest):
    def mix(self, **config):
        return mix_audio.mix(config, self.dir)

    def test_music_is_lowered_under_the_voice(self):
        write_tone(self.dir / "voice.wav", 2)
        write_tone(self.dir / "bed.wav", 3, 200)
        music = {"src": "bed.wav", "start": 0, "end": 10, "under_voice_db": -14, "alone_db": -6}
        voice = {"src": "voice.wav", "start": 4}
        both = self.mix(duration=10, voice=[voice], music=[music])
        only_voice = self.mix(duration=10, voice=[voice])
        bed = both - only_voice
        self.assertEqual(len(both), 10 * SR)
        self.assertAlmostEqual(db(only_voice[int(4.1 * SR):int(5.9 * SR)]), -20, delta=0.3)
        self.assertAlmostEqual(db(bed[int(4.5 * SR):int(5.5 * SR)]), -34, delta=0.5)
        self.assertAlmostEqual(db(bed[int(1.0 * SR):int(1.3 * SR)]), -26, delta=0.5)

    def test_short_music_loops_without_a_gap(self):
        write_tone(self.dir / "bed.wav", 2, 200)
        out = self.mix(duration=9, music=[{"src": "bed.wav", "start": 0, "end": 9}])
        levels = [db(out[i:i + SR // 10]) for i in range(SR, 8 * SR, SR // 10)]
        self.assertGreater(min(levels), -34)

    def test_effect_lands_on_its_cue(self):
        out = self.mix(duration=3, sfx=[{"name": "pop", "at": 2.0}])
        self.assertFalse(np.any(out[:2 * SR]))
        self.assertGreater(np.abs(out[2 * SR:2 * SR + 5000]).max(), 0.05)

    def test_every_effect_plays_at_its_edges(self):
        for name in mix_audio.SFX:
            with self.subTest(name):
                out = self.mix(duration=1, sfx=[{"name": name, "at": 0}, {"name": name, "at": 0.95}])
                self.assertEqual(len(out), SR)
                self.assertTrue(np.all(np.isfinite(out)))
                self.assertTrue(np.any(out))

    def test_loud_mix_does_not_clip(self):
        write_tone(self.dir / "voice.wav", 2)
        out = self.mix(duration=2, voice=[{"src": "voice.wav", "start": 0, "gain_db": 24}])
        self.assertLessEqual(np.abs(out).max(), 0.951)

    def test_unknown_effect_and_silent_file_are_errors(self):
        write_tone(self.dir / "silent.wav", 1, amplitude=0)
        with self.assertRaises(SystemExit):
            self.mix(duration=1, sfx=[{"name": "boom", "at": 0}])
        with self.assertRaises(SystemExit):
            self.mix(duration=1, voice=[{"src": "silent.wav", "start": 0}])


class VideoTest(TempDirTest):
    def setUp(self):
        super().setUp()
        self.video, self.stills = self.dir / "video.mp4", self.dir / "stills"
        self.stills.mkdir()
        ffmpeg("-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30:duration=2", "-pix_fmt", "yuv420p", "-crf", "12", self.video)
        for frame in (0, 31, 59):
            ffmpeg("-i", self.video, "-vf", f"select=eq(n\\,{frame})", "-frames:v", "1", self.stills / f"f_{frame:05d}.png")

    def test_audit_passes_matching_frames(self):
        r = run("audit.py", self.video, self.stills)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("compared 3 frames, flagged 0", r.stdout)

    def test_audit_flags_only_the_broken_frame(self):
        path = self.stills / "f_00031.png"
        im = Image.open(path).convert("RGB")
        im.paste((255, 255, 255), (300, 160, 340, 200))
        im.paste((0, 0, 0), (340, 160, 380, 200))
        im.save(path)
        r = run("audit.py", self.video, self.stills)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("flagged 1", r.stdout)
        self.assertIn("frame 31:", r.stdout)
        self.assertTrue((self.stills / "flagged.jpg").exists())

    def test_audit_rejects_a_frame_past_the_end(self):
        Image.new("RGB", (640, 360)).save(self.stills / "f_00090.png")
        r = run("audit.py", self.video, self.stills)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("only 3 of the 4", r.stderr)

    def test_sheet(self):
        keyframes = self.dir / "keyframes.json"
        keyframes.write_text(json.dumps([["开场", 0], ["middle", 31], ["end", 59]]), encoding="utf-8")
        r = run("sheet.py", self.stills, keyframes, "--per-sheet", "2")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(list(self.stills.glob("sheet_*.jpg"))), 2)

    def test_sheet_reports_a_missing_still(self):
        keyframes = self.dir / "keyframes.json"
        keyframes.write_text(json.dumps([["start", 0], ["lost", 45]]), encoding="utf-8")
        r = run("sheet.py", self.stills, keyframes)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("lost (frame 45)", r.stderr)

    def test_mix_and_finalize(self):
        write_tone(self.dir / "voice.wav", 2)
        (self.dir / "mix.json").write_text(json.dumps({"duration": 2, "voice": [{"src": "voice.wav", "start": 0}]}))
        r = run("mix_audio.py", self.dir / "mix.json", self.dir / "mix.wav")
        self.assertEqual(r.returncode, 0, r.stderr)
        r = run("finalize.py", self.video, self.dir / "mix.wav", self.dir / "final.mp4")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("warning", r.stdout)
        streams = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name", "-of", "csv=p=0",
                                  str(self.dir / "final.mp4")], capture_output=True, text=True).stdout.split()
        self.assertEqual(streams, ["h264", "aac"])

    def test_finalize_rejects_different_lengths(self):
        write_tone(self.dir / "mix.wav", 1)
        r = run("finalize.py", self.video, self.dir / "mix.wav", self.dir / "final.mp4")
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse((self.dir / "final.mp4").exists())


if __name__ == "__main__":
    unittest.main()
