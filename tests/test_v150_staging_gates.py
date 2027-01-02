"""Staging gates added after the v1.5.0 neutral first-read audits.

Each test names the audit finding it comes from (audit/v1.5.0/
FIRST-READ-AUDITS.md). Every one failed on the engine before the gate
existed: the layout passed and a neutral reader still could not read it.
"""
import copy
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
sys.dont_write_bytecode = True

import lettering_core as core  # noqa: E402
import letter as letter_cli  # noqa: E402
import validate  # noqa: E402

TWO = {"canvas": {"w": 800, "h": 760},
       "panels": [{"id": "P", "x": 10, "y": 10, "w": 780, "h": 740,
                   "beat": "P"}],
       "faces": [{"panel": "P", "who": "ava", "box": [130, 330, 160, 175],
                  "expression": "joy"},
                 {"panel": "P", "who": "bo", "box": [500, 420, 150, 165],
                  "expression": "neutral"}],
       "items": [{"kind": "bubble", "panel": "P", "order": 1,
                  "speaker": "ava", "text": "You came back."},
                 {"kind": "bubble", "panel": "P", "order": 2,
                  "speaker": "bo", "text": "I promised."}]}


def run(data):
    lay, fails = core.load_layout(copy.deepcopy(data))
    assert not fails, fails
    fails = core.place(lay)
    return lay, {f.code for f in fails} | {f.code for f in core.check(lay)}


class Baseline(unittest.TestCase):
    def test_clean_two_shot_passes(self):
        self.assertEqual(run(TWO)[1], set())


class FaceAndSubject(unittest.TestCase):
    def test_small_speaking_face_fails(self):            # audits D, E: tiny speakers
        d = copy.deepcopy(TWO)
        d["faces"][0]["box"] = [150, 400, 60, 66]
        self.assertIn("SPEAKER-FACE-TOO-SMALL", run(d)[1])

    def test_small_silent_face_is_allowed(self):
        d = copy.deepcopy(TWO)
        d["faces"].append({"panel": "P", "who": "crowd", "box": [700, 600, 40, 44]})
        self.assertNotIn("SPEAKER-FACE-TOO-SMALL", run(d)[1])

    def test_speaker_needs_an_expression(self):          # audit E: smiling refusals
        d = copy.deepcopy(TWO)
        d["faces"][1].pop("expression")
        self.assertIn("EXPRESSION-MISSING", run(d)[1])

    def test_blocking_neutral_face_does_not_smile(self):
        d = copy.deepcopy(TWO)
        lay, _ = run(d)
        im = letter_cli.blocking_image(lay)
        fc = lay["faces"][1]
        mx, my = [int(v) for v in fc["mouth"]]
        # a flat mouth puts ink on the mouth line itself
        self.assertEqual(im.getpixel((mx, my)), core.INK)

    def test_big_panel_tiny_subject_fails(self):         # audit E: 1.5 screens, tiny figures
        d = copy.deepcopy(TWO)
        d["faces"] = [{"panel": "P", "who": "ava", "box": [300, 300, 60, 66]}]
        d["items"] = []
        self.assertIn("SUBJECT-TOO-SMALL", run(d)[1])

    def test_establishing_shot_is_exempt(self):
        d = copy.deepcopy(TWO)
        d["panels"][0]["establishing"] = True
        d["faces"] = [{"panel": "P", "who": "ava", "box": [300, 300, 60, 66]}]
        d["items"] = []
        self.assertNotIn("SUBJECT-TOO-SMALL", run(d)[1])


