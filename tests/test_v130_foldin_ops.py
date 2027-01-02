"""Fold-in lane: nano-default preset + Igris ops blocking fixes.

Covers: preset required, register/shape, geometry bands, caption
bare vs capsule, computed contrast, vote pair, SFX bands, story
files enforced, episode_job floors, blind-audit content, render
proof magic/dimensions, owner approver, status state machine,
sample_gate, companions_used, script/plan diff, --checklist,
reference episode RESULT PASS non-demo, Nano plates 17-20,
one SKILL pipeline, Nano visual-only labels, OpenMontage map.
"""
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

GOOD = REPO / "examples/dry-test-fresh-profile/segment-plan-good.json"
REF = REPO / "examples/reference-episode"
sys.path.insert(0, str(REPO / "tests"))
from fixtures.published import make_published  # noqa: E402


def panels(plan):
    return [p for seg in plan["segments"]
            for p in seg["panels_detail"]]


class _Plan(unittest.TestCase):
    def fails(self, mutate):
        plan = json.loads(GOOD.read_text())
        mutate(plan)
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        path = tmp / "plan.json"
        path.write_text(json.dumps(plan))
        return "\n".join(validate_series(path).failures)

    def assertFailsWith(self, mutate, *words):
        fails = self.fails(mutate)
        for word in words:
            self.assertIn(word, fails)


class NanoPreset(_Plan):
    def test_preset_required(self):
        self.assertFailsWith(
            lambda p: p["lettering"].pop("preset"), "nano-default")
        self.assertFailsWith(
            lambda p: p["lettering"].update(preset="house-style"),
            "nano-default")

    def test_register_shape_mismatch(self):
        def mutate(plan):
            bubble = panels(plan)[2]["bubbles"][0]
            bubble.update(register="shout", type="oval")
        self.assertFailsWith(mutate, "does not match register")

    def test_geometry_bands(self):
        for field, value in (("w", 180), ("w", 720),
                             ("padding_side_px", 20),
                             ("padding_vertical_px", 10),
                             ("tail_length_px", 90),
                             ("tail_base_px", 60),
                             ("tail_tip_gap_px", 80)):
            def mutate(plan, field=field, value=value):
                panels(plan)[2]["bubbles"][0][field] = value
            self.assertIn(field, self.fails(mutate))

    def test_aspect_band(self):
        def mutate(plan):
            bubble = panels(plan)[2]["bubbles"][0]
            bubble.update(w=680, h=100, lines=1)
        self.assertIn("aspect", self.fails(mutate))

    def test_caption_capsule_needs_dark_lock(self):
        def mutate(plan):
            for panel in panels(plan):
                if panel.get("caption"):
                    panel["caption"].update(mode="capsule",
                                            shape="capsule")
            plan["lettering"]["caption_mode"] = "capsule"
        self.assertIn("capsule", self.fails(mutate))

    def test_caption_mixing_modes_fails(self):
        def mutate(plan):
            for panel in panels(plan):
                if panel.get("caption"):
                    panel["caption"]["mode"] = "capsule"
        self.assertIn("caption", self.fails(mutate))

    def test_contrast_computed(self):
        def mutate(plan):
            plan["lettering"]["colours"]["text"] = "#eeeeee"
        self.assertIn("contrast", self.fails(mutate))

    def test_vote_pair_equal_caps(self):
        def mutate(plan):
            bubble = panels(plan)[2]["bubbles"][0]
            bubble.update(register="vote", type="vote-oval",
                          text="Stay here", placement="gutter",
                          tail_kind="none")
            panels(plan)[2]["bubbles"].append(
                dict(bubble, text="RUN AWAY", w=bubble["w"] + 80))
        fails = self.fails(mutate)
        self.assertTrue("vote" in fails.lower(), fails)

    def test_sfx_bands_and_source(self):
        def mutate(plan):
            for panel in panels(plan):
                if panel.get("sfx"):
                    panel["sfx"].update(size_px=200, source="x")
        fails = self.fails(mutate)
        self.assertIn("sfx", fails.lower())

    def test_episode_job_floors(self):
        self.assertFailsWith(
            lambda p: p["episode_job"].update(question="why?"),
            "episode_job")
        self.assertFailsWith(
            lambda p: p["episode_job"].pop("ending"), "ending")
        self.assertFailsWith(
            lambda p: p["episode_job"].update(causality=["a b"]),
            "causality")


