"""v1.5.0 adversarial tests. Each test was written BEFORE its fix and
failed on v1.4.1 (see audit/v1.5.0/TEST-RESULTS.md for the red run).
They pin the bypasses and contradictions found in the audit."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from validate import validate_series  # noqa: E402
import lettering_render  # noqa: E402

GOOD = REPO / "examples" / "dry-test-fresh-profile" / "segment-plan-good.json"
REF = REPO / "examples" / "reference-episode"
sys.path.insert(0, str(REPO / "tests"))
from fixtures.published import make_published  # noqa: E402


def _panels(plan):
    return [p for s in plan["segments"] for p in s["panels_detail"]]


class RendererBypass(unittest.TestCase):
    """B01: lettering_render.py with no panel rectangle treated the
    whole canvas as the panel, so a bubble in the white gutter
    between two panels passed the 'inside the panel' gate."""

    def test_missing_panel_is_a_stop(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        plan = {"canvas": {"w": 800, "h": 2000},
                "font": {"size": 36},
                "items": [{"kind": "bubble", "shape": "oval",
                           "text": "In the gap.", "x": 200, "y": 900,
                           "w": 360, "h": 130, "reading_order": 1}]}
        p = tmp / "plan.json"
        p.write_text(json.dumps(plan))
        data, err = lettering_render.load_plan(str(p))
        self.assertIsNone(data)
        self.assertIn("panel", err.lower())

    def test_small_font_is_a_stop(self):
        """B02: no minimum size existed in the renderer."""
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        plan = {"canvas": {"w": 800, "h": 800},
                "panel": {"x": 0, "y": 0, "w": 800, "h": 800},
                "font": {"size": 14},
                "items": [{"kind": "bubble", "shape": "oval",
                           "text": "Tiny.", "x": 200, "y": 100, "w": 300,
                           "h": 120, "reading_order": 1}]}
        p = tmp / "plan.json"
        p.write_text(json.dumps(plan))
        data, err = lettering_render.load_plan(str(p))
        self.assertIsNone(data)
        self.assertIn("TEXT-TOO-SMALL", err)


class ValidatorForgery(unittest.TestCase):
    def fails(self, mutate):
        plan = json.loads(GOOD.read_text())
        mutate(plan)
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        (tmp / "webtoon").mkdir()
        (tmp / "webtoon" / "01.webp").write_bytes(b"artifact" * 20)
        path = tmp / "plan.json"
        path.write_text(json.dumps(plan))
        return "\n".join(validate_series(path).failures)

    def test_declared_in_panel_pct_cannot_hide_a_gutter_bubble(self):
        """B03: in_panel_pct and placement were trusted as typed; a
        bubble whose own x/y/w/h lie outside the panel passed."""
        def m(plan):
            for p in _panels(plan):
                if p.get("bubbles"):
                    b = p["bubbles"][0]
                    b["y"] = p["h"] + 60   # below the panel: gutter
                    b["in_panel_pct"] = 100
                    return
        self.assertIn("BUBBLE-COORDS-OUTSIDE", self.fails(m))

    def test_validator_message_no_longer_teaches_straddle(self):
        """B04: the banned-placement message said 'speech straddles
        the panel top edge', contradicting the hard gate."""
        src = (REPO / "scripts" / "validate.py").read_text()
        self.assertNotIn("speech straddles the", src)