class GapsAndCaptions(unittest.TestCase):
    def stack(self, gap, **later):
        return {"canvas": {"w": 800, "h": 2000},
                "panels": [{"id": "A", "x": 0, "y": 0, "w": 800, "h": 400,
                            "beat": "A", "establishing": True},
                           dict({"id": "B", "x": 0, "y": 400 + gap, "w": 800,
                                 "h": 400, "beat": "B",
                                 "establishing": True}, **later)],
                "faces": [], "items": []}

    def test_long_gap_needs_a_reason(self):              # audits A, C, D, E
        self.assertIn("GAP-NO-REASON", run(self.stack(360))[1])

    def test_gap_inside_its_intent_band_passes(self):
        self.assertNotIn("GAP-NO-REASON",
                         run(self.stack(360, gap_intent="contemplation"))[1])

    def test_house_normal_alias_is_not_a_reason(self):
        self.assertIn("GAP-NO-REASON",
                      run(self.stack(360, gap_intent="normal"))[1])

    def test_default_caption_is_a_box_inside_the_panel(self):  # 4 of 5 audits
        d = self.stack(100)
        d["items"] = [{"kind": "caption", "panel": "B", "order": 1,
                       "beat": "B", "text": "Three years later."}]
        lay, got = run(d)
        cap = lay["items"][0]
        pr = lay["panels"]["B"]["rect"]
        self.assertEqual(got, set())
        self.assertTrue(pr[0] <= cap["x"] and cap["x"] + cap["w"] <= pr[2]
                        and pr[1] <= cap["y"] and cap["y"] + cap["h"] <= pr[3])

    def test_box_caption_avoids_props(self):
        d = self.stack(100)
        d["keep_clear"] = [{"panel": "B", "box": [14, 514, 300, 100],
                            "what": "bell"}]
        d["items"] = [{"kind": "caption", "panel": "B", "order": 1,
                       "beat": "B", "text": "Three years later."}]
        self.assertNotIn("TEXT-ON-PROP", run(d)[1])


class OffPanelVoices(unittest.TestCase):
    def two_panels(self, voice_panel_after):
        faces = [{"panel": "Q" if voice_panel_after else "O", "who": "bo",
                  "box": [300, 900 if voice_panel_after else 300, 160, 175],
                  "expression": "neutral"}]
        return {"canvas": {"w": 800, "h": 1400},
                "panels": [{"id": "O", "x": 0, "y": 0, "w": 800, "h": 600,
                            "beat": "O", "establishing": True},
                           {"id": "P", "x": 0, "y": 650, "w": 800, "h": 100,
                            "beat": "P"},
                           {"id": "Q", "x": 0, "y": 780, "w": 800, "h": 600,
                            "beat": "Q", "establishing": True}],
                "faces": faces,
                "items": []}

    def test_offpanel_line_must_name_its_voice(self):    # audits B, E
        d = copy.deepcopy(TWO)
        d["items"] = [{"kind": "bubble", "panel": "P", "order": 1,
                       "speaker": "offpanel:right", "text": "Wait!"}]
        self.assertIn("OFFPANEL-NO-VOICE", run(d)[1])

    def test_voice_seen_only_before_is_not_enough(self):  # audit E6
        lay, _ = core.load_layout(self.two_panels(False))
        lay["items"] = [{"kind": "bubble", "panel": "P", "order": 1,
                         "speaker": "offpanel:left", "voice": "bo",
                         "text": "Wait!", "cx": 200, "cy": 700,
                         "rx": 80, "ry": 40}]
        self.assertIn("OFFPANEL-UNSEEN",
                      {f.code for f in core._check_staging(lay)})

    def test_voice_revealed_next_panel_passes(self):
        lay, _ = core.load_layout(self.two_panels(True))
        lay["items"] = [{"kind": "bubble", "panel": "P", "order": 1,
                         "speaker": "offpanel:left", "voice": "bo",
                         "text": "Wait!"}]
        self.assertNotIn("OFFPANEL-UNSEEN",
                         {f.code for f in core._check_staging(lay)})

    def test_offpanel_tail_is_long_enough_to_see(self):  # audit E: "a notch"
        d = copy.deepcopy(TWO)
        d["items"] = [{"kind": "bubble", "panel": "P", "order": 1,
                       "speaker": "offpanel:right", "voice": "bo",
                       "voice_named_in_line": True, "text": "It's me, Bo!"}]
        lay, got = run(d)
        self.assertEqual(got, set())
        self.assertGreaterEqual(lay["items"][0]["tail"]["length"],
                                core.OFFPANEL_TAIL_MIN)


class SoundAndOverlap(unittest.TestCase):
    def base(self, **sfx):
        d = copy.deepcopy(TWO)
        d["keep_clear"] = [{"panel": "P", "box": [600, 100, 100, 160],
                            "what": "door"}]
        d["items"] = [dict({"kind": "sfx", "panel": "P", "order": 1,
                            "x": 480, "y": 120, "size": 56,
                            "text": "knock"}, **sfx)]
        return d

    def test_sfx_without_source_fails(self):             # audits A, C, D
        self.assertIn("SFX-NO-SOURCE", run(self.base())[1])

    def test_sfx_source_must_be_drawn(self):
        self.assertIn("SFX-SOURCE-NOT-SHOWN",
                      run(self.base(source="bell"))[1])

    def test_sfx_far_from_source_fails(self):            # audit E3
        self.assertIn("SFX-FAR-FROM-SOURCE",
                      run(self.base(source="door", x=60, y=60))[1])

    def test_sfx_beside_source_passes(self):
        self.assertEqual(run(self.base(source="door"))[1], set())

    def test_sfx_over_caption_fails(self):               # E4: CREAK on the caption
        d = self.base(source="door", x=40, y=40)
        d["items"].insert(0, {"kind": "caption", "panel": "P", "order": 0,
                              "beat": "P", "text": "Later that night."})
        self.assertIn("TEXT-OVERLAP", run(d)[1])


