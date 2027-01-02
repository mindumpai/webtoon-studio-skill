"""v1.3.0 story-first gates, integration fields, and tools."""
import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from validate import validate_series  # noqa: E402
import image_index_check  # noqa: E402
import lettering_render  # noqa: E402
import reader_build  # noqa: E402

GOOD = REPO / "examples" / "dry-test-fresh-profile" / \
    "segment-plan-good.json"
GENRES = ("drama", "romance", "action", "fantasy", "sci-fi",
          "anime", "comedy", "horror", "slice")


class _Plan(unittest.TestCase):
    def fails(self, mutate):
        plan = json.loads(GOOD.read_text())
        mutate(plan)
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        path = tmp / "plan.json"
        path.write_text(json.dumps(plan))
        return "\n".join(validate_series(path).failures)


class StoryGates(_Plan):
    def test_good_story_passes(self):
        self.assertEqual(self.fails(lambda p: None), "")

    def test_missing_story_lock_fails(self):
        fails = self.fails(lambda p: p.pop("story"))
        self.assertIn("story lock is required before form", fails)

    def test_and_then_beat_fails(self):
        def mutate(plan):
            plan["story"]["beats"][1]["cause_link"] = "and-then"
        self.assertIn("never and-then", self.fails(mutate))

    def test_shuffleable_beat_fails(self):
        def mutate(plan):
            plan["story"]["beats"][2]["cause_from"] = "B9"
        self.assertIn("shuffleable", self.fails(mutate))

    def test_unpaired_thread_fails(self):
        def mutate(plan):
            plan["story"]["threads"][0].pop("payoff_episode")
        self.assertIn("setup/payoff must be paired",
                      self.fails(mutate))

    def test_subplot_cap_fails(self):
        def mutate(plan):
            for i in range(3):
                plan["story"]["threads"].append({
                    "id": "C%d" % i, "kind": "subplot-c",
                    "setup_episode": "episode-01",
                    "payoff_episode": "episode-02",
                    "status": "planted"})
        self.assertIn("B + 2 cap", self.fails(mutate))

    def test_retell_author_as_auditor_fails(self):
        def mutate(plan):
            plan["story"]["retell"]["auditors"][0]["auditor"] = \
                plan["story"]["retell"]["author"]
        self.assertIn("auditor != author", self.fails(mutate))

    def test_unresolved_confusion_fails(self):
        def mutate(plan):
            plan["story"]["retell"]["auditors"][1]["confusion"] = \
                [{"text": "why did she leave?", "resolved": False}]
        self.assertIn("unresolved confusion is a FAIL",
                      self.fails(mutate))

    def test_missing_age_and_relay_fail(self):
        def mutate(plan):
            plan["story"]["retell"]["auditors"] = \
                plan["story"]["retell"]["auditors"][:2]
            # v1.5.1: "pending" is an honest PENDING line (see
            # test_v151_issue14 PendingStoryGates); any other non-pass
            # status still fails
            plan["story"]["retell"]["mute_test"]["status"] = \
                "skipped"
        fails = self.fails(mutate)
        self.assertIn("age-20", fails)
        self.assertIn("mute_test", fails)

    def test_episode_sentence_field_fails(self):
        def mutate(plan):
            plan["story"]["episode_sentence"].pop("open_question")
        self.assertIn("episode_sentence.open_question",
                      self.fails(mutate))


class IntegrationFields(_Plan):
    def test_panel_spec_omission_fails(self):
        def mutate(plan):
            panel = plan["segments"][0]["panels_detail"][1]
            panel["panel_spec"].pop("camera")
        self.assertIn("panel_spec.camera", self.fails(mutate))

    def test_mood_adjective_without_visual_cause_fails(self):
        def mutate(plan):
            panel = plan["segments"][0]["panels_detail"][1]
            panel["composition"] = "a moody epic shot"
            panel.pop("visual_cause")
        self.assertIn("visual_cause", self.fails(mutate))

    def test_reference_role_numbering_fails(self):
        def mutate(plan):
            for seg in plan["segments"]:
                for panel in seg["panels_detail"]:
                    if panel.get("reference_selection"):
                        panel["reference_selection"][0][
                            "role_number"] = 9
                        return
        self.assertIn("role_number", self.fails(mutate))

    def test_ledger_font_bands(self):
        def old_standard(plan):
            plan["lettering"]["sizes_px_at_800"].update(
                dialogue=24, whisper=18)
        fails = self.fails(old_standard)
        self.assertIn("outside 34-48", fails)  # v1.5.1 band
        self.assertIn("whisper", fails)


