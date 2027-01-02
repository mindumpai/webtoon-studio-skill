"""v1.5.0: every owner failure fails a named gate; the new tools refuse fakes.

Each test builds the failing situation from the owner's evidence
(plate 22, remnant sheets, plates 05/06/11) and asserts the exact code
the engine or tool prints. A passing twin proves the gate is not
simply refusing everything.
"""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import lettering_core as core  # noqa: E402
import story_options  # noqa: E402
import controls  # noqa: E402
import story_check  # noqa: E402

BASE = {"canvas": {"w": 800, "h": 760},
        "panels": [{"id": "P", "x": 10, "y": 10, "w": 780, "h": 740,
                    "beat": "P"}],
        # faces big enough for the subject gate (4% of the panel) and
        # each with the expression the staging gate asks for
        "faces": [{"panel": "P", "who": "ava", "box": [130, 330, 160, 175],
                   "expression": "joy"},
                  {"panel": "P", "who": "bo", "box": [500, 420, 150, 165],
                   "expression": "neutral"}],
        "items": [{"kind": "bubble", "panel": "P", "order": 1,
                   "speaker": "ava", "text": "You came back."},
                  {"kind": "bubble", "panel": "P", "order": 2,
                   "speaker": "bo", "text": "I promised."}]}


def placed(base=BASE):
    lay, fails = core.load_layout(copy.deepcopy(base))
    assert not fails
    fails = core.place(lay)
    return lay, fails


def codes(lay):
    return {f.code for f in core.check(lay)}


def hand(lay, idx, cx, cy, tip, base_dy=None):
    it = lay["items"][idx]
    core.measure(lay, it)
    by = cy + it["ry"] if base_dy is None else cy + base_dy
    it.update(cx=cx, cy=cy, tail={"kind": "triangle", "base": (cx, by),
                                  "tip": tip,
                                  "poly": [(cx - 12, by), (cx + 12, by), tip]})
    return it


class EngineBaseline(unittest.TestCase):
    def test_auto_placement_passes(self):
        lay, fails = placed()
        self.assertEqual(fails, [])
        self.assertEqual(codes(lay), set())


class OwnerFailuresFailByName(unittest.TestCase):
    """Plate 22 fails 1-8 and the plate 05/06/11 teachings."""

    def test_gutter_or_straddle_bubble(self):            # fail 1, plate 06 DO
        lay, _ = placed()
        hand(lay, 0, 400, 10, (205, 450))
        self.assertIn("BUBBLE-OUTSIDE-PANEL", codes(lay))

    def test_giant_tail(self):                          # fail 1
        lay, _ = placed()
        hand(lay, 0, 400, 120, (205, 450))
        self.assertTrue({"TAIL-TOO-LONG", "DETACHED-TAIL"} & codes(lay))

    def test_despair_black_oval_needs_lock(self):        # fail 2
        lay, _ = placed()
        lay["items"][0]["register"] = "despair"
        self.assertIn("REGISTER-LOCK", codes(lay))

    def test_far_from_speaker(self):                     # fail 4
        lay, _ = placed()
        hand(lay, 0, 640, 120, (230, 400))
        self.assertTrue({"FAR-FROM-SPEAKER", "CLOSER-TO-WRONG-FACE"}
                        & codes(lay))

    def test_overlap(self):                              # fail 5
        lay, _ = placed()
        a, b = lay["items"]
        b["cx"], b["cy"] = a["cx"] + 20, a["cy"] + 10
        self.assertIn("BUBBLE-OVERLAP", codes(lay))

    def test_tail_stabs_face(self):                      # fail 6
        lay, _ = placed()
        hand(lay, 0, 210, 180, (210, 400))
        self.assertIn("TAIL-STABS-FACE", codes(lay))

    def test_narration_on_prop(self):                    # fail 7
        data = copy.deepcopy(BASE)
        data["keep_clear"] = [{"panel": "P", "box": [300, 100, 300, 200],
                               "what": "book page"}]
        data["items"] = [{"kind": "caption", "panel": "P", "order": 1,
                          "beat": "P", "style": "bare-inside",
                          "text": "Violin out of pawn."}]
        lay, _ = core.load_layout(data)
        it = lay["items"][0]
        core.measure(lay, it)
        it.update(x=320, y=150, w=it["tw"] + 12, h=it["th"] + 12)
        self.assertTrue({"TEXT-ON-PROP", "CAPTION-ON-ART"} & codes(lay))

    def test_detached_floating_tail(self):               # fail 8
        lay, _ = placed()
        it = lay["items"][1]
        it["tail"] = {"kind": "triangle", "base": (300, 700),
                      "tip": (320, 720),
                      "poly": [(290, 700), (310, 700), (320, 720)]}
        self.assertIn("DETACHED-TAIL", codes(lay))

    def test_tail_points_at_wrong_person(self):          # remnant, plate 06
        lay, _ = placed()
        a = lay["items"][0]
        a["tail"] = {"kind": "triangle",
                     "base": (a["cx"], a["cy"] + a["ry"]),
                     "tip": (560, 430),
                     "poly": [(a["cx"] - 12, a["cy"] + a["ry"]),
                              (a["cx"] + 12, a["cy"] + a["ry"]),
                              (560, 430)]}
        self.assertTrue({"TAIL-WRONG-SPEAKER", "TAIL-TOO-LONG"} & codes(lay))

    def test_tiny_text(self):                            # plate 11 thumb
        data = copy.deepcopy(BASE)
        data["items"][0]["size"] = 20
        lay, _ = core.load_layout(data)
        core.place(lay)
        self.assertIn("TEXT-TOO-SMALL", codes(lay))

    def test_no_room_is_a_fail_not_a_shrink(self):
        data = copy.deepcopy(BASE)
        data["panels"][0].update(w=300, h=260)
        data["faces"] = [{"panel": "P", "who": "ava",
                          "box": [60, 60, 180, 190]}]
        data["items"] = [{"kind": "bubble", "panel": "P", "order": 1,
                          "speaker": "ava",
                          "text": "This line is far too long to fit in a "
                                  "small panel over a big face."}]
        lay, _ = core.load_layout(data)
        fails = core.place(lay)
        self.assertTrue({"NO-ROOM", "NO-FIT"} & {f.code for f in fails})


