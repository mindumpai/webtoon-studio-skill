"""Permanent adversarial fixtures from Igris's PR6 re-review.

Each bad case passed at PR6 head e529d5e. They must FAIL now, in plain
words, while the good cases still pass.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from validate import SUPPORTED_SKILL_VERSIONS, validate_series  # noqa: E402

MINI = REPO / "examples" / "mini-example"
GOOD_PLAN = REPO / "examples" / "dry-test-fresh-profile" / "segment-plan-good.json"
DISCLOSURE = ("AI generated the panel art from the locked character "
              "sheets; a person wrote, lettered, and edited it.")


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

    def publishable(self, licence="CC0 1.0", owner_date="2026-12-31",
                    disclosure=DISCLOSURE):
        (self.series / "asset-manifest.json").write_text(json.dumps({
            "original_only": False,
            "assets": [{
                "name": "sky texture", "creator": "Example Creator",
                "source_url": "https://example.invalid/sky",
                "licence": licence, "date_checked": "2026-12-31",
                "attribution": "none required",
                "standalone_redistribution": False}]}))
        cover = json.loads(
            (self.series / "metadata.json").read_text())["cover"]
        self.meta(publish_status="published",
                  audit_status="pass 2026-12-31", structure_demo=False,
                  render_proof={"phone": cover, "tablet": cover,
                                "desktop": cover},
                  owner_approved_by="owner",
                  owner_approved_date=owner_date,
                  ai_disclosure=disclosure,
                  asset_manifest="asset-manifest.json")


class DivideCeilingGate(unittest.TestCase):
    def _run(self, *args):
        return subprocess.run(
            [sys.executable, str(REPO / "scripts" / "divide_episodes.py"),
             *args], capture_output=True, text=True)

    def test_length_class_bounds_not_only_widens(self):
        r = self._run("--panels", "76", "--length-class", "indie")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("Episode 1: 38 panels", r.stdout)
        self.assertIn("Episode 2: 38 panels", r.stdout)
        self.assertNotIn("Episode 1: 76 panels", r.stdout)

    def test_explicit_per_episode_over_ceiling_stops(self):
        r = self._run("--panels", "500", "--per-episode", "500")
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("waiver", r.stdout.lower())

    def test_explicit_per_episode_over_class_ceiling_stops(self):
        r = self._run("--panels", "76", "--length-class", "indie",
                      "--per-episode", "76")
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("ceiling", r.stdout.lower())

    def test_structured_length_waiver_allows_over_ceiling(self):
        r = self._run(
            "--panels", "90", "--per-episode", "90",
            "--length-waiver-reason",
            "finale must stay one unbroken scroll for the reveal",
            "--length-waiver-compensation",
            "extra silent reaction panels and a recap-free opening",
            "--length-waiver-approved-by", "owner")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("Episode 1: 90 panels", r.stdout)

    def test_incomplete_length_waiver_stops(self):
        r = self._run("--panels", "90", "--per-episode", "90",
                      "--length-waiver-approved-by", "anyone")
        self.assertNotEqual(r.returncode, 0, r.stdout)

    def test_class_under_ceiling_stays_one_episode(self):
        r = self._run("--panels", "30", "--length-class", "indie")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("Episode 1: 30 panels", r.stdout)
        self.assertNotIn("Episode 2", r.stdout)


class PublishLicenceGate(_Mini):
    def test_invented_licence_fails(self):
        self.publishable(licence="Totally Fine Trust Me")
        self.assertIn("licence", self.fails().lower())

    def test_stuffed_original_licence_fails(self):
        self.publishable(licence="Totally original trust me")
        self.assertIn("licence", self.fails().lower())
        self.publishable(licence="Original own work")
        self.assertNotIn("licence", self.fails().lower())

    def test_nc_licence_still_fails(self):
        self.publishable(licence="CC BY-NC 4.0")
        self.assertIn("licence", self.fails().lower())

    def test_allowlisted_licences_pass(self):
        for licence in ("CC0 1.0", "CC BY 4.0", "CC BY-SA 4.0",
                        "SIL OFL 1.1", "Pexels License",
                        "Clip Studio Assets terms",
                        "Blambot indie licence", "Wapopo export terms",
                        "NASA media use guidelines", "Public domain"):
            self.publishable(licence=licence)
            self.assertNotIn("licence", self.fails().lower(), licence)

    def test_licence_allowlist_is_full_string_not_token(self):
        # Igris PR6B: a licence merely containing an allowlisted
        # token passed. The whole string must be the licence.
        for licence in ("Fake CC0 Trust Me", "not CC0",
                        "CC0 revoked", "CC0-ish", "Pexels-ish",
                        "CC BY 4.0 trust me", "MIT", "Apache-2.0"):
            self.publishable(licence=licence)
            self.assertIn("licence", self.fails().lower(), licence)

    def test_exact_licence_spellings_pass(self):
        for licence in ("CC0", "CC BY", "CC BY-SA", "OFL",
                        "MIT License", "Apache License 2.0",
                        "Apache 2.0", "Pexels", "Clip Studio Assets",
                        "Blambot indie", "Wapopo", "NASA media",
                        "original"):
            self.publishable(licence=licence)
            self.assertNotIn("licence", self.fails().lower(), licence)

    def test_owner_approved_date_must_be_real(self):
        self.publishable(owner_date="2026-99-99")
        self.assertIn("not a real date", self.fails())

    def test_owner_approved_date_not_in_future(self):
        self.publishable(owner_date="2099-01-01")
        self.assertIn("future", self.fails().lower())

    def test_ai_disclosure_needs_plain_words(self):
        self.publishable(disclosure="x")
        self.assertIn("ai_disclosure", self.fails())
        self.publishable()
        self.assertNotIn("ai_disclosure", self.fails())


class SheetUniquenessGate(_Mini):
    def test_duplicate_version_lines_fail(self):
        sheet = self.series / "characters" / "sheets" / "mina.md"
        sheet.write_text(sheet.read_text() + "\nVersion: 2\n")
        self.assertIn("exactly one", self.fails())

    def test_version_line_with_space_before_colon_counts(self):
        sheet = self.series / "characters" / "sheets" / "mina.md"
        sheet.write_text(sheet.read_text() + "\nVersion : 2\n")
        self.assertIn("exactly one", self.fails())

    def test_one_sheet_file_for_two_characters_fails(self):
        regp = self.series / "characters" / "registry.json"
        reg = json.loads(regp.read_text())
        reg["characters"][1]["sheet"] = reg["characters"][0]["sheet"]
        regp.write_text(json.dumps(reg))
        sheet = self.series / "characters" / "sheets" / "mina.md"
        sheet.write_text(sheet.read_text() + "\n"
                         + reg["characters"][1]["identity_block"] + "\n")
        self.assertIn("unique", self.fails().lower())

    def test_filler_word_sheet_fails(self):
        sheet = self.series / "characters" / "sheets" / "mina.md"
        reg = json.loads(
            (self.series / "characters" / "registry.json").read_text())
        ident = reg["characters"][0]["identity_block"]
        filler = " ".join(["word"] * 30)
        sheet.write_text(
            "# Mina\nVersion: 1\nRegistry version: 1\n"
            "## Brief\n" + filler + "\n"
            "## Identity block\n" + ident + " " + filler + "\n"
            "## Silhouette and differentiation\n" + filler + "\n"
            "## Sheet contents\nturnaround expression poses palette "
            "drift " + filler + "\n"
            "## Checks\n" + filler + "\n"
            "## Reuse and version history\n" + filler + "\n")
        self.assertIn("filler", self.fails().lower())


class MetadataGate(_Mini):
    def test_skill_version_required(self):
        m = self.meta()
        del m["skill_version"]
        (self.series / "metadata.json").write_text(json.dumps(m))
        self.assertIn("skill_version", self.fails())

    def test_cast_duplicate_fails(self):
        m = self.meta()
        self.meta(cast=m["cast"] + [m["cast"][0]])
        self.assertIn("duplicate", self.fails().lower())

    def test_mentioned_only_duplicate_fails(self):
        self.meta(mentioned_only=["Cato", "Cato"])
        self.assertIn("duplicate", self.fails().lower())


class PlanAndDocsGate(unittest.TestCase):
    def test_length_class_floor_is_ceiling_only(self):
        plan = json.loads(GOOD_PLAN.read_text())
        plan["length_class"] = "indie"  # floor 20, plan is shorter
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        p = tmp / "plan.json"
        p.write_text(json.dumps(plan))
        fails = "\n".join(validate_series(p).failures).lower()
        self.assertNotIn("ceiling", fails)
        self.assertNotIn("floor", fails)

    def test_companion_long_form_row_names_actual_skill(self):
        skill = (REPO / "SKILL.md").read_text()
        self.assertNotIn("owner-installed", skill)
        long_form = [ln for ln in skill.splitlines()
                     if "long-form" in ln and ln.startswith("|")]
        self.assertTrue(any("build-scroll-webtoon" in ln
                            for ln in long_form), long_form)

    def test_waiver_approver_checklist_owns_identity(self):
        gates = (REPO / "references" / "publish-gates.md").read_text()
        self.assertIn("cannot verify", gates)
        self.assertIn("approved_by", gates)
        self.assertIn("ceiling-only", gates)


class SupportedVersionsDocConsistency(unittest.TestCase):
    def test_versioning_doc_lists_supported_versions(self):
        doc = (REPO / "references" / "versioning-release.md").read_text()
        for v in SUPPORTED_SKILL_VERSIONS:
            self.assertIn(v, doc)


if __name__ == "__main__":
    unittest.main()