class RefCopy(unittest.TestCase):
    def copy_ref(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        dst = tmp / "episode"
        shutil.copytree(REF, dst)
        return make_published(dst)

    def fails(self, dst):
        return "\n".join(validate_series(dst).failures)

    def test_blank_proof_fails(self):
        """B05: a blank white PNG of the right width passed as a
        phone/tablet/desktop render proof."""
        from PIL import Image
        dst = self.copy_ref()
        for name, w in (("phone", 390), ("tablet", 768),
                        ("desktop", 1280)):
            old = Image.open(dst / "proofs" / (name + ".png"))
            Image.new("RGB", (w, old.height), "white").save(
                dst / "proofs" / (name + ".png"))
        self.assertIn("PROOF-BLANK", self.fails(dst))

    def test_partial_proof_fails(self):
        """B06: the reference episode's proofs showed the cover and
        segment 1 only (1394px phone strip for 4 segments) and the
        validator accepted them as the episode's render proof."""
        from PIL import Image
        dst = self.copy_ref()
        for name in ("phone", "tablet", "desktop"):
            path = dst / "proofs" / (name + ".png")
            im = Image.open(path)
            im.crop((0, 0, im.width, im.height // 3)).save(path)
        self.assertIn("PROOF-INCOMPLETE", self.fails(dst))

    def test_published_episode_needs_checked_lettering(self):
        """B07: a published episode needed no measured lettering at
        all; the audit's ticked boxes were the only evidence."""
        dst = self.copy_ref()
        shutil.rmtree(dst / "lettering", ignore_errors=True)
        self.assertIn("LETTERING-EVIDENCE", self.fails(dst))

    def test_lettered_art_must_match_textfree_master(self):
        """B08: nothing compared the lettered segment with its
        text-free master, so paint-over repairs were invisible."""
        from PIL import Image, ImageDraw
        dst = self.copy_ref()
        seg = sorted((dst / "webtoon").glob("0*.png"))[0]
        im = Image.open(seg).convert("RGB")
        ImageDraw.Draw(im).rectangle([10, 10, 200, 200],
                                     fill=(255, 0, 255))
        im.save(seg)
        self.assertIn("ART-CHANGED-OUTSIDE-LETTERING", self.fails(dst))


class DocContradictions(unittest.TestCase):
    """B09-B13: the skill's own plates and docs taught the failures
    its hard gate bans."""

    def teaching_text(self):
        skip = {"lettering-failure-catalogue.md", "CHANGELOG.md",
                "evidence-ledger.md", "failure-gate-map.md"}
        out = []
        for p in REPO.rglob("*.md"):
            if p.name in skip or "audit" in p.parts or ".git" in p.parts:
                continue
            out.append((p, p.read_text(encoding="utf-8")))
        out.append((REPO / "references/images/make_plates.py",
                    (REPO / "references/images/make_plates.py").read_text()))
        return out

    def test_no_doc_or_plate_teaches_gutter_or_straddle_bubbles(self):
        bad = [r"straddles the panel top edge", r"alone in (the )?gutter",
               r"STRADDLE SPEECH", r"straddle-top oval", r"gutter thought",
               r"cloud below the panel"]
        hits = []
        for p, text in self.teaching_text():
            for pat in bad:
                for m in re.finditer(pat, text, re.I):
                    line = text[max(0, m.start() - 80):m.end() + 80]
                    if re.search(r"FAIL|never|banned|do not|don't|not ",
                                 line, re.I):
                        continue
                    hits.append("%s: %s" % (p.relative_to(REPO), m.group(0)))
        self.assertEqual(hits, [])

    def test_make_plates_uses_bundled_fonts_only(self):
        src = (REPO / "references/images/make_plates.py").read_text()
        self.assertNotIn("/usr/share/fonts", src)
        self.assertNotIn("/home/hatch", src)

    def test_make_plates_runs_on_a_clean_machine(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        out = subprocess.run([sys.executable,
                              str(REPO / "references/images/make_plates.py"),
                              "--out", str(tmp)], capture_output=True,
                             text=True, timeout=600)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertTrue(any(tmp.glob("*.png")))

    def test_skill_md_is_short_enough_to_follow(self):
        lines = (REPO / "SKILL.md").read_text().splitlines()
        self.assertLessEqual(len(lines), 500)

    def test_bangla_fonts_claim_matches_repo(self):
        text = (REPO / "SKILL.md").read_text()
        self.assertNotIn("named not\n  bundled", text)
        self.assertNotIn("named not bundled", text)
        for f in ("hindsiliguri", "notosansbengali", "balooda2"):
            self.assertTrue((REPO / "assets/fonts" / f).is_dir())

    def test_plate_count_claims_match_files(self):
        plates = sorted((REPO / "references/images").glob("[0-9][0-9]-*.png"))
        text = (REPO / "SKILL.md").read_text()
        # a count claim names the whole range ("plates 01-25"), not a pair
        # like "plates 01-02"
        for m in re.finditer(r"plates? 01-(\d\d)\b", text):
            if int(m.group(1)) < 10:
                continue
            self.assertEqual(int(m.group(1)), len(plates), m.group(0))

    def test_no_external_story_skill_is_required(self):
        """B14: a fresh agent was told five third-party skills are
        REQUIRED (install from the web) before any new story, which
        blocks any agent that cannot or should not install code."""
        text = (REPO / "SKILL.md").read_text()
        self.assertNotRegex(text, r"(?i)required for a new story idea")
        self.assertIn("story_options.py", text)


if __name__ == "__main__":
    unittest.main()


class ScriptSpeakerDiff(unittest.TestCase):
    """B15: script and plan gave the same line to DIFFERENT speakers
    (reference episode P08/P11: script says Mina, plan says Jonah)
    and the exact-text diff passed because it compared text only."""

    def test_speaker_swap_fails(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        dst = tmp / "episode"
        shutil.copytree(REF, dst)
        plan = json.loads((dst / "segment-plan.json").read_text())
        for seg in plan["segments"]:
            for p in seg["panels_detail"]:
                for b in p.get("bubbles") or []:
                    if b.get("speaker") == "Mina":
                        b["speaker"] = "Jonah"
                        (dst / "segment-plan.json").write_text(
                            json.dumps(plan))
                        out = "\n".join(validate_series(dst).failures)
                        self.assertIn("SPEAKER-DIFF", out)
                        return
        self.fail("no Mina line found")
