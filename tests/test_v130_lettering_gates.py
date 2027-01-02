"""v1.3.0 lettering/rendering gates: adversarial fixtures.

The Night-Ledger-like bad plan (rounded pills, gutter bubbles, no
bubble_space, caption-heavy, 108 panels, 8-character dialogue panel,
same generator/auditor, no font lock) must FAIL with named reasons.
Good plans pass, stiff-bad still fails, waivers are structured only.
"""
import copy
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from validate import validate_series  # noqa: E402

GOOD_PLAN = (REPO / "examples" / "dry-test-fresh-profile"
             / "segment-plan-good.json")
MINI = REPO / "examples" / "mini-example"


def panels_of(plan):
    return [p for seg in plan["segments"] for p in seg["panels_detail"]]


class _Plan(unittest.TestCase):
    def fails(self, mutate):
        plan = json.loads(GOOD_PLAN.read_text())
        mutate(plan)
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        # A real gate artifact beside the plan, so PASS fixtures
        # judge an existing file (fabricated paths fail by name).
        (tmp / "webtoon").mkdir()
        (tmp / "webtoon" / "01.webp").write_bytes(b"artifact" * 20)
        path = tmp / "plan.json"
        path.write_text(json.dumps(plan))
        return "\n".join(validate_series(path).failures)

    def assertFailsWith(self, mutate, *words):
        fails = self.fails(mutate)
        for word in words:
            self.assertIn(word, fails)
        return fails


class NightLedgerBadPlan(_Plan):
    def test_night_ledger_like_plan_fails_named_reasons(self):
        plan = json.loads(GOOD_PLAN.read_text())
        # 108 panels: repeat segments with unique ids.
        base = copy.deepcopy(plan["segments"])
        segs, n = [], 0
        while n < 108:
            for seg in base:
                seg = copy.deepcopy(seg)
                for panel in seg["panels_detail"]:
                    n += 1
                    panel["id"] = "P%03d" % n
                seg["panels"] = len(seg["panels_detail"])
                segs.append(seg)
                if n >= 108:
                    break
        plan["segments"] = segs
        plan["total_panels"] = n
        panels = panels_of(plan)
        # Rounded pills in the gutter, no reserved space.
        for panel in panels:
            panel.pop("bubble_space", None)
            for bubble in panel["bubbles"]:
                bubble["type"] = "rounded-rect"
                bubble["placement"] = "white-gutter"
        # Caption-heavy: captions narrate over most panels.
        for panel in panels[::2]:
            if panel["type"] != "H":
                panel["caption"] = {
                    "text": "Later that night in the district",
                    "kind": "narration", "shape": "rectangle",
                    "placement": "in-panel", "words": 6, "w": 360,
                    "reading_order": 1}
                for bubble in panel["bubbles"]:
                    bubble["reading_order"] += 1
        # 8-character dialogue panel in a medium shot.
        crowd = next(p for p in panels if p["shot"] == "medium"
                     and p["bubbles"])
        crowd["characters"] = ["C%d" % i for i in range(8)]
        crowd["subjects"] = 8
        crowd["sheets_attached"] = ["C%d@v1" % i for i in range(8)]
        crowd["bubbles"][0]["speaker"] = "C0"
        crowd["bubbles"][0]["tail_target"] = "C0"
        # No font lock, scaling with same generator/auditor.
        plan["lettering"].pop("font")
        plan["production_stage"] = "scaling"
        plan["scaling_allowed"] = True
        plan["gates"]["sample_segment"].update(
            status="pass", file="webtoon/01.webp",
            generator="same-person", auditor="same-person",
            date="2026-12-31", phone_width_checked=True,
            exact_text_diff="zero")
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        path = tmp / "plan.json"
        path.write_text(json.dumps(plan))
        fails = "\n".join(validate_series(path).failures)
        for word in ("rounded-rect", "white gutter", "bubble_space",
                     "ceiling", "max 3 named characters",
                     "auditor and generator are the same",
                     "lettering.font", "episode_gate"):
            self.assertIn(word, fails)

    def test_caption_heavy_without_waiver_fails(self):
        def mutate(plan):
            for panel in panels_of(plan):
                if panel["bubbles"] and panel["id"] not in ("P03",):
                    panel["bubbles"] = []
                    panel["caption"] = {
                        "text": "She thought about the rain",
                        "kind": "narration", "shape": "rectangle",
                        "placement": "in-panel", "words": 5, "w": 360,
                        "reading_order": 1}
                    panel["bubble_space"] = {
                        "reserved": True, "zone": "upper-left",
                        "w": 360, "h": 90, "clear_of_faces": True}
        self.assertFailsWith(mutate, "caption+silence ratio",
                             "dialogue panels")

    def test_clock_caption_only_on_time_change(self):
        def mutate(plan):
            panel = panels_of(plan)[0]
            panel["caption"] = {
                "text": "11:47 PM", "kind": "clock",
                "shape": "rectangle", "placement": "in-panel",
                "words": 2, "w": 300, "reading_order": 1}
            panel["bubble_space"] = {
                "reserved": True, "zone": "upper-left", "w": 300,
                "h": 90, "clear_of_faces": True}
        self.assertFailsWith(mutate, "clock captions only on")

    def test_caption_over_12_words_fails(self):
        def mutate(plan):
            panel = next(p for p in panels_of(plan)
                         if p["type"] == "H")
            panel["caption"]["text"] = " ".join(["word"] * 13)
            panel["caption"]["words"] = 13
        self.assertFailsWith(mutate, "caption max 12 words")


