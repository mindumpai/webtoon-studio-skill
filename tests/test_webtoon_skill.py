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
        # v1.5.0: "bubble" dropped - the bubble-shape quota was removed
        # on purpose (finding F-D7); stiffness still fails by name.
        for word in ("uniform", "same shot"):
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


class PlaceAndCharacterConsistency(unittest.TestCase):
    """E rule: place sheets + main-character reference packs first;
    every panel/image/video/generation shot names place_id, situation,
    relevant background elements, place_state, and a minimal
    sufficient reference_selection. Good example passes; each bad
    mutation of the good plan fails."""
    GOOD = REPO / "examples" / "place-consistency" / "segment-plan-good.json"
    BAD = REPO / "examples" / "place-consistency" / "segment-plan-bad.json"

    def _failures(self, mutate=None):
        plan = json.loads(self.GOOD.read_text())
        if mutate:
            mutate(plan)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "segment-plan.json"
            path.write_text(json.dumps(plan))
            return "\n".join(validate_series(path).failures)

    @staticmethod
    def _panels(plan):
        return {panel["id"]: panel for seg in plan["segments"]
                for panel in seg["panels_detail"]}

    def test_good_example_passes_bad_example_fails(self):
        good = validate_series(self.GOOD)
        self.assertEqual(good.failures, [], good.report())
        bad = validate_series(self.BAD)
        self.assertFalse(bad.passed)
        text = "\n".join(bad.failures)
        for needle in ("reference pack missing: back angle",
                       "expressions", "no situation",
                       "irrelevant/random", "no place registry entry",
                       "story_beat/change_reason",
                       "missing from character_references_attached",
                       "no place_reference_attached",
                       "video shot V01 has no place_id",
                       "library incomplete: top-view map",
                       "night variant (needed",
                       "planned place 'alley'",
                       "is dump-all", "is not in frame",
                       "never teleport", "reading_order"):
            self.assertIn(needle, text)

    def test_missing_place_registry_or_entry_fails(self):
        self.assertIn("no place registry", self._failures(
            lambda plan: plan.pop("places")))
        self.assertIn("no place registry entry", self._failures(
            lambda plan: plan.update(places=[
                p for p in plan["places"]
                if p["place_id"] != "alley"])))

    def test_panel_missing_place_situation_background_fails(self):
        cases = [
            (lambda p: self._panels(p)["P02"].pop("place_id"),
             "has no place_id"),
            (lambda p: self._panels(p)["P02"].pop("situation"),
             "has no situation"),
            (lambda p: self._panels(p)["P02"].pop("background_elements"),
             "no background_elements"),
            (lambda p: self._panels(p)["P02"].pop("place_state"),
             "no place_state"),
        ]
        for mutate, needle in cases:
            with self.subTest(needle=needle):
                self.assertIn(needle, self._failures(mutate))

    def test_background_element_relevance_fails(self):
        def set_relevance(value):
            def mutate(plan):
                element = self._panels(plan)["P03"]["background_elements"][0]
                if value is None:
                    element.pop("relevance")
                else:
                    element["relevance"] = value
            return mutate
        for value in (None, "irrelevant", "random"):
            with self.subTest(relevance=value):
                self.assertIn("irrelevant/random",
                              self._failures(set_relevance(value)))

    def test_place_state_change_without_story_beat_fails(self):
        for field in ("time", "weather", "damage", "props", "crowd",
                      "layout"):
            def mutate(plan, field=field):
                state = self._panels(plan)["P03"]["place_state"]
                state[field] = ["changed"] if field == "props" else "changed"
            with self.subTest(field=field):
                self.assertIn("story_beat/change_reason",
                              self._failures(mutate))
        # The good plan's P10 weather change carries a story beat.
        self.assertNotIn("story_beat/change_reason", self._failures())

    def test_video_shot_missing_place_or_situation_fails(self):
        self.assertIn("video shot V01 has no place_id", self._failures(
            lambda plan: plan["video_shots"][0].pop("place_id")))
        self.assertIn("video shot V01 has no situation", self._failures(
            lambda plan: plan["video_shots"][0].pop("situation")))

    def test_main_character_reference_pack_missing_pieces_fail(self):
        for field in ("front", "side", "back", "three_quarter",
                      "close_face", "full_body", "expressions",
                      "poses_actions", "scale_vs_others",
                      "outfit_variants", "signature_details",
                      "do_drift", "dont_drift"):
            def mutate(plan, field=field):
                main = next(c for c in plan["characters"] if c["main"])
                main["reference_pack"].pop(field)
            with self.subTest(field=field):
                self.assertIn("reference pack missing",
                              self._failures(mutate))
        self.assertIn("no character registry", self._failures(
            lambda plan: plan.pop("characters")))

    def test_shot_without_character_and_place_references_fails(self):
        cases = [
            (lambda p: self._panels(p)["P03"].pop(
                "character_references_attached"),
             "no character_references_attached"),
            (lambda p: self._panels(p)["P03"].pop(
                "place_reference_attached"),
             "no place_reference_attached"),
            (lambda p: p["video_shots"][0].pop(
                "character_references_attached"),
             "video shot V01 has no character_references_attached"),
            (lambda p: p["video_shots"][0].pop(
                "place_reference_attached"),
             "video shot V01 has no place_reference_attached"),
        ]
        for mutate, needle in cases:
            with self.subTest(needle=needle):
                self.assertIn(needle, self._failures(mutate))

        def generation_without_refs(plan):
            shot = dict(plan["video_shots"][0], id="G01")
            shot.pop("character_references_attached")
            shot.pop("place_reference_attached")
            plan["generations"] = [shot]
        text = self._failures(generation_without_refs)
        self.assertIn("generation shot G01 has no character_references_attached",
                      text)
        self.assertIn("generation shot G01 has no place_reference_attached", text)

    def test_scaffold_creates_place_and_pack_structure(self):
        from scaffold_series import scaffold
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "ep"
            scaffold(target, title="My Series")
            self.assertTrue((target / "places" / "registry.json").is_file())
            self.assertTrue((target / "places" / "sheets"
                             / "EXAMPLE-place.md").is_file())
            self.assertTrue((target / "characters" / "references"
                             / "EXAMPLE-character"
                             / "reference-pack.md").is_file())
            meta = json.loads((target / "metadata.json").read_text())
            self.assertEqual(meta["place_registry"],
                             "places/registry.json")
            self.assertIn("TODO-place", meta["place_versions"])
            registry = json.loads(
                (target / "characters" / "registry.json").read_text())
            pack = registry["characters"][0]["reference_pack"]
            for field in ("front", "side", "back", "three_quarter",
                          "close_face", "full_body", "expressions",
                          "poses_actions", "scale_vs_others",
                          "outfit_variants", "signature_details",
                          "do_drift", "dont_drift"):
                self.assertIn(field, pack)

    def test_library_episodes_share_place_workspace(self):
        from scaffold_series import scaffold_library, add_episode
        with tempfile.TemporaryDirectory() as tmp:
            lib = Path(tmp) / "lib"; scaffold_library(lib, title="Lib")
            add_episode(lib, "My Series", 1)
            add_episode(lib, "My Series", 2)
            shared = lib / "my-series" / "places"
            self.assertTrue((shared / "registry.json").is_file())
            self.assertTrue((shared / "sheets"
                             / "EXAMPLE-place.md").is_file())
            self.assertTrue((lib / "my-series" / "characters"
                             / "references" / "EXAMPLE-character"
                             / "reference-pack.md").is_file())
            for n in (1, 2):
                ep = lib / "my-series" / ("episode-%02d" % n)
                self.assertFalse((ep / "places").exists())
                self.assertFalse((ep / "characters").exists())
                meta = json.loads((ep / "metadata.json").read_text())
                self.assertEqual(meta["place_registry"],
                                 "../places/registry.json")
                self.assertEqual(meta["character_registry"],
                                 "../characters/registry.json")