class StoryOptionsTool(unittest.TestCase):
    def good(self):
        doc = story_options.template("a ferry keeper must break a rule")
        opts = [
            ("The Lighthouse Debt", "A keeper hides that her lamp failed "
             "the night a trawler sank, and a survivor comes asking who "
             "turned it off"),
            ("Garden of Borrowed Days", "Two rival grandmothers share one "
             "allotment plot and discover their late husbands were the "
             "same man"),
            ("Robot Exam", "A repair robot must pass a human school exam to "
             "keep its owner's shop open, but it cannot lie about its "
             "own mistakes"),
            ("Pawned Violin", "A street busker pawns her violin for rent and "
             "a silent pawnbroker starts playing it better than she ever "
             "could at midnight"),
            ("River Without Bridges", "Smugglers kidnap the only ferry pilot "
             "in a flooded town and her little brother has one night to "
             "bring her home alive"),
        ]
        for i, o in enumerate(doc["options"]):
            title, log = opts[i]
            o.update(title=title, logline=log, lead="lead %d" % i,
                     want="get what %s promises" % title, price="her job",
                     hook_panels_1_3="Panel one shows the trouble and "
                                     "panel three asks who caused it",
                     stages={s_: "%s stage of %s" % (s_, title)
                             for s_ in story_options.STAGES},
                     cause_chain=["Trouble starts", "but she hides it",
                                  "therefore people panic",
                                  "so she must confess"],
                     open_loops=[{"question": "who caused it",
                                  "closes_in": "ep2 panel 10"}],
                     episode1_cliffhanger="The stranger holds the missing "
                                          "piece that proves her guilt",
                     cliffhanger_honesty="the piece was shown missing in P4",
                     age10_retell="A girl tells the truth about the trouble "
                                  "even though she could lose everything",
                     why_readers_keep_scrolling="Every few panels the "
                                                "stranger reveals one more "
                                                "secret",
                     risks=["slow start"], written_by="writer-%d" % i,
                     scored_by="scorer",
                     scores={c: 9 - i for c in story_options.CRITERIA})
        story_options.rank(doc)
        doc["owner_choice"] = {"status": "mixed", "pick": None,
                               "mix_of": ["O1", "O3"],
                               "mix_note": "O1 setting and lead with the "
                                           "O3 stranger and his secret",
                               "why": "I like the lighthouse with a twist"}
        return doc

    def test_good_record_passes(self):
        self.assertEqual(story_options.check(self.good()), [])

    def test_template_is_refused(self):
        fails = story_options.check(story_options.template("x"))
        self.assertTrue(any(f.startswith("EMPTY-FIELD") for f in fails))
        self.assertTrue(any(f.startswith("OWNER-PENDING") for f in fails))

    def test_same_method_twice(self):
        doc = self.good()
        doc["options"][1]["method"] = doc["options"][0]["method"]
        self.assertTrue(any("METHOD-REPEATED" in f
                            for f in story_options.check(doc)))

    def test_and_then_chain(self):
        doc = self.good()
        doc["options"][0]["cause_chain"][2] = "and then it rains"
        self.assertTrue(any("AND-THEN" in f for f in story_options.check(doc)))

    def test_self_scored(self):
        doc = self.good()
        doc["options"][0]["scored_by"] = doc["options"][0]["written_by"]
        self.assertTrue(any("SELF-SCORED" in f
                            for f in story_options.check(doc)))

    def test_five_copies_of_one_story(self):
        doc = self.good()
        for o in doc["options"][1:]:
            o["logline"] = doc["options"][0]["logline"]
        self.assertTrue(any("NOT-DISTINCT" in f
                            for f in story_options.check(doc)))

    def test_ranking_must_follow_scores(self):
        doc = self.good()
        doc["ranking"] = list(reversed(doc["ranking"]))
        self.assertTrue(any("RANKING-ORDER" in f
                            for f in story_options.check(doc)))


