import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import image_index_check  # noqa: E402
import lettering_render  # noqa: E402


class AstaGaps(unittest.TestCase):
    def test_quickstart_scaffolds_validates_reader(self):
        with tempfile.TemporaryDirectory() as td:
            target = str(Path(td) / "ep")
            r = subprocess.run(
                [sys.executable, str(REPO / "scripts/quickstart.py"),
                 target, "--title", "T"],
                capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("validate:", r.stdout)
            self.assertTrue((Path(target) / "reader/index.html").is_file())

    def test_plate_provenance_required(self):
        self.assertEqual(image_index_check.check(
            REPO / "references/images"), [])
        with tempfile.TemporaryDirectory() as td:
            folder = Path(td)
            (folder / "01-x.png").write_bytes(b"x" * 6000)
            (folder / "README.md").write_text(
                "## 01\n![a useful alt text here](01-x.png)\n"
                "- **Origin:** somewhere.\n")
            fails = image_index_check.check(folder)
            self.assertTrue(any("provenance" in f for f in fails))

    def test_lettering_overflow_fails(self):
        plan = {"canvas": {"w": 800, "h": 600},
                "font": {"size": 36},
                "items": [{"kind": "bubble", "shape": "oval",
                           "text": " ".join(["word"] * 30),
                           "x": 10, "y": 10, "w": 300, "h": 90}]}
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "plan.json"
            p.write_text(json.dumps(plan))
            data, err = lettering_render.load_plan(str(p))
            self.assertIsNone(data)
            self.assertIn("needs", err)

    def test_nano_visual_only_label(self):
        skill = (REPO / "SKILL.md").read_text()
        self.assertIn("visual/structure", skill)
        self.assertIn("never a story model", skill)


if __name__ == "__main__":
    unittest.main()


class BanglaLettering(unittest.TestCase):
    def test_bangla_reference_and_plate(self):
        ref = (REPO / "references/bangla-lettering.md").read_text()
        for word in ("Hind Siliguri", "Noto Sans Bengali",
                     "Baloo Da 2", "SIL OFL 1.1", "যুক্তাক্ষর",
                     "Roman Banglish", "zero"):
            self.assertIn(word, ref)
        self.assertTrue((REPO / "references/images/"
                         "21-bangla-lettering.png").is_file())
