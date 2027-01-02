"""v1.5.1: the 13 findings of the pull-request review of v1.5.0.

Each test rebuilds the reviewer's failure scenario. Every one failed on
v1.5.0 (e1103b3) and passes here; audit/v1.5.1/TEST-RESULTS.md records
the red and green runs.
"""
import copy
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import lettering_core as core  # noqa: E402
import validate  # noqa: E402

PANEL = {"id": "P1", "x": 0, "y": 200, "w": 800, "h": 600, "beat": "P1"}


class Sink(object):
    def __init__(self):
        self.failures, self.passes, self.pending = [], [], []

    def fail(self, m):
        self.failures.append(m)

    def ok(self, m):
        self.passes.append(m)

    def pend(self, m):
        self.pending.append(m)


def _layout(items, faces=None):
    return {"canvas": {"w": 800, "h": 1000}, "panels": [dict(PANEL)],
            "faces": faces if faces is not None else [
                {"panel": "P1", "who": "ava", "box": [120, 480, 160, 170],
                 "expression": "neutral"},
                {"panel": "P1", "who": "bo", "box": [520, 500, 150, 165],
                 "expression": "neutral"}],
            "items": items}


class Finding1EngineLayoutsResolveFromSeriesFolder(unittest.TestCase):
    def test_layout_found_when_run_from_elsewhere(self):
        with tempfile.TemporaryDirectory() as tmp:
            series = Path(tmp) / "S"
            (series / "lettering").mkdir(parents=True)
            (series / "lettering" / "01.layout.json").write_text(json.dumps(
                _layout([{"kind": "bubble", "panel": "P1", "order": 1,
                          "speaker": "ava", "text": "You came back, Bo."},
                         {"kind": "bubble", "panel": "P1", "order": 2,
                          "speaker": "bo", "text": "I said I would, Ava."}])))
            plan = {"lettering": {"measured_by": "scripts/letter.py",
                                  "layouts": ["lettering/01.layout.json"]},
                    "segments": []}
            sink = Sink()
            cwd = os.getcwd()
            os.chdir(tmp)            # NOT the series folder
            try:
                validate._engine_lettering(plan, series, sink, "segment plan")
            finally:
                os.chdir(cwd)
            self.assertFalse([f for f in sink.failures if "missing" in f],
                             sink.failures)

    def test_episode_validation_passes_series_as_base_dir(self):
        src = (REPO / "scripts" / "validate.py").read_text(encoding="utf-8")
        block = src[src.index("(place_entries, character_entries, roots, "
                              "planned_places,"):]
        block = block[:block.index("# Video gate")]
        self.assertEqual(block.count("base_dir=series"), 2, block)


class Finding2NameOnPageIgnoresCase(unittest.TestCase):
    def test_template_layout_names_its_speakers(self):
        sink = Sink()
        validate._episode_staging(["templates/lettering-layout.json"], REPO,
                                  sink, "tpl")
        self.assertFalse([f for f in sink.failures
                          if "NAME-NOT-ON-PAGE" in f], sink.failures)

    def test_name_still_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "a.json"
            p.write_text(json.dumps(_layout([
                {"kind": "bubble", "panel": "P1", "order": 1,
                 "speaker": "ava", "text": "You came back."},
                {"kind": "bubble", "panel": "P1", "order": 2,
                 "speaker": "bo", "text": "I promised."}])))
            sink = Sink()
            validate._episode_staging(["a.json"], tmp, sink, "x")
            self.assertTrue([f for f in sink.failures
                             if "NAME-NOT-ON-PAGE" in f])

    def test_name_inside_a_longer_word_is_not_a_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "a.json"
            p.write_text(json.dumps(_layout([
                {"kind": "bubble", "panel": "P1", "order": 1,
                 "speaker": "bo", "text": "The boat is late."}],
                faces=[{"panel": "P1", "who": "bo",
                        "box": [520, 500, 150, 165],
                        "expression": "neutral"}])))
            sink = Sink()
            validate._episode_staging(["a.json"], tmp, sink, "x")
            self.assertTrue([f for f in sink.failures
                             if "NAME-NOT-ON-PAGE" in f])