class ControlsTool(unittest.TestCase):
    def test_every_preset_passes(self):
        for g in controls.PRESETS:
            self.assertEqual(controls.check(controls.new(g)), [], g)

    def test_conflicts_fail_plainly(self):
        c = controls.new("comedy")
        c.update(audience="kids", rating="mature")
        self.assertTrue(any("audience=kids + rating=mature" in f
                            for f in controls.check(c)))
        c = controls.new("horror")
        c["ending"] = "soft"
        self.assertTrue(any("genre=horror + ending=soft" in f
                            for f in controls.check(c)))
        c = controls.new("drama")
        c.update(density="dense", dialogue="talky")
        self.assertTrue(any("density=dense + dialogue=talky" in f
                            for f in controls.check(c)))

    def test_unknown_value(self):
        c = controls.new("romance")
        c["pacing"] = "glacial"
        self.assertTrue(any(f.startswith("VALUE: pacing") for f in
                            controls.check(c)))


class PromptBuilder(unittest.TestCase):
    def run_pb(self, panel_spec, chars=None):
        tmp = Path(tempfile.mkdtemp())
        (tmp / "layout.json").write_text(json.dumps(BASE))
        plan = {"style_lock": "clean soft-cel webtoon rendering thin even "
                              "ink line warm dusk palette",
                "characters": chars if chars is not None else {
                    "ava": {"identity": "Ava seventeen short black bob "
                                        "yellow raincoat freckles left cheek",
                            "sheet": "ava.png"},
                    "bo": {"identity": "Bo eighteen tall brown curly hair "
                                       "green scarf scar right brow",
                           "sheet": "bo.png"}},
                "places": {"dock": {"block": "wooden ferry dock at dusk "
                                             "bell post left",
                                    "view": "dock.png"}},
                "layout": "layout.json", "segment": "01",
                "panels": {"P": panel_spec}}
        (tmp / "p.json").write_text(json.dumps(plan))
        r = subprocess.run([sys.executable, str(REPO / "scripts" /
                                                "prompt_builder.py"),
                            str(tmp / "p.json"), "--out-dir",
                            str(tmp / "out")], capture_output=True,
                           text=True)
        return r, tmp

    def test_writes_prompt_guide_and_sample_first(self):
        r, tmp = self.run_pb({"place": "dock", "shot": "medium two-shot",
                              "action": "Bo steps onto the dock"})
        self.assertEqual(r.returncode, 0, r.stdout)
        text = (tmp / "out" / "01-P.prompt.txt").read_text()
        for part in ("[STYLE LOCK]", "[CHARACTERS]", "[EMPTY ZONES]",
                     "[NO TEXT]", "Ava seventeen short black bob"):
            self.assertIn(part, text)
        self.assertTrue((tmp / "out" / "01-P.guide.png").is_file())
        self.assertTrue((tmp / "out" / "01.sample-first.txt").is_file())

    def test_two_actions_fail(self):
        r, _ = self.run_pb({"place": "dock", "shot": "wide",
                            "action": "Bo runs in and then hugs Ava"})
        self.assertIn("ONE-ACTION", r.stdout)

    def test_missing_identity_fails(self):
        r, _ = self.run_pb({"place": "dock", "shot": "wide",
                            "action": "Bo waves"}, chars={})
        self.assertIn("IDENTITY", r.stdout)

    def test_asking_for_a_bubble_fails(self):
        r, _ = self.run_pb({"place": "dock", "shot": "wide with a speech "
                            "bubble", "action": "Bo waves"})
        self.assertIn("ASKS-FOR-TEXT", r.stdout)