class EpisodePlaceAndPackGates(_MiniCopy):
    """Episode folders: place registry and main pack are gates too."""

    def test_missing_place_registry_fails(self):
        (self.series / "places" / "registry.json").unlink()
        self.assertIn("place registry is missing", self.failures_text())

    def test_unlocked_place_sheet_fails(self):
        path = self.series / "places" / "registry.json"
        data = json.loads(path.read_text())
        data["places"][0]["status"] = "proposed"
        path.write_text(json.dumps(data))
        self.assertIn("not locked", self.failures_text())

    def test_main_character_pack_missing_angle_fails(self):
        path = self.series / "characters" / "registry.json"
        data = json.loads(path.read_text())
        main = next(c for c in data["characters"] if c.get("main"))
        main["reference_pack"].pop("back")
        main["reference_pack"].pop("expressions")
        path.write_text(json.dumps(data))
        text = self.failures_text()
        self.assertIn("reference pack missing: back angle", text)
        self.assertIn("expressions", text)


class ReferenceSelectionLibraryTransitionCraft(unittest.TestCase):
    """E correction: minimal sufficient selection (not dump-all),
    complete place library before production, map-route transitions,
    explicit craft checks. Mutations of the good example fail."""
    GOOD = REPO / "examples" / "place-consistency" / "segment-plan-good.json"

    def _failures(self, mutate):
        plan = json.loads(self.GOOD.read_text())
        mutate(plan)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "segment-plan.json"
            path.write_text(json.dumps(plan))
            return "\n".join(validate_series(path).failures)

    @staticmethod
    def _panels(plan):
        return {panel["id"]: panel for seg in plan["segments"]
                for panel in seg["panels_detail"]}

    def test_selection_missing_dumpall_overcap_notinframe(self):
        cases = [
            (lambda p: self._panels(p)["P03"].pop(
                "reference_selection"), "no reference_selection"),
            (lambda p: self._panels(p)["P03"][
                "reference_selection"].append(
                    {"ref": "all-refs", "kind": "character",
                     "subject": "Mina", "view": "front",
                     "why": "everything"}), "is dump-all"),
            (lambda p: self._panels(p)["P05"][
                "reference_selection"].append(
                    {"ref": "Spirit@v1#front", "kind": "character",
                     "subject": "Spirit", "view": "front",
                     "why": "not in frame"}), "is not in frame"),
            (lambda p: self._panels(p)["P03"][
                "reference_selection"][1].update(subject="alley"),
             "not the place shown"),
            (lambda p: self._panels(p)["P03"][
                "reference_selection"].append(
                    {"ref": "market-lane#spaceship", "kind": "prop",
                     "subject": "spaceship", "view": "close-up",
                     "why": "cool"}), "not in frame/place"),
            (lambda p: self._panels(p)["P03"][
                "reference_selection"][0].pop("why"), "has no why"),
        ]
        for mutate, needle in cases:
            with self.subTest(needle=needle):
                self.assertIn(needle, self._failures(mutate))

        def over_cap(plan):
            panel = self._panels(plan)["P03"]
            panel["reference_selection"] += [
                {"ref": "market-lane#storm bell", "kind": "prop",
                 "subject": "storm bell", "view": "close-up",
                 "why": "bell"}] * 3
        self.assertIn("over the cap", self._failures(over_cap))

        def all_angles(plan):
            panel = self._panels(plan)["P03"]
            panel["reference_selection"] = [
                {"ref": "Mina@v1#%s" % view, "kind": "character",
                 "subject": "Mina", "view": view, "why": "angle"}
                for view in ("front", "side", "back", "three-quarter",
                             "close-face")]
        self.assertIn("dump-all", self._failures(all_angles))

    def test_selection_needed_angle_expression_place_view(self):
        def no_expression(plan):
            for sel in self._panels(plan)["P03"]["reference_selection"]:
                sel.pop("expression", None)
        self.assertIn("expression reference",
                      self._failures(no_expression))

        def wrong_variant(plan):
            for sel in self._panels(plan)["P03"]["reference_selection"]:
                if sel["kind"] == "place":
                    sel["view"] = "exterior-day"
        self.assertIn("needed night variant",
                      self._failures(wrong_variant))

        def interior_needed(plan):
            for sel in self._panels(plan)["P03"]["reference_selection"]:
                if sel["kind"] == "place":
                    sel["view"] = "interior-night"
        self.assertIn("needs the interior variant",
                      self._failures(interior_needed))

    def test_place_library_incomplete_fails(self):
        cases = [
            (lambda p: p.update(planned_places=p["planned_places"]
                                + ["unbuilt-room"]),
             "planned place 'unbuilt-room'"),
            (lambda p: p.pop("planned_places"), "no planned_places"),
            (lambda p: p.update(place_library_complete=False),
             "not marked complete"),
            (lambda p: p["places"][0]["library"].pop("top_view_map"),
             "library incomplete: top-view map"),
            (lambda p: p["places"][0]["library"].pop("night_variant"),
             "night variant (needed"),
            (lambda p: p["places"][0]["library"].pop("close_ups"),
             "close-ups"),
            (lambda p: p["places"][0].pop("library"),
             "library incomplete"),
        ]
        for mutate, needle in cases:
            with self.subTest(needle=needle):
                self.assertIn(needle, self._failures(mutate))

    def test_transition_route_landmarks_establishing(self):
        cases = [
            (lambda p: self._panels(p)["P07"].pop("transition"),
             "never teleport"),
            (lambda p: self._panels(p)["P07"]["transition"].pop(
                "route"), "has no meaningful route"),
            (lambda p: self._panels(p)["P07"]["transition"].update(
                landmarks=["spaceship"]), "do not match the place maps"),
            (lambda p: self._panels(p)["P07"]["transition"].pop(
                "establishing_beat"), "no establishing beat"),
            (lambda p: self._panels(p)["P07"]["transition"].update(
                to="memory-rain"), "does not match place change"),
        ]
        for mutate, needle in cases:
            with self.subTest(needle=needle):
                self.assertIn(needle, self._failures(mutate))

    def test_craft_checks(self):
        cases = [
            (lambda p: self._panels(p)["P01"].update(shot="close"),
             "not an establishing shot"),
            (lambda p: p["hook"].update(panels=[2, 3]),
             "hook panels"),
            (lambda p: p["cliffhanger"].update(panels=[5, 6]),
             "cliffhanger panels"),
            (lambda p: [panel.update(gap_intent="normal")
                        for panel in self._panels(p).values()],
             "pacing/gutter rhythm"),
            (lambda p: [b.update(reading_order=9)
                        for b in self._panels(p)["P08"]["bubbles"]],
             "reading_order"),
            # Evidence-ledger Rule 31 bands supersede the old
            # 12-word cap: flag over 20, reject over 35.
            (lambda p: self._panels(p)["P03"]["bubbles"][0].update(
                text="word " * 36, words=36),
             "hard ceiling 35"),
        ]
        for mutate, needle in cases:
            with self.subTest(needle=needle):
                self.assertIn(needle, self._failures(mutate))

    def test_scaffold_place_library_structure(self):
        from scaffold_series import scaffold
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "ep"
            scaffold(target, title="My Series")
            self.assertTrue((target / "places" / "library"
                             / "EXAMPLE-place-library.md").is_file())
            registry = json.loads(
                (target / "places" / "registry.json").read_text())
            self.assertFalse(registry["library_complete"])
            self.assertEqual(registry["planned_places"], ["TODO-place"])
            library = registry["places"][0]["library"]
            for field in ("top_view_map", "close_ups", "angle_views",
                          "interior", "exterior", "day_variant",
                          "night_variant"):
                self.assertIn(field, library)
            plan = json.loads(
                (target / "segment-plan.json").read_text())
            self.assertIn("planned_places", plan)
            panel = plan["segments"][0]["panels_detail"][0]
            self.assertTrue(panel["reference_selection"])