class Finding3CapsuleCaption(unittest.TestCase):
    def _run(self, style):
        lay, fails = core.load_layout(_layout([
            {"kind": "caption", "panel": "P1", "beat": "P1",
             "style": style, "text": "Later."}]))
        self.assertEqual(fails, [])
        fails = core.place(lay) + core.check(lay)
        return {f.code for f in fails}

    def test_capsule_is_placed_inside_and_passes(self):
        self.assertFalse({"CAPTION-UNANCHORED", "CAPTION-OUTSIDE-PANEL"}
                         & self._run("capsule"))

    def test_unknown_style_is_named(self):
        self.assertIn("CAPTION-STYLE-UNKNOWN", self._run("cloud-banner"))


def _render(data):
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "plan.json"
        p.write_text(json.dumps(data))
        return subprocess.run(
            [sys.executable, str(REPO / "scripts" / "lettering_render.py"),
             str(p), "--out", str(Path(tmp) / "o.svg")],
            capture_output=True, text=True, timeout=60)


class Finding4RenderNoPanelIsAPlainStop(unittest.TestCase):
    def test_no_traceback(self):
        r = _render({"panels": [{"id": "P1", "x": 0, "y": 0, "w": 800,
                                 "h": 600}],
                     "font": {"size": 36},
                     "items": [{"kind": "caption", "shape": "capsule",
                                "text": "Later.", "x": 100, "y": 100,
                                "w": 300, "h": 140}]})
        self.assertNotIn("Traceback", r.stdout + r.stderr)
        self.assertIn("names no panel", r.stdout + r.stderr)


class Finding5EngineModeKeepsGrammarFailures(unittest.TestCase):
    def test_banned_type_and_register_mismatch_still_fail(self):
        sink = Sink()
        proxy = validate._EngineMeasured(sink)
        proxy.fail("segment plan panel P01 bubble type 'rounded-rect' is "
                   "banned/legacy; use 'oval'")
        proxy.fail("segment plan panel P01 bubble type 'jagged' does not "
                   "match register 'speech' (must be 'oval')")
        proxy.fail("segment plan panel P01 tail_target 'bo' is not its "
                   "speaker; tail_target names who the tail aims at")
        proxy.fail("segment plan panel P01 GUTTER BUBBLE FAIL: "
                   "bubble_space.zone 'white-gutter' reserves gutter space")
        self.assertEqual(len(sink.failures), 4)

    def test_pure_geometry_still_dropped(self):
        sink = Sink()
        proxy = validate._EngineMeasured(sink)
        proxy.fail("segment plan panel P01 bubble padding_side_px 12 "
                   "under 28")
        proxy.fail("segment plan panel P01 bubble has no tail_target; the "
                   "script names the tail target per bubble")
        self.assertEqual(sink.failures, [])


class Finding6MixedLayoutIsPlaced(unittest.TestCase):
    def test_hand_placed_caption_does_not_unplace_bubbles(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "lettering").mkdir()
            (base / "lettering" / "01.layout.json").write_text(json.dumps(
                _layout([{"kind": "caption", "panel": "P1", "beat": "P1",
                          "style": "box-inside", "text": "Dawn.",
                          "x": 30, "y": 230, "w": 160, "h": 80},
                         {"kind": "bubble", "panel": "P1", "order": 1,
                          "speaker": "ava", "text": "You came back, Bo."},
                         {"kind": "bubble", "panel": "P1", "order": 2,
                          "speaker": "bo", "text": "I said I would, Ava."}])))
            plan = {"lettering": {"measured_by": "scripts/letter.py",
                                  "layouts": ["lettering/01.layout.json"]},
                    "segments": []}
            sink = Sink()
            validate._engine_lettering(plan, base, sink, "segment plan")
            self.assertFalse([f for f in sink.failures if "UNPLACED" in f],
                             sink.failures)