class ReadingOrder(unittest.TestCase):
    def test_first_speaker_on_the_right_fails(self):     # audit E5
        d = copy.deepcopy(TWO)
        d["items"][0]["speaker"], d["items"][1]["speaker"] = "bo", "ava"
        self.assertIn("FIRST-SPEAKER-RIGHT", run(d)[1])

    def test_later_balloon_never_starts_higher(self):    # audit E2
        lay, _ = run(TWO)
        a, b = lay["items"]
        b["cy"] = a["cy"] - 20
        b["ry"] = a["ry"]
        codes = {f.code for f in core.check(lay)}
        self.assertIn("READING-ORDER", codes)

    def test_bubble_under_the_face_fails(self):           # audit E4
        lay, _ = run(TWO)
        a = lay["items"][0]
        a["cy"] = lay["faces"][0]["rect"][3] + a["ry"] + 10
        self.assertIn("BUBBLE-BELOW-FACE",
                      {f.code for f in core.check(lay)})


class BlockingProps(unittest.TestCase):
    def test_head_noun_picks_the_shape(self):            # E2: "bell post" drawn as a bell
        self.assertEqual(letter_cli.prop_shape({"what": "bell post"}), "post")
        self.assertEqual(letter_cli.prop_shape({"what": "medicine bottles"}),
                         "bottle")
        self.assertEqual(letter_cli.prop_shape({"what": "the bell"}), "bell")
        self.assertEqual(letter_cli.prop_shape({"what": "ledger"}), "box")

    def test_thought_text_is_upright(self):               # E4: thin italic thought
        self.assertEqual(core.REGISTERS["thought"][1], "dialogue")


class StandInArtReadsAsOneWorld(unittest.TestCase):
    """B2/B3 audits: look-alike figures, a radio that changed colour,
    a new background colour in every panel."""

    def layout(self):
        return {"canvas": {"w": 800, "h": 1100},
                "panels": [{"id": "A", "x": 0, "y": 0, "w": 800, "h": 500, "beat": "A"},
                           {"id": "B", "x": 0, "y": 560, "w": 800, "h": 500, "beat": "B"}],
                "faces": [{"panel": "A", "who": "dadi", "age": "old",
                           "box": [100, 200, 130, 140], "expression": "neutral"},
                          {"panel": "A", "who": "shirin",
                           "box": [500, 200, 130, 140], "expression": "neutral"},
                          {"panel": "A", "who": "radio", "kind": "device",
                           "box": [300, 380, 150, 90], "body_color": [120, 110, 100]}],
                "keep_clear": [{"panel": "B", "what": "Dadi's radio",
                                "box": [300, 900, 150, 90], "color": [200, 160, 60]}],
                "items": []}

    def test_two_people_do_not_look_alike(self):
        lay, _ = core.load_layout(self.layout())
        im = letter_cli.blocking_image(lay)
        hair = [im.getpixel((int(f["rect"][0] + 65), int(f["rect"][1] + 20)))
                for f in lay["faces"][:2]]
        self.assertNotEqual(hair[0], hair[1])

    def test_one_radio_one_colour(self):
        lay, _ = core.load_layout(self.layout())
        im = letter_cli.blocking_image(lay)
        talk = im.getpixel((440, 460))
        shelf = im.getpixel((440, 980))
        self.assertEqual(talk, shelf)

    def test_panels_without_bg_share_the_place_colour(self):
        lay, _ = core.load_layout(self.layout())
        im = letter_cli.blocking_image(lay)
        self.assertEqual(im.getpixel((760, 40)), im.getpixel((760, 600)))