class LetteringLaw(_Plan):
    def test_gutter_speech_bubble_fails(self):
        def mutate(plan):
            bubble = panels_of(plan)[2]["bubbles"][0]
            bubble.update(register="speech", type="oval",
                          placement="gutter-below")
        self.assertFailsWith(mutate, "GUTTER BUBBLE FAIL")

    def test_legacy_bubble_shapes_fail_with_hint(self):
        for legacy in ("spiky", "cloud", "dotted", "pill"):
            def mutate(plan, legacy=legacy):
                panels_of(plan)[2]["bubbles"][0]["type"] = legacy
            self.assertFailsWith(mutate, "banned/legacy")

    def test_missing_bubble_space_fails(self):
        self.assertFailsWith(
            lambda plan: panels_of(plan)[2].pop("bubble_space"),
            "missing bubble_space")

    def test_missing_anti_tagged_field_fails(self):
        for field in ("story_beat", "composition", "continuity_link",
                      "camera_purpose"):
            def mutate(plan, field=field):
                panels_of(plan)[2].pop(field)
            self.assertFailsWith(mutate, "anti-tagged-AI-image")

    def test_tail_stop_and_reading_order_fail(self):
        def mutate(plan):
            bubble = panels_of(plan)[2]["bubbles"][0]
            bubble["tail_tip_gap_px"] = 2
            bubble["tail_length_px"] = 140
            bubble["reading_order"] = 7
        self.assertFailsWith(mutate, "tail_tip_gap_px",
                             "tail_length_px", "reading_order")

    def test_word_budget_flag_and_hard_ceiling(self):
        def flagged(plan):
            bubble = panels_of(plan)[2]["bubbles"][0]
            bubble["text"] = " ".join(["word"] * 25)
            bubble["words"] = 25
        self.assertFailsWith(flagged, "flagged at 25 words")
        def hard(plan):
            bubble = panels_of(plan)[2]["bubbles"][0]
            bubble["text"] = " ".join(["word"] * 36)
            bubble["words"] = 36
        self.assertFailsWith(hard, "hard ceiling 35")

    def test_dialogue_not_locked_before_layout_fails(self):
        self.assertFailsWith(
            lambda plan: plan["lettering"].update(
                dialogue_locked_before_layout=False),
            "dialogue_locked_before_layout")

    def test_font_licence_must_be_allowlisted_and_checked(self):
        def mutate(plan):
            plan["lettering"]["font"].update(
                licence="Totally Fine Trust Me",
                licence_checked=False)
        self.assertFailsWith(mutate, "lettering.font.licence",
                             "licence_checked")

    def test_size_floors_and_large_form_reconciliation(self):
        # nano-default preset bands supersede ledger/large-form.
        def too_small(plan):
            plan["lettering"]["sizes_px_at_800"]["dialogue"] = 18
        self.assertFailsWith(too_small, "outside 34-48")  # v1.5.1 band
        def preset_ok(plan):
            plan["lettering"]["sizes_px_at_800"].update(
                dialogue=36, whisper=36, caption=38, shout=54)
        self.assertEqual(self.fails(preset_ok), "")
        def old_ledger(plan):
            plan["lettering"]["sizes_px_at_800"].update(
                dialogue=28, whisper=22, caption=24, shout=42)
        self.assertFailsWith(old_ledger, "nano-default")

    def test_integrated_lettering_needs_sample_proof(self):
        def mutate(plan):
            plan["lettering"]["mode"] = "integrated-in-art"
            plan["production_stage"] = "batch"
        self.assertFailsWith(mutate, "integrated-in-art",
                             "sample_segment")


