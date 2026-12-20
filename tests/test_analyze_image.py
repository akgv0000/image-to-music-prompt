"""Smoke tests for the signal-analysis script and skill format."""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "analyze_image.py"


def make_image(path, kind):
    rng = np.random.default_rng(1)
    if kind == "bright_blue":
        y, x = np.mgrid[0:600, 0:900]
        img = np.stack([120 + 80 * x / 900,
                        180 + 40 * y / 600,
                        230 - 60 * y / 600], axis=2).astype("uint8")
    else:
        img = np.clip(rng.normal(70, 45, (600, 900, 3))
                      + np.array([70, -30, -30]), 0, 255).astype("uint8")
    Image.fromarray(img).save(path)


def run_script(image, tmp, extra=None):
    out = Path(tmp) / "report.md"
    spec = Path(tmp) / "spec.json"
    midi = Path(tmp) / "melody.mid"
    cmd = [sys.executable, str(SCRIPT), str(image),
           "--out", str(out), "--json", str(spec), "--midi", str(midi)]
    if extra:
        cmd += extra
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    return (json.loads(spec.read_text(encoding="utf-8")),
            out.read_text(encoding="utf-8"), midi.read_bytes())


class AnalyzeImageTest(unittest.TestCase):
    def test_bright_smooth_image_is_calm(self):
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / "bright.jpg"
            make_image(image, "bright_blue")
            spec, report, midi = run_script(image, tmp)
            self.assertLess(spec["music"]["bpm"], 80)
            self.assertEqual(spec["music"]["genre_hint_signal_only"],
                             "ambient neoclassical")
            self.assertTrue(midi.startswith(b"MThd"))
            self.assertIn("Suno style", report)

    def test_dark_noisy_image_is_darker_and_faster(self):
        with tempfile.TemporaryDirectory() as tmp:
            bright = Path(tmp) / "bright.jpg"
            dark = Path(tmp) / "dark.jpg"
            make_image(bright, "bright_blue")
            make_image(dark, "dark_red")
            bright_spec, _, _ = run_script(bright, tmp)
            dark_spec, _, _ = run_script(dark, tmp)
            self.assertGreater(dark_spec["music"]["bpm"],
                               bright_spec["music"]["bpm"])
            self.assertEqual(dark_spec["music"]["genre_hint_signal_only"],
                             "dark cinematic")

    def test_deterministic_and_vertical_scan(self):
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / "bright.jpg"
            make_image(image, "bright_blue")
            first, _, _ = run_script(image, tmp)
            second, _, _ = run_script(image, tmp)
            self.assertEqual(first, second)
            vertical, report, _ = run_script(image, tmp,
                                             ["--scan", "vertical"])
            self.assertIn("Scan mode vertical", report)
            self.assertEqual(len(vertical["music"]["melody_16_steps"]), 16)


class SkillFormatTest(unittest.TestCase):
    def test_frontmatter(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        frontmatter = text.split("---\n")[1]
        name = re.search(r"^name: (.+)$", frontmatter, re.M).group(1)
        description = re.search(r"^description: (.+)$", frontmatter,
                                re.M).group(1)
        self.assertRegex(name, r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertEqual(name, ROOT.name)
        self.assertLessEqual(len(description), 1024)
        self.assertIn("license: MIT", frontmatter)


if __name__ == "__main__":
    unittest.main()
