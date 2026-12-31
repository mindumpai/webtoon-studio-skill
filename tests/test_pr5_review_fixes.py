"""Permanent adversarial fixtures from Igris's PR5 review (+ Asta risks).

Each bad case here passed validation before the fix. They must FAIL now,
in plain words, while the good examples still pass.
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

MINI = REPO / "examples" / "mini-example"
GOOD_PLAN = REPO / "examples" / "dry-test-fresh-profile" / "segment-plan-good.json"


class _Mini(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.series = self.tmp / "s"
        shutil.copytree(MINI, self.series)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def meta(self, **changes):
        p = self.series / "metadata.json"
        m = json.loads(p.read_text())
        m.update(changes)
        p.write_text(json.dumps(m))
        return m

    def fails(self):
        return "\n".join(validate_series(self.series).failures)


class DetailedSheetGate(_Mini):
    def test_one_line_keyword_sheet_fails(self):
        sheet = self.series / "characters" / "sheets" / "mina.md"
        reg = json.loads((self.series / "characters" / "registry.json").read_text())
        ident = reg["characters"][0]["identity_block"]
        sheet.write_text(
            "# Mina\nVersion: 1\nRegistry version: 1\n"
            "brief identity block silhouette turnaround expression poses "
            "palette drift checks version history " + ident + "\n")
        self.assertIn("not detailed", self.fails())

    def test_headings_with_empty_bullets_fail(self):
        sheet = self.series / "characters" / "sheets" / "mina.md"
        reg = json.loads((self.series / "characters" / "registry.json").read_text())
        ident = reg["characters"][0]["identity_block"]
        sheet.write_text(
            "# Mina\nVersion: 1\nRegistry version: 1\n"
            "## Brief\n- Role:\n- Flaw:\n"
            "## Identity block\n" + ident + "\n"
            "## Silhouette and differentiation\n- Silhouette:\n"
            "## Sheet contents\n- Turnaround:\n- Expressions:\n"
            "## Checks\n- [ ] silhouette\n"
            "## Reuse and version history\n- v1:\n")
        self.assertIn("not detailed", self.fails())

    def test_sheet_version_anchored_not_first_match(self):
        sheet = self.series / "characters" / "sheets" / "mina.md"
        text = sheet.read_text()
        # Registry version line first, sheet's own Version bumped to 2,
        # registry still says 1: must fail (old regex matched registry).
        text = text.replace("Version: 1", "Version: 2", 1)
        sheet.write_text(text)
        self.assertIn("version does not match", self.fails())

    def test_identity_whitespace_drift_passes_real_drift_fails(self):
        sheet = self.series / "characters" / "sheets" / "mina.md"
        text = sheet.read_text()
        sheet.write_text(text.replace("deep teal work coat",
                                      "deep   teal\nwork   coat"))
        self.assertNotIn("identity block", self.fails())
        sheet.write_text(text.replace("deep teal", "bright red"))
        self.assertIn("identity block", self.fails())


class WholeCastGate(_Mini):
    def test_mentioned_only_without_sheet_or_pin_fails(self):
        self.meta(mentioned_only=["Cato"])
        self.assertIn("Cato", self.fails())

    def test_ghost_pin_fails(self):
        m = self.meta()
        m["character_versions"]["Ghost"] = 1
        (self.series / "metadata.json").write_text(json.dumps(m))
        self.assertIn("Ghost", self.fails())

    def test_bool_pin_fails(self):
        m = self.meta()
        m["character_versions"]["Mina"] = True
        (self.series / "metadata.json").write_text(json.dumps(m))
        self.assertIn("Mina", self.fails())

    def test_cast_as_string_fails(self):
        self.meta(cast="Mina")
        self.assertIn("cast", self.fails())

    def test_mentioned_only_speaker_fails(self):
        # Registered + pinned mentioned-only who then speaks: must be cast.
        regp = self.series / "characters" / "registry.json"
        reg = json.loads(regp.read_text())
        cato = copy.deepcopy(reg["characters"][1])
        cato["name"] = "Cato"
        cato["sheet"] = "characters/sheets/cato.md"
        reg["characters"].append(cato)
        regp.write_text(json.dumps(reg))
        shutil.copy(self.series / "characters" / "sheets" / "jonah.md",
                    self.series / "characters" / "sheets" / "cato.md")
        m = self.meta(mentioned_only=["Cato"])
        m["character_versions"]["Cato"] = 1
        (self.series / "metadata.json").write_text(json.dumps(m))
        script = self.series / "script" / "dialogue-script.md"
        script.write_text(script.read_text() + "\n**Cato:** I speak now.\n")
        self.assertIn("Cato", self.fails())


class SharedWorkspaceGate(_Mini):
    def test_absolute_registry_path_fails(self):
        self.meta(character_registry=str(
            (self.series / "characters" / "registry.json").resolve()))
        self.assertIn("registry", self.fails().lower())

    def test_traversal_sheet_path_fails(self):
        regp = self.series / "characters" / "registry.json"
        reg = json.loads(regp.read_text())
        reg["characters"][0]["sheet"] = \
            "characters/sheets/../../../outside.md"
        regp.write_text(json.dumps(reg))
        self.assertIn("sheet", self.fails().lower())

    def test_registry_outside_workspace_fails(self):
        self.meta(character_registry="../../elsewhere/registry.json")
        self.assertIn("registry", self.fails().lower())

    def test_library_example_uses_shared_workspace(self):
        lib = REPO / "examples" / "library" / "the-last-ferry-bell"
        self.assertTrue((lib / "characters" / "registry.json").is_file())
        for n in (1, 2):
            ep = lib / ("episode-%02d" % n)
            self.assertFalse((ep / "characters").exists())
            meta = json.loads((ep / "metadata.json").read_text())
            self.assertEqual(meta["character_registry"],
                             "../characters/registry.json")
        result = validate_series(REPO / "examples" / "library")
        self.assertEqual(result.failures, [], result.report())


class VersionAndPublishGate(_Mini):
    def test_skill_version_validated(self):
        self.meta(skill_version="9.9.9")
        self.assertIn("skill_version", self.fails())
        self.meta(skill_version="not-a-version")
        self.assertIn("skill_version", self.fails())

    def test_published_needs_owner_approval_and_disclosure(self):
        self.meta(publish_status="published",
                  audit_status="pass 2026-12-31", structure_demo=False)
        fails = self.fails()
        self.assertIn("owner_approved", fails)
        self.assertIn("ai_disclosure", fails)
        self.assertIn("asset_manifest", fails)


class PlanGate(unittest.TestCase):
    def _plan_file(self, mutate):
        plan = json.loads(GOOD_PLAN.read_text())
        mutate(plan)
        tmp = Path(tempfile.mkdtemp())
        p = tmp / "plan.json"
        p.write_text(json.dumps(plan))
        self.addCleanup(shutil.rmtree, tmp)
        return "\n".join(validate_series(p).failures)

    def test_recap_panels_string_plain_failure_no_traceback(self):
        fails = self._plan_file(
            lambda plan: plan["episode_job"].update(recap_panels="two"))
        self.assertIn("recap_panels", fails)

    def test_bad_types_everywhere_plain_failures(self):
        def mutate(plan):
            plan["episode_job"] = "yes"
            plan["adaptation_notes"] = "ending silent dialogue"
            plan["segments"][0]["panels_detail"][0]["bubbles"] = ["oops"]
            plan["hook"] = "big"
        fails = self._plan_file(mutate)
        self.assertTrue(fails)

    def test_adaptation_note_keyword_waiver_fails(self):
        def mutate(plan):
            plan["genre_profile"] = "slice"
            plan["episode_job"]["ending_type"] = "danger"
            plan["adaptation_notes"] = [{
                "rule": "ending silent dialogue",
                "reason": "x" * 40, "compensation": "none"}]
        self.assertIn("adaptation", self._plan_file(mutate).lower())

    def test_adaptation_note_structured_with_approver_passes(self):
        def mutate(plan):
            plan["genre_profile"] = "slice"
            plan["episode_job"]["ending_type"] = "danger"
            plan["adaptation_notes"] = [{
                "rule": "ending",
                "reason": "ferry bell danger is the series promise here",
                "compensation": "soft final panel after the threat",
                "approved_by": "owner"}]
        fails = self._plan_file(mutate)
        self.assertNotIn("off-profile", fails)

    def test_length_class_ceiling(self):
        def mutate(plan):
            plan["length_class"] = "indie"  # 20-40, plan has 11 detail
            # declare a 112-panel episode via total + detail duplication
            plan["total_panels"] = 112
        self.assertIn("length", self._plan_file(mutate).lower())

    def test_over_ceiling_episode_fails_without_waiver(self):
        # Build a real 112-panel detail plan by repeating good segments
        # with unique ids; ceiling check must fire.
        plan = json.loads(GOOD_PLAN.read_text())
        base = copy.deepcopy(plan["segments"])
        segs, n = [], 0
        while n < 112:
            for seg in base:
                s = copy.deepcopy(seg)
                for panel in s["panels_detail"]:
                    n += 1
                    panel["id"] = "P%03d" % n
                s["panels"] = len(s["panels_detail"])
                segs.append(s)
                if n >= 112:
                    break
        plan["segments"] = segs
        plan["total_panels"] = n
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        p = tmp / "plan.json"
        p.write_text(json.dumps(plan))
        fails = "\n".join(validate_series(p).failures)
        self.assertIn("ceiling", fails.lower())

    def test_duplicate_panel_ids_fail(self):
        def mutate(plan):
            plan["segments"][0]["panels_detail"][1]["id"] = \
                plan["segments"][0]["panels_detail"][0]["id"]
        self.assertIn("panel id", self._plan_file(mutate).lower())

    def test_segment_panels_mismatch_detail_fails(self):
        def mutate(plan):
            plan["segments"][0]["panels"] = 5
        self.assertIn("panels_detail", self._plan_file(mutate))


class DivideGate(unittest.TestCase):
    def _run(self, *args):
        return subprocess.run(
            [sys.executable, str(REPO / "scripts" / "divide_episodes.py"),
             *args], capture_output=True, text=True)

    def test_long_single_episode_not_silently_split(self):
        r = self._run("--panels", "76")
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("length-class", r.stdout)

    def test_long_drama_class_keeps_single_episode(self):
        r = self._run("--panels", "76", "--length-class", "long-drama")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("Episode 1: 76 panels", r.stdout)
        self.assertNotIn("Episode 2", r.stdout)

    def test_explicit_split_still_works(self):
        r = self._run("--panels", "112", "--per-episode", "56")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("Episode 2: 56 panels", r.stdout)


class DocsGate(unittest.TestCase):
    def test_skill_table_sheets_before_form_and_companion_routing(self):
        skill = (REPO / "SKILL.md").read_text()
        self.assertLess(skill.index("| 2 Story tournament"),
                        skill.index("| 3 Story lock"))
        self.assertLess(skill.index("| 3 Story lock"),
                        skill.index("| 4 Characters + places"))
        self.assertLess(skill.index("| 4 Characters + places"),
                        skill.index("| 6 Form, genre"))
        self.assertIn("Companion skills", skill)
        for name in ("build-scroll-webtoon", "base-webtoon-style",
                     "character_design_reusable", "webtoon_storyboard"):
            self.assertIn(name, skill)

    def test_no_tests_after_main_guard(self):
        text = (REPO / "tests" / "test_webtoon_skill.py").read_text()
        guard = text.index('if __name__ == "__main__":')
        self.assertNotIn("class ", text[guard:])


if __name__ == "__main__":
    unittest.main()
