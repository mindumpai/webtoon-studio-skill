"""Tests at the public seams: divide_episodes functions and validate_series().

Run: python3 -m unittest discover -s tests -v   (from repo root)
"""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

from divide_episodes import divide_panels, plan_episodes  # noqa: E402
from validate import validate_series  # noqa: E402

MINI = REPO / "examples" / "mini-example"
SQQUISHY = REPO / "examples" / "sqquishy-folk"
LIBRARY = REPO / "examples" / "library"


class DivisionMath(unittest.TestCase):
    def test_full_arc_56_panels_14_segments_of_4(self):
        self.assertEqual(divide_panels(56, panels_per_segment=4), [4] * 14)

    def test_remainder_is_spread_not_dumped_in_last_segment(self):
        parts = divide_panels(57, panels_per_segment=4)
        self.assertEqual(sum(parts), 57)
        self.assertLessEqual(max(parts) - min(parts), 1)
        self.assertTrue(all(1 <= p <= 5 for p in parts))

    def test_small_episode(self):
        self.assertEqual(divide_panels(12, panels_per_segment=4), [4, 4, 4])
        self.assertEqual(divide_panels(1), [1])

    def test_invalid_inputs_raise(self):
        for bad in (0, -3):
            with self.assertRaises(ValueError):
                divide_panels(bad)
        with self.assertRaises(ValueError):
            divide_panels(20, panels_per_segment=6)  # 6+ panels: split instead
        with self.assertRaises(ValueError):
            divide_panels(20, panels_per_segment=0)

    def test_plan_episodes_from_panels(self):
        plan = plan_episodes(total_panels=112, panels_per_episode=56,
                              panels_per_segment=4)
        self.assertEqual([e["panels"] for e in plan], [56, 56])
        self.assertEqual([len(e["segments"]) for e in plan], [14, 14])
        self.assertEqual(sum(sum(e["segments"]) for e in plan), 112)

    def test_plan_episodes_avoids_tiny_last_episode(self):
        plan = plan_episodes(total_panels=130, panels_per_episode=56)
        self.assertEqual(sum(e["panels"] for e in plan), 130)
        sizes = [e["panels"] for e in plan]
        self.assertLessEqual(max(sizes) - min(sizes), 1)

    def test_plan_episodes_from_beats(self):
        # 28 beats at 2 panels per beat = 56 panels = one full-arc episode.
        plan = plan_episodes(total_beats=28, panels_per_beat=2,
                              panels_per_episode=56)
        self.assertEqual(len(plan), 1)
        self.assertEqual(plan[0]["panels"], 56)

    def test_plan_episodes_needs_a_length(self):
        with self.assertRaises(ValueError):
            plan_episodes(panels_per_episode=56)


class ExampleSeriesValidates(unittest.TestCase):
    def test_mini_example_passes(self):
        result = validate_series(MINI)
        self.assertEqual(result.failures, [], result.report())

    def test_sqquishy_structure_example_passes(self):
        result = validate_series(SQQUISHY)
        self.assertEqual(result.failures, [], result.report())