class EpisodePlaceLibraryGate(_MiniCopy):
    def test_incomplete_episode_place_library_fails(self):
        path = self.series / "places" / "registry.json"
        data = json.loads(path.read_text())
        data["library_complete"] = False
        data["places"][0]["library"].pop("top_view_map")
        path.write_text(json.dumps(data))
        text = self.failures_text()
        self.assertIn("not marked complete", text)
        self.assertIn("library incomplete: top-view map", text)



class Lane2SemanticMutations(unittest.TestCase):
    """Independent-review mutations: semantic holes must fail, and
    the false-failure cases must pass."""
    GOOD = REPO / "examples" / "place-consistency" / "segment-plan-good.json"

    def _result(self, mutate=None):
        plan = json.loads(self.GOOD.read_text())
        if mutate:
            mutate(plan)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "segment-plan.json"
            path.write_text(json.dumps(plan))
            return validate_series(path)

    def _failures(self, mutate):
        return "\n".join(self._result(mutate).failures)

    @staticmethod
    def _panels(plan):
        return {panel["id"]: panel for seg in plan["segments"]
                for panel in seg["panels_detail"]}

    def test_background_situation_angle_trace(self):
        cases = [
            (lambda p: self._panels(p)["P03"]["background_elements"]
             .append({"element": "spaceship",
                      "relevance": "looks cool in frame"}),
             "does not trace to place"),
            (lambda p: self._panels(p)["P03"].update(
                situation="spaceship battle over the lane"),
             "does not match a registered situation"),
            (lambda p: self._panels(p)["P03"].pop("angle"),
             "has no angle"),
            (lambda p: p["video_shots"][0].pop("camera"),
             "video shot V01 has no angle"),
            (lambda p: self._panels(p)["P03"]["reference_selection"][0]
             .pop("view"), "has no view/angle"),
        ]
        for mutate, needle in cases:
            with self.subTest(needle=needle):
                self.assertIn(needle, self._failures(mutate))

    def test_selection_ref_expression_outfit_why(self):
        def sel(plan):
            return self._panels(plan)["P03"]["reference_selection"][0]
        cases = [
            (lambda p: sel(p).update(ref="x"), "does not trace to the pack"),
            (lambda p: sel(p).update(ref="Mina@v99#three-quarter"),
             "does not trace to the pack"),
            (lambda p: sel(p).update(ref="Spirit@v1#three-quarter"),
             "does not trace to the pack"),
            (lambda p: sel(p).update(ref="Mina@v1#back"),
             "does not trace to the pack"),
            (lambda p: sel(p).update(expression="ecstatic"),
             "is not in the reference pack expressions"),
            (lambda p: sel(p).update(outfit="spacesuit"),
             "is not a pack outfit variant"),
            (lambda p: sel(p).update(why="consistency in general"),
             "why 'consistency in general' is generic"),
            (lambda p: self._panels(p)["P03"]["reference_selection"][1]
             .update(ref="alley@v1#exterior-night"),
             "does not trace to the place library"),
            (lambda p: self._panels(p)["P03"]["reference_selection"][2]
             .update(ref="alley#storm bell"),
             "does not trace to place"),
        ]
        for mutate, needle in cases:
            with self.subTest(needle=needle):
                self.assertIn(needle, self._failures(mutate))
        # Valid expression + outfit pass.
        def valid(plan):
            sel(plan).update(expression="shock",
                             outfit="night market coat, locked")
        self.assertEqual(self._result(valid).failures, [])

    def test_legacy_refs_policed(self):
        cases = [
            (lambda p: self._panels(p)["P03"]
             ["character_references_attached"].append("Spirit@v1"),
             "off-frame"),
            (lambda p: self._panels(p)["P03"].update(
                character_references_attached=[
                    "Mina@v1#front", "Mina@v1#side", "Mina@v1#back"]),
             "dump-all"),
            (lambda p: self._panels(p)["P03"]["sheets_attached"]
             .append("Spirit@v1"), "sheets_attached"),
            (lambda p: self._panels(p)["P03"].update(
                sheets_attached=["Mina@v99"]),
             "sheets_attached 'Mina@v99' version"),
            (lambda p: self._panels(p)["P03"].update(
                place_reference_attached="market-lane@v99"),
             "version must match the registry"),
            (lambda p: self._panels(p)["P03"].update(
                place_reference_attached="alley@v1"),
             "does not match place_id"),
            (lambda p: self._panels(p)["P03"].update(
                character_references_attached=["all-refs"]),
             "dump-all"),
        ]
        for mutate, needle in cases:
            with self.subTest(needle=needle):
                self.assertIn(needle, self._failures(mutate))

    def test_standalone_sheet_paths_checked_where_workspace_present(self):
        source = REPO / "examples" / "place-consistency"
        for mutate, needle in (
                (lambda p: p["places"][0].update(
                    sheet="places/sheets/nope.md"), "does not exist"),
                (lambda p: p["places"][0]["library"].update(
                    top_view_map="places/library/nope.md#top-view-map"),
                 "does not exist"),
                (lambda p: p["characters"][0]["reference_pack"].update(
                    front="characters/references/mina/nope.md#front"),
                 "does not exist"),
                (lambda p: p["characters"][0].update(
                    sheet="characters/sheets/nope.md"), "does not exist")):
            with tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp) / "place-consistency"
                shutil.copytree(source, folder)
                plan = json.loads(
                    (folder / "segment-plan-good.json").read_text())
                mutate(plan)
                path = folder / "segment-plan-good.json"
                path.write_text(json.dumps(plan))
                self.assertIn(needle, "\n".join(
                    validate_series(path).failures))

    def test_pack_and_library_junk_rejected(self):
        def main_pack(plan):
            return next(c for c in plan["characters"]
                        if c["main"])["reference_pack"]
        cases = [
            (lambda p: main_pack(p).update(
                front="x", side="x", back="x", three_quarter="x",
                close_face="x", full_body="x"), "reference pack missing"),
            (lambda p: main_pack(p).update(
                expressions=["joy"] * 6), "expressions (at least 6"),
            (lambda p: main_pack(p).update(
                expressions=["neutral", "joy", "anger", "grief",
                             "shock"]), "expressions (at least 6"),
            (lambda p: main_pack(p).update(outfit_variants=["x"]),
             "outfit variants"),
            (lambda p: main_pack(p).update(scale_vs_others="x"),
             "scale vs others"),
            (lambda p: p["places"][0]["library"].update(
                close_ups=["x", "x"]), "close-ups"),
            (lambda p: p["places"][0]["library"].update(
                angle_views=["places/library/a.md#angle",
                             "places/library/a.md#angle"]),
             "angle views"),
            (lambda p: p["places"][0]["library"].update(
                exterior=p["places"][0]["library"]["top_view_map"]),
             "distinct library references"),
            (lambda p: p["places"][0].update(fixed_elements=["x"]),
             "fixed_elements"),
            (lambda p: p["places"][0].pop("situations"),
             "registered situations"),
        ]
        for mutate, needle in cases:
            with self.subTest(needle=needle):
                self.assertIn(needle, self._failures(mutate))

    def test_planned_places_cover_used_and_transition_semantics(self):
        cases = [
            (lambda p: p.update(planned_places=["market-lane",
                                                "memory-rain"]),
             "not in planned_places"),
            (lambda p: self._panels(p)["P07"]["transition"].pop("from"),
             "must name from and to"),
            (lambda p: self._panels(p)["P07"]["transition"].pop("to"),
             "must name from and to"),
            (lambda p: self._panels(p)["P07"]["transition"].update(
                route="walk"), "has no meaningful route"),
            (lambda p: self._panels(p)["P07"]["transition"].update(
                route="take a long unrelated detour through nowhere"),
             "does not trace to the place maps"),
            (lambda p: self._panels(p)["P07"]["transition"].update(
                landmarks=["alley mouth", "spaceship"]),
             "do not match the place maps"),
            (lambda p: self._panels(p)["P07"]["transition"].update(
                establishing_beat="x"), "establishing beat 'x'"),
        ]
        for mutate, needle in cases:
            with self.subTest(needle=needle):
                self.assertIn(needle, self._failures(mutate))

    def test_missing_place_state_does_not_skip_checks(self):
        def no_state_no_selection(plan):
            panel = self._panels(plan)["P03"]
            panel.pop("place_state")
            panel.pop("reference_selection")
        text = self._failures(no_state_no_selection)
        self.assertIn("no place_state", text)
        self.assertIn("no reference_selection", text)

        def no_state_teleport(plan):
            panel = self._panels(plan)["P07"]
            panel.pop("place_state")
            panel.pop("transition")
        text = self._failures(no_state_teleport)
        self.assertIn("no place_state", text)
        self.assertIn("never teleport", text)

        # Same place after a stateless panel: no false teleport.
        text = self._failures(
            lambda p: self._panels(p)["P03"].pop("place_state"))
        self.assertIn("no place_state", text)
        self.assertNotIn("place changes", text)

    def test_false_failures_now_pass(self):
        def second_ref(plan):
            panel = self._panels(plan)["P03"]
            panel["reference_selection"].append(
                {"role_number": len(panel["reference_selection"]) + 1,
                 "ref": "Mina@v1#close-face", "kind": "character",
                 "subject": "Mina", "view": "close-face",
                 "expression": "shock",
                 "why": "focal face: Mina shock expression fills "
                        "the close frame"})
            panel["character_references_attached"].append(
                "Mina@v1#close-face")
        self.assertEqual(self._result(second_ref).failures, [])

        def second_scale_ref(plan):
            panel = self._panels(plan)["P03"]
            panel["reference_selection"].append(
                {"role_number": len(panel["reference_selection"]) + 1,
                 "ref": "Mina@v1#full-body", "kind": "character",
                 "subject": "Mina", "view": "full-body",
                 "why": "scale vs the spirit in frame"})
        self.assertEqual(self._result(second_scale_ref).failures, [])

        def top_map(plan):
            sel = self._panels(plan)["P01"]["reference_selection"][0]
            sel.update(ref="market-lane@v1#top-view-map",
                       view="top-view-map",
                       why="top-view map shows the lane route and "
                           "entrance layout")
        self.assertEqual(self._result(top_map).failures, [])

        def situation_still(plan):
            sel = self._panels(plan)["P01"]["reference_selection"][0]
            sel.update(ref="market-lane@v1#situation-still",
                       view="situation-still",
                       why="situation still for the upward rain "
                           "situation in the lane")
        self.assertEqual(self._result(situation_still).failures, [])

        # Day variant unused by this night story: not required.
        self.assertEqual(self._result(
            lambda p: p["places"][0]["library"].pop(
                "day_variant")).failures, [])
        # Night variant used: missing fails.
        self.assertIn("night variant", self._failures(
            lambda p: p["places"][0]["library"].pop("night_variant")))
        # Planned day variant missing fails even if unused on panels.
        def planned_day(plan):
            plan["places"][0]["planned_variants"] = ["day"]
            plan["places"][0]["library"].pop("day_variant")
        self.assertIn("day variant (needed", self._failures(planned_day))


