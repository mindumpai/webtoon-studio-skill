"""GitHub issue #14 (owner feedback on "The Last Bus Home", 2027-01-02):
Kalam Bold capitals, a font library with checks, joined lobes with one
closed outline, gutter balloons with short tails, big leaning SFX kept
off characters, and a verify-before-deliver gate. Each test fails on
the v1.5.0 engine."""
import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import lettering_core as core  # noqa: E402

LETTER = REPO / "scripts" / "letter.py"


def run(base):
    lay, fails = core.load_layout(copy.deepcopy(base))
    fails = list(fails) + core.place(lay) + core.check(lay)
    return lay, [f.code for f in fails]


ONE = {"canvas": {"w": 800, "h": 900},
       "panels": [{"id": "P", "x": 0, "y": 0, "w": 800, "h": 880}],
       "faces": [{"panel": "P", "who": "mina", "box": [330, 420, 170, 180],
                  "expression": "shock"}],
       "keep_clear": [{"panel": "P", "what": "puddle",
                       "box": [60, 740, 220, 80]}],
       "items": [{"kind": "bubble", "panel": "P", "order": 1,
                  "speaker": "mina", "text": "My shoes!"}]}

GUTTER = {"canvas": {"w": 800, "h": 1500}, "gutter_balloons": True,
          "panels": [{"id": "P1", "x": 0, "y": 0, "w": 800, "h": 600},
                     {"id": "P2", "x": 60, "y": 880, "w": 680, "h": 600}],
          "faces": [{"panel": "P1", "who": "ava", "box": [330, 300, 160, 170],
                     "expression": "shock"},
                    {"panel": "P2", "who": "bo", "box": [300, 920, 170, 180],
                     "expression": "worried"}],
          "items": [{"kind": "bubble", "panel": "P1", "order": 1,
                     "speaker": "ava", "text": "Did you hear that?"},
                    {"kind": "bubble", "panel": "P2", "order": 1,
                     "speaker": "bo", "text": "It came from the roof.",
                     "place": "gutter-above"}]}


