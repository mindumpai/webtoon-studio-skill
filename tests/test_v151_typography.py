"""v1.5.1 typography, measured from nine real episodes
(references/real-webtoon-typography.md). Each test fails on v1.5.0."""
import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import lettering_core as core  # noqa: E402
import controls  # noqa: E402
import re_extract  # noqa: E402

BASE = {"canvas": {"w": 800, "h": 760},
        "panels": [{"id": "P", "x": 10, "y": 10, "w": 780, "h": 740,
                    "beat": "P"}],
        "faces": [{"panel": "P", "who": "ava", "box": [130, 330, 160, 175],
                   "expression": "neutral"},
                  {"panel": "P", "who": "bo", "box": [500, 420, 150, 165],
                   "expression": "neutral"}],
        "items": [{"kind": "bubble", "panel": "P", "order": 1,
                   "speaker": "ava", "text": "You came back, Bo."},
                  {"kind": "bubble", "panel": "P", "order": 2,
                   "speaker": "bo", "text": "I promised I would, Ava."}]}


def run(base):
    lay, fails = core.load_layout(copy.deepcopy(base))
    assert not fails
    fails = core.place(lay) + core.check(lay)
    return lay, [f.code for f in fails]


class Kits(unittest.TestCase):
    def test_every_kit_file_is_bundled_with_its_licence(self):
        for name, kit in core.TYPE_KITS.items():
            for role, fid in kit.items():
                if role == "case":
                    continue
                self.assertIn(fid, core.FONT_LIBRARY, (name, role))
                self.assertEqual(core.font_problems(fid), [], (name, fid))

    def test_every_library_font_is_bundled_with_its_licence(self):
        for fid, (rel, _, script, roles) in core.FONT_LIBRARY.items():
            path = REPO / "assets" / "fonts" / rel
            self.assertTrue(path.is_file(), path)
            self.assertTrue(any((path.parent / n).is_file()
                                for n in ("OFL.txt", "LICENSE.txt")), path)
            self.assertIn(script, ("latin", "bengali"))
            self.assertTrue(roles)

    def test_speech_and_caption_use_different_faces(self):
        for name in ("comic-mixed", "comic-caps", "bn-comic"):
            kit = core.TYPE_KITS[name]
            self.assertNotEqual(kit["dialogue"], kit["caption"], name)
            self.assertNotEqual(kit["dialogue"], kit["system"], name)

    def test_each_kit_letters_a_clean_layout(self):
        for name in ("comic-mixed", "comic-caps", "hand", "classic"):
            b = copy.deepcopy(BASE)
            b["type_kit"] = name
            _, codes = run(b)
            self.assertEqual(codes, [], name)

    def test_caps_kit_draws_capitals_but_keeps_the_text(self):
        b = copy.deepcopy(BASE)
        b["type_kit"] = "comic-caps"
        lay, _ = run(b)
        it = lay["items"][0]
        self.assertEqual(it["text"], "You came back, Bo.")
        self.assertEqual(" ".join(it["lines"]), "YOU CAME BACK, BO.")

    def test_default_kit_is_bold_caps_lettering(self):
        lay, _ = run(BASE)
        self.assertEqual(lay["items"][0]["kit"], "comic-caps")


class LineBreaks(unittest.TestCase):
    def f(self):
        return core.font("dialogue", 36, "en", "comic-mixed")

    def test_breaks_after_punctuation(self):
        lines = core.diamond_wrap("Wait, Mina! One more crossing, please!",
                                  self.f(), 496)
        self.assertEqual(lines[0], "Wait, Mina!")

    def test_no_line_ends_on_a_lead_in_word(self):
        for t in ("The rule is the rule, Jonah.",
                  "Then the medicine crosses tonight.",
                  "I rang it late. The harbour master will hear it from me."):
            for ln in core.diamond_wrap(t, self.f(), 496)[:-1]:
                self.assertNotIn(ln.split()[-1].lower(), core.LEAD_IN_WORDS,
                                 (t, ln))

    def test_line_pitch_is_real_practice(self):
        f = self.f()
        cap = f.getbbox("H")[3] - f.getbbox("H")[1]
        pitch = core.line_height(f) * 1.12
        self.assertTrue(1.4 <= pitch / cap <= 1.9, pitch / cap)


class Rendering(unittest.TestCase):
    def test_curved_tail_stays_inside_the_triangle(self):
        poly = [(100, 100), (126, 100), (113, 150)]
        from PIL import Image, ImageDraw
        tri = Image.new("L", (300, 300), 0)
        ImageDraw.Draw(tri).polygon(poly, fill=255)
        for x, y in core._curved_tail(poly):
            self.assertEqual(tri.getpixel((int(round(x)), int(round(y)))) or
                             tri.getpixel((int(x), int(y))), 255, (x, y))

    def test_outline_weight_is_real_practice(self):
        self.assertTrue(3 <= core.OUTLINE_W <= 8)

    def test_pale_speaker_tint_passes_dark_fails(self):
        b = copy.deepcopy(BASE)
        b["items"][1]["fill"] = [255, 203, 169]
        self.assertEqual(run(b)[1], [])
        b["items"][1]["fill"] = [40, 40, 40]
        self.assertIn("BUBBLE-FILL-DARK", run(b)[1])

    def test_dot_only_reaction_balloon(self):
        b = copy.deepcopy(BASE)
        b["items"][0]["text"] = "..."
        self.assertEqual(run(b)[1], [])

    def test_word_cap_is_the_real_maximum(self):
        self.assertEqual(core.MAX_WORDS_PER_BUBBLE, 15)