class _MiniCopy(unittest.TestCase):
    """Base: a private copy of the mini example per test."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.series = self.tmp / "series"
        shutil.copytree(MINI, self.series)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def failures_text(self):
        return "\n".join(validate_series(self.series).failures)

class ValidatorCatchesBreaks(_MiniCopy):
    """Each test copies the mini example and breaks exactly one thing."""

    def test_registry_missing_a_speaker_fails(self):
        script = self.series / "script" / "dialogue-script.md"
        script.write_text(script.read_text() + "\n**Stranger:** Hello?\n")
        self.assertIn("Stranger", self.failures_text())

    def test_registry_missing_cast_member_fails(self):
        meta_path = self.series / "metadata.json"
        meta = json.loads(meta_path.read_text())
        meta["cast"].append("Unregistered Person")
        meta_path.write_text(json.dumps(meta))
        self.assertIn("Unregistered Person", self.failures_text())

    def test_missing_character_sheet_fails(self):
        sheets = list((self.series / "characters" / "sheets").glob("*.md"))
        sheets[0].unlink()
        self.assertIn("sheet", self.failures_text().lower())

    def test_unregistered_sheet_file_fails(self):
        extra = self.series / "characters" / "sheets" / "extra.md"
        extra.write_text("# Extra\n")
        self.assertIn("extra.md", self.failures_text())

    def test_division_math_mismatch_fails(self):
        plan_path = self.series / "episode-plan.json"
        plan = json.loads(plan_path.read_text())
        plan["segments"][0]["panels"] = 3  # sum no longer equals total
        plan_path.write_text(json.dumps(plan))
        self.assertIn("division", self.failures_text().lower())

    def test_oversized_segment_fails(self):
        plan_path = self.series / "episode-plan.json"
        plan = json.loads(plan_path.read_text())
        plan["segments"][0]["panels"] = 9
        plan["total_panels"] = sum(s["panels"] for s in plan["segments"])
        plan_path.write_text(json.dumps(plan))
        self.assertIn("segment", self.failures_text().lower())

    def test_unchecked_continuity_item_fails(self):
        ledger = self.series / "script" / "continuity-ledger.md"
        ledger.write_text(ledger.read_text() + "\n- [ ] Prop state checked\n")
        self.assertIn("continuity", self.failures_text().lower())

    def test_missing_continuity_section_fails(self):
        ledger = self.series / "script" / "continuity-ledger.md"
        text = ledger.read_text().replace("Geography locks", "Places")
        ledger.write_text(text)
        self.assertIn("Geography locks", self.failures_text())

    def test_broken_reader_link_fails(self):
        reader = self.series / "reader" / "index.html"
        reader.write_text(reader.read_text().replace(
            "../webtoon/01.svg", "../webtoon/99.svg"))
        self.assertIn("99.svg", self.failures_text())

    def test_segment_not_linked_in_reader_fails(self):
        reader = self.series / "reader" / "index.html"
        lines = [ln for ln in reader.read_text().splitlines()
                 if "02.svg" not in ln]
        reader.write_text("\n".join(lines))
        self.assertIn("02.svg", self.failures_text())

    def test_missing_metadata_field_fails(self):
        meta_path = self.series / "metadata.json"
        meta = json.loads(meta_path.read_text())
        del meta["synopsis"]
        meta_path.write_text(json.dumps(meta))
        self.assertIn("synopsis", self.failures_text())


class RepoShape(unittest.TestCase):
    def test_templates_present(self):
        expected = [
            "intake.md", "story-bible.md", "character-sheet.md",
            "character-registry.json", "background-plate.md",
            "episode-plan.json", "director-breakdown.md",
            "dialogue-script.md", "continuity-ledger.md",
            "reader-criteria.md", "blind-audit.md", "metadata.json",
            "video-clip-plan.md", "library.json", "library.html", "segment-plan.json",
        ]
        for name in expected:
            self.assertTrue((REPO / "templates" / name).is_file(), name)

    def test_references_present(self):
        expected = [
            "intake-story.md", "episodes-division.md",
            "characters-consistency.md", "backgrounds-world.md",
            "director-dialogue.md", "continuity-audit.md",
            "reader-library.md", "metadata-video-free-tools.md",
            "form-grammar-anti-stiff.md", "intake-questions.md",
            "generation-qc.md",
            "design-structure-lettering-writing.md",
        ]
        for name in expected:
            self.assertTrue((REPO / "references" / name).is_file(), name)

    def test_top_level_files_present(self):
        for name in ("SKILL.md", "README.md", "LICENSE", "CREDITS.md",
                     "NOTICE", "LICENSES/Apache-2.0.txt", ".gitignore"):
            self.assertTrue((REPO / name).is_file(), name)

    def test_scaffold_creates_series_tree(self):
        from scaffold_series import scaffold
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "my-series"
            created = scaffold(target, title="My Series")
            self.assertTrue((target / "metadata.json").is_file())
            self.assertTrue((target / "characters" / "registry.json").is_file())
            self.assertTrue((target / "reader" / "index.html").is_file())
            self.assertGreater(len(created), 5)
            meta = json.loads((target / "metadata.json").read_text())
            self.assertEqual(meta["title"], "My Series")


class ReaderOrderAndCover(_MiniCopy):
    """M1: reversed or cover-less readers must fail, not pass."""

    def rewrite_reader(self, links):
        imgs = "\n".join('<img src="../webtoon/%s">' % name
                         for name in links)
        (self.series / "reader" / "index.html").write_text(
            "<html><body>\n%s\n</body></html>\n" % imgs)

    def test_reversed_reader_without_cover_fails(self):
        self.rewrite_reader(["03.svg", "02.svg", "01.svg"])
        text = self.failures_text()
        self.assertIn("reader", text)
        self.assertIn("cover first", text)

    def test_cover_after_segments_fails(self):
        self.rewrite_reader(["01.svg", "02.svg", "03.svg", "cover.svg"])
        self.assertIn("cover first", self.failures_text())

    def test_duplicated_segment_fails(self):
        self.rewrite_reader(
            ["cover.svg", "01.svg", "02.svg", "02.svg", "03.svg"])
        self.assertIn("reader", self.failures_text())


class PlainErrorsAndPlaceholders(_MiniCopy):
    """m1/m2/m3: bad types, TODOs, metadata paths, audit status."""

    def edit_json(self, rel, mutate):
        path = self.series / rel
        data = json.loads(path.read_text())
        mutate(data)
        path.write_text(json.dumps(data))

    def test_string_segment_panels_fails_plainly(self):
        self.edit_json("episode-plan.json",
                       lambda d: d["segments"][0].update(panels="4"))
        self.assertIn("whole number", self.failures_text())

    def test_string_metadata_panels_fails_plainly(self):
        self.edit_json("metadata.json", lambda d: d.update(panels="12"))
        self.assertIn("whole number", self.failures_text())

    def test_todo_metadata_fails_without_pass_line(self):
        self.edit_json("metadata.json",
                       lambda d: d.update(synopsis="TODO write this"))
        result = validate_series(self.series)
        self.assertIn("TODO", "\n".join(result.failures))
        self.assertNotIn("metadata fields complete", result.passes)

    def test_metadata_paths_must_resolve(self):
        for field in ("script", "director", "video_plan"):
            self.edit_json("metadata.json",
                           lambda d, f=field: d.update({f: "nope.md"}))
            self.assertIn(field, self.failures_text())
            self.edit_json("metadata.json", lambda d, f=field: d.update(
                {f: {"script": "script/dialogue-script.md",
                     "director": "script/director-breakdown.md",
                     "video_plan": "video/clip-plan.md"}[f]}))

    def test_credits_field_required(self):
        self.edit_json("metadata.json", lambda d: d.pop("credits"))
        self.assertIn("credits", self.failures_text())

    def test_audit_status_menu_text_fails(self):
        self.edit_json("metadata.json", lambda d: d.update(
            audit_status="not audited / pass / fail, with date"))
        self.assertIn("audit_status", self.failures_text())

    def test_audit_pass_needs_date(self):
        self.edit_json("metadata.json",
                       lambda d: d.update(audit_status="pass"))
        self.assertIn("date", self.failures_text())

    def test_publish_status_value_checked(self):
        self.edit_json("metadata.json",
                       lambda d: d.update(publish_status="whenever"))
        self.assertIn("publish_status", self.failures_text())

    def test_missing_blind_audit_fails(self):
        (self.series / "webtoon" / "blind-audit.md").unlink()
        self.assertIn("blind audit is missing", self.failures_text())

    def test_blind_audit_verdict_must_match_status(self):
        audit = self.series / "webtoon" / "blind-audit.md"
        audit.write_text(audit.read_text().replace("Verdict: PASS",
                                                   "Verdict: FAIL"))
        self.assertIn("verdict", self.failures_text().lower())

    def test_missing_reader_criteria_fails(self):
        (self.series / "script" / "reader-criteria.md").unlink()
        self.assertIn("reader criteria is missing", self.failures_text())

    def test_missing_background_plates_fail(self):
        for plate in (self.series / "backgrounds").glob("*.md"):
            plate.unlink()
        self.assertIn("background plate", self.failures_text())


class DividePlainErrors(unittest.TestCase):
    def test_bad_input_returns_code_not_traceback(self):
        import divide_episodes
        self.assertEqual(divide_episodes.main(["--panels", "0"]), 2)
        self.assertEqual(divide_episodes.main([]), 2)
        self.assertEqual(
            divide_episodes.main(["--panels", "20", "--per-segment", "6"]),
            2)


class LibraryValidation(unittest.TestCase):
    """M2: library artefact, links, and order."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.library = self.tmp / "library"
        shutil.copytree(LIBRARY, self.library)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def failures_text(self):
        return "\n".join(validate_series(self.library).failures)

    def test_example_library_passes(self):
        result = validate_series(LIBRARY)
        self.assertEqual(result.failures, [], result.report())

    def test_library_page_out_of_order_fails(self):
        page = self.library / "index.html"
        lines = page.read_text().splitlines()
        items = [ln for ln in lines if "<li>" in ln]
        page.write_text(page.read_text().replace(items[0], "@@")
                        .replace(items[1], items[0])
                        .replace("@@", items[1]))
        self.assertIn("library page", self.failures_text())

    def test_library_missing_episode_link_fails(self):
        page = self.library / "index.html"
        lines = [ln for ln in page.read_text().splitlines()
                 if "episode-02" not in ln]
        page.write_text("\n".join(lines))
        self.assertIn("library page", self.failures_text())

    def test_library_episodes_out_of_order_in_json_fails(self):
        path = self.library / "library.json"
        data = json.loads(path.read_text())
        data["webtoons"][0]["episodes"].reverse()
        path.write_text(json.dumps(data))
        self.assertIn("ascending", self.failures_text())

    def test_library_episode_number_mismatch_fails(self):
        meta_path = (self.library / "the-last-ferry-bell" / "episode-02"
                     / "metadata.json")
        meta = json.loads(meta_path.read_text())
        meta["episode_number"] = 7
        meta_path.write_text(json.dumps(meta))
        self.assertIn("episode_number", self.failures_text())