class GenreProof(unittest.TestCase):
    def test_all_genre_plans_pass_with_story(self):
        folder = REPO / "examples" / "dry-test-fresh-profile"
        plans = {"drama": "segment-plan-good.json"}
        for genre in GENRES[1:]:
            plans[genre] = "segment-plan-%s.json" % genre
        for genre, name in plans.items():
            with self.subTest(genre=genre):
                result = validate_series(folder / name)
                self.assertEqual(result.failures, [],
                                 result.report())
                plan = json.loads((folder / name).read_text())
                self.assertEqual(plan["genre_profile"], genre)
                self.assertIn("episode_sentence", plan["story"])


class Tools(unittest.TestCase):
    def test_story_check_cli(self):
        run = subprocess.run(
            [sys.executable, str(REPO / "scripts" / "story_check.py"),
             str(GOOD)], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout)
        self.assertIn("story lock", run.stdout)
        bad = subprocess.run(
            [sys.executable, str(REPO / "scripts" / "story_check.py"),
             str(REPO / "nope.json")], capture_output=True, text=True)
        self.assertEqual(bad.returncode, 1)
        self.assertIn("STOP:", bad.stdout)
        self.assertNotIn("Traceback", bad.stdout + bad.stderr)

    def test_image_index_check(self):
        self.assertEqual(
            image_index_check.check(REPO / "references" / "images"),
            [])
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        (tmp / "README.md").write_text("![x](01-a.png)\n")
        failures = image_index_check.check(tmp)
        self.assertTrue(any("does not exist" in f
                            for f in failures))

    def test_lettering_render_svg_and_proof(self):
        plan = {"canvas": {"w": 800, "h": 600},
                "panel": {"x": 0, "y": 0, "w": 800, "h": 600},  # v1.5.0: panel required (B01)
                "font": {"family": "sans-serif", "size": 36},
                "items": [
                    {"kind": "bubble", "shape": "oval",
                     "text": "Fix my umbrella.", "x": 80, "y": 60,
                     "w": 360, "h": 160, "reading_order": 1,
                     "tail": {"to_x": 300, "to_y": 290}},
                    {"kind": "caption", "shape": "bare",
                     "text": "That night.", "x": 40, "y": 420,
                     "w": 240, "h": 70, "reading_order": 2},
                    {"kind": "sfx", "text": "TOK", "x": 520,
                     "y": 200, "w": 160, "h": 80,
                     "reading_order": 3}]}
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        plan_path = tmp / "lettering.json"
        plan_path.write_text(json.dumps(plan))
        out = tmp / "overlay.svg"
        self.assertEqual(lettering_render.main(
            [str(plan_path), "--out", str(out), "--proof"]), 0)
        svg = out.read_text()
        self.assertIn('width="390"', svg)
        self.assertIn("umbrella.", svg)
        self.assertIn("<ellipse", svg)
        self.assertIn("<rect", svg)
        bad = copy.deepcopy(plan)
        bad["items"][0]["shape"] = "rounded-rect"
        plan_path.write_text(json.dumps(bad))
        self.assertEqual(lettering_render.main(
            [str(plan_path), "--out", str(out)]), 1)

    def test_lettering_render_png_if_pillow(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow not installed")
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        panel = tmp / "panel.png"
        Image.new("RGB", (800, 600), "white").save(panel)
        plan = {"canvas": {"w": 800, "h": 600},
                "panel": {"x": 0, "y": 0, "w": 800, "h": 600},  # v1.5.0: panel required (B01)
                "items": [{"kind": "bubble", "shape": "oval",
                           "text": "Hello there.", "x": 80,
                           "y": 60, "w": 360, "h": 120,
                           "reading_order": 1,
                           "tail": {"to_x": 300, "to_y": 250}}]}
        plan_path = tmp / "lettering.json"
        plan_path.write_text(json.dumps(plan))
        out = tmp / "lettered.png"
        self.assertEqual(lettering_render.main(
            [str(plan_path), "--panel", str(panel),
             "--out", str(out), "--proof"]), 0)
        with Image.open(out) as image:
            self.assertEqual(image.width, 390)

    def test_reader_build(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        episode = tmp / "ep"
        (episode / "webtoon").mkdir(parents=True)
        (episode / "metadata.json").write_text(
            json.dumps({"title": "Test Episode"}))
        for name in ("cover.svg", "01.svg", "02.svg"):
            (episode / "webtoon" / name).write_text(
                "<svg xmlns='http://www.w3.org/2000/svg'></svg>")
        built, error = reader_build.build(episode)
        self.assertIsNone(error)
        page = built.read_text()
        self.assertIn("Test Episode", page)
        self.assertLess(page.index("cover.svg"),
                        page.index("01.svg"))
        self.assertIn('alt="Test Episode segment 01"', page)
        built2, error2 = reader_build.build(tmp / "missing")
        self.assertIsNone(built2)
        self.assertIn("STOP:", error2)


if __name__ == "__main__":
    unittest.main()