class ResidualReviewDefects(unittest.TestCase):
    """Residual review defects: expressions threshold split, embedded
    shadow ignored without detail, semantic masking (background trace
    substring, relevance/story_beat tokens), crash on segments int /
    metadata.json, and the character-row schema split. Each mutation
    must FAIL in plain words; the good plan still passes."""
    GOOD = REPO / "examples" / "place-consistency" / "segment-plan-good.json"

    def _result(self, mutate=None):
        plan = json.loads(self.GOOD.read_text())
        if mutate:
            mutate(plan)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "segment-plan.json"
            path.write_text(json.dumps(plan))
            return validate_series(path)

    def _failures(self, mutate):
        return "\n".join(self._result(mutate).failures)

    @staticmethod
    def _panels(plan):
        return {panel["id"]: panel for seg in plan["segments"]
                for panel in seg["panels_detail"]}

    def test_expressions_threshold_aligned_at_six(self):
        skill = (REPO / "SKILL.md").read_text()
        registry = (REPO / "templates"
                    / "character-registry.json").read_text()
        segment = (REPO / "templates"
                   / "segment-plan.json").read_text()
        self.assertIn("`expressions` >=6", skill)
        self.assertIn("expressions (>=6)", registry)
        self.assertIn("at least 6 expressions", segment)
        for text in (skill, registry, segment):
            self.assertNotIn(">=4", text)
        # Validator agrees: 4 or 5 expressions on a main character fail.
        for count in (4, 5):
            def mutate(plan, count=count):
                main = next(c for c in plan["characters"]
                            if c["main"])
                main["reference_pack"]["expressions"] = [
                    "neutral", "joy", "anger", "grief",
                    "shock"][:count]
            with self.subTest(count=count):
                self.assertIn("expressions (at least 6",
                              self._failures(mutate))

    def test_episode_plan_embedded_shadow_without_detail_fails(self):
        # Mini: episode-plan has segment division only, no
        # panels_detail/shots; embedded copies must still be checked.
        with tempfile.TemporaryDirectory() as tmp:
            series = Path(tmp) / "s"
            shutil.copytree(MINI, series)
            plan_path = series / "episode-plan.json"
            plan = json.loads(plan_path.read_text())
            plan["places"] = [{"place_id": "evil-place"}]
            plan["characters"] = [{"name": "Evil"}]
            plan_path.write_text(json.dumps(plan))
            text = "\n".join(validate_series(series).failures)
            self.assertIn("embedded place registry entry "
                          "'evil-place' shadows the shared", text)
            self.assertIn("embedded character registry entry "
                          "'Evil' shadows the shared", text)
        # Library episode: same mutation inside a shared workspace.
        with tempfile.TemporaryDirectory() as tmp:
            library = Path(tmp) / "library"
            shutil.copytree(LIBRARY, library)
            plan_path = (library / "the-last-ferry-bell"
                         / "episode-01" / "episode-plan.json")
            plan = json.loads(plan_path.read_text())
            plan["places"] = [{"place_id": "evil-place"}]
            plan["characters"] = [{"name": "Evil"}]
            plan_path.write_text(json.dumps(plan))
            text = "\n".join(validate_series(library).failures)
            self.assertIn("shadows the shared place registry", text)
            self.assertIn("shadows the shared character registry",
                          text)
        # A copy of a registered row that differs (incl. the
        # identity fields) is a shadow mismatch, not a pass.
        with tempfile.TemporaryDirectory() as tmp:
            series = Path(tmp) / "s"
            shutil.copytree(MINI, series)
            plan_path = series / "episode-plan.json"
            plan = json.loads(plan_path.read_text())
            plan["places"] = [{"place_id": "ferry-dock",
                               "version": 99}]
            plan["characters"] = [{"name": "Mina",
                                   "identity_block": "someone else"}]
            plan_path.write_text(json.dumps(plan))
            text = "\n".join(validate_series(series).failures)
            self.assertIn("embedded place registry entry ferry-dock "
                          "does not match the shared registry", text)
            self.assertIn("embedded character registry entry Mina "
                          "does not match the shared registry", text)

    def test_background_trace_needs_registered_element_in_full(self):
        # Substring / partial-word shortenings of a registered
        # element do not trace.
        for name in ("bell", "market", "storm", "market stall",
                     "stormbell", "stalls"):
            def mutate(plan, name=name):
                element = self._panels(plan)["P03"][
                    "background_elements"][1]
                element["element"] = name
            with self.subTest(element=name):
                self.assertIn("does not trace to place",
                              self._failures(mutate))
        # Exact and whole-word registered names still trace.
        def word_boundary(plan):
            element = self._panels(plan)["P03"][
                "background_elements"][1]
            element["element"] = "cracked storm bell"
        self.assertEqual(self._result(word_boundary).failures, [])
        self.assertEqual(self._result().failures, [])

    def test_relevance_and_story_beat_tokens_fail(self):
        for value in ("x", "stuff", "needed", "relevant"):
            def mutate(plan, value=value):
                self._panels(plan)["P03"]["background_elements"][0][
                    "relevance"] = value
            with self.subTest(relevance=value):
                self.assertIn("no meaningful relevance reason",
                              self._failures(mutate))
        # P10 changes place_state weather; change_reason must
        # name it (story_beat alone no longer justifies state).
        for value in ("x", "stuff", "change", "things change",
                      "stuff happens", "the state changes"):
            def mutate(plan, value=value):
                self._panels(plan)["P10"]["change_reason"] = value
            with self.subTest(change_reason=value):
                self.assertIn("does not name the change",
                              self._failures(mutate))
        # A beat naming the change passes (the good plan's own).
        self.assertNotIn("does not name the change",
                         "\n".join(self._result().failures))

    def test_segments_int_and_metadata_fail_plainly(self):
        # Standalone plan: segments / panels_detail as numbers.
        text = self._failures(lambda p: p.update(segments=3))
        self.assertIn("segments must be a list", text)
        text = self._failures(
            lambda p: p["segments"][0].update(panels_detail=3))
        self.assertIn("panels_detail must be a list", text)
        with tempfile.TemporaryDirectory() as tmp:
            # metadata.json validated as a file: its segments count
            # is a number, not a segment list; plain FAIL.
            meta = Path(tmp) / "metadata.json"
            shutil.copyfile(MINI / "metadata.json", meta)
            text = "\n".join(validate_series(meta).failures)
            self.assertIn("segments must be a list", text)
            # Episode folder: episode-plan segments as a number.
            series = Path(tmp) / "s"
            shutil.copytree(MINI, series)
            plan_path = series / "episode-plan.json"
            plan = json.loads(plan_path.read_text())
            plan["segments"] = 3
            plan_path.write_text(json.dumps(plan))
            text = "\n".join(validate_series(series).failures)
            self.assertIn("episode plan segments must be a "
                          "non-empty list", text)
            # Segment plan beside a valid episode plan.
            shutil.copytree(MINI, Path(tmp) / "s2")
            series2 = Path(tmp) / "s2"
            (series2 / "segment-plan.json").write_text(
                json.dumps({"segments": 3}))
            text = "\n".join(validate_series(series2).failures)
            self.assertIn("segment plan segments must be a list",
                          text)
            # Metadata field of the wrong type: plain FAIL.
            shutil.copytree(MINI, Path(tmp) / "s3")
            series3 = Path(tmp) / "s3"
            meta_path = series3 / "metadata.json"
            data = json.loads(meta_path.read_text())
            data["cover"] = 3
            meta_path.write_text(json.dumps(data))
            text = "\n".join(validate_series(series3).failures)
            self.assertIn("metadata cover must be a file path", text)
        # CLI: exit 1, RESULT FAIL, no traceback.
        import subprocess
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "segment-plan.json"
            bad.write_text(json.dumps({"segments": 3}))
            for target in (bad, MINI / "metadata.json"):
                run = subprocess.run(
                    [sys.executable,
                     str(REPO / "scripts" / "validate.py"),
                     str(target)], capture_output=True, text=True)
                self.assertEqual(run.returncode, 1, run.stdout)
                self.assertIn("RESULT: FAIL", run.stdout)
                self.assertNotIn("Traceback",
                                 run.stdout + run.stderr)

    def test_character_row_schema_one_shape_everywhere(self):
        row_fields = ("name", "role", "sheet", "identity_block",
                      "palette", "voice", "status", "version")
        # Template, good example, and registry template agree.
        for rel in ("templates/segment-plan.json",
                    "templates/character-registry.json",
                    "examples/place-consistency/"
                    "segment-plan-good.json"):
            data = json.loads((REPO / rel).read_text())
            for row in data["characters"]:
                for field in row_fields:
                    self.assertTrue(row.get(field),
                                    "%s %s missing %s"
                                    % (rel, row.get("name"), field))
        # Validator enforces the same row on embedded characters:
        # dropping identity_block/palette/voice fails, main or not.
        for index in (0, 1):
            for field in ("identity_block", "palette", "voice"):
                def mutate(plan, index=index, field=field):
                    plan["characters"][index].pop(field)
                with self.subTest(index=index, field=field):
                    self.assertIn("registry entry is missing: "
                                  + field, self._failures(mutate))