def _series_with_quotes(tmp):
    series = Path(tmp) / "S"
    (series / "script").mkdir(parents=True)
    (series / "lettering").mkdir()
    (series / "script" / "dialogue-script.md").write_text(
        '- P01 A: **Mina:** "The rule is the rule."\n', encoding="utf-8")
    (series / "segment-plan.json").write_text(json.dumps({
        "segments": [{"panels_detail": [{"id": "P01", "bubbles": [
            {"speaker": "Mina", "text": "The rule is the rule."}]}]}]}))
    return series


class Finding7QuotesNormalisedOnBothSides(unittest.TestCase):
    def test_quoted_script_matches_unquoted_plan(self):
        with tempfile.TemporaryDirectory() as tmp:
            series = _series_with_quotes(tmp)
            sink = Sink()
            validate._check_script_plan_diff(series, {}, sink)
            self.assertEqual(sink.failures, [])

    def test_norm_line(self):
        self.assertEqual(validate._norm_line('  "Hi."  '), "Hi.")
        self.assertEqual(validate._norm_line("\u201cHi.\u201d"), "Hi.")
        self.assertEqual(validate._norm_line('He said "no".'),
                         'He said "no".')

    def test_lettering_diff_uses_the_same_form(self):
        src = (REPO / "scripts" / "validate.py").read_text(encoding="utf-8")
        self.assertIn("lettered[_norm_line(whole)] += 1", src)  # v1.6.0: chains rejoined first
        self.assertNotIn("t.strip('\"') for t in script_texts", src)


class Finding8ShoutNeedsNoLock(unittest.TestCase):
    def test_jagged_shout_renders_without_lock(self):
        r = _render({"panels": [{"id": "P1", "x": 0, "y": 0, "w": 800,
                                 "h": 600}],
                     "font": {"size": 36}, "register_locks": [],
                     "items": [{"kind": "bubble", "shape": "jagged",
                                "panel": "P1", "text": "STOP!",
                                "x": 200, "y": 150, "w": 360,
                                "h": 200}]})
        self.assertIn("PASS", r.stdout, r.stdout + r.stderr)


class Finding9OnePanelSampleQuota(unittest.TestCase):
    def test_need_types_capped(self):
        src = (REPO / "scripts" / "validate.py").read_text(encoding="utf-8")
        self.assertIn("need_types = min(n_pan, 5, max(2, n_pan - 2))", src)


class Finding10MaskFallbackDrawsBoxes(unittest.TestCase):
    def test_fallback_masks_item_boxes(self):
        import art_check
        import letter

        def boom(_data):
            raise KeyError("font")
        saved = letter._restore
        letter._restore = boom          # the engine layer cannot be drawn
        try:
            data = {"items": [{"kind": "caption", "x": 10, "y": 10,
                               "w": 50, "h": 20}], "panels": []}
            m = art_check._mask_lettering(data, None, (100, 100))
        finally:
            letter._restore = saved
        self.assertEqual(m.getpixel((30, 20)), 255)
        self.assertEqual(m.getpixel((95, 95)), 0)


class Extra1VoteHasNoTail(unittest.TestCase):
    def test_vote_register_tail_free(self):
        self.assertEqual(core.REGISTERS["vote"][2], "none")
        self.assertNotIn("vote", core.REGISTER_ALIASES)


class Extra2PendingPrintedOnce(unittest.TestCase):
    def test_pend_dedupes(self):
        r = validate.Result()
        r.pend("simulated retell")
        r.pend("simulated retell")
        self.assertEqual(r.pending, ["simulated retell"])


class Extra3ShortRealNamesAccepted(unittest.TestCase):
    def test_na_rae_is_a_person(self):
        self.assertTrue(validate._meaningful_person("Na Rae"))
        self.assertFalse(validate._meaningful_person("n/a"))
        self.assertFalse(validate._meaningful_person("NA"))
        self.assertFalse(validate._meaningful_person("self"))


if __name__ == "__main__":
    unittest.main()


import story_check  # noqa: E402


