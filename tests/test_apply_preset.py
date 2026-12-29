#!/usr/bin/env python3
"""Tests for KAGAMI standalone character preset engine (scripts/apply_preset.py)."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = SKILL_ROOT / "scripts" / "apply_preset.py"


def run_cli(*args: str, script: Path = SCRIPT) -> tuple[int, dict]:
    r = subprocess.run([sys.executable, "-B", str(script), *args], capture_output=True, text=True)
    return r.returncode, json.loads(r.stdout.strip().splitlines()[-1])


class TestKagamiPreset(unittest.TestCase):
    def test_validation_and_standalone(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            rc_bad, _ = run_cli("--preset", "character@1", "--set", "role=wizard", "--out", td)
            self.assertEqual(rc_bad, 2)
            rc_unk, _ = run_cli("--preset", "character@1", "--set", "wings=true", "--out", td)
            self.assertEqual(rc_unk, 2)

            iso = Path(td) / "kagami_only"
            (iso / "scripts").mkdir(parents=True)
            shutil.copy2(SCRIPT, iso / "scripts" / "apply_preset.py")
            shutil.copytree(SKILL_ROOT / "assets" / "presets", iso / "assets" / "presets")
            out_dir = Path(td) / "char"
            rc, d = run_cli(
                "--preset", "character@1",
                "--set", "name=LYRA-9",
                "--set", "role=cyber",
                "--set", "hair_color=#ec4899",
                "--set", "outfit_color=#111827",
                "--set", "eye_color=#38bdf8",
                "--out", str(out_dir),
                script=iso / "scripts" / "apply_preset.py",
            )
            self.assertEqual(rc, 0)
            self.assertTrue(Path(d["spec"]).is_file())
            txt = (out_dir / "index.html").read_text(encoding="utf-8")
            self.assertIn("LYRA-9", txt)
            self.assertIn('data-role="cyber"', txt)
            self.assertIn("#ec4899", txt)

    def test_preview_pixels_differ(self) -> None:
        try:
            import playwright  # noqa: F401
        except ImportError:
            self.skipTest("playwright not installed")
        with tempfile.TemporaryDirectory() as td:
            a, b = Path(td) / "a", Path(td) / "b"
            rc1, _ = run_cli("--preset", "character@1", "--preview", "--out", str(a))
            rc2, _ = run_cli(
                "--preset", "character@1",
                "--set", "name=MAGE-K",
                "--set", "role=mage",
                "--set", "hair_color=#f97316",
                "--set", "outfit_color=#312e81",
                "--set", "eye_color=#facc15",
                "--preview", "--out", str(b),
            )
            self.assertEqual(rc1, 0)
            self.assertEqual(rc2, 0)
            self.assertNotEqual(
                hashlib.sha256((a / "preview.png").read_bytes()).hexdigest(),
                hashlib.sha256((b / "preview.png").read_bytes()).hexdigest(),
            )


if __name__ == "__main__":
    unittest.main()