class ScaffoldLibraryAndSafety(unittest.TestCase):
    """M2 scaffold support, m4 atomicity and title escaping."""

    def test_library_add_episodes_in_order(self):
        from scaffold_series import add_episode, scaffold_library
        with tempfile.TemporaryDirectory() as tmp:
            library = Path(tmp) / "lib"
            scaffold_library(library, title="My Library")
            add_episode(library, "My Series", 2, episode_title="Second")
            add_episode(library, "My Series", 1)
            add_episode(library, "Other Series", 1)
            data = json.loads((library / "library.json").read_text())
            numbers = [e["episode_number"]
                       for e in data["webtoons"][0]["episodes"]]
            self.assertEqual(numbers, [1, 2])
            self.assertTrue((library / "my-series" / "episode-02"
                             / "reader" / "index.html").is_file())
            page = (library / "index.html").read_text()
            self.assertLess(page.index("episode-01"),
                            page.index("episode-02"))
            self.assertIn("other-series/episode-01/reader/index.html",
                          page)
            with self.assertRaises(FileExistsError):
                add_episode(library, "My Series", 1)

    def test_add_episode_to_non_library_stops_plainly(self):
        from scaffold_series import add_episode, main
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                add_episode(Path(tmp), "My Series", 1)
            self.assertEqual(
                main([tmp, "--add-episode", "1", "--webtoon", "X"]), 1)

    def test_title_is_html_escaped(self):
        from scaffold_series import scaffold, scaffold_library
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "ep"
            scaffold(target, title='A <B> & "C"')
            reader = (target / "reader" / "index.html").read_text()
            self.assertIn("A &lt;B&gt; &amp; &quot;C&quot;", reader)
            self.assertNotIn("<B>", reader)
            library = Path(tmp) / "lib"
            scaffold_library(library, title="Lib <One>")
            self.assertIn("Lib &lt;One&gt;",
                          (library / "index.html").read_text())

    def test_failed_scaffold_leaves_no_half_made_folder(self):
        import scaffold_series
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "ep"
            real_copy = scaffold_series.shutil.copyfile
            calls = {"n": 0}

            def failing_copy(src, dst):
                calls["n"] += 1
                if calls["n"] == 3:
                    raise OSError("No space left on device")
                return real_copy(src, dst)

            scaffold_series.shutil.copyfile = failing_copy
            try:
                with self.assertRaises(OSError):
                    scaffold_series.scaffold(target, title="X")
            finally:
                scaffold_series.shutil.copyfile = real_copy
            self.assertFalse(target.exists())
            self.assertEqual(list(Path(tmp).iterdir()), [])
            # Retry after the failure works: no refusal over leftovers.
            scaffold_series.scaffold(target, title="X")
            self.assertTrue((target / "metadata.json").is_file())

    def test_fresh_scaffold_has_no_pass_lines(self):
        from scaffold_series import scaffold
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "ep"
            scaffold(target, title="My Series")
            result = validate_series(target)
            self.assertFalse(result.passed)
            self.assertEqual(result.passes, [], result.report())