class RenderingAndFormGates(_Plan):
    def test_patch_policy_and_lock_change_enforced(self):
        def mutate(plan):
            plan["rendering_lock"].update(
                lock_change="patch-old-panels",
                patch_policy="overlay-restyle")
        self.assertFailsWith(mutate, "regenerate-not-patch",
                             "minor-fixes-only")

    def test_face_floors_fail(self):
        def mutate(plan):
            for panel in panels_of(plan):
                if panel["id"] == "P03":
                    panel["face_px_at_800"] = 60
                if panel["id"] == "P09":
                    panel["face_px_at_800"] = 150
        self.assertFailsWith(mutate, "speaking face",
                             "emotional-turn face")

    def test_group_wide_dialogue_needs_waiver(self):
        def mutate(plan):
            panel = next(p for p in panels_of(plan)
                         if p["id"] == "P10")
            panel["characters"] = ["A", "B", "C", "D", "E"]
            panel["subjects"] = 5
            panel["sheets_attached"] = ["%s@v1" % c
                                         for c in panel["characters"]]
            panel["bubbles"] = [{
                "speaker": "A", "type": "oval", "text": "We go now.",
                "words": 3, "lines": 1, "w": 400,
                "placement": "in-panel", "tail_target": "A",
                "tail_to": "mouth", "tail_stop_pct": 55,
                "padding_letter_widths": 1.0, "reading_order": 1}]
            panel["bubble_space"] = {
                "reserved": True, "zone": "upper-left", "w": 400,
                "h": 170, "clear_of_faces": True}
            panel["face_px_at_800"] = 130
        self.assertFailsWith(mutate, "group wide")