class _RefCopy(unittest.TestCase):
    def copy_ref(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        dst = tmp / "episode"
        shutil.copytree(REF, dst)
        # v1.5.0: the shipped example is honestly story-locked; the
        # publish-gate tests run on a labelled published fixture copy
        return make_published(dst)

    def fails(self, dst):
        return "\n".join(validate_series(dst).failures)


class ReferenceEpisode(_RefCopy):
    def test_reference_episode_passes_non_demo(self):
        """The shipped example passes at the status its evidence
        supports, and claims no audit or approval nobody gave."""
        result = validate_series(REF)
        self.assertEqual(result.failures, [], result.report())
        meta = json.loads((REF / "metadata.json").read_text())
        self.assertEqual(meta["status"], "story-locked")
        self.assertEqual(meta["publish_status"], "unpublished")
        self.assertTrue(meta["audit_status"].startswith("not audited"))
        for key in ("owner_approver", "owner_approved_by", "sample_gate"):
            self.assertNotIn(key, meta)
        self.assertIs(meta["video_planned"], False)
        self.assertNotIn("structure_demo", meta)
        self.assertTrue((REF / "asset-manifest.json").is_file())
        for name in ("phone", "tablet", "desktop"):
            self.assertTrue((REF / "proofs" / (name + ".png"))
                            .is_file())

    def test_published_fixture_passes(self):
        dst = self.copy_ref()
        result = validate_series(dst)
        self.assertEqual(result.failures, [], result.report())
        meta = json.loads((dst / "metadata.json").read_text())
        self.assertEqual(meta["status"], "published")
        self.assertIn("TEST FIXTURE", meta["_fixture"])

    def test_story_files_deletion_fails(self):
        for rel in ("intake.md", "world/story-bible.md"):
            dst = self.copy_ref()
            (dst / rel).unlink()
            self.assertIn("story", self.fails(dst).lower(), rel)

    def test_audit_content_checked(self):
        dst = self.copy_ref()
        audit = dst / "webtoon/blind-audit.md"
        audit.write_text(audit.read_text().replace(
            "- [x] H1", "- [] H1"))
        self.assertIn("must be present and ticked", self.fails(dst))
        dst = self.copy_ref()
        audit = dst / "webtoon/blind-audit.md"
        text = audit.read_text()
        start = text.index("## Blind retell")
        end = text.index("## Criteria")
        audit.write_text(text[:start] + "## Blind retell\n\nshort\n\n"
                         + text[end:])
        self.assertIn("retell", self.fails(dst))
        dst = self.copy_ref()
        audit = dst / "webtoon/blind-audit.md"
        audit.write_text(audit.read_text().replace(
            "Auditor ID: test-auditor-fixture",
            "Auditor ID: test-generator-fixture"))
        self.assertIn("auditor", self.fails(dst).lower())

    def test_render_proof_magic_and_size(self):
        dst = self.copy_ref()
        (dst / "proofs/phone.png").write_text("not an image")
        self.assertIn("magic bytes", self.fails(dst))
        dst = self.copy_ref()
        from PIL import Image
        Image.new("RGB", (200, 400), "white").save(
            dst / "proofs/phone.png")
        self.assertIn("390", self.fails(dst))

    def test_owner_approver_named_and_matching(self):
        dst = self.copy_ref()
        meta = json.loads((dst / "metadata.json").read_text())
        meta["owner_approver"] = "x"
        meta["owner_approved_by"] = "x"
        (dst / "metadata.json").write_text(json.dumps(meta))
        self.assertIn("owner_approver", self.fails(dst))
        dst = self.copy_ref()
        meta = json.loads((dst / "metadata.json").read_text())
        meta["owner_approved_by"] = "Someone Else"
        (dst / "metadata.json").write_text(json.dumps(meta))
        self.assertIn("owner_approver", self.fails(dst))

    def test_status_jump_and_revision_chain(self):
        dst = self.copy_ref()
        meta = json.loads((dst / "metadata.json").read_text())
        meta["revision_log"] = [meta["revision_log"][0],
                                meta["revision_log"][-1]]
        (dst / "metadata.json").write_text(json.dumps(meta))
        self.assertIn("revision_log", self.fails(dst))

    def test_sample_gate_before_audit_pass(self):
        dst = self.copy_ref()
        meta = json.loads((dst / "metadata.json").read_text())
        meta["sample_gate"]["verdict"] = "pending"
        (dst / "metadata.json").write_text(json.dumps(meta))
        self.assertIn("sample_gate", self.fails(dst))

    def test_companions_used_required(self):
        dst = self.copy_ref()
        meta = json.loads((dst / "metadata.json").read_text())
        meta.pop("companions_used")
        (dst / "metadata.json").write_text(json.dumps(meta))
        self.assertIn("companions_used", self.fails(dst))

    def test_script_plan_diff(self):
        dst = self.copy_ref()
        script = dst / "script/dialogue-script.md"
        script.write_text(script.read_text()
                          + "\n- **Mina:** Unscripted extra line.\n")
        self.assertIn("script/plan text diff", self.fails(dst))


class DocsAndPlates(unittest.TestCase):
    def test_nano_plates_exist_small(self):
        folder = REPO / "references/images"
        for name in ("17-nano-opening-caption-rhythm.png",
                     "18-nano-speech-thought-registers.png",
                     "19-nano-caption-soundfirst-quietthought.png",
                     "20-nano-system-shout-dark.png"):
            path = folder / name
            self.assertTrue(path.is_file(), name)
            self.assertLess(path.stat().st_size, 600 * 1024, name)
        readme = (folder / "README.md").read_text()
        self.assertIn("Twenty-eight plates", readme)  # v1.5.1: 01-28
        self.assertIn("visual/structure only", readme)

    def test_skill_one_pipeline_and_nano_label(self):
        skill = (REPO / "SKILL.md").read_text()
        self.assertNotIn("6b.", skill)
        self.assertNotIn("1b", skill)
        for step in range(1, 12):
            self.assertIn("| %d " % step, skill)
        self.assertIn("visual/structure", skill)
        self.assertIn("attach the relevant Nano visual", skill)
        story = (REPO / "references/story-first.md").read_text()
        self.assertIn("not** a storyline", story)

    def test_openmontage_stage_map(self):
        text = (REPO / "references/openmontage-stage-map.md") \
            .read_text()
        for word in ("Inputs", "Outputs", "Gate", "AGPL",
                     "idea level", "sample_gate", "video_planned"):
            self.assertIn(word, text)

    def test_task_packet_template(self):
        text = (REPO / "templates/task-packet.md").read_text()
        for word in ("Owner", "Reviewer", "Exact inputs",
                     "Tools allowed", "Acceptance checklist",
                     "Failure path", "status"):
            self.assertIn(word, text)

    def test_checklist_grouped(self):
        run = subprocess.run(
            [sys.executable, str(REPO / "scripts/validate.py"),
             "--checklist", str(REF)],
            capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout)
        self.assertIn("RESULT: PASS", run.stdout)
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        dst = tmp / "episode"
        shutil.copytree(REF, dst)
        (dst / "intake.md").unlink()
        run = subprocess.run(
            [sys.executable, str(REPO / "scripts/validate.py"),
             "--checklist", str(dst)],
            capture_output=True, text=True)
        self.assertEqual(run.returncode, 1)
        self.assertIn("- [ ]", run.stdout)
        self.assertIn("Story", run.stdout)


if __name__ == "__main__":
    unittest.main()