class StoryPull(unittest.TestCase):
    def plan(self):
        panels = []
        for i in range(12):
            panels.append({"id": "P%02d" % (i + 1),
                           "tension": ["up", "up", "release"][i % 3],
                           "payoff": "reveal" if i % 4 == 3 else ""})
        panels[0]["hook"] = True
        panels[1]["shows"] = ["bell"]
        for x in panels[2:]:
            if x["payoff"]:
                x["rests_on"] = ["bell"]
        panels[-1].update(cliffhanger=True, cliff_fact="bell shown in P02")
        return {"segments": [{"panels_detail": panels}]}

    def test_good_passes(self):
        self.assertEqual(story_check.pull_check(self.plan()), [])

    def test_late_hook_and_no_payoff_and_no_release(self):
        p = self.plan()
        ps = p["segments"][0]["panels_detail"]
        ps[0]["hook"] = False
        for x in ps:
            x["payoff"] = ""
            x["tension"] = "up"
        ps[-1]["cliff_fact"] = ""
        fails = " ".join(story_check.pull_check(p))
        for code in ("HOOK-LATE", "NO-PAYOFF", "NO-RELEASE",
                     "CLIFF-UNEARNED"):
            self.assertIn(code, fails)


class ReverseEngineeringRightsGate(unittest.TestCase):
    def run_re(self, *args):
        return subprocess.run([sys.executable, str(REPO / "scripts" /
                                                   "re_extract.py")] +
                              list(args), capture_output=True, text=True)

    def test_rights_are_required(self):
        tmp = tempfile.mkdtemp()
        img = REPO / "examples/reference-episode/webtoon/01.png"
        r = self.run_re("extract", str(img), "--out", tmp)
        self.assertNotEqual(r.returncode, 0)

    def test_links_are_never_downloaded(self):
        tmp = tempfile.mkdtemp()
        r = self.run_re("extract", "https://example.com/ep1.png",
                        "--rights", "own", "--out", tmp)
        self.assertIn("never downloads", r.stdout + r.stderr)

    def test_study_only_stores_no_images_and_needs_notes(self):
        tmp = Path(tempfile.mkdtemp())
        img = REPO / "examples/reference-episode/webtoon/01.png"
        r = self.run_re("extract", str(img), "--rights", "study-only",
                        "--out", str(tmp))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(sorted(p.name for p in tmp.iterdir()),
                         ["extraction.json"])
        r = self.run_re("check", str(tmp / "extraction.json"))
        self.assertIn("MANUAL-EMPTY", r.stdout)
        (tmp / "copy.png").write_bytes(img.read_bytes())
        r = self.run_re("check", str(tmp / "extraction.json"))
        self.assertIn("RIGHTS-STUDY-ONLY", r.stdout)

    def test_measures_panels_and_gaps(self):
        tmp = Path(tempfile.mkdtemp())
        r = self.run_re("extract", str(REPO / "examples/reference-episode/"
                                             "webtoon"),
                        "--rights", "own", "--out", str(tmp))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        doc = json.loads((tmp / "extraction.json").read_text())
        self.assertGreater(doc["summary"]["panels"], 4)


class DialogueAsCaption(unittest.TestCase):
    """B10: 'off-camera' dialogue was allowed as a caption in the
    template and 12 example plans; a spoken line must be a balloon."""

    def test_template_has_no_spoken_caption(self):
        tpl = (REPO / "templates/segment-plan.json").read_text()
        self.assertNotIn('"off-camera"', tpl)


