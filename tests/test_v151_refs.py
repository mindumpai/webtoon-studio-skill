"""v1.5.1: real-webtoon reference map (refs.py), balloon measurement in
re_extract.py, and the start-here map in SKILL.md."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import re_extract  # noqa: E402
import refs  # noqa: E402

PY = sys.executable


def run(*a):
    return subprocess.run([PY, *a], cwd=ROOT, capture_output=True,
                          text=True)


class RefsIndex(unittest.TestCase):
    def test_check_passes(self):
        self.assertEqual(refs.check(), [])

    def test_pick_names_links_for_each_genre(self):
        for g in ("horror", "romance", "action", "comedy", "slice",
                  "fantasy", "sci-fi", "mystery", "thriller", "drama"):
            r = run("scripts/refs.py", "pick", "--genre", g)
            self.assertEqual(r.returncode, 0, g + r.stdout)
            self.assertIn("https://www.webtoons.com/", r.stdout, g)
            self.assertIn("adapt:", r.stdout, g)

    def test_pick_fills_up_with_nearest_genres(self):
        r = run("scripts/refs.py", "pick", "--genre", "horror")
        self.assertEqual(r.stdout.count("== "), 3, r.stdout)
        self.assertIn("Sweet Home", r.stdout.split("== ")[1])
        self.assertIn("nearest genre", r.stdout)
        self.assertIn("refs.py show", r.stdout)

    def test_unknown_genre_stops(self):
        r = run("scripts/refs.py", "pick", "--genre", "westernz")
        self.assertEqual(r.returncode, 2)

    def test_check_fails_on_missing_index_entry(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            fake = tmp / "real-webtoon-studies"
            shutil.copytree(refs.STUDIES, fake)
            idx = json.loads((fake / "index.json").read_text())
            idx["studies"] = idx["studies"][1:]
            (fake / "index.json").write_text(json.dumps(idx))
            old_s, old_i = refs.STUDIES, refs.INDEX
            refs.STUDIES, refs.INDEX = fake, fake / "index.json"
            try:
                f = refs.check()
            finally:
                refs.STUDIES, refs.INDEX = old_s, old_i
            self.assertTrue(any(x.startswith("INDEX-MISSING") for x in f), f)
        finally:
            shutil.rmtree(tmp)

    def test_check_fails_on_non_viewer_link_and_bad_genre(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            fake = tmp / "real-webtoon-studies"
            shutil.copytree(refs.STUDIES, fake)
            idx = json.loads((fake / "index.json").read_text())
            idx["studies"][0]["url"] = "http://example.com/x"
            idx["studies"][0]["genres"] = ["westernz"]
            (fake / "index.json").write_text(json.dumps(idx))
            old_s, old_i = refs.STUDIES, refs.INDEX
            refs.STUDIES, refs.INDEX = fake, fake / "index.json"
            try:
                f = refs.check()
            finally:
                refs.STUDIES, refs.INDEX = old_s, old_i
            self.assertTrue(any(x.startswith("INDEX-URL") for x in f), f)
            self.assertTrue(any(x.startswith("INDEX-GENRE") for x in f), f)
        finally:
            shutil.rmtree(tmp)

    def test_every_study_is_study_only_with_no_images(self):
        for e in refs.load_index():
            d = refs.STUDIES / e["id"]
            self.assertEqual(refs.load_study(e["id"])["rights_basis"],
                             "study-only")
            self.assertEqual(
                [p.name for p in d.iterdir() if p.suffix.lower() in
                 (".png", ".jpg", ".jpeg", ".webp", ".mp4")], [], e["id"])


class BalloonMeasure(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = Path(tempfile.mkdtemp())
        cls.doc = re_extract.extract(
            ROOT / "examples" / "demo-comedy-ep01" / "webtoon", "own", "",
            cls.out)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.out)

    def test_finds_every_demo_balloon_with_its_line_count(self):
        good = tot = 0
        for seg, m in zip(("01", "02", "03"), self.doc["measured"]):
            placed = json.loads((ROOT / "examples" / "demo-comedy-ep01" /
                                 "lettering" / ("%s.placed.json" % seg))
                                .read_text())
            for i in placed["items"]:
                if i.get("kind", "bubble") != "bubble":
                    continue
                tot += 1
                hit = [b for b in m["balloons"]
                       if b["x"] <= i["cx"] <= b["x"] + b["w"]
                       and b["y"] <= i["cy"] <= b["y"] + b["h"]]
                if hit and hit[0]["text_lines"] == len(i["lines"]):
                    good += 1
        self.assertEqual((good, tot), (14, 14))

    def test_glyph_height_matches_the_kit(self):
        meds = [m["balloon_summary"]["median_glyph_height_at_800"]
                for m in self.doc["measured"] if m["balloons"]]
        for v in meds:
            self.assertTrue(30 <= v <= 44, meds)

    def test_no_balloon_on_a_textless_image(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            from PIL import Image, ImageDraw
            im = Image.new("RGB", (800, 1200), "white")
            d = ImageDraw.Draw(im)
            d.rectangle((20, 60, 780, 1100), fill=(90, 110, 140))
            d.ellipse((200, 200, 500, 380), fill="white")   # blank oval
            p = tmp / "a.png"
            im.save(p)
            m = re_extract.measure(p)
            self.assertEqual(m["balloons"], [])
        finally:
            shutil.rmtree(tmp)

    def test_cover_is_not_measured_as_a_page(self):
        names = [m["file"] for m in self.doc["measured"]]
        self.assertNotIn("cover.png", names)
        self.assertEqual(names, ["01.png", "02.png", "03.png"])

    def test_study_only_still_refuses_links(self):
        with self.assertRaises(SystemExit):
            re_extract.extract("https://www.webtoons.com/en/x", "study-only",
                               "", self.out / "x")


class StartHere(unittest.TestCase):
    def test_skill_opens_with_a_map_whose_paths_exist(self):
        s = (ROOT / "SKILL.md").read_text()
        a = s.index("## Start here")
        self.assertLess(a, s.index("## Fast path"))
        block = s[a:s.index("## Fast path")]
        import re
        paths = re.findall(r"`((?:references|examples|templates|assets|"
                           r"scripts|audit)/[^`<> ]*)`", block)
        self.assertGreaterEqual(len(paths), 8)
        for p in paths:
            p = p.rstrip("/")
            self.assertTrue((ROOT / p).exists(), p)
        self.assertIn("refs.py pick --genre", block)


if __name__ == "__main__":
    unittest.main()