class StopGates(_Plan):
    def test_batch_without_sample_pass_fails(self):
        self.assertFailsWith(
            lambda plan: plan.update(production_stage="batch",
                                     batch_allowed=True),
            "sample_segment", "STOP")

    def test_scaling_without_episode_pass_fails(self):
        def mutate(plan):
            plan["production_stage"] = "scaling"
            plan["scaling_allowed"] = True
            plan["gates"]["sample_segment"].update(
                status="pass", file="webtoon/01.webp",
                generator="gen-a", auditor="aud-b",
                date="2026-12-31", phone_width_checked=True,
                exact_text_diff="zero")
        self.assertFailsWith(mutate, "episode_gate", "STOP")

    def test_sample_pass_artifact_fields_enforced(self):
        def mutate(plan):
            plan["production_stage"] = "batch"
            plan["gates"]["sample_segment"].update(
                status="pass", generator="gen-a", auditor="gen-a")
        self.assertFailsWith(
            mutate, "auditor and generator are the same",
            "artifact file", "phone_width_checked",
            "exact_text_diff")

    def test_publish_needs_sample_and_episode_artifacts(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        series = tmp / "s"
        shutil.copytree(MINI, series)
        meta_path = series / "metadata.json"
        meta = json.loads(meta_path.read_text())
        meta.update(publish_status="published",
                    audit_status="pass 2026-12-31",
                    structure_demo=False)
        meta_path.write_text(json.dumps(meta))
        fails = "\n".join(validate_series(series).failures)
        self.assertIn("sample_segment", fails)
        self.assertIn("episode_gate", fails)


class SfxCaptionBypass(_Plan):
    def test_narration_as_sfx_fails_named(self):
        # 19-word narration smuggled into sfx.text on 7 of 11
        # panels: caption budget cannot be bypassed through SFX.
        narration = " ".join(["narration"] * 19)
        def mutate(plan):
            targets = [x for x in panels_of(plan)
                       if x["type"] != "H"][:7]
            self.assertEqual(len(targets), 7)
            for panel in targets:
                panel["sfx"] = {"text": narration,
                                "placement": "in-panel"}
        fails = self.assertFailsWith(mutate, "sfx max 4 words",
                                     "words/panel")
        self.assertEqual(fails.count("sfx max 4 words"), 7)

    def test_sfx_word_cap_boundary(self):
        def five(plan):
            panels_of(plan)[5]["sfx"] = {
                "text": "one two three four five",
                "placement": "in-panel"}
        self.assertFailsWith(five, "sfx is 5 words", "sfx max 4")
        def four(plan):
            panels_of(plan)[5]["sfx"] = {
                "text": "distant bell tolls twice",
                "placement": "in-panel"}
        self.assertNotIn("sfx max 4", self.fails(four))


class AuditorAlias(_Plan):
    def _gate(self, plan, generator, auditor):
        plan["production_stage"] = "batch"
        plan["batch_allowed"] = True
        plan["gates"]["sample_segment"].update(
            status="pass", file="webtoon/01.webp",
            generator=generator, auditor=auditor,
            date="2026-12-31", phone_width_checked=True,
            exact_text_diff="zero")

    def test_alias_auditors_fail(self):
        for alias in ("gen-a (neutral auditor)", "Gen-A.", "gen_a",
                      "auditor-gen-a", "GEN A", "gen-a!"):
            def mutate(plan, alias=alias):
                self._gate(plan, "gen-a", alias)
            self.assertFailsWith(mutate, "same identity")

    def test_distinct_auditor_passes_gate(self):
        def mutate(plan):
            self._gate(plan, "gen-a", "aud-b")
        self.assertEqual(self.fails(mutate), "")

    def test_blind_audit_alias_fails(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        series = tmp / "s"
        shutil.copytree(MINI, series)
        audit = series / "webtoon" / "blind-audit.md"
        audit.write_text(audit.read_text()
                         .replace("Generator: demo generator.",
                                  "Generator: gen-a")
                         .replace("Auditor: demo reviewer, did not "
                                  "write the script. Blind read at "
                                  "390px.",
                                  "Auditor: gen-a (neutral auditor)"))
        fails = "\n".join(validate_series(series).failures)
        self.assertIn("blind audit auditor and generator are the "
                      "same identity", fails)


class GateArtifactExistence(_Plan):
    def test_plan_only_fabricated_gate_file_fails(self):
        def mutate(plan):
            plan["production_stage"] = "batch"
            plan["gates"]["sample_segment"].update(
                status="pass", file="webtoon/fabricated-nope.webp",
                generator="gen-a", auditor="aud-b",
                date="2026-12-31", phone_width_checked=True,
                exact_text_diff="zero")
        self.assertFailsWith(mutate, "gates.sample_segment.file",
                             "does not exist")

    def test_named_gate_file_must_exist_even_pending(self):
        def mutate(plan):
            plan["gates"]["episode_gate"]["file"] = \
                "webtoon/not-there.webp"
        self.assertFailsWith(mutate, "gates.episode_gate.file",
                             "does not exist")

    def _folder_with_plan(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        series = tmp / "s"
        shutil.copytree(MINI, series)
        plan = json.loads(GOOD_PLAN.read_text())
        (series / "segment-plan.json").write_text(json.dumps(plan))
        return series

    def test_folder_series_lock_file_must_exist(self):
        series = self._folder_with_plan()
        fails = "\n".join(validate_series(series).failures)
        self.assertIn("series_lock.file", fails)
        self.assertIn("does not exist in the episode folder", fails)
        (series / "world" / "series-lock.md").write_text(
            "# LOCK\n")
        fails = "\n".join(validate_series(series).failures)
        self.assertNotIn("series_lock.file", fails)

    def test_folder_and_publish_fabricated_gate_files_fail(self):
        series = self._folder_with_plan()
        (series / "world" / "series-lock.md").write_text("# LOCK\n")
        plan = json.loads((series / "segment-plan.json").read_text())
        plan["production_stage"] = "batch"
        plan["gates"]["sample_segment"].update(
            status="pass", file="webtoon/fabricated.webp",
            generator="gen-a", auditor="aud-b", date="2026-12-31",
            phone_width_checked=True, exact_text_diff="zero")
        (series / "segment-plan.json").write_text(json.dumps(plan))
        fails = "\n".join(validate_series(series).failures)
        self.assertIn("gates.sample_segment.file", fails)
        self.assertIn("does not exist", fails)
        # Publish validation: metadata gates, same rule.
        meta_path = series / "metadata.json"
        meta = json.loads(meta_path.read_text())
        gate = {"status": "pass", "file": "webtoon/fabricated.webp",
                "generator": "gen-a", "auditor": "aud-b",
                "date": "2026-12-31", "phone_width_checked": True,
                "exact_text_diff": "zero"}
        meta.update(publish_status="published",
                    audit_status="pass 2026-12-31",
                    structure_demo=False,
                    gates={"sample_segment": dict(gate),
                           "episode_gate": dict(gate)})
        meta_path.write_text(json.dumps(meta))
        fails = "\n".join(validate_series(series).failures)
        self.assertIn("publish gate gates.sample_segment.file",
                      fails)
        self.assertIn("does not exist", fails)


class LengthWaiverMetadata(unittest.TestCase):
    def _fails(self, **meta_updates):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        series = tmp / "s"
        shutil.copytree(MINI, series)
        meta_path = series / "metadata.json"
        meta = json.loads(meta_path.read_text())
        meta.update(panels=108, **meta_updates)
        meta_path.write_text(json.dumps(meta))
        return "\n".join(validate_series(series).failures)

    def test_over_ceiling_without_waiver_fails(self):
        self.assertIn("single-episode ceiling", self._fails())

    def test_adaptation_notes_length_waiver_honoured(self):
        fails = self._fails(adaptation_notes=[{
            "rule": "length",
            "reason": "one continuous night, splitting breaks "
                      "the single-location arc in half",
            "compensation": "extra silent reaction panels",
            "approved_by": "owner"}])
        self.assertNotIn("single-episode ceiling", fails)

    def test_length_waiver_object_honoured_malformed_fails(self):
        fails = self._fails(length_waiver={
            "reason": "one continuous night, splitting breaks "
                      "the single-location arc in half",
            "compensation": "extra silent reaction panels",
            "approved_by": "owner"})
        self.assertNotIn("single-episode ceiling", fails)
        fails = self._fails(length_waiver={"reason": "long"})
        self.assertIn("single-episode ceiling", fails)
        self.assertIn("not a structured waiver", fails)


class FreshProfile(_Plan):
    def test_fallback_font_licence_checked(self):
        def bad(plan):
            plan["lettering"]["font"]["fallback_licence"] = \
                "Totally Fine Trust Me"
        self.assertFailsWith(bad, "fallback_licence",
                             "not on the allowlist")
        def missing(plan):
            plan["lettering"]["font"].pop("fallback_licence")
        self.assertFailsWith(missing, "fallback_licence")

    def test_segment_plan_template_aligned_with_episode_plan(self):
        seg = json.loads((REPO / "templates"
                          / "segment-plan.json").read_text())
        ep = json.loads((REPO / "templates"
                         / "episode-plan.json").read_text())
        self.assertEqual(seg["total_panels"], ep["total_panels"])
        self.assertGreater(seg["total_panels"], 1)
        self.assertEqual(
            [(s["file"], s["panels"], len(s["panels_detail"]))
             for s in seg["segments"]],
            [(s["file"], s["panels"], s["panels"])
             for s in ep["segments"]])
        self.assertEqual(
            sum(len(s["panels_detail"]) for s in seg["segments"]),
            seg["total_panels"])

    def test_filled_segment_plan_template_passes(self):
        plan = json.loads((REPO / "templates"
                           / "segment-plan.json").read_text())
        plan.update(genre_profile="drama",
                    setting_profile="contemporary",
                    title="Template check episode",
                    hook={"panels": [1, 3],
                          "image": "rain falls up over market",
                          "open_question": "who asked for the mend"},
                    episode_job={
                        "question": "will she pay the spirit price openly?",
                        "change": "she chooses to pay openly",
                        "ending_type": "dilemma",
                        "recap_panels": 0,
                        "ending": "the episode ends on the dilemma "
                                  "beat, paid honestly in the "
                                  "final panels",
                        "causality": [
                            "Mina works alone in the rain because "
                            "nobody else will mend the street",
                            "The spirit offers a mend but names a "
                            "memory as the price",
                            "Mina pays openly because the street "
                            "matters more than pride"]},
                    world_profile={"rules": ["rain can fall up"],
                                   "cost": "one memory",
                                   "limits": "one street"},
                    source_ledger=[{"claim": "rain magic",
                                    "status": "invented-fiction"}])
        plan["cliffhanger"]["unresolved"] = "which memory she pays"
        # v1.3.0: story lock + place/character registries are part
        # of the canonical plan; fill them from the good dry plan.
        good = json.loads(GOOD_PLAN.read_text())
        for key in ("story", "places", "characters",
                    "planned_places", "place_library_complete"):
            plan[key] = copy.deepcopy(good[key])
        good_panels = {panel["id"]: panel
                       for seg in good["segments"]
                       for panel in seg["panels_detail"]}
        good_panels["P12"] = copy.deepcopy(good_panels["P11"])
        plan["cliffhanger"]["panels"] = [11, 12]
        plan["video_shots"] = []
        names = {"TODO Lead": "Mina", "TODO Second": "Spirit",
                 "Lead": "Mina", "Second": "Spirit"}
        plan["lettering"]["font"] = {
            "name": "Patrick Hand",
            "fallback": "Comic Neue, sans-serif",
            "licence": "SIL OFL 1.1",
            "fallback_licence": "SIL OFL 1.1",
            "licence_checked": True, "checked_date": "2026-12-31"}
        plan["lettering"]["caption_font"] = {
            "name": "Source Serif 4",
            "fallback": "Georgia, serif",
            "licence": "SIL OFL 1.1",
            "fallback_licence": "SIL OFL 1.1",
            "licence_checked": True, "checked_date": "2026-12-31"}
        for seg in plan["segments"]:
            seg.update(beat="beat text here", cause="cause text",
                       consequence="consequence text")
            for panel in seg["panels_detail"]:
                panel["characters"] = [names.get(c, c)
                                       for c in panel["characters"]]
                panel["sheets_attached"] = [
                    names.get(x.split("@")[0], x.split("@")[0])
                    + "@v1" for x in panel["sheets_attached"]]
                for key in ("situation", "background_elements",
                            "place_state",
                            "place_reference_attached",
                            "character_references_attached",
                            "reference_selection", "panel_spec",
                            "visual_cause", "transition_in", "transition",
                            "angle", "subjects"):
                    if key in good_panels.get(panel["id"], {}):
                        panel[key] = copy.deepcopy(
                            good_panels[panel["id"]][key])
                panel["transition_in"] = panel.get(
                    "transition_in") if not str(panel.get(
                        "transition_in", "")).startswith("TODO") \
                    else "switching by scroll reveal"
                panel.update(
                    place_id=good_panels[panel["id"]]["place_id"],
                    story_beat="something changes in panel %s"
                    % panel["id"],
                    composition="framing, bubble zone clear of face",
                    continuity_link="cause before, consequence next",
                    camera_purpose="shot size shows the emotion")
                # v1.5.1 STALE-PANEL-SPEC: a copied spec must describe
                # THIS panel (its shot, size and beat)
                spec = panel.get("panel_spec")
                if isinstance(spec, dict):
                    spec["spatial_framing"] = "%s shot, panel %sx%s at " \
                        "800 width" % (panel.get("shot"), panel.get("w"),
                                       panel.get("h"))
                    spec["scene"] = "%s - something changes in panel " \
                        "%s" % (panel["place_id"], panel["id"])
                for bubble in panel["bubbles"]:
                    bubble["speaker"] = names.get(
                        bubble["speaker"], bubble["speaker"])
                    bubble["tail_target"] = bubble["speaker"]
                    # v1.5.1 DUPLICATE-PANEL-LINE: every panel's line is
                    # its own (a copied line needs repeat_of)
                    bubble.update(text="Exact line %s." % panel["id"],
                                  words=3)
                if panel.get("caption"):
                    panel["caption"].update(
                        text="Fix my umbrella.", words=3)
                    if "speaker" in panel["caption"]:
                        panel["caption"]["speaker"] = names.get(
                            panel["caption"]["speaker"],
                            panel["caption"]["speaker"])
                if panel.get("power"):
                    panel["power"] = {
                        "user": "Spirit", "form": "rain canopy",
                        "cost": "one memory",
                        "state_change": "rain stops"}
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        path = tmp / "plan.json"
        path.write_text(json.dumps(plan))
        result = validate_series(path)
        self.assertEqual(result.failures, [], result.report())

    def test_route_font_source_and_lock_notes_documented(self):
        design = (REPO / "references"
                  / "design-structure-lettering-writing.md").read_text()
        generation = (REPO / "references"
                      / "generation-qc.md").read_text()
        for text in (design, generation):
            for word in ("SVG/HTML overlay", "Krita", "Inkscape",
                         "Google Fonts", "OFL"):
                self.assertIn(word, text)
        self.assertIn("at most 4 words", design)
        lock = (REPO / "templates" / "series-lock.md").read_text()
        for word in ("single-weight", "second face", "synthetic"):
            self.assertIn(word.lower(), lock.lower())
        metadata_ref = (REPO / "references"
                        / "metadata-video-free-tools.md").read_text()
        self.assertIn("segment-plan.json", metadata_ref)
        self.assertIn("world/series-lock.md", metadata_ref)

    def test_version_130_and_base_reconcile_note(self):
        self.assertEqual((REPO / "VERSION").read_text().strip(),
                         "1.6.0")  # bumped in v1.6.0
        changelog = (REPO / "CHANGELOG.md").read_text()
        self.assertIn("## [1.3.0]", changelog)
        self.assertNotIn("Version-collision flag", changelog)
        self.assertIn("reconciled/rebased onto that merged main",
                      changelog)
        self.assertIn("version: 1.6.0",
                      (REPO / "SKILL.md").read_text())


class BannedPlacementPhrases(_Plan):
    def test_banned_phrases_in_prose_fail_named(self):
        for phrase in ("rounded pill bubble above the panel",
                       "bubble floating in white above the art",
                       "rectangle caption box above the panel",
                       "rounded rect speech box in the corner"):
            def mutate(plan, phrase=phrase):
                panels_of(plan)[2]["composition"] = phrase
            self.assertFailsWith(mutate, "contradicts the nano-default")
        def straddle_ok(plan):
            panels_of(plan)[2]["composition"] = \
                "speech oval straddling the panel top edge"
        self.assertNotIn("contradicts the nano-default",
                         self.fails(straddle_ok))
        def beat(plan):
            panels_of(plan)[2]["story_beat"] = \
                "she speaks from a pill in the gutter"
        self.assertFailsWith(beat, "story_beat says 'pill'")

    def test_negated_ban_mention_passes(self):
        def mutate(plan):
            panels_of(plan)[2]["composition"] = \
                "no pill, oval bubble inside the panel, clear face"
        self.assertNotIn("contradicts the nano-default",
                         self.fails(mutate))


class LargeFormBands(_Plan):
    """nano-default size bands (ledger/large-form superseded)."""

    def test_preset_band_set_enforced(self):
        for role, value in (("dialogue", 30), ("whisper", 28),
                            ("caption", 32), ("shout", 44),
                            ("shout", 64), ("sfx_small", 30),
                            ("sfx_peak", 90)):
            def mutate(plan, role=role, value=value):
                plan["lettering"]["sizes_px_at_800"][role] = value
            self.assertFailsWith(mutate, "nano-default")

    def test_old_ledger_sizes_fail(self):
        def mutate(plan):
            plan["lettering"]["sizes_px_at_800"].update(
                dialogue=28, whisper=22, caption=24, shout=42)
        fails = self.fails(mutate)
        for word in ("dialogue size 28 outside 34-48",
                     "whisper size 22 outside 34-46",
                     "caption size 24 outside 36-42",
                     "shout size 42 outside 46-60"):
            self.assertIn(word, fails)


class GoodPlansStillPass(unittest.TestCase):
    def test_all_dry_test_good_plans_pass(self):
        folder = REPO / "examples" / "dry-test-fresh-profile"
        for path in sorted(folder.glob("segment-plan-*.json")):
            if "stiff" in path.name:
                continue
            result = validate_series(path)
            self.assertEqual(result.failures, [],
                             "%s\n%s" % (path.name, result.report()))

    def test_stiff_bad_still_fails_for_stiffness(self):
        path = (REPO / "examples" / "dry-test-fresh-profile"
                / "segment-plan-stiff-bad.json")
        fails = "\n".join(validate_series(path).failures)
        # v1.5.0: "bubble" dropped - the bubble-shape quota was removed
        # on purpose (finding F-D7); stiffness still fails by name.
        for word in ("uniform", "same shot"):
            self.assertIn(word, fails)

    def test_series_lock_template_and_scaffold(self):
        self.assertTrue((REPO / "templates"
                         / "series-lock.md").is_file())
        from scaffold_series import scaffold
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "ep"
            scaffold(target, title="My Series")
            self.assertTrue((target / "world"
                             / "series-lock.md").is_file())
            self.assertTrue((target
                             / "asset-manifest.json").is_file())
            result = validate_series(target)
            self.assertFalse(result.passed)
            self.assertEqual(result.passes, [], result.report())


if __name__ == "__main__":
    unittest.main()