class FreshAgentFindings(unittest.TestCase):
    """Iteration 2: bugs two fresh agents hit using only the skill."""

    def test_offpanel_tail_touches_the_border(self):
        data = copy.deepcopy(BASE)
        data["items"] = [{"kind": "bubble", "panel": "P", "order": 1,
                          "speaker": "offpanel:right", "voice": "bo",
                          "voice_named_in_line": True,
                          "text": "Wait for me, it's Bo!"}]
        lay, _ = core.load_layout(data)
        self.assertEqual(core.place(lay), [])
        self.assertEqual(codes(lay), set())
        tip = lay["items"][0]["tail"]["tip"]
        self.assertGreaterEqual(tip[0], 10 + 780 - 4)

    def test_rounding_in_placed_json_never_fails_check(self):
        lay, _ = placed()
        it = lay["items"][0]
        it["cx"] = round(10 + 14 + it["rx"] - 0.04, 1)
        it["rx"] = round(it["rx"], 1)
        self.assertNotIn("BUBBLE-OUTSIDE-PANEL", codes(lay))

    def test_device_speaker_is_drawn_as_an_object(self):
        import letter as letter_cli
        data = copy.deepcopy(BASE)
        data["faces"][1]["kind"] = "device"
        lay, _ = core.load_layout(data)
        core.place(lay)
        self.assertEqual(codes(lay), set())
        im = letter_cli.blocking_image(lay)
        x0, y0, x1, y1 = [int(v) for v in lay["faces"][1]["rect"]]
        skin = (255, 214, 170)
        px = [im.getpixel((x, y)) for x in range(x0, x1, 4)
              for y in range(y0, y1, 4)]
        self.assertFalse(any(p == skin for p in px))

    def test_diff_mask_covers_angular_balloon_corners(self):
        import art_check
        from PIL import Image
        data = copy.deepcopy(BASE)
        data["items"][0]["register"] = "device"
        data["items"][1]["register"] = "system"
        lay, _ = core.load_layout(data)
        core.place(lay)
        import letter as letter_cli
        placed_data = letter_cli._serialisable(data, lay)
        art = Image.new("RGB", (800, 760), (40, 60, 90))
        lettered = core.draw(art, lay)
        mask = art_check._mask_lettering(placed_data, lay, art.size)
        a, b, m = art.load(), lettered.load(), mask.load()
        stray = sum(1 for x in range(0, 800, 2) for y in range(0, 760, 2)
                    if a[x, y] != b[x, y] and not m[x, y])
        self.assertEqual(stray, 0)

    def test_bangla_balloons_are_fitted_wider(self):
        base = {"canvas": {"w": 800, "h": 700},
                "panels": [{"id": "P", "x": 0, "y": 0, "w": 800, "h": 700,
                            "beat": "P"}],
                "faces": [{"panel": "P", "who": "a", "box": [300, 400, 180, 190],
                           "expression": "neutral"}],
                "items": [{"kind": "bubble", "panel": "P", "order": 1,
                           "speaker": "a", "text": "বৃষ্টি নামলেই ফেরি ছাড়বে।"}]}
        lay, _ = core.load_layout(base)
        self.assertEqual(core.place(lay), [])
        self.assertEqual(codes(lay), set())
        self.assertGreaterEqual(lay["items"][0]["size"], 36)

    def test_short_plan_scales_variety_quotas(self):
        import validate
        r = validate.Result()
        panels = [{"id": "P%02d" % i, "type": t} for i, t in
                  enumerate("CDBA", 1)]
        plan = {"segments": [{"panels_detail": panels}]}
        validate._check_form_plan(plan, r, "short plan")
        text = "\n".join(r.failures)
        self.assertNotIn("tall peak (F)", text)
        self.assertNotIn("at least 2 detail", text)

    def test_not_approved_is_not_an_approver(self):
        import validate
        for v in ("not approved (owner absent)", "pending", "simulated"):
            self.assertFalse(validate._meaningful_person(v), v)
        self.assertTrue(validate._meaningful_person("Rahima Akter"))

    def test_bangla_sfx_has_no_case_rule(self):
        import validate
        self.assertFalse(any(c.isalpha() and c.lower() != c.upper()
                             for c in "ঝমঝম"))

    def test_divide_has_short_class(self):
        import divide_episodes
        self.assertIn("short", divide_episodes.LENGTH_CLASSES)
        self.assertEqual(divide_episodes.LENGTH_CLASSES,
                         __import__("validate").LENGTH_CLASSES)

    def test_scaffold_registry_pointer_is_not_an_embedded_copy(self):
        import validate
        r = validate.Result()
        validate._resolve_embedded_registries(
            {"place_registry": "places/registry.json",
             "character_registry": "characters/registry.json"},
            r, "episode plan", [], [], None, None)
        self.assertFalse(any("must be a list" in f for f in r.failures))

    def test_first_read_sheet_is_an_answer_key(self):
        r = subprocess.run([sys.executable, str(REPO / "scripts/letter.py"),
                            "first-read", str(REPO / "examples/reference-"
                                              "episode/lettering/01.placed.json")],
                           capture_output=True, text=True)
        self.assertIn("ANSWER KEY", r.stdout)
