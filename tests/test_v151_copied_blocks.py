"""v1.5.1 copied-block tests. The genre dry-test plans were made by
copying one plan and editing it, and kept blocks from the source
story: a story lead who is not in the cast, a speaker or power user
from another cast, and a panel that repeats another panel's beat.
Each gate test below was written before its gate and failed first."""
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from validate import validate_series  # noqa: E402

DRY = REPO / "examples" / "dry-test-fresh-profile"
GOOD = DRY / "segment-plan-good.json"
CODES = ("STORY-LEAD-NOT-IN-CAST", "SPEAKER-NOT-IN-CAST",
         "POWER-USER-NOT-IN-CAST", "DUPLICATE-PANEL-BEAT",
         "DUPLICATE-PANEL-LINE")


def _panels(plan):
    return [p for s in plan["segments"] for p in s["panels_detail"]]


def _panel(plan, pid):
    return next(p for p in _panels(plan) if p["id"] == pid)


def _failures(plan):
    tmp = Path(tempfile.mkdtemp())
    try:
        (tmp / "webtoon").mkdir()
        (tmp / "webtoon" / "01.webp").write_bytes(b"artifact" * 20)
        path = tmp / "plan.json"
        path.write_text(json.dumps(plan))
        return "\n".join(validate_series(path).failures)
    finally:
        shutil.rmtree(tmp)


def _good():
    return json.loads(GOOD.read_text(encoding="utf-8"))


class CopiedBlockGates(unittest.TestCase):
    def test_good_plan_has_no_copied_block_failure(self):
        out = _failures(_good())
        for code in CODES:
            self.assertFalse(code in out, code)

    def test_story_lead_not_in_cast_fails(self):
        """(a) the story block names a lead from another story."""
        plan = _good()
        plan["story"]["lead"]["name"] = "Oskar"
        self.assertIn("STORY-LEAD-NOT-IN-CAST", _failures(plan))

    def test_episode_sentence_who_not_in_cast_fails(self):
        plan = _good()
        plan["story"]["episode_sentence"]["who"] = "Oskar"
        self.assertIn("STORY-LEAD-NOT-IN-CAST", _failures(plan))

    def test_overheard_speaker_not_in_cast_fails(self):
        """(b) an overheard or gutter line skipped the panel-characters
        check, so a speaker from another cast passed."""
        plan = _good()
        bubble = next(b for p in _panels(plan) for b in p["bubbles"])
        bubble["speaker"] = "Oskar"
        bubble["tail_target"] = "Oskar"
        bubble["overheard"] = True
        self.assertIn("SPEAKER-NOT-IN-CAST", _failures(plan))

    def test_offpanel_voice_not_in_cast_fails(self):
        plan = _good()
        bubble = next(b for p in _panels(plan) for b in p["bubbles"])
        bubble["speaker"] = "offpanel:left"
        bubble["tail_target"] = "offpanel:left"
        bubble["voice"] = "Oskar"
        self.assertIn("SPEAKER-NOT-IN-CAST", _failures(plan))

    def test_power_user_not_in_cast_fails(self):
        plan = _good()
        _panel(plan, "P10")["power"]["user"] = "Oskar"
        self.assertIn("POWER-USER-NOT-IN-CAST", _failures(plan))

    def test_valid_voices_do_not_fail(self):
        """Off-panel voices, device and system speakers are not cast
        members and must keep passing the cast gate."""
        plan = _good()
        bubbles = [b for p in _panels(plan) for b in p["bubbles"]]
        bubbles[0].update({"speaker": "offpanel:right",
                           "tail_target": "offpanel:right"})
        bubbles[1].update({"speaker": "offpanel:left",
                           "tail_target": "offpanel:left",
                           "voice": "spirit"})
        bubbles[2].update({"speaker": "radio", "register": "device",
                           "device": "radio"})
        bubbles[3].update({"speaker": "Market PA",
                           "register": "system"})
        out = _failures(plan)
        self.assertNotIn("SPEAKER-NOT-IN-CAST", out)

    def test_duplicate_story_beat_fails(self):
        """(c) P11 carried P03's beat word for word."""
        plan = _good()
        _panel(plan, "P11")["story_beat"] = \
            _panel(plan, "P03")["story_beat"]
        out = _failures(plan)
        self.assertIn("DUPLICATE-PANEL-BEAT", out)
        self.assertRegex(out, r"P03.*P11|P11.*P03")

    def test_duplicate_scene_and_action_fails(self):
        plan = _good()
        spec3 = _panel(plan, "P03")["panel_spec"]
        spec11 = _panel(plan, "P11")["panel_spec"]
        spec11["scene"] = spec3["scene"]
        spec11["subject_motion"] = spec3["subject_motion"]
        self.assertIn("DUPLICATE-PANEL-BEAT", _failures(plan))

    def test_duplicate_line_in_p03_and_p11_fails(self):
        """The action plan's P11 repeated P03's line word for word."""
        plan = _good()
        _panel(plan, "P11")["bubbles"][0]["text"] = \
            _panel(plan, "P03")["bubbles"][0]["text"]
        self.assertIn("DUPLICATE-PANEL-LINE", _failures(plan))

    def test_marked_callback_line_passes(self):
        plan = _good()
        bubble = _panel(plan, "P11")["bubbles"][0]
        bubble["text"] = _panel(plan, "P03")["bubbles"][0]["text"]
        bubble["repeat_of"] = "P03"
        self.assertNotIn("DUPLICATE-PANEL-LINE", _failures(plan))


class DryPlansCarryTheirOwnStory(unittest.TestCase):
    """Every genre dry-test plan names its own lead and cast."""

    def plans(self):
        for f in sorted(DRY.glob("segment-plan-*.json")):
            if f.name != "segment-plan-stiff-bad.json":
                yield f, json.loads(f.read_text(encoding="utf-8"))

    def test_no_copied_block_failures(self):
        for f, plan in self.plans():
            out = _failures(plan)
            for code in CODES:
                self.assertFalse(code in out, "%s: %s" % (f.name, code))

    def test_no_umbrella_story_outside_the_umbrella_cast(self):
        for f, plan in self.plans():
            cast = {c["name"] for c in plan["characters"]}
            if "Mina" in cast:
                continue
            text = json.dumps(plan)
            for word in ("Mina", "umbrella", "Spirit", "rain canopy"):
                self.assertFalse(word in text, "%s still names %r"
                                 % (f.name, word))

    def test_lead_and_episode_job_match_the_cast(self):
        for f, plan in self.plans():
            cast = {c["name"] for c in plan["characters"]}
            story = plan["story"]
            self.assertIn(story["lead"]["name"], cast, f.name)
            self.assertIn(story["episode_sentence"]["who"], cast, f.name)
            for line in plan["episode_job"]["causality"]:
                names = set(re.findall(r"\b[A-Z][a-z]+\b", line))
                foreign = {"Mina", "Spirit"} - cast
                self.assertFalse(names & foreign, (f.name, line))


if __name__ == "__main__":
    unittest.main()