class ControlsKit(unittest.TestCase):
    def test_genre_picks_a_kit(self):
        self.assertEqual(controls.new("action")["type_kit"], "comic-caps")
        self.assertEqual(controls.new("romance")["type_kit"], "comic-caps")
        self.assertEqual(controls.check(controls.new("horror")), [])

    def test_language_kit_conflicts_fail_plainly(self):
        c = controls.new("romance")
        c["language"] = "bn"
        self.assertTrue(any("type_kit" in f for f in controls.check(c)))
        c["type_kit"] = "bn-comic"
        self.assertFalse(any("type_kit" in f for f in controls.check(c)))


class RealStudies(unittest.TestCase):
    def test_nine_studies_pass_the_rights_checked_format(self):
        d = REPO / "references" / "real-webtoon-studies"
        files = sorted(d.glob("*/extraction.json"))
        self.assertGreaterEqual(len(files), 9)
        for f in files:
            self.assertEqual(re_extract.check(f), [], f)
            doc = json.loads(f.read_text(encoding="utf-8"))
            self.assertEqual(doc["rights_basis"], "study-only")
            self.assertNotIn("/tmp/", json.dumps(doc))
            self.assertEqual([p for p in f.parent.iterdir()
                              if p.name != "extraction.json"], [])

    def test_typography_reference_links_every_study(self):
        doc = (REPO / "references" / "real-webtoon-typography.md").read_text(
            encoding="utf-8")
        for f in (REPO / "references" / "real-webtoon-studies").iterdir():
            self.assertIn(f.name, doc)


if __name__ == "__main__":
    unittest.main()


JOIN = {"canvas": {"w": 800, "h": 1000},
        "panels": [{"id": "P", "x": 0, "y": 0, "w": 800, "h": 1000,
                    "beat": "P"}],
        "faces": [{"panel": "P", "who": "ava", "box": [500, 660, 230, 250],
                   "expression": "neutral"}],
        "items": [{"kind": "bubble", "panel": "P", "order": 1,
                   "speaker": "ava",
                   "text": "A single nip after these long decades of waiting..."},
                  {"kind": "bubble", "panel": "P", "order": 2,
                   "speaker": "ava", "join_prev": True,
                   "text": "You're a cold-hearted one, that you are."}]}


class JoinedBalloons(unittest.TestCase):
    """Owner's reference screenshot: two lines of one speaker drawn as
    one joined shape with one tail."""

    def test_join_places_one_shape_one_tail(self):
        lay, codes = run(JOIN)
        self.assertEqual(codes, [])
        self.assertEqual(sum(1 for i in lay["items"] if i.get("tail")), 1)
        a, b = lay["items"]
        self.assertLessEqual(core._ellipse_gap(a, b), core.JOIN_MAX_GAP)

    def test_join_counts_as_one_balloon(self):
        self.assertEqual(len(core._join_groups(run(JOIN)[0]["items"])), 1)

    def test_broken_join_fails(self):
        b = copy.deepcopy(JOIN)
        b["faces"].append({"panel": "P", "who": "bo", "box": [60, 700, 200,
                                                             220],
                           "expression": "neutral"})
        b["items"][1]["speaker"] = "bo"
        self.assertIn("JOIN-BROKEN", run(b)[1])

    def test_two_tails_on_a_join_fail(self):
        lay, _ = run(JOIN)
        lead = [i for i in lay["items"] if i.get("tail")][0]
        other = [i for i in lay["items"] if i is not lead][0]
        other["tail"] = dict(lead["tail"])
        self.assertIn("JOIN-TAILS", {f.code for f in core.check(lay)})

    def test_join_draws_without_a_seam(self):
        from PIL import Image
        lay, _ = run(JOIN)
        img = core.draw(Image.new("RGB", (800, 1000), (120, 130, 150)), lay)
        a, b = lay["items"]
        mx, my = int((a["cx"] + b["cx"]) / 2), int((a["cy"] + b["cy"]) / 2)
        self.assertEqual(img.getpixel((mx, my)), (255, 255, 255))

    def test_narrow_space_reshapes_before_failing(self):
        # a balloon that fits beside a head only as more, shorter lines
        lay, codes = run(BASE)
        self.assertEqual(codes, [])


class ProfessionalDefaults(unittest.TestCase):
    def test_caps_kit_is_bold_lettering_at_a_real_size(self):
        self.assertEqual(core.DEFAULT_KIT["en"], "comic-caps")
        f = core.font("dialogue", core.DEFAULT_SIZE["dialogue"], "en",
                      "comic-caps")
        cap = f.getbbox("H")[3] - f.getbbox("H")[1]
        self.assertTrue(28 <= cap <= 34, cap)   # owner reference: ~31-33

    def test_typographic_apostrophe(self):
        self.assertEqual(core.shown("you're", "comic-caps"), "YOU\u2019RE")
        self.assertEqual(core.shown("'Hi'", "comic-mixed"), "'Hi'")