class LicencePaperwork(unittest.TestCase):
    """M3: Apache text + NOTICE, MIT originals, accurate scope."""

    def test_apache_text_and_notice_present(self):
        apache = (REPO / "LICENSES" / "Apache-2.0.txt").read_text()
        self.assertIn("Apache License", apache)
        self.assertIn("Version 2.0", apache)
        notice = (REPO / "NOTICE").read_text()
        for part in ("build-scroll-webtoon", "base-webtoon-style",
                     "Apache License", "MIT License", "reader-library"):
            self.assertIn(part, notice)

    def test_readme_states_mixed_licensing(self):
        readme = (REPO / "README.md").read_text()
        self.assertIn("Apache", readme)
        self.assertIn("NOTICE", readme)
        credits = (REPO / "CREDITS.md").read_text()
        self.assertNotIn("Verify upstream provenance", credits)

    def test_communication_is_named(self):
        for rel in ("SKILL.md", "README.md",
                    "references/director-dialogue.md",
                    "references/continuity-audit.md"):
            self.assertIn("communication",
                          (REPO / rel).read_text().lower(), rel)


class AntiStiffFormPlan(unittest.TestCase):
    """Uniform grid must FAIL; varied A-H plan must PASS."""
    def _run(self, name):
        import subprocess
        return subprocess.run(
            [sys.executable, str(REPO / "scripts" / "validate.py"),
             str(REPO / "examples" / "dry-test-fresh-profile" / name)],
            capture_output=True, text=True)
    def test_good_plan_passes(self):
        r = self._run("segment-plan-good.json")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("anti-stiff", r.stdout)
    def test_romance_and_horror_profiles_pass_differently(self):
        for name, profile in (("segment-plan-romance.json", "romance"),
                              ("segment-plan-horror.json", "horror")):
            r = self._run(name)
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("genre profile " + profile, r.stdout)
    def test_stiff_plan_fails(self):
        r = self._run("segment-plan-stiff-bad.json")
        self.assertEqual(r.returncode, 1, r.stdout)
        for word in ("uniform", "same shot", "bubble"):
            self.assertIn(word, r.stdout)