class EpisodeGates(unittest.TestCase):
    def episode(self, tmp, layouts):
        rels = []
        for k, lay in enumerate(layouts, 1):
            rel = "lettering/%02d.layout.json" % k
            p = Path(tmp) / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps(lay))
            rels.append(rel)
        return rels

    def fails(self, layouts):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        rels = self.episode(tmp, layouts)
        r = validate.Result()
        validate._episode_staging(rels, tmp, r, "ep")
        return "\n".join(r.failures)

    def panel(self, pid, y, left, right, lines):
        return {"canvas": {"w": 800, "h": 800}, "panels": [
            {"id": pid, "x": 0, "y": y, "w": 800, "h": 700, "beat": pid}],
            "faces": [{"panel": pid, "who": left, "box": [100, y + 400, 160, 175]},
                      {"panel": pid, "who": right, "box": [500, y + 400, 160, 175]}],
            "items": [{"kind": "bubble", "panel": pid, "order": k + 1,
                       "speaker": who, "text": t}
                      for k, (who, t) in enumerate(lines)]}

    def test_side_swap_fails(self):                      # audit E2
        a = self.panel("P1", 0, "ava", "bo", [("ava", "Hi, Bo.")])
        b = self.panel("P2", 0, "bo", "ava", [("bo", "Hi, Ava.")])
        self.assertIn("SIDE-SWAP", self.fails([a, b]))

    def test_crossing_the_line_on_purpose_passes(self):
        a = self.panel("P1", 0, "ava", "bo", [("ava", "Hi, Bo.")])
        b = self.panel("P2", 0, "bo", "ava", [("bo", "Hi, Ava.")])
        b["panels"][0]["crosses_line"] = True
        self.assertNotIn("SIDE-SWAP", self.fails([a, b]))

    def test_unnamed_speaker_fails(self):                # audit E2: "red-coat person"
        a = self.panel("P1", 0, "ava", "bo", [("ava", "Hello."), ("bo", "Hi.")])
        b = self.panel("P2", 0, "ava", "bo", [("ava", "Well?"), ("bo", "No.")])
        text = self.fails([a, b])
        self.assertIn("NAME-NOT-ON-PAGE: ava", text)
        self.assertIn("NAME-NOT-ON-PAGE: bo", text)

    def test_named_in_a_line_passes(self):
        a = self.panel("P1", 0, "ava", "bo", [("ava", "Hello, bo."),
                                              ("bo", "Hi, ava.")])
        self.assertNotIn("NAME-NOT-ON-PAGE", self.fails([a]))

    def test_bangla_written_name_counts(self):
        a = self.panel("P1", 0, "rahima", "bo", [("rahima", "কেমন আছো, bo?"),
                                                  ("bo", "ভালো, রহিমা।")])
        a["faces"][0]["name_on_page"] = "রহিমা"
        self.assertNotIn("NAME-NOT-ON-PAGE: rahima", self.fails([a]))


class PlanGates(unittest.TestCase):
    def test_box_inside_caption_mode_is_accepted(self):
        self.assertIn("box-inside", validate.CAPTION_MODES)
        self.assertIn("in-panel-corner",
                      validate.CAPTION_PLACEMENTS["box-inside"])

    def test_offpanel_voice_counts_as_its_character_in_speaker_diff(self):
        src = (REPO / "scripts/validate.py").read_text()
        self.assertIn('who.startswith("offpanel") and bubble.get("voice")', src)

    def test_expression_plan_mismatch_is_checked(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        lay = copy.deepcopy(TWO)
        lay["faces"][1]["expression"] = "joy"
        (tmp / "l.json").write_text(json.dumps(lay))
        plan = {"lettering": {"measured_by": "scripts/letter.py",
                              "layouts": ["l.json"]},
                "segments": [{"panels_detail": [{
                    "id": "P", "reference_selection": [
                        {"kind": "character", "subject": "bo",
                         "expression": "grief"}]}]}]}
        r = validate.Result()
        validate._engine_lettering(plan, tmp, r, "plan")
        self.assertIn("EXPRESSION-PLAN-MISMATCH", "\n".join(r.failures))


class TemplatePasses(unittest.TestCase):
    def test_layout_template_passes_every_gate(self):
        data = json.loads((REPO / "templates/lettering-layout.json")
                          .read_text())
        self.assertEqual(run(data)[1], set())


class ReferenceHonesty(unittest.TestCase):
    def test_shipped_example_claims_no_review_it_did_not_get(self):
        meta = json.loads((REPO / "examples/reference-episode/metadata.json")
                          .read_text())
        self.assertNotIn("owner_approver", meta)
        self.assertEqual(meta["status"], "story-locked")
        audit = (REPO / "examples/reference-episode/webtoon/blind-audit.md"
                 ).read_text()
        self.assertIn("not audited", audit)
        self.assertNotIn("Verdict: PASS", audit)


if __name__ == "__main__":
    unittest.main()