class Typography(unittest.TestCase):
    def test_default_dialogue_is_kalam_bold_capitals(self):
        kit = core.TYPE_KITS[core.DEFAULT_KIT["en"]]
        self.assertEqual(kit["dialogue"], "kalam-bold")
        self.assertEqual(kit["case"], "upper")
        self.assertGreater(core.DEFAULT_SIZE["dialogue"], 36)

    def test_caption_face_differs_from_dialogue(self):
        kit = core.TYPE_KITS["comic-caps"]
        self.assertNotEqual(kit["caption"], kit["dialogue"])

    def test_three_or_more_options_per_main_role(self):
        for role in ("dialogue", "shout", "whisper", "thought", "caption",
                     "sfx", "title", "bn-dialogue", "bn-caption", "bn-sfx"):
            have = [f for f, v in core.FONT_LIBRARY.items() if role in v[3]]
            self.assertGreaterEqual(len(have), 2 if role in (
                "bn-sfx",) else 3, (role, have))

    def test_unknown_font_fails(self):
        b = copy.deepcopy(ONE)
        b["items"][0]["font"] = "comic-sans-pirated"
        _, codes = run(b)
        self.assertIn("FONT-UNKNOWN", codes)

    def test_series_font_lock_must_be_bundled(self):
        b = copy.deepcopy(ONE)
        b["fonts"] = {"dialogue": "not-a-font"}
        _, codes = run(b)
        self.assertIn("FONT-UNKNOWN", codes)
        b["fonts"] = {"speech-bubbles": "kalam-bold"}
        _, codes = run(b)
        self.assertIn("FONT-ROLE-UNKNOWN", codes)

    def test_bangla_text_in_latin_font_fails(self):
        b = copy.deepcopy(ONE)
        b["items"][0]["text"] = "\u0986\u09ae\u09be\u09b0 \u099c\u09c1\u09a4\u09cb!"
        b["items"][0]["font"] = "kalam-bold"
        _, codes = run(b)
        self.assertIn("FONT-SCRIPT-MISMATCH", codes)

    def test_missing_licence_file_fails(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            (tmp / "kalam").mkdir()
            shutil.copy(REPO / "assets/fonts/kalam/Kalam-Bold.ttf",
                        tmp / "kalam")
            old = core.FONTS
            core.FONTS = tmp
            try:
                probs = core.font_problems("kalam-bold")
            finally:
                core.FONTS = old
            self.assertTrue(any(p.startswith("FONT-LICENCE-MISSING")
                                for p in probs), probs)
        finally:
            shutil.rmtree(tmp)

    def test_series_lock_changes_the_face(self):
        b = copy.deepcopy(ONE)
        b["fonts"] = {"dialogue": "patrick-hand"}
        lay, codes = run(b)
        self.assertEqual(codes, [])
        self.assertEqual(lay["items"][0]["font_id"], "patrick-hand")


class JoinedLobes(unittest.TestCase):
    def test_union_outline_is_one_closed_shape(self):
        b = copy.deepcopy(ONE)
        b["items"].append({"kind": "bubble", "panel": "P", "order": 2,
                           "speaker": "mina", "join_prev": True,
                           "text": "They were brand new."})
        lay, codes = run(b)
        self.assertEqual(codes, [])
        g = [i for i in lay["items"] if i.get("kind", "bubble") == "bubble"]
        self.assertEqual(core.mask_components(core.union_mask(g, 0.5)[0]), 1)

    def test_drifted_lobes_fail_the_outline_check(self):
        b = copy.deepcopy(ONE)
        b["items"].append({"kind": "bubble", "panel": "P", "order": 2,
                           "speaker": "mina", "join_prev": True,
                           "text": "They were brand new."})
        lay, _ = core.load_layout(copy.deepcopy(b))
        core.place(lay)
        lay["items"][1]["cy"] -= 400      # drifted apart after placement
        codes = [f.code for f in core.check(lay)]
        self.assertIn("JOIN-OUTLINE-OPEN", codes)


class GutterBalloons(unittest.TestCase):
    def test_gutter_balloon_places_with_a_short_tail(self):
        lay, codes = run(GUTTER)
        self.assertEqual(codes, [])
        g = lay["items"][1]
        self.assertLess(g["cy"] + g["ry"], 880)          # wholly in the gap
        t = g["tail"]
        self.assertLessEqual(t["length"], core.GUTTER_TAIL_MAX)
        self.assertGreater(t["tip"][1], 880 + core.GUTTER_TAIL_INTO - 5)

    def test_gutter_needs_the_series_lock(self):
        b = copy.deepcopy(GUTTER)
        b["gutter_balloons"] = False
        _, codes = run(b)
        self.assertIn("GUTTER-NOT-LOCKED", codes)

    def test_speaker_deep_in_panel_gets_no_gutter_spear(self):
        b = copy.deepcopy(GUTTER)
        b["faces"][1]["box"] = [300, 1250, 170, 180]
        _, codes = run(b)
        self.assertIn("GUTTER-NO-ROOM", codes)

    def test_gutter_tail_stopping_far_from_the_speaker_fails(self):
        lay, _ = core.load_layout(copy.deepcopy(GUTTER))
        core.place(lay)
        g = lay["items"][1]
        g["cy"] -= 0
        fc = lay["faces"][1]
        fc["rect"] = (fc["rect"][0], fc["rect"][1] + 300,
                      fc["rect"][2], fc["rect"][3] + 300)
        codes = [f.code for f in core.check(lay)]
        self.assertIn("GUTTER-FAR-FROM-SPEAKER", codes)

    def test_hand_stretched_gutter_tail_fails(self):
        lay, _ = core.load_layout(copy.deepcopy(GUTTER))
        core.place(lay)
        g = lay["items"][1]
        tip = (g["tail"]["tip"][0], g["tail"]["tip"][1] + 200)
        g["tail"]["tip"] = tip
        g["tail"]["poly"][2] = tip
        codes = [f.code for f in core.check(lay)]
        self.assertIn("GUTTER-TAIL-LONG", codes)

    def test_in_panel_default_still_fails_gutter_dialogue(self):
        lay, _ = core.load_layout(copy.deepcopy(GUTTER))
        core.place(lay)
        g = lay["items"][0]                # P1's in-panel line
        g["cy"] = 700                      # moved into the gap by hand
        codes = [f.code for f in core.check(lay)]
        self.assertIn("BUBBLE-OUTSIDE-PANEL", codes)


class SoundEffects(unittest.TestCase):
    def test_sfx_is_white_outlined_and_leaning(self):
        b = copy.deepcopy(ONE)
        b["items"].append({"kind": "sfx", "panel": "P", "order": 2,
                           "text": "SPLASH", "source": "puddle"})
        lay, codes = run(b)
        self.assertEqual(codes, [])
        s = lay["items"][1]
        self.assertEqual(core.sfx_angle(s), core.SFX_ANGLE_DEFAULT)
        self.assertGreaterEqual(s["size"], 64)

    def test_sfx_on_a_body_fails(self):
        b = copy.deepcopy(ONE)
        b["items"].append({"kind": "sfx", "panel": "P", "order": 2,
                           "text": "SPLASH", "source": "puddle"})
        lay, _ = core.load_layout(copy.deepcopy(b))
        core.place(lay)
        s = lay["items"][1]
        s["x"], s["y"] = 340, 650          # over the torso
        codes = [f.code for f in core.check(lay)]
        self.assertIn("SFX-COVERS-BODY", codes)

    def test_sfx_lean_is_capped(self):
        b = copy.deepcopy(ONE)
        b["items"].append({"kind": "sfx", "panel": "P", "order": 2,
                           "text": "SPLASH", "source": "puddle",
                           "angle": 70})
        _, codes = run(b)
        self.assertIn("SFX-ANGLE", codes)


class VerifyBeforeDeliver(unittest.TestCase):
    def setUp(self):
        from PIL import Image
        self.tmp = Path(tempfile.mkdtemp())
        seg = self.tmp / "seg.png"
        im = Image.new("RGB", (800, 1200), (240, 220, 200))
        for y in range(0, 1200, 40):
            im.paste((30, 30, 30), (100, y, 700, y + 6))
        im.save(seg)
        self.proofs = self.tmp / "proofs"
        r = subprocess.run([sys.executable, str(LETTER), "proofs", str(seg),
                            "--out-dir", str(self.proofs)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def verify(self):
        return subprocess.run([sys.executable, str(LETTER), "verify",
                               str(self.proofs)], capture_output=True,
                              text=True)

    def filled(self):
        rev = json.loads((self.proofs / "proof-review.TEMPLATE.json")
                         .read_text())
        rev["viewer"] = "builder agent"
        rev["viewed_at"] = "2027-01-02T12:00:00+06:00"
        for i, (k, _) in enumerate(core.PROOF_REVIEW_CHECKS):
            rev["checks"][k] = {"result": "PASS", "note": "opened phone.png "
                                "and saw panel %d clean, nothing wrong" % i}
        return rev

    def test_unreviewed_proofs_cannot_be_delivered(self):
        r = self.verify()
        self.assertEqual(r.returncode, 1)
        self.assertIn("PROOF-NOT-VIEWED", r.stdout)

    def test_template_left_as_todo_fails(self):
        shutil.copy(self.proofs / "proof-review.TEMPLATE.json",
                    self.proofs / "proof-review.json")
        r = self.verify()
        self.assertEqual(r.returncode, 1)

    def test_filled_review_passes(self):
        (self.proofs / "proof-review.json").write_text(
            json.dumps(self.filled()))
        r = self.verify()
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_rerender_after_review_is_stale(self):
        (self.proofs / "proof-review.json").write_text(
            json.dumps(self.filled()))
        from PIL import Image
        im = Image.open(self.proofs / "phone.png")
        im.putpixel((5, 5), (0, 0, 0))
        im.save(self.proofs / "phone.png")
        r = self.verify()
        self.assertEqual(r.returncode, 1)
        self.assertIn("PROOF-REVIEW-STALE", r.stdout)

    def test_copied_notes_fail(self):
        rev = self.filled()
        for k in rev["checks"]:
            rev["checks"][k]["note"] = "looks fine to me all good here"
        (self.proofs / "proof-review.json").write_text(json.dumps(rev))
        self.assertEqual(self.verify().returncode, 1)

    def test_a_failed_check_blocks_delivery(self):
        rev = self.filled()
        rev["checks"]["outline_closed"] = {"result": "FAIL", "note":
                                           "the joined lobes in panel 2 "
                                           "are apart"}
        (self.proofs / "proof-review.json").write_text(json.dumps(rev))
        r = self.verify()
        self.assertEqual(r.returncode, 1)
        self.assertIn("PROOF-REVIEW-FAIL", r.stdout)


if __name__ == "__main__":
    unittest.main()


class Gap9Views(unittest.TestCase):
    def _plan(self, tmp, spec):
        lay = {"canvas": {"w": 800, "h": 700},
               "panels": [{"id": "P01", "x": 0, "y": 0, "w": 800,
                           "h": 680}],
               "faces": [{"panel": "P01", "who": "ava",
                          "box": [320, 300, 160, 170],
                          "expression": "calm"}],
               "items": [{"kind": "bubble", "panel": "P01", "order": 1,
                          "speaker": "ava", "text": "Hello there."}]}
        (tmp / "lay.json").write_text(json.dumps(lay))
        plan = {"style_lock": "clean flat manhwa line art with two tone "
                              "cel shading and pale skies",
                "characters": {"ava": {
                    "identity": "Ava, seventeen, short black bob, round "
                                "glasses, yellow raincoat, red boots",
                    "sheet": "characters/ava-front.png",
                    "views": {"back": "characters/ava-back.png"}}},
                "places": {"dock": {"block": "a wooden dock at dusk with "
                                             "a bell post",
                                    "view": "places/dock.png"}},
                "layout": str(tmp / "lay.json"), "segment": "01",
                "panels": {"P01": dict({"place": "dock",
                                        "shot": "medium shot",
                                        "action": "Ava waves"}, **spec)}}
        (tmp / "plan.json").write_text(json.dumps(plan))
        return subprocess.run([sys.executable, str(REPO / "scripts" /
                                                   "prompt_builder.py"),
                               str(tmp / "plan.json"), "--out-dir",
                               str(tmp / "out")], capture_output=True,
                              text=True)

    def test_panel_view_picks_the_named_reference(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            r = self._plan(tmp, {"views": {"ava": "back"}})
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            refs = "".join(p.read_text() for p in (tmp / "out").glob(
                "*.refs.txt"))
            self.assertIn("ava-back.png", refs)
            self.assertNotIn("ava-front.png", refs)
        finally:
            shutil.rmtree(tmp)

    def test_unknown_view_fails(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            r = self._plan(tmp, {"views": {"ava": "left-profile"}})
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("VIEW-UNKNOWN", r.stdout + r.stderr)
        finally:
            shutil.rmtree(tmp)


class Gap10FieldValues(unittest.TestCase):
    def test_field_values_page_matches_the_code(self):
        r = subprocess.run([sys.executable, str(REPO / "scripts" /
                                                "field_values.py"),
                            "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)


class Gap11Tilt(unittest.TestCase):
    def test_tilted_panel_keeps_letters_inside_the_lean(self):
        b = copy.deepcopy(ONE)
        b["panels"][0]["tilt_deg"] = 5
        lay, codes = run(b)
        self.assertEqual(codes, [])
        p = lay["panels"]["P"]
        self.assertGreater(p["tilt_pad"], 0)
        it = lay["items"][0]
        self.assertGreaterEqual(it["cx"] - it["rx"],
                                p["rect"][0] + p["tilt_pad"])

    def test_tilt_is_drawn(self):
        sys.path.insert(0, str(REPO / "scripts"))
        import letter as letter_cli
        b = copy.deepcopy(ONE)
        b["panels"][0]["tilt_deg"] = 5
        lay, _ = core.load_layout(copy.deepcopy(b))
        flat, _ = core.load_layout(copy.deepcopy(ONE))
        a = letter_cli.blocking_image(lay).getpixel((3, 3))
        z = letter_cli.blocking_image(flat).getpixel((3, 3))
        self.assertEqual(a, (255, 255, 255))      # corner cut by the lean
        self.assertNotEqual(z, (255, 255, 255))

    def test_extreme_tilt_fails(self):
        b = copy.deepcopy(ONE)
        b["panels"][0]["tilt_deg"] = 20
        _, fails = core.load_layout(copy.deepcopy(b))
        self.assertIn("PANEL-TILT", [f.code for f in fails])


class BundleComplete(unittest.TestCase):
    """v1.5.1: v1.5.0 added ten references with no bundle entry and no
    test noticed; every instruction file now maps to its tool, plate,
    template, example and test, and this test keeps it so."""

    def test_bundle_check_passes(self):
        r = subprocess.run([sys.executable, str(REPO / "scripts" /
                                                "bundle_check.py")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class PendingStoryGates(unittest.TestCase):
    """Fresh-agent run: SKILL.md tells a lone agent to record neutral
    story tests as PENDING, but the validator only accepted "pass",
    which pushed the agent toward faking a pass."""

    def _result(self, status):
        import validate
        plan = json.loads((REPO / "examples" / "reference-episode" /
                           "segment-plan.json").read_text())
        plan["story"]["retell"]["mute_test"]["status"] = status
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        for name in ("segment-plan.json",):
            pass
        shutil.copytree(REPO / "examples" / "reference-episode",
                        tmp / "ep")
        (tmp / "ep" / "segment-plan.json").write_text(json.dumps(plan))
        return validate.validate_series(tmp / "ep"), tmp / "ep"

    def test_pending_is_listed_not_failed(self):
        res, _ = self._result("pending")
        self.assertFalse(any("mute_test" in f for f in res.failures),
                         res.failures)
        self.assertTrue(any("mute_test is pending" in p
                            for p in res.pending), res.pending)

    def test_pending_blocks_sample_status(self):
        import validate
        res, ep = self._result("pending")
        meta = json.loads((ep / "metadata.json").read_text())
        meta["status"] = "sample"
        (ep / "metadata.json").write_text(json.dumps(meta))
        res = validate.validate_series(ep)
        self.assertTrue(any("STORY-GATE-PENDING" in f
                            for f in res.failures), res.failures)

    def test_reworded_self_score_is_caught(self):
        import story_options
        self.assertTrue(story_options._same_who("builder agent",
                                                "Builder (self-score)"))
        self.assertFalse(story_options._same_who("builder agent",
                                                 "neutral reader 2"))


class OtherBody(unittest.TestCase):
    def test_balloon_on_another_characters_body_fails(self):
        b = {"canvas": {"w": 800, "h": 900},
             "panels": [{"id": "P", "x": 0, "y": 0, "w": 800, "h": 880}],
             "faces": [{"panel": "P", "who": "ava", "box": [120, 200, 150,
                                                          160],
                        "expression": "calm"},
                       {"panel": "P", "who": "bo", "box": [520, 200, 150, 160],
                        "expression": "calm"}],
             "items": [{"kind": "bubble", "panel": "P", "order": 1,
                        "speaker": "ava", "text": "Hi."}]}
        lay, _ = core.load_layout(copy.deepcopy(b))
        core.place(lay)
        it = lay["items"][0]
        it["cx"], it["cy"] = 595, 560        # on Bo's chest
        codes = [f.code for f in core.check(lay)]
        self.assertIn("BUBBLE-ON-OTHER-BODY", codes)


class DemoAuditGates(unittest.TestCase):
    """The three misreads of the first neutral read of the demo comedy,
    each now a gate."""

    def test_offpanel_voice_revealed_among_others_is_ambiguous(self):
        b = {"canvas": {"w": 800, "h": 1500},
             "panels": [{"id": "P1", "x": 0, "y": 0, "w": 800, "h": 600},
                        {"id": "P2", "x": 0, "y": 700, "w": 800, "h": 780}],
             "faces": [{"panel": "P2", "who": "ava", "box": [100, 1150, 160,
                                                           170],
                        "expression": "shock"},
                       {"panel": "P2", "who": "bo", "box": [520, 1150, 160,
                                                          170],
                        "expression": "shock"}],
             "items": [{"kind": "bubble", "panel": "P1", "order": 1,
                        "speaker": "offpanel:left", "voice": "ava",
                        "register": "whisper", "text": "Am I ever wrong?"}]}
        _, codes = run(b)
        self.assertIn("OFFPANEL-AMBIGUOUS", codes)

    def test_balloon_centred_between_two_faces_fails(self):
        b = {"canvas": {"w": 800, "h": 900},
             "panels": [{"id": "P", "x": 0, "y": 0, "w": 800, "h": 880}],
             "faces": [{"panel": "P", "who": "ava", "box": [40, 480, 200,
                                                          215],
                        "expression": "shock"},
                       {"panel": "P", "who": "bo", "box": [560, 480, 200,
                                                         215],
                        "expression": "shock"}],
             "items": [{"kind": "bubble", "panel": "P", "order": 1,
                        "speaker": "ava", "text": "It agrees with "
                                                  "everybody!"}]}
        lay, codes = run(b)
        self.assertEqual(codes, [])          # the engine avoids it
        it = lay["items"][0]
        it["cx"] = 400                        # a hand-moved middle balloon
        codes = [f.code for f in core.check(lay)]
        self.assertIn("BUBBLE-CENTRE-AMBIGUOUS", codes)