class GateEnforcement(unittest.TestCase):
    """Igris/Brook: validator is a gate, not a suggestion."""
    def _plan(self, name):
        import subprocess
        return subprocess.run([sys.executable, str(REPO/"scripts"/"validate.py"),
            str(REPO/"examples"/"dry-test-fresh-profile"/name)],
            capture_output=True, text=True)
    def test_fresh_genre_plans_pass(self):
        for g in ("fantasy","sci-fi","action","anime","animation"):
            r=self._plan(f"segment-plan-{g}.json")
            self.assertEqual(r.returncode,0,r.stdout)
            self.assertIn("PLAN PASS",r.stdout)
    def test_published_unaudited_fails(self):
        import tempfile, shutil, json
        with tempfile.TemporaryDirectory() as tmp:
            series=Path(tmp)/"s"; shutil.copytree(MINI,series)
            mp=series/"metadata.json"; m=json.loads(mp.read_text())
            m.pop("structure_demo",None); m["publish_status"]="published"
            m["audit_status"]="not audited"; mp.write_text(json.dumps(m))
            fails="\n".join(validate_series(series).failures)
            self.assertIn("publish gate",fails)
    def test_no_segment_plan_fails_unless_demo(self):
        import tempfile, shutil, json
        with tempfile.TemporaryDirectory() as tmp:
            series=Path(tmp)/"s"; shutil.copytree(MINI,series)
            mp=series/"metadata.json"; m=json.loads(mp.read_text())
            m.pop("structure_demo",None); mp.write_text(json.dumps(m))
            self.assertIn("STOP gate","\n".join(validate_series(series).failures))
    def test_scaffold_creates_segment_plan(self):
        from scaffold_series import scaffold
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp)/"ep"; scaffold(target,title="My Series")
            self.assertTrue((target/"segment-plan.json").is_file())
            self.assertTrue((target/"script"/"source-ledger.md").is_file())