class Gap8FactLedger(unittest.TestCase):
    """GAPS.md 8: a payoff that rests on an unshown or only-spoken fact."""

    def panels(self):
        return [{"id": "P01", "tension": "hold", "hook": True,
                 "shows": ["bell"], "tells": ["rule"]},
                {"id": "P02", "tension": "up", "payoff": "reveal",
                 "rests_on": ["bell"]},
                {"id": "P03", "tension": "release", "cliffhanger": True,
                 "cliff_fact": "bell shown in P01", "rests_on": ["bell"]}]

    def test_shown_fact_passes(self):
        self.assertEqual(story_check.fact_ledger(self.panels()), [])

    def test_only_spoken_fails(self):
        ps = self.panels()
        ps[1]["rests_on"] = ["rule"]
        self.assertIn("KEY-FACT-ONLY-SPOKEN",
                      " ".join(story_check.fact_ledger(ps)))

    def test_said_twice_passes(self):
        ps = self.panels()
        ps[1]["tells"] = ["rule"]
        ps[2]["rests_on"] = ["rule"]
        self.assertEqual(story_check.fact_ledger(ps), [])

    def test_missing_setup_and_missing_rests_on(self):
        ps = self.panels()
        ps[1]["rests_on"] = ["map"]
        del ps[2]["rests_on"]
        out = " ".join(story_check.fact_ledger(ps))
        self.assertIn("SETUP-MISSING", out)
        self.assertIn("RESTS-ON-MISSING", out)

    def test_same_panel_setup_is_not_earlier(self):
        ps = self.panels()
        ps[1]["shows"] = ["map"]
        ps[1]["rests_on"] = ["map"]
        self.assertIn("SETUP-MISSING", " ".join(story_check.fact_ledger(ps)))


class StalePanelSpec(unittest.TestCase):
    """Found in review: the reference episode's panel_spec described
    another story, a 0x0 panel and the wrong subject."""

    def panel(self, **spec):
        base = {"subject": "Mina", "subject_motion": "she rings the bell",
                "scene": "ferry-dock - Mina rings the bell at sundown",
                "spatial_framing": "close shot, panel 800x700 at 800 width",
                "camera": "face readable"}
        base.update(spec)
        return {"id": "P01", "shot": "close", "w": 800, "h": 700,
                "characters": ["Mina"], "panel_spec": base,
                "story_beat": "Mina rings the last bell at sundown"}

    def fails(self, panel):
        sink = Sink()
        validate._check_panel_specs([panel], sink, "t")
        return " ".join(f for f in sink.failures if "STALE" in f)

    def test_true_spec_passes(self):
        self.assertEqual(self.fails(self.panel()), "")

    def test_other_story_scene_fails(self):
        self.assertIn("shares no word", self.fails(self.panel(
            scene="ferry-dock - hook: rain falls upward over night market")))

    def test_wrong_size_and_shot_fail(self):
        out = self.fails(self.panel(
            spatial_framing="none shot, panel 0x0 at 800 width"))
        self.assertIn("does not name the panel's shot", out)
        self.assertIn("does not give the panel size", out)

    def test_wrong_subject_fails(self):
        self.assertIn("names nobody", self.fails(self.panel(subject="Jonah")))

    def test_reference_episode_is_clean(self):
        plan = json.loads((REPO / "examples/reference-episode/"
                           "segment-plan.json").read_text(encoding="utf-8"))
        ps = [p for s in plan["segments"] for p in s["panels_detail"]]
        sink = Sink()
        validate._check_panel_specs(ps, sink, "ref")
        self.assertFalse([f for f in sink.failures if "STALE" in f],
                         sink.failures)
        self.assertEqual(story_check.pull_check(plan), [])


class Gap7ExamplePlansPassPull(unittest.TestCase):
    def test_every_example_plan_passes_pull(self):
        d = REPO / "examples" / "dry-test-fresh-profile"
        for f in sorted(d.glob("segment-plan-*.json")):
            if f.name == "segment-plan-stiff-bad.json":
                continue
            plan = json.loads(f.read_text(encoding="utf-8"))
            self.assertEqual(story_check.pull_check(plan), [], f.name)