class Lane2PlanShadowingVideoLibrary(unittest.TestCase):
    def _mini_copy(self, tmp):
        series = Path(tmp) / "s"
        shutil.copytree(MINI, series)
        return series

    def test_both_plans_checked_and_embedded_shadow_fails(self):
        good = json.loads((REPO / "examples" / "place-consistency"
                           / "segment-plan-good.json").read_text())
        with tempfile.TemporaryDirectory() as tmp:
            series = self._mini_copy(tmp)
            # Segment plan embeds registries that shadow mini's
            # shared ferry-dock/Mina/Jonah workspace.
            (series / "segment-plan.json").write_text(json.dumps(good))
            text = "\n".join(validate_series(series).failures)
            self.assertIn("segment plan", text)
            self.assertIn("shadows the shared", text)
        with tempfile.TemporaryDirectory() as tmp:
            series = self._mini_copy(tmp)
            # Bad detail in episode-plan, bad segment-plan too:
            # neither shadows the other.
            episode = json.loads(
                (series / "episode-plan.json").read_text())
            episode["segments"] = good["segments"]
            episode["total_panels"] = good["total_panels"]
            (series / "episode-plan.json").write_text(
                json.dumps(episode))
            stiff = (REPO / "examples" / "dry-test-fresh-profile"
                     / "segment-plan-stiff-bad.json").read_text()
            (series / "segment-plan.json").write_text(stiff)
            text = "\n".join(validate_series(series).failures)
            self.assertIn("episode plan", text)
            self.assertIn("segment plan", text)

    def test_video_gate_and_demo_labelling(self):
        result = validate_series(MINI)
        self.assertEqual(result.mode, "demo")
        self.assertIn("DEMO PASS", result.report())
        self.assertTrue(any("not a video pass" in line
                            for line in result.passes))
        with tempfile.TemporaryDirectory() as tmp:
            series = self._mini_copy(tmp)
            meta_path = series / "metadata.json"
            meta = json.loads(meta_path.read_text())
            meta.pop("structure_demo", None)
            meta_path.write_text(json.dumps(meta))
            text = "\n".join(validate_series(series).failures)
            self.assertIn("video gate", text)
            self.assertIn("prose clip-plan.md alone", text)
        with tempfile.TemporaryDirectory() as tmp:
            series = self._mini_copy(tmp)
            meta_path = series / "metadata.json"
            meta = json.loads(meta_path.read_text())
            meta.pop("structure_demo", None)
            meta_path.write_text(json.dumps(meta))
            clip = series / "video" / "clip-plan.md"
            clip.write_text("# Video\n\n```json\n" + json.dumps(
                {"video_shots": [{"id": "V01", "characters": ["Mina"],
                                  "situation": "dock at dusk"}]})
                + "\n```\n")
            text = "\n".join(validate_series(series).failures)
            self.assertIn("video clip plan video shot V01 has no "
                          "place_id", text)
            self.assertNotIn("video gate: no JSON", text)

    def test_library_demo_surface_and_shared_workspace(self):
        result = validate_series(LIBRARY)
        self.assertEqual(result.failures, [], result.report())
        self.assertEqual(result.mode, "demo")
        self.assertIn("DEMO PASS", result.report())
        with tempfile.TemporaryDirectory() as tmp:
            library = Path(tmp) / "library"
            shutil.copytree(LIBRARY, library)
            episode = (library / "the-last-ferry-bell" / "episode-01")
            (episode / "characters").mkdir()
            text = "\n".join(validate_series(library).failures)
            self.assertIn("per-episode characters/ copy", text)
        with tempfile.TemporaryDirectory() as tmp:
            library = Path(tmp) / "library"
            shutil.copytree(LIBRARY, library)
            meta_path = (library / "the-last-ferry-bell"
                         / "episode-02" / "metadata.json")
            meta = json.loads(meta_path.read_text())
            meta["character_registry"] = "characters/registry.json"
            meta_path.write_text(json.dumps(meta))
            text = "\n".join(validate_series(library).failures)
            self.assertIn("shared", text)

    def test_scaffold_teaches_minimal_selection(self):
        from scaffold_series import scaffold
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "ep"
            scaffold(target, title="My Series")
            generated = "\n".join(
                path.read_text(errors="ignore")
                for path in target.rglob("*") if path.is_file())
            for phrase in ("attach this sheet to every",
                           "attach this pack", "to every generation",
                           "attaches the character + place",
                           "attach each character",
                           "attach the locked place sheet"):
                self.assertNotIn(phrase, generated.lower())
            self.assertIn("minimal sufficient", generated)
            segment = json.loads(
                (target / "segment-plan.json").read_text())
            self.assertNotIn("places", segment)
            self.assertNotIn("characters", segment)
        episode_template = json.loads(
            (REPO / "templates" / "episode-plan.json").read_text())
        self.assertNotIn("places", episode_template)
        self.assertNotIn("characters", episode_template)

    def test_unittest_main_runs_all_classes(self):
        text = Path(__file__).read_text()
        guard = 'if __name__ == "__' + 'main__":'  # not the guard itself
        self.assertGreater(text.rindex(guard),
                           text.rindex("class Lane2"))


if __name__ == "__main__":
    unittest.main()