if __name__ == "__main__":
    unittest.main()


class CharacterSheetsFirstAndVersioning(unittest.TestCase):
    """E rule: all detailed sheets first, workspace reuse, versioned."""
    def _copy(self, tmp):
        import shutil
        series = Path(tmp) / "s"; shutil.copytree(MINI, series); return series
    def test_version_files_match(self):
        v = (REPO / "VERSION").read_text().strip()
        self.assertIn("version: " + v, (REPO / "SKILL.md").read_text())
        self.assertIn("## [%s]" % v, (REPO / "CHANGELOG.md").read_text())
        self.assertIn("everybody reviews", (REPO / "references" /
                      "versioning-release.md").read_text())
    def test_unlocked_or_thin_sheet_fails(self):
        import tempfile, json
        with tempfile.TemporaryDirectory() as tmp:
            s = self._copy(tmp)
            reg = s / "characters" / "registry.json"
            d = json.loads(reg.read_text()); d["characters"][0]["status"] = "proposed"
            reg.write_text(json.dumps(d))
            self.assertIn("not locked", "\n".join(validate_series(s).failures))
            d["characters"][0]["status"] = "locked"; reg.write_text(json.dumps(d))
            sheet = s / d["characters"][0]["sheet"]
            sheet.write_text("# Mina\nVersion: 1\nBrief only.\n")
            self.assertIn("not detailed", "\n".join(validate_series(s).failures))
    def test_version_pin_mismatch_fails(self):
        import tempfile, json
        with tempfile.TemporaryDirectory() as tmp:
            s = self._copy(tmp); mp = s / "metadata.json"
            m = json.loads(mp.read_text()); m["character_versions"]["Mina"] = 99
            mp.write_text(json.dumps(m))
            self.assertIn("pin for Mina", "\n".join(validate_series(s).failures))
    def test_library_episodes_share_character_workspace(self):
        import tempfile, json
        from scaffold_series import scaffold_library, add_episode
        with tempfile.TemporaryDirectory() as tmp:
            lib = Path(tmp) / "lib"; scaffold_library(lib, title="Lib")
            add_episode(lib, "My Series", 1); add_episode(lib, "My Series", 2)
            shared = lib / "my-series" / "characters" / "registry.json"
            self.assertTrue(shared.is_file())
            for n in (1, 2):
                ep = lib / "my-series" / ("episode-%02d" % n)
                self.assertFalse((ep / "characters").exists())
                meta = json.loads((ep / "metadata.json").read_text())
                self.assertEqual(meta["character_registry"],
                                 "../characters/registry.json")
