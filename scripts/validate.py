#!/usr/bin/env python3
"""Validate a webtoon episode folder, or a whole library, before
review or publishing.

Usage:
    python3 scripts/validate.py path/to/episode-folder
    python3 scripts/validate.py path/to/library-folder

Exit code 0 means every check passed. Each failure is printed in plain
words so a person or an agent can fix exactly that thing. Bad input
(wrong types, placeholder TODOs, broken JSON) fails in plain words,
never with a traceback.

An episode folder looks like this (scripts/scaffold_series.py makes it):

    episode-01/
      metadata.json            title, slug, panels, cast, status, paths
      episode-plan.json        total_panels + segments (file, panels, beat)
      characters/registry.json one row per character: the single source
      characters/sheets/*.md   one sheet per registered character
      backgrounds/*.md         one plate record per place
      script/dialogue-script.md   speakers written as **Name:** line
      script/continuity-ledger.md sections + checklist, all ticked
      script/reader-criteria.md   questions a first reader must answer
      webtoon/cover.svg, 01.svg, 02.svg, ...   segment files in order
      webtoon/blind-audit.md   blind retell with a PASS/FAIL verdict
      reader/index.html        cover first, then segments in reading order

A library folder holds webtoons, each holding episode folders:

    library/
      library.json   title, slug, webtoons -> episodes (number, title, path)
      index.html     library page linking every episode reader, in order
      my-webtoon/episode-01/   an episode folder as above
      my-webtoon/episode-02/

Checks: required files; metadata fields, types, placeholder TODOs, and
that every metadata path (cover, script, director, video plan) resolves;
audit/publish status values; episode division math (segment panels sum
to the total, 1-5 panels per segment, beats filled, files exist);
registry completeness (every cast member and every speaker is
registered, every registered sheet exists, no unregistered sheet);
continuity ledger sections present, no TODOs, checklist all ticked;
reader-criteria and background plates present with no TODOs; blind
audit present with a verdict matching audit_status; reader links
resolve and run cover first, then segments in episode-plan order.
For a library: webtoon/episode order, library page links resolve to
each episode reader (with its cover) in that exact order, and every
episode folder passes the episode checks above.
"""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

METADATA_FIELDS = ["title", "slug", "episode_number", "panels", "segments",
                   "synopsis", "cover", "cast", "script", "director",
                   "video_plan", "credits", "audit_status",
                   "publish_status"]
METADATA_PATH_FIELDS = ["cover", "script", "director", "video_plan"]
REGISTRY_FIELDS = ["name", "role", "sheet", "identity_block", "palette",
                   "voice", "status", "version"]
CONTINUITY_SECTIONS = ["Cast locks", "Geography locks", "Prop locks",
                       "Time and light", "Wardrobe", "Hard bans",
                       "State changes"]
MAX_PANELS_PER_SEGMENT = 5
SPEAKER_RE = re.compile(r"\*\*([^*:\n]+):\*\*")
# Uppercase markers only, so the word "example" in normal prose is fine.
PLACEHOLDER_RE = re.compile(r"(?-i:\b(TODO|EXAMPLE)\b)|(?i:\b(TBD|PLACEHOLDER|XXX)\b|todo-|lorem ipsum|your text here|\[fill)")
AUDIT_STATUS_RE = re.compile(r"^(not audited|pass|fail)\b", re.IGNORECASE)
PUBLISH_STATUS_RE = re.compile(r"^(unpublished|published|scheduled)\b",
                               re.IGNORECASE)
DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
SKILL_VERSION = "1.1.1"
# Episodes pinned to these skill versions validate; anything else needs
# the migration note in references/versioning-release.md first.
SUPPORTED_SKILL_VERSIONS = {"1.1.0", "1.1.1"}
# Episode length classes (SKILL.md locks): name -> (floor, ceiling).
LENGTH_CLASSES = {"indie": (20, 40), "standard": (40, 60),
                  "full-story": (48, 64), "long-drama": (60, 76)}
MAX_EPISODE_PANELS = 76
WAIVER_RULES = {"ending", "silent", "dialogue", "length"}
# Publish licence allowlist (references/resource-library.md +
# publish-gates.md): unknown or invented licence names fail closed.
# Blocked tags win first, so CC BY-NC never rides the CC BY allowance.
# Patterns are full-string (fullmatch): a licence merely containing
# an allowlisted token ("Fake CC0 Trust Me", "not CC0",
# "CC0 revoked", "CC0-ish") fails. Only the exact spellings named
# in the resource library pass, with a version suffix only where
# the library names one (CC BY 4.0, SIL OFL 1.1, ...). Bare "MIT"
# and "Apache-2.0" fail closed; write "MIT License" /
# "Apache License 2.0".
LICENCE_BLOCKED_RE = re.compile(r"\b(NC|ND|GPL)\b|GPL-")
LICENCE_ALLOWED_RES = [re.compile(pat, re.IGNORECASE) for pat in (
    r"CC0(?: 1\.0)?", r"CC BY(?:-SA)?(?: \d\.\d)?",
    r"(?:SIL )?OFL(?: 1\.1)?",
    r"Apache(?: License)? 2\.0", r"MIT License",
    r"public domain", r"Pexels(?: License)?",
    r"Clip Studio Assets(?: terms)?",
    r"Blambot indie(?: licen[cs]e)?",
    r"Wapopo(?: export terms)?",
    r"NASA media(?: use guidelines)?",
    r"original(?: own work)?")]


class Result:
    def __init__(self, mode='episode'):
        self.passes = []
        self.failures = []
        self.mode = mode

    def ok(self, message):
        self.passes.append(message)

    def fail(self, message):
        self.failures.append(message)

    @property
    def passed(self):
        return not self.failures

    def report(self):
        lines = ["PASS: " + m for m in self.passes]
        lines += ["FAIL: " + m for m in self.failures]
        label = {"plan": "PLAN PASS (art not checked)",
                 "demo": "DEMO PASS (structure only, not publishable)"}.get(
                     self.mode, "PASS") if self.passed else "FAIL"
        lines.append("RESULT: %s (%d passed, %d failed)"
                     % (label,
                        len(self.passes), len(self.failures)))
        return "\n".join(lines)


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _is_placeholder(value):
    if isinstance(value, str):
        return bool(PLACEHOLDER_RE.search(value))
    if isinstance(value, list):
        return any(_is_placeholder(v) for v in value)
    return False


def _load_json(path, result, label):
    if not path.is_file():
        result.fail("%s is missing (%s)" % (label, path.name))
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        result.fail("%s is not valid JSON: %s" % (label, exc))
        return None
    except (OSError, UnicodeDecodeError) as exc:
        result.fail("%s could not be read: %s" % (label, exc))
        return None
    if not isinstance(data, dict):
        result.fail("%s must be a JSON object, not %s"
                    % (label, type(data).__name__))
        return None
    return data


def _read_text(path, result, label):
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        result.fail("%s could not be read: %s" % (label, exc))
        return None


# --- Form grammar A-H / anti-stiff plan checks (governing preset) ---
PANEL_GEOMETRY = {  # type: (w_min, w_max, h_min, h_max)
    "A": (400, 560, 90, 180), "B": (560, 700, 350, 700),
    "C": (800, 800, 600, 950), "D": (380, 560, 300, 600),
    "E": (560, 800, 500, 850), "F": (800, 800, 1150, 1500),
    "G": (560, 800, 500, 950), "H": (0, 0, 0, 0)}
GAP_BANDS = {"quick": (120, 200), "normal": (300, 550),
             "pause": (550, 700), "scene": (600, 1000)}
BUBBLE_TYPES = {"oval", "spiky", "jagged", "black-fuzzy", "dotted"}
WHITE_BUBBLES = {"spiky", "jagged", "black-fuzzy"}

# Adaptive genre profiles (references/adaptive-genre-profiles.md).
# Ranges are house settings from reader/creator research, not platform
# law: a plan is checked against its own profile, deviations need an
# adaptation_notes entry instead of silent drift.
GENRE_PROFILES = {
    "romance": {"endings": {"interrupted", "emotional", "dilemma", "revelation"},
                "min_silent_ratio": 0.25, "max_words_per_panel": 8},
    "action": {"endings": {"danger", "revelation", "twist", "dilemma"},
               "min_silent_ratio": 0.20, "max_words_per_panel": 6},
    "comedy": {"endings": {"soft", "emotional", "twist"},
               "min_silent_ratio": 0.15, "max_words_per_panel": 8},
    "horror": {"endings": {"danger", "revelation", "twist"},
               "min_silent_ratio": 0.40, "max_words_per_panel": 5},
    "drama": {"endings": {"revelation", "dilemma", "emotional", "twist"},
              "min_silent_ratio": 0.15, "max_words_per_panel": 10},
    "slice": {"endings": {"soft", "emotional"},
              "min_silent_ratio": 0.25, "max_words_per_panel": 8},
    "fantasy": {"endings": {"danger", "revelation", "dilemma", "twist"},
                "min_silent_ratio": 0.20, "max_words_per_panel": 8},
    "sci-fi": {"endings": {"danger", "revelation", "dilemma", "twist"},
               "min_silent_ratio": 0.20, "max_words_per_panel": 8},
    "anime": {"endings": {"danger", "revelation", "emotional", "twist", "dilemma"},
              "min_silent_ratio": 0.20, "max_words_per_panel": 7},
    "animation": {"endings": {"danger", "revelation", "emotional", "twist", "soft"},
                  "min_silent_ratio": 0.25, "max_words_per_panel": 6},
    "thriller": {"endings": {"danger", "revelation", "twist"},
                 "min_silent_ratio": 0.25, "max_words_per_panel": 6},
    "mystery": {"endings": {"revelation", "twist", "dilemma"},
                "min_silent_ratio": 0.20, "max_words_per_panel": 9},
}
SETTING_PROFILES = {"fantasy", "sci-fi", "contemporary", "historical",
                    "mythic", "dystopian", "slice-world"}
STYLE_LOCKS = {"anime", "manhwa", "flat", "painterly", "cel", "chibi",
               "cinematic", "minimal"}
MEDIUMS = {"scroll", "animation", "video"}
FORM_PRESETS = {
    "a-h-scroll": None,
    "sqquishy-a-h": None,
    "borderless-cinematic": {"A": (400, 800, 90, 260), "B": (560, 800, 350, 800),
        "C": (800, 800, 600, 1100), "D": (380, 700, 300, 700),
        "E": (560, 800, 500, 950), "F": (800, 800, 1150, 1700),
        "G": (560, 800, 500, 1100), "H": (0, 0, 0, 0)},
}
ENDING_TYPES = {"danger", "revelation", "dilemma", "interrupted",
                "twist", "emotional", "soft"}


def _check_profile(plan, panels, result, label):
    """Genre-profile + episode-job checks. Only when plan declares them;
    template and SKILL.md require them for new plans."""
    before = len(result.failures)
    profile_name = plan.get("genre_profile")
    job = plan.get("episode_job")
    if job is not None and not isinstance(job, dict):
        result.fail("%s episode_job must be an object with question, "
                    "change, ending_type, recap_panels, not %r"
                    % (label, job))
        job = {}
    job = job or {}
    if profile_name is None and not job:
        result.fail("%s needs genre_profile + episode_job (STOP gate)" % label)
        return
    # Structured waivers only: exact rule name, real reason,
    # compensation, and a named approver. A keyword-stuffed note
    # ("ending silent dialogue") waives nothing.
    waived = set()
    notes_raw = plan.get("adaptation_notes")
    if notes_raw is not None and not isinstance(notes_raw, list):
        result.fail("%s adaptation_notes must be a list of structured "
                    "waivers {rule, reason, compensation, approved_by}"
                    % label)
        notes_raw = []
    for note in notes_raw or []:
        if not isinstance(note, dict) \
                or note.get("rule") not in WAIVER_RULES \
                or len(str(note.get("reason") or "")) <= 25 \
                or not note.get("compensation") \
                or not note.get("approved_by"):
            result.fail("%s adaptation_notes entry %r is not a structured "
                        "waiver: rule must be exactly one of %s, with a "
                        "reason over 25 characters, a compensation, and "
                        "approved_by naming who approved it"
                        % (label, note, sorted(WAIVER_RULES)))
        else:
            waived.add(note["rule"])
    notes = waived
    if profile_name not in GENRE_PROFILES:
        result.fail("%s genre_profile %r is not one of %s"
                    % (label, profile_name, sorted(GENRE_PROFILES)))
        return
    prof = GENRE_PROFILES[profile_name]
    if not job.get("question") or not job.get("change") or "TODO" in str(job.get("question")):
        result.fail("%s episode_job needs question + change; an episode "
                    "where nothing changes is filler" % label)
    ending = job.get("ending_type")
    if ending not in ENDING_TYPES:
        result.fail("%s episode_job.ending_type %r not in %s"
                    % (label, ending, sorted(ENDING_TYPES)))
    elif ending not in prof["endings"] and "ending" not in notes:
        result.fail("%s %s profile ending %r is off-profile %s; adapt "
                    "with an adaptation_notes entry or change ending"
                    % (label, profile_name, ending, sorted(prof["endings"])))
    recap = job.get("recap_panels", 0)
    if not _is_int(recap) or recap < 0:
        result.fail("%s episode_job.recap_panels must be a whole number "
                    "of 0 or more, not %r" % (label, recap))
        recap = 0
    if panels and recap > max(1, int(0.15 * len(panels))):
        result.fail("%s recap_panels %d over 15%% of %d panels; visual "
                    "reminder only, never replayed panels"
                    % (label, recap, len(panels)))
    if panels:
        silent = sum(1 for x in panels if not x.get("bubbles"))
        if silent / len(panels) < prof["min_silent_ratio"] \
                and "silent" not in notes:
            result.fail("%s %s profile silent ratio %d/%d under %.0f%%; "
                        "reaction/empty panels let lines land"
                        % (label, profile_name, silent, len(panels),
                           prof["min_silent_ratio"] * 100))
        words = sum(len(str(b.get("text") or "").split())
                    for x in panels
                    for b in (x.get("bubbles") or [])
                    if isinstance(b, dict))
        if words / len(panels) > prof["max_words_per_panel"] \
                and "dialogue" not in notes:
            result.fail("%s %s profile dialogue %.1f words/panel over "
                        "%d; cut lines repeating the image"
                        % (label, profile_name, words / len(panels),
                           prof["max_words_per_panel"]))
    for field, allowed in (("setting_profile", SETTING_PROFILES),
                           ("style_lock", STYLE_LOCKS), ("medium", MEDIUMS)):
        v = plan.get(field)
        if v is not None and v not in allowed:
            result.fail("%s %s %r not in %s" % (label, field, v, sorted(allowed)))
    secondary = plan.get("secondary_profiles") or []
    if not isinstance(secondary, list):
        result.fail("%s secondary_profiles must be a list" % label)
        secondary = []
    for sp in secondary:
        if sp not in GENRE_PROFILES:
            result.fail("%s secondary profile %r unknown" % (label, sp))
    if profile_name in ("fantasy", "sci-fi", "anime", "animation") or plan.get("setting_profile") in ("fantasy", "sci-fi"):
        wp = plan.get("world_profile")
        if not isinstance(wp, dict) or not (wp.get("rules") and wp.get("cost") and wp.get("limits")):
            result.fail("%s %s needs world_profile {rules, cost, limits}; magic/tech without limits breaks stakes" % (label, profile_name))
    ledger = plan.get("source_ledger") or []
    if not isinstance(ledger, list):
        result.fail("%s source_ledger must be a list" % label)
        ledger = []
    for entry in ledger:
        if not isinstance(entry, dict) or not entry.get("claim"):
            result.fail("%s source_ledger entry needs a claim" % label); continue
        st = entry.get("status")
        if st not in ("verified", "inferred", "invented-fiction", "unknown"):
            result.fail("%s source_ledger %r status must be verified/inferred/invented-fiction/unknown" % (label, entry.get("claim")))
        elif st == "verified" and not str(entry.get("source_url") or "").startswith("http"):
            result.fail("%s verified claim %r needs source_url; unverified facts are how hallucination enters" % (label, entry.get("claim")))
        elif st == "unknown" and plan.get("publish_ready"):
            result.fail("%s unknown claim %r blocks publish_ready" % (label, entry.get("claim")))
    if profile_name == "animation":
        shots = plan.get("animation_shots") or []
        if not shots or any(not (isinstance(x, dict) and x.get("duration_s") and x.get("action") and x.get("camera")) for x in shots):
            result.fail("%s animation needs animation_shots with duration_s, action, camera; panels alone do not validate motion" % label)
    # Length class is ceiling-only, not prose: the ceiling binds, the
    # floor does not (a shorter episode is fine). Declared class binds the
    # episode; over the long-drama ceiling always needs a split or a
    # structured approved length waiver.
    declared = plan.get("total_panels")
    count = max(len(panels), declared if _is_int(declared) else 0)
    length_class = plan.get("length_class")
    if length_class is not None and length_class not in LENGTH_CLASSES:
        result.fail("%s length_class %r is not one of %s"
                    % (label, length_class, sorted(LENGTH_CLASSES)))
    elif length_class and count > LENGTH_CLASSES[length_class][1] \
            and "length" not in waived:
        result.fail("%s length_class %s ceiling is %d panels but the "
                    "episode has %d; split it or record an approved "
                    "length waiver" % (label, length_class,
                                       LENGTH_CLASSES[length_class][1],
                                       count))
    if count > MAX_EPISODE_PANELS and "length" not in waived:
        result.fail("%s episode has %d panels, over the %d-panel "
                    "single-episode ceiling; divide it into episodes "
                    "(scripts/divide_episodes.py) or record an approved "
                    "length waiver" % (label, count, MAX_EPISODE_PANELS))
    if len(result.failures) == before:
        result.ok("%s genre profile %s + episode job" % (label, profile_name))


def _check_form_plan(plan, result, label="segment plan"):
    """Anti-stiff checks on panels_detail. Returns True if plan had detail."""
    segments = plan.get("segments") or []
    if not isinstance(segments, list):
        result.fail("%s segments must be a list" % label)
        return True
    panels = []
    for seg in segments:
        if not isinstance(seg, dict):
            result.fail("%s segment %r must be an object" % (label, seg))
            continue
        detail = seg.get("panels_detail") or []
        if not isinstance(detail, list) or \
                not all(isinstance(x, dict) for x in detail):
            result.fail("%s segment %s panels_detail must be a list of "
                        "panel objects" % (label, seg.get("file")))
            continue
        if detail and _is_int(seg.get("panels")) \
                and seg["panels"] != len(detail):
            result.fail("%s segment %s declares %d panels but "
                        "panels_detail has %d; counts are derived, "
                        "not declared" % (label, seg.get("file"),
                                           seg["panels"], len(detail)))
        panels += detail
    if not panels:
        return False
    before = len(result.failures)
    ids = [x.get("id") for x in panels]
    if len(ids) != len(set(ids)) or None in ids:
        result.fail("%s panel ids must be present and unique (got %s)"
                    % (label, ids))
    preset = plan.get("form_preset") or "a-h-scroll"
    geometry = PANEL_GEOMETRY
    if isinstance(preset, dict):
        geo = preset.get("geometry") or {}
        if not preset.get("name") or set(geo) != set("ABCDEFGH"):
            result.fail("%s custom form_preset needs name + geometry for A-H" % label)
        else:
            try:
                geometry = {k: tuple(int(n) for n in v)
                            for k, v in geo.items()}
                assert all(len(v) == 4 for v in geometry.values())
            except (TypeError, ValueError, AssertionError):
                result.fail("%s custom form_preset geometry values must "
                            "be [w_min, w_max, h_min, h_max] numbers"
                            % label)
    elif preset not in FORM_PRESETS:
        result.fail("%s form_preset %r not one of %s (or a custom preset object with its own geometry)" % (label, preset, sorted(FORM_PRESETS)))
    elif FORM_PRESETS[preset]:
        geometry = FORM_PRESETS[preset]
    if _is_placeholder(str(plan)):
        result.fail("%s plan still holds placeholder text" % label)
    hook = plan.get("hook")
    if not isinstance(hook, dict):
        result.fail("%s hook must be an object with image + "
                    "open_question" % label)
        hook = {}
    if not hook.get("image") or not hook.get("open_question"):
        result.fail("%s hook needs image + open_question in panels 1-3" % label)
    if plan.get("ending") == "cliffhanger":
        cliff = plan.get("cliffhanger")
        if not isinstance(cliff, dict):
            cliff = {}
        if not cliff.get("unresolved") or cliff.get("resolution") is not False:
            result.fail("%s cliffhanger needs unresolved choice/threat "
                        "with resolution false" % label)
    types = [x.get("type") for x in panels]
    if len(set(types)) < 5:
        result.fail("%s uses only %d panel types %s; use at least 5 of "
                    "A-H (uniform grid is stiff)" % (label, len(set(types)), sorted(set(str(t) for t in types))))
    if types.count("D") < 2:
        result.fail("%s needs at least 2 detail inserts (type D)" % label)
    if not ({"F", "G"} & set(types)):
        result.fail("%s needs a tall peak (F) or fade/memory (G) panel" % label)
    bubble_types = set(); seg_pause=[]
    for seg in segments:
        detail = seg.get("panels_detail") or [] if isinstance(seg, dict) else []
        height = sum((x.get("h") if _is_int(x.get("h")) else 0)
                     + (x.get("gap_after_px")
                        if _is_int(x.get("gap_after_px")) else 0)
                     for x in detail if isinstance(x, dict))
        canvas = plan.get("canvas")
        seg_h = canvas.get("segment_h", 3200) \
            if isinstance(canvas, dict) else 3200
        if _is_int(seg_h) and height > seg_h:
            result.fail("%s segment %s panels+gaps %dpx exceed segment "
                        "height %d; split, never shrink gaps"
                        % (label, seg.get("file"), height, seg_h))
        seg_pause.append(any(_is_int(x.get("gap_after_px"))
                             and x["gap_after_px"] >= 550
                             for x in detail if isinstance(x, dict)))
    if seg_pause and sum(seg_pause) < (len(seg_pause)+1)//2:
        result.fail("%s pause/scene gap in only %d/%d segments; white is story time" % (label,sum(seg_pause),len(seg_pause)))
    if plan.get("total_panels") not in (None,len(panels)):
        result.fail("%s total_panels %r != %d detail panels" % (label,plan.get("total_panels"),len(panels)))
    hp = hook.get("panels") or []
    if not isinstance(hp, list) or not all(_is_int(n) for n in hp):
        result.fail("%s hook panels must be a list of panel numbers"
                    % label)
        hp = []
    if hp and (min(hp)<1 or max(hp)>3):
        result.fail("%s hook panels %r must be within 1-3" % (label,hp))
    for x in panels:
        pid, t = x.get("id", "?"), x.get("type")
        if t not in geometry:
            result.fail("%s panel %s type %r is not A-H" % (label, pid, t))
            continue
        wmin, wmax, hmin, hmax = geometry[t]
        if not (_is_int(x.get("w")) and wmin <= x["w"] <= wmax
                and _is_int(x.get("h")) and hmin <= x["h"] <= hmax):
            result.fail("%s panel %s type %s geometry %sx%s outside "
                        "%d-%dx%d-%d" % (label, pid, t, x.get("w"),
                        x.get("h"), wmin, wmax, hmin, hmax))
        gap, intent = x.get("gap_after_px"), x.get("gap_intent", "normal")
        if intent not in GAP_BANDS or not _is_int(gap) \
                or not GAP_BANDS.get(intent, (0, 0))[0] <= (gap or 0) <= GAP_BANDS.get(intent, (0, 0))[1]:
            # last panel may end short; all others must sit in a band
            if x is not panels[-1]:
                result.fail("%s panel %s gap %r (%s) outside its band %s"
                            % (label, pid, gap, intent, GAP_BANDS.get(intent)))
        chars = x.get("characters") or []
        if not isinstance(chars, list) or \
                not all(isinstance(c, str) for c in chars):
            result.fail("%s panel %s characters must be a list of "
                        "names" % (label, pid))
            chars = []
        sheets = x.get("sheets_attached") or []
        if not isinstance(sheets, list):
            result.fail("%s panel %s sheets_attached must be a list; "
                        "the exact sheet attaches to every panel"
                        % (label, pid))
            sheets = []
        for c in chars:
            if not any(str(sh).split("@")[0]==c for sh in sheets):
                result.fail("%s panel %s character %s has no sheet attached"
                            % (label, pid, c))
        bubbles = x.get("bubbles") or []
        if not isinstance(bubbles, list) or \
                not all(isinstance(b, dict) for b in bubbles):
            result.fail("%s panel %s bubbles must be a list of bubble "
                        "objects" % (label, pid))
            bubbles = [b for b in bubbles if isinstance(b, dict)] \
                if isinstance(bubbles, list) else []
        if len(bubbles) > 3:
            result.fail("%s panel %s has %d bubbles; max 3" % (label, pid, len(bubbles)))
        for b in bubbles:
            bubble_types.add(b.get("type"))
            if b.get("type") not in BUBBLE_TYPES:
                result.fail("%s panel %s bubble type %r unknown" % (label, pid, b.get("type")))
            if b.get("type") in WHITE_BUBBLES and b.get("placement") != "white":
                result.fail("%s panel %s %s bubble must sit alone in white"
                            % (label, pid, b.get("type")))
            actual_words = len(str(b.get("text") or "").split())
            if actual_words > 12 or (_is_int(b.get("lines"))
                                     and b["lines"] > 4):
                result.fail("%s panel %s bubble over 12 words / 4 lines; split with white" % (label, pid))
            if b.get("words") is not None and b.get("words") != actual_words:
                result.fail("%s panel %s bubble words %r != actual %d; word counts are derived, not declared" % (label, pid, b.get("words"), actual_words))
            if b.get("w") is not None and not (_is_int(b["w"])
                                               and 450 <= b["w"] <= 680):
                result.fail("%s panel %s bubble width %r outside 450-680" % (label, pid, b.get("w")))
            if not b.get("tail_target"):
                result.fail("%s panel %s bubble has no tail_target" % (label, pid))
            elif b["tail_target"] not in (b.get("speaker"), "none-overheard"):
                result.fail("%s panel %s tail_target %r is not its speaker" % (label, pid, b["tail_target"]))
            if b.get("speaker") and chars and b["speaker"] not in chars and b.get("tail_target") != "none-overheard":
                result.fail("%s panel %s speaker %s not in panel characters" % (label, pid, b["speaker"]))
        power = x.get("power")
        if power and not (isinstance(power, dict) and power.get("cost")
                          and power.get("state_change")):
            result.fail("%s panel %s power beat needs cost + state_change" % (label, pid))
    white_moment = any(b.get("placement") == "white" for x in panels
                       for b in (x.get("bubbles") or [])
                       if isinstance(b, dict))
    if "H" not in types and not white_moment:
        result.fail("%s needs an H overheard or white-bubble moment; sound before source builds curiosity" % label)
    for x in panels:
        if x.get("type") == "H" and not any(b.get("type") in ("jagged", "spiky") and b.get("placement") == "white" for b in (x.get("bubbles") or []) if isinstance(b, dict)):
            result.fail("%s H panel %s needs jagged/spiky bubbles in white before speakers appear" % (label, x.get("id")))
        if not x.get("shot"):
            result.fail("%s panel %s has no shot; framing must be declared" % (label, x.get("id")))
        ri = x.get("repeat_intent")
        if ri is not None and not (isinstance(ri, str) and len(ri) >= 10):
            result.fail("%s panel %s repeat_intent must be a reason string, not a blanket exemption" % (label, x.get("id")))
    if sum(1 for x in panels if x.get("repeat_intent")) > 2:
        result.fail("%s repeat_intent used over 2x; repetition is a beat, not a layout" % label)
    for i in range(len(panels) - 2):
        a, b, c = panels[i:i + 3]
        def near(u, v):
            return u and v and abs(u - v) <= 0.10 * max(u, v)
        if all(near(a.get(k), b.get(k)) and near(b.get(k), c.get(k)) for k in ("w", "h", "gap_after_px")) and not b.get("repeat_intent"):
            result.fail("%s panels %s-%s near-identical geometry 3x (stiff)" % (label, a.get("id"), c.get("id")))
    bubble_total = sum(len(x.get("bubbles") or [])
                       if isinstance(x.get("bubbles"), list) else 0
                       for x in panels)
    min_bt = 2 if plan.get("genre_profile") in ("slice","comedy","horror","animation") else 3
    if bubble_total >= 4 and len(bubble_types) < min_bt:
        result.fail("%s uses only bubble type(s) %s; shape is emotion, "
                    "use at least %d" % (label, sorted(str(t) for t in bubble_types), min_bt))
    for i in range(len(panels) - 2):
        a, b, c = panels[i:i + 3]
        if a.get("type") == b.get("type") == c.get("type") and not b.get("repeat_intent"):
            result.fail("%s panels %s-%s same type %s 3x in a row (stiff)"
                        % (label, a.get("id"), c.get("id"), a.get("type")))
        if a.get("shot") == b.get("shot") == c.get("shot") and a.get("shot") not in (None, "none") and not b.get("repeat_intent"):
            result.fail("%s panels %s-%s same shot %s 3x in a row (stiff framing)"
                        % (label, a.get("id"), c.get("id"), a.get("shot")))
        gaps = [x.get("gap_after_px") for x in (a, b, c)]
        if len(set(gaps)) == 1 and not b.get("repeat_intent"):
            result.fail("%s panels %s-%s equal gaps %s 3x in a row (uniform gutter)"
                        % (label, a.get("id"), c.get("id"), gaps[0]))
    _check_profile(plan, panels, result, label)
    if len(result.failures) == before:
        result.ok("%s form A-H anti-stiff (%d panels, %d types)"
                  % (label, len(panels), len(set(types))))
    return True


def _check_asset_manifest(series, meta, result):
    """Per-episode licence manifest gate. Third-party assets are never
    bundled with the skill; every used asset is logged with licence,
    date checked, and attribution. Licence must be on the allowlist
    (CC0/CC BY/CC BY-SA/OFL/named stock terms); invented or unknown
    licence names, NC/ND/GPL-only, and no-licence all fail closed."""
    rel = meta.get("asset_manifest")
    if not rel or not isinstance(rel, str):
        result.fail("publish gate: asset_manifest path is required "
                    "(per-episode licence log; see "
                    "templates/asset-manifest.json)")
        return
    if Path(rel).is_absolute() or \
            series.resolve() not in (series / rel).resolve().parents:
        result.fail("publish gate: asset_manifest %s must live inside "
                    "the episode folder" % rel)
        return
    data = _load_json(series / rel, result, "asset manifest")
    if data is None:
        return
    assets = data.get("assets")
    if not isinstance(assets, list):
        result.fail("asset manifest assets must be a list (empty only "
                    "when every asset is original, stated in "
                    "original_only)")
        return
    if not assets and not data.get("original_only"):
        result.fail("asset manifest is empty but original_only is not "
                    "stated; log every third-party asset or declare "
                    "the episode original-only")
    for asset in assets:
        if not isinstance(asset, dict):
            result.fail("asset manifest entry %r must be an object"
                        % (asset,))
            continue
        for field in ("name", "creator", "source_url", "licence",
                      "date_checked", "attribution"):
            if not asset.get(field):
                result.fail("asset manifest entry %r is missing %s"
                            % (asset.get("name"), field))
        licence = str(asset.get("licence") or "").strip()
        if LICENCE_BLOCKED_RE.search(licence.upper()) \
                or not any(pat.fullmatch(licence)
                           for pat in LICENCE_ALLOWED_RES):
            result.fail("asset %r licence %r is not on the publish "
                        "allowlist (CC0, CC BY, CC BY-SA, OFL, or a "
                        "named stock licence from the resource "
                        "library); unknown or invented licence names "
                        "fail closed, and NC/ND/GPL-only blocks "
                        "commercial publishing. Replace it with an "
                        "original or allowlisted asset"
                        % (asset.get("name"), asset.get("licence")))
        checked = str(asset.get("date_checked") or "")
        m = DATE_RE.search(checked)
        if m:
            import datetime
            try:
                datetime.date.fromisoformat(m.group(0))
            except ValueError:
                result.fail("asset %r date_checked %s is not a real "
                            "date" % (asset.get("name"), m.group(0)))
        if asset.get("standalone_redistribution"):
            result.fail("asset %r claims standalone redistribution; "
                        "third-party assets are used in-panel only, "
                        "never bundled or redistributed"
                        % asset.get("name"))


def _check_metadata(series, result):
    before = len(result.failures)
    meta = _load_json(series / "metadata.json", result, "metadata")
    if meta is None:
        return None
    missing = [f for f in METADATA_FIELDS
               if meta.get(f) in (None, "", [])]
    if missing:
        result.fail("metadata is missing field(s): " + ", ".join(missing))
    for field in ("episode_number", "panels", "segments"):
        value = meta.get(field)
        if value is not None and not (_is_int(value) and value >= 1):
            result.fail("metadata %s must be a whole number of 1 or more, "
                        "not %r" % (field, value))
    for field in ("title", "slug", "synopsis", "credits"):
        value = meta.get(field)
        if value is not None and not isinstance(value, str):
            result.fail("metadata %s must be text, not %r" % (field, value))
    cast = meta.get("cast")
    if cast is not None and not (
            isinstance(cast, list)
            and all(isinstance(c, str) and c for c in cast)):
        result.fail("metadata cast must be a list of character names")
    elif isinstance(cast, list) and len(cast) != len(set(cast)):
        result.fail("metadata cast has duplicate character names; "
                    "each character appears once")
    mentioned_dup = meta.get("mentioned_only")
    if isinstance(mentioned_dup, list) \
            and len(mentioned_dup) != len(set(mentioned_dup)):
        result.fail("metadata mentioned_only has duplicate character "
                    "names; each character appears once")
    mentioned = meta.get("mentioned_only", [])
    if not (isinstance(mentioned, list)
            and all(isinstance(c, str) and c for c in mentioned)):
        result.fail("metadata mentioned_only must be a list of "
                    "character names (minor characters still need a "
                    "locked sheet + pin before they appear)")
    skill_version = meta.get("skill_version")
    if skill_version is None:
        result.fail("metadata skill_version is required (pin the "
                    "skill version this episode was made with, e.g. "
                    "%r); legacy episodes add the pin after the "
                    "migration check in "
                    "references/versioning-release.md" % SKILL_VERSION)
    elif skill_version not in SUPPORTED_SKILL_VERSIONS:
        result.fail("metadata skill_version %r is not supported by "
                    "validator %s (supported: %s); follow the "
                    "migration note in references/versioning-release.md"
                    % (skill_version, SKILL_VERSION,
                       ", ".join(sorted(SUPPORTED_SKILL_VERSIONS))))
    if _is_int(meta.get("panels")) \
            and meta["panels"] > MAX_EPISODE_PANELS:
        result.fail("metadata panels %d is over the %d-panel "
                    "single-episode ceiling; divide the episode"
                    % (meta["panels"], MAX_EPISODE_PANELS))
    for field in METADATA_FIELDS:
        if _is_placeholder(meta.get(field)):
            result.fail("metadata %s still holds a TODO/EXAMPLE "
                        "placeholder: %r" % (field, meta.get(field)))
    for field in METADATA_PATH_FIELDS:
        value = meta.get(field)
        if value is None:
            continue
        if not isinstance(value, str):
            result.fail("metadata %s must be a file path, not %r"
                        % (field, value))
        elif series.resolve() not in (series / value).resolve().parents:
            result.fail("metadata %s path escapes episode folder: %s" % (field, value))
        elif not (series / value).is_file():
            result.fail("metadata %s file does not exist: %s"
                        % (field, value))
    audit = meta.get("audit_status")
    if isinstance(audit, str) and audit:
        match = AUDIT_STATUS_RE.match(audit)
        if not match or "/" in audit:
            result.fail("metadata audit_status must start with 'not "
                        "audited', 'pass', or 'fail' (one value, with a "
                        "date), not %r" % audit)
        elif match.group(1).lower() in ("pass", "fail") \
                and not DATE_RE.search(audit):
            result.fail("metadata audit_status %r needs the audit date "
                        "(YYYY-MM-DD)" % audit)
    publish = meta.get("publish_status")
    if isinstance(publish, str) and publish \
            and not PUBLISH_STATUS_RE.match(publish):
        result.fail("metadata publish_status must start with "
                    "'unpublished', 'published', or 'scheduled', not %r"
                    % publish)
    pub = str(publish or "").lower(); aud = str(audit or "").lower()
    if pub.startswith(("published", "scheduled")):
        if not aud.startswith("pass"):
            result.fail("publish gate: %r but audit_status is %r; published unaudited work is how defects ship" % (publish, audit))
        if meta.get("structure_demo"):
            result.fail("publish gate: structure demo cannot be published")
        proof = meta.get("render_proof")
        if not isinstance(proof, dict):
            proof = {}
        for view in ("phone", "tablet", "desktop"):
            rel = proof.get(view)
            if not rel or not (series / str(rel)).is_file():
                result.fail("publish gate: render_proof.%s screenshot missing; code inspection is not render proof" % view)
        owner_date = str(meta.get("owner_approved_date") or "")
        owner_match = DATE_RE.search(owner_date)
        if not meta.get("owner_approved_by") or not owner_match:
            result.fail("publish gate: owner_approved_by + "
                        "owner_approved_date (YYYY-MM-DD) are required; "
                        "nothing publishes without the owner's approval")
        else:
            import datetime
            try:
                approved = datetime.date.fromisoformat(
                    owner_match.group(0))
            except ValueError:
                result.fail("publish gate: owner_approved_date %s is "
                            "not a real date" % owner_match.group(0))
            else:
                # Approval cannot be dated in the future; a
                # scheduled episode still needs approval already
                # given, dated today or earlier.
                if approved > datetime.date.today():
                    result.fail("publish gate: owner_approved_date "
                                "%s is in the future; owner approval "
                                "must already be given (today or "
                                "earlier)" % owner_match.group(0))
        disclosure = str(meta.get("ai_disclosure") or "").strip()
        if len(disclosure) < 40 or len(disclosure.split()) < 8:
            result.fail("publish gate: ai_disclosure must say in plain "
                        "words what AI made and what a person made "
                        "(a full sentence, not a token)")
        _check_asset_manifest(series, meta, result)
    if aud.startswith(("pass", "fail")):
        m = DATE_RE.search(aud)
        if m:
            import datetime
            try: datetime.date.fromisoformat(m.group(0))
            except ValueError: result.fail("audit date %s is not a real date" % m.group(0))
    if len(result.failures) == before:
        result.ok("metadata fields complete, paths resolve, statuses valid")
    return meta


def _check_division(series, meta, result):
    before = len(result.failures)
    plan = _load_json(series / "episode-plan.json", result, "episode plan")
    if plan is None:
        return []
    segments = plan.get("segments")
    total = plan.get("total_panels")
    if not isinstance(segments, list) or not segments:
        result.fail("episode plan segments must be a non-empty list")
        return []
    if not (_is_int(total) and total >= 1):
        result.fail("episode plan total_panels must be a whole number of "
                    "1 or more, not %r" % (total,))
    files = []
    summed = 0
    math_ok = _is_int(total)
    for index, seg in enumerate(segments, 1):
        if not isinstance(seg, dict):
            result.fail("episode plan segment %d must be an object with "
                        "file, panels, and beat" % index)
            math_ok = False
            continue
        panels = seg.get("panels")
        if not _is_int(panels):
            result.fail("segment %s panels must be a whole number, not %r"
                        % (seg.get("file"), panels))
            math_ok = False
        else:
            summed += panels
            if not 1 <= panels <= MAX_PANELS_PER_SEGMENT:
                result.fail("segment %s has %s panels; keep 1-%d per "
                            "segment and split bigger ones"
                            % (seg.get("file"), panels,
                               MAX_PANELS_PER_SEGMENT))
        beat = seg.get("beat")
        if not isinstance(beat, str) or not beat:
            result.fail("segment %s has no beat" % seg.get("file"))
        elif _is_placeholder(beat):
            result.fail("segment %s beat still holds a TODO placeholder"
                        % seg.get("file"))
        rel = seg.get("file")
        if not isinstance(rel, str) or not rel:
            result.fail("episode plan segment %d has no file path" % index)
            continue
        files.append(rel)
        if not (series / rel).is_file():
            result.fail("segment file does not exist: " + rel)
    has_detail = _check_form_plan(plan, result, "episode plan")
    if not has_detail:
        seg_path = series / "segment-plan.json"
        if seg_path.is_file():
            seg_plan = _load_json(seg_path, result, "segment plan")
            has_detail = bool(seg_plan) and _check_form_plan(seg_plan, result, "segment plan")
        if not has_detail:
            if (meta or {}).get("structure_demo"):
                result.mode = "demo"
            else:
                result.fail("STOP gate: episode has no panels_detail segment plan (segment-plan.json); anti-stiff/genre checks cannot be skipped")
    if math_ok and total != summed:
        result.fail("division math: segment panels sum to %s but "
                    "total_panels is %s" % (summed, total))
    elif math_ok and meta and _is_int(meta.get("panels")) \
            and meta.get("panels") != total:
        result.fail("division math: metadata panels %s != episode plan "
                    "total_panels %s" % (meta.get("panels"), total))
    elif math_ok and meta and _is_int(meta.get("segments")) \
            and meta.get("segments") != len(segments):
        result.fail("division math: metadata segments %s != %d segments "
                    "in episode plan" % (meta.get("segments"), len(segments)))
    if len(files) != len(set(files)):
        result.fail("segment files are not unique")
    import hashlib
    hashes = {}
    for rel in files + ([meta["cover"]] if meta and meta.get("cover") else []):
        fp = series / rel
        if fp.is_file():
            data = fp.read_bytes()
            if len(data) < 50:
                result.fail("image %s is near-empty (%d bytes)" % (rel, len(data)))
            if fp.suffix.lower() == ".svg" and _is_placeholder(data.decode("utf-8", "ignore")):
                result.fail("image %s still holds placeholder text" % rel)
            h = hashlib.sha256(data).hexdigest()
            if h in hashes:
                result.fail("image %s duplicates %s (cover/segment reuse)" % (rel, hashes[h]))
            hashes[h] = rel
    if len(result.failures) == before:
        result.ok("episode division math (%s panels in %d segments)"
                  % (total, len(segments)))
    return files


# A detailed sheet follows templates/character-sheet.md: real section
# headings with real content under each. Keywords alone prove nothing.
SHEET_SECTIONS = {
    "brief": 12,
    "identity block": 15,
    "silhouette and differentiation": 15,
    "sheet contents": 15,
    "checks": 10,
    "reuse and version history": 10,
}
SHEET_CONTENT_WORDS = ["turnaround", "expression", "poses", "palette",
                       "drift"]


def _sheet_sections(text):
    """Map lower-cased '## heading' -> body text under it."""
    sections, current = {}, None
    for line in text.splitlines():
        match = re.match(r"^##\s+(.+?)\s*$", line)
        if match:
            current = match.group(1).strip().lower()
            sections[current] = []
        elif current:
            sections[current].append(line)
    return {k: "\n".join(v) for k, v in sections.items()}


def _section_words(body):
    """Words of real content: empty template labels do not count."""
    words = 0
    for line in body.splitlines():
        line = re.sub(r"^\s*[-*]\s*(\[[ xX]\]\s*)?", "", line).strip()
        if not line:
            continue
        if ":" in line and not line.split(":", 1)[1].strip():
            continue  # "- Role:" with nothing after it
        words += len(line.split())
    return words


def _check_detailed_sheet(name, text, result):
    sections = _sheet_sections(text)
    for heading, floor in SHEET_SECTIONS.items():
        body = next((b for h, b in sections.items()
                     if h.startswith(heading)), None)
        if body is None:
            result.fail("character sheet %s is not detailed: missing "
                        "section heading '## %s' from "
                        "templates/character-sheet.md (sheets first, "
                        "more detail than the examples)"
                        % (name, heading.title()))
        elif _section_words(body) < floor:
            result.fail("character sheet %s is not detailed: section "
                        "'## %s' holds only %d words of real content "
                        "(need %d+); keyword lists and empty template "
                        "labels are not a sheet"
                        % (name, heading.title(),
                           _section_words(body), floor))
        else:
            words = re.findall(r"[a-z']+", body.lower())
            if words and len(set(words)) / len(words) < 0.35:
                result.fail("character sheet %s section '## %s' is "
                            "filler: %d words but only %d unique; "
                            "repeated words are not detail, write the "
                            "real labelled facts"
                            % (name, heading.title(), len(words),
                               len(set(words))))
    contents = next((b.lower() for h, b in sections.items()
                     if h.startswith("sheet contents")), "")
    for need in SHEET_CONTENT_WORDS:
        if need not in contents:
            result.fail("character sheet %s sheet-contents section "
                        "does not cover %r (turnaround, expressions, "
                        "poses, palette, drift)" % (name, need))


def _check_registry(series, meta, result, library_episode=False):
    """Character-sheet-first gate: detailed locked versioned sheets for
    the whole cast (cast + mentioned-only), kept in the shared
    workspace, pinned per episode. Paths must stay inside the
    workspace: no absolute paths, no traversal out."""
    before = len(result.failures)
    meta = meta or {}
    reg_rel = meta.get("character_registry") or "characters/registry.json"
    if not isinstance(reg_rel, str) or not reg_rel:
        result.fail("metadata character_registry must be a path to the "
                    "shared workspace registry")
        return
    if Path(reg_rel).is_absolute():
        result.fail("metadata character_registry %s is an absolute "
                    "path; the registry lives in the shared series "
                    "workspace, referenced relatively" % reg_rel)
        return
    reg_path = (series / reg_rel).resolve()
    # Workspace root = parent of characters/. It must be the episode
    # folder itself (single episode) or its parent (library episodes
    # share one workspace per webtoon). Anything else is outside.
    root = reg_path.parent.parent
    if reg_path.name != "registry.json" \
            or reg_path.parent.name != "characters" \
            or root not in (series.resolve(), series.resolve().parent):
        result.fail("metadata character_registry %s resolves outside "
                    "the series workspace; sheets live in the shared "
                    "characters/ workspace, never copied per episode "
                    "and never outside it" % reg_rel)
        return
    if library_episode and root != series.resolve().parent:
        result.fail("library episode must use the shared workspace "
                    "../characters/registry.json, not a per-episode "
                    "characters/ copy")
        return
    if library_episode and (series / "characters").exists():
        result.fail("library episode carries its own characters/ copy; "
                    "one shared workspace per webtoon, reused by "
                    "every episode")
    data = _load_json(reg_path, result, "character registry")
    if data is None:
        return
    reg_version = data.get("registry_version")
    if not _is_int(reg_version) or reg_version < 1:
        result.fail("character registry needs registry_version (whole "
                    "number >= 1); sheets are versioned in the workspace")
    if meta.get("character_registry_version") != reg_version:
        result.fail("episode must pin character_registry_version %r "
                    "(metadata has %r); reuse the shared sheets, pinned"
                    % (reg_version, meta.get("character_registry_version")))
    entries = data.get("characters")
    if not isinstance(entries, list) or not entries:
        result.fail("character registry characters must be a non-empty list")
        return
    names, registered_sheets, by_name = [], set(), {}
    sheet_owners = {}
    for entry in entries:
        if not isinstance(entry, dict):
            result.fail("registry entry must be an object, not %r" % (entry,))
            continue
        missing = [f for f in REGISTRY_FIELDS if not entry.get(f)]
        if missing:
            result.fail("registry entry %r is missing: %s"
                        % (entry.get("name"), ", ".join(missing)))
        for field in REGISTRY_FIELDS:
            if _is_placeholder(entry.get(field)):
                result.fail("registry entry %r field %s still holds a "
                            "TODO/EXAMPLE placeholder"
                            % (entry.get("name"), field))
        name = entry.get("name"); names.append(name); by_name[name] = entry
        if entry.get("status") != "locked":
            result.fail("character %s sheet status %r is not locked; "
                        "all sheets lock before the webtoon starts"
                        % (name, entry.get("status")))
        if not _is_int(entry.get("version")) or entry.get("version", 0) < 1:
            result.fail("character %s needs a sheet version (whole "
                        "number >= 1)" % name)
        sheet = entry.get("sheet")
        if isinstance(sheet, str) and sheet:
            sheet_path = (root / sheet).resolve()
            sheets_root = (root / "characters" / "sheets").resolve()
            if Path(sheet).is_absolute() or ".." in Path(sheet).parts \
                    or sheets_root not in sheet_path.parents:
                result.fail("character %s sheet %r must live inside "
                            "the shared workspace characters/sheets/ "
                            "(no absolute paths, no ../ traversal)"
                            % (name, sheet))
                continue
            if sheet_path in sheet_owners:
                result.fail("character sheet %s is shared by %s and "
                            "%s; registry sheet paths must be unique "
                            "per character, one sheet file each"
                            % (sheet, sheet_owners[sheet_path], name))
            sheet_owners[sheet_path] = name
            registered_sheets.add(sheet_path.name)
            if not sheet_path.is_file():
                result.fail("character sheet does not exist for %s: %s"
                            % (name, sheet))
            else:
                text = _read_text(sheet_path, result,
                                  "character sheet " + str(name)) or ""
                _check_detailed_sheet(name, text, result)
                if _is_placeholder(text):
                    result.fail("character sheet %s still holds "
                                "TODO/EXAMPLE placeholders" % name)
                # Anchored to the sheet's own Version line; a
                # "Registry version:" line elsewhere must not match.
                # "Version : 2" (space before colon) still counts as
                # a Version line, so it cannot hide a second one.
                version_lines = re.findall(
                    r"^Version\s*:.*$", text, re.MULTILINE)
                if len(version_lines) != 1:
                    result.fail("character sheet %s must hold exactly "
                                "one 'Version: N' line (found %d); "
                                "duplicate version lines hide drift"
                                % (name, len(version_lines)))
                numeric = re.findall(
                    r"^Version\s*:\s*(\d+)\s*$", text, re.MULTILINE)
                vm = numeric[0] if len(numeric) == 1 else None
                if vm is None or int(vm) != entry.get("version"):
                    result.fail("character sheet %s version does not "
                                "match registry version %r (sheet needs "
                                "its own 'Version: N' line)"
                                % (name, entry.get("version")))
                rm = re.search(r"^Registry version:\s*(\d+)\s*$", text,
                               re.MULTILINE)
                if rm and _is_int(reg_version) \
                        and int(rm.group(1)) != reg_version:
                    result.fail("character sheet %s registry version "
                                "line says %s but the registry is v%s; "
                                "bump both together"
                                % (name, rm.group(1), reg_version))
                ident = str(entry.get("identity_block") or "")
                # Whitespace-normalized: line wraps are fine, changed
                # words/colours are drift and still fail.
                norm = lambda s: re.sub(r"\s+", " ", s).strip().lower()
                if ident and norm(ident) not in norm(text):
                    result.fail("character sheet %s does not contain the "
                                "registry identity block verbatim "
                                "(whitespace may differ, words may not)"
                                % name)
        elif sheet is not None:
            result.fail("registry entry %r sheet must be a file path" % (name,))
    if len(names) != len(set(names)):
        result.fail("registry has duplicate character names")
    # Whole cast: cast + mentioned-only. Minor/mentioned-only
    # characters get the same locked sheet + pin before they appear;
    # the fast path is a short sheet, never no sheet.
    cast = meta.get("cast")
    mentioned = meta.get("mentioned_only") or []
    if not isinstance(cast, list) \
            or not all(isinstance(c, str) and c for c in cast):
        result.fail("metadata cast must be a list of character names")
        cast = []
    if not isinstance(mentioned, list) \
            or not all(isinstance(c, str) and c for c in mentioned):
        result.fail("metadata mentioned_only must be a list of "
                    "character names")
        mentioned = []
    overlap = sorted(set(cast) & set(mentioned))
    if overlap:
        result.fail("character(s) %s are in both cast and "
                    "mentioned_only; pick one" % ", ".join(overlap))
    required = list(cast) + [c for c in mentioned if c not in cast]
    pins = meta.get("character_versions")
    if not isinstance(pins, dict) or not pins:
        result.fail("episode metadata must pin character_versions "
                    "{name: sheet_version} for the whole cast")
        pins = {}
    for person in required:
        if person not in names:
            result.fail("cast member %s has no character sheet in "
                        "the registry (all sheets first, mentioned-only "
                        "included)" % person)
        elif not _is_int(pins.get(person)) \
                or pins.get(person) != by_name[person].get("version"):
            result.fail("episode pin for %s is %r, registry sheet "
                        "version is %r (pins are whole numbers)"
                        % (person, pins.get(person),
                           by_name[person].get("version")))
    for ghost in sorted(set(pins) - set(required)):
        result.fail("episode pin for %s has no cast or mentioned-only "
                    "character; pins cover exactly the whole cast"
                    % ghost)
    script = series / "script" / "dialogue-script.md"
    if not script.is_file():
        result.fail("dialogue script is missing (script/dialogue-script.md)")
    else:
        text = _read_text(script, result, "dialogue script")
        if text is not None:
            speakers = set(SPEAKER_RE.findall(text))
            for speaker in sorted(speakers):
                if speaker not in names:
                    result.fail("speaker %s speaks in the script but has "
                                "no character sheet (all sheets first)"
                                % speaker)
                elif speaker in mentioned:
                    result.fail("mentioned-only character %s speaks in "
                                "the script; move them to cast (sheet "
                                "+ pin already required either way)"
                                % speaker)
            if speakers and speakers <= set(names) \
                    and not speakers & set(mentioned):
                result.ok("every speaker has a locked sheet (%s)"
                          % ", ".join(sorted(speakers)))
    sheets_dir = root / "characters" / "sheets"
    if sheets_dir.is_dir():
        for sheet_file in sorted(sheets_dir.glob("*.md")):
            if sheet_file.name not in registered_sheets and "-v" not in sheet_file.stem:
                result.fail("sheet file %s is not in the registry"
                            % sheet_file.name)
    if len(result.failures) == before:
        result.ok("character sheets first: %d detailed locked sheets, "
                  "registry v%s, episode pins match"
                  % (len(entries), reg_version))


def _check_continuity(series, result):
    before = len(result.failures)
    ledger = series / "script" / "continuity-ledger.md"
    if not ledger.is_file():
        result.fail("continuity ledger is missing "
                    "(script/continuity-ledger.md)")
        return
    text = _read_text(ledger, result, "continuity ledger")
    if text is None:
        return
    for section in CONTINUITY_SECTIONS:
        if section.lower() not in text.lower():
            result.fail("continuity ledger is missing section: " + section)
    if _is_placeholder(text):
        result.fail("continuity ledger still holds TODO/EXAMPLE "
                    "placeholders")
    unticked = [ln.strip() for ln in text.splitlines()
                if ln.strip().startswith("- [ ]")]
    for item in unticked:
        result.fail("continuity checklist item not done: " + item)
    if len(result.failures) == before:
        result.ok("continuity ledger complete, checklist all ticked")


def _check_criteria_plates_audit(series, meta, result):
    before = len(result.failures)
    criteria = series / "script" / "reader-criteria.md"
    if not criteria.is_file():
        result.fail("reader criteria is missing "
                    "(script/reader-criteria.md)")
    else:
        text = _read_text(criteria, result, "reader criteria")
        if text is not None and _is_placeholder(text):
            result.fail("reader criteria still holds TODO/EXAMPLE "
                        "placeholders")
    plates_dir = series / "backgrounds"
    plates = sorted(plates_dir.glob("*.md")) if plates_dir.is_dir() else []
    if not plates:
        result.fail("no background plate records found (backgrounds/*.md)")
    for plate in plates:
        if _is_placeholder(plate.name):
            result.fail("background plate %s is still an EXAMPLE "
                        "placeholder; rename and fill it" % plate.name)
            continue
        text = _read_text(plate, result, "background plate " + plate.name)
        if text is not None and _is_placeholder(text):
            result.fail("background plate %s still holds TODO/EXAMPLE "
                        "placeholders" % plate.name)
    audit_file = series / "webtoon" / "blind-audit.md"
    audit = (meta or {}).get("audit_status")
    status = None
    if isinstance(audit, str):
        match = AUDIT_STATUS_RE.match(audit)
        if match and "/" not in audit:
            status = match.group(1).lower()
    if not audit_file.is_file():
        result.fail("blind audit is missing (webtoon/blind-audit.md)")
    elif status in ("pass", "fail"):
        text = _read_text(audit_file, result, "blind audit")
        if text is not None:
            if _is_placeholder(text):
                result.fail("blind audit still holds TODO/EXAMPLE "
                            "placeholders")
            auditor = re.search(r"^Auditor:\s*(.+)$", text,
                                re.MULTILINE | re.IGNORECASE)
            generator = re.search(r"^Generator:\s*(.+)$", text,
                                  re.MULTILINE | re.IGNORECASE)
            if not auditor or not generator:
                result.fail("blind audit must name Auditor: and "
                            "Generator: (the auditor never generated "
                            "what they judge)")
            elif auditor.group(1).strip().lower() == \
                    generator.group(1).strip().lower():
                result.fail("blind audit auditor and generator are "
                            "the same (%s); self-audit misses its own "
                            "drift" % auditor.group(1).strip())
            verdict = re.search(r"verdict:?\s*\**\s*(PASS|FAIL)\b",
                                text, re.IGNORECASE)
            if not verdict:
                result.fail("blind audit has no 'Verdict: PASS' or "
                            "'Verdict: FAIL' line")
            elif verdict.group(1).lower() != status:
                result.fail("blind audit verdict is %s but metadata "
                            "audit_status is %r"
                            % (verdict.group(1).upper(), audit))
    if len(result.failures) == before:
        result.ok("reader criteria, background plates, and blind audit "
                  "present and consistent")


class _LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ("href", "src") and value:
                self.links.append(value)


def _resolved_links(page, result, label):
    """Local links of an HTML page, resolved, in page order."""
    text = _read_text(page, result, label)
    if text is None:
        return []
    parser = _LinkParser()
    parser.feed(text)
    resolved = []
    for link in parser.links:
        if link.startswith(("http://", "https://", "mailto:", "#", "data:")):
            continue
        target = (page.parent / link.split("#")[0]).resolve()
        resolved.append((link, target))
        if not target.is_file():
            result.fail("%s link does not resolve to a real file: %s"
                        % (label, link))
    return resolved


def _order_failure(result, label, expected, actual_targets, order_words):
    expected_targets = [t for _, t in expected]
    if actual_targets == expected_targets:
        return
    lookup = {t: name for name, t in expected}

    def names(targets):
        return ", ".join(lookup.get(t, str(t)) for t in targets) or "(none)"

    result.fail("%s links are missing, duplicated, or out of order: "
                "page links run %s, but order is %s: %s"
                % (label, names(actual_targets), order_words,
                   names(expected_targets)))


def _check_reader(series, meta, segment_files, result):
    before = len(result.failures)
    reader = series / "reader" / "index.html"
    if not reader.is_file():
        result.fail("reader page is missing (reader/index.html)")
        return
    cover = (meta or {}).get("cover")
    expected = []
    if isinstance(cover, str) and cover:
        expected.append((cover, (series / cover).resolve()))
    else:
        result.fail("reader cannot be checked for cover order: metadata "
                    "cover is missing")
    expected += [(rel, (series / rel).resolve()) for rel in segment_files]
    rtext = _read_text(reader, result, "reader") or ""
    if "display:none" in rtext.replace(" ", "") or 'alt=""' in rtext:
        result.fail("reader hides images or has empty alt text")
    links = _resolved_links(reader, result, "reader")
    expected_targets = [t for _, t in expected]
    actual = [t for _, t in links if t in expected_targets]
    _order_failure(result, "reader", expected, actual,
                   "cover first, then segments in episode-plan order")
    if len(result.failures) == before:
        result.ok("reader links resolve, cover first, segments in "
                  "reading order")


def _validate_episode(series, result, library_episode=False):
    meta = _check_metadata(series, result)
    segment_files = _check_division(series, meta, result)
    _check_registry(series, meta, result, library_episode)
    _check_continuity(series, result)
    _check_criteria_plates_audit(series, meta, result)
    _check_reader(series, meta, segment_files, result)
    return meta


def _validate_library(library, result):
    before = len(result.failures)
    data = _load_json(library / "library.json", result, "library")
    if data is None:
        return
    for field in ("title", "slug"):
        value = data.get(field)
        if not isinstance(value, str) or not value:
            result.fail("library %s must be text" % field)
        elif _is_placeholder(value):
            result.fail("library %s still holds a TODO placeholder" % field)
    webtoons = data.get("webtoons")
    if not isinstance(webtoons, list) or not webtoons:
        result.fail("library webtoons must be a non-empty list")
        return
    expected_links = []
    seen_slugs = set()
    for webtoon in webtoons:
        if not isinstance(webtoon, dict):
            result.fail("library webtoon entry must be an object")
            continue
        title = webtoon.get("title")
        slug = webtoon.get("slug")
        for field, value in (("title", title), ("slug", slug)):
            if not isinstance(value, str) or not value:
                result.fail("library webtoon %s must be text" % field)
            elif _is_placeholder(value):
                result.fail("library webtoon %s still holds a TODO "
                            "placeholder" % field)
        if slug in seen_slugs:
            result.fail("library has two webtoons with slug %r" % slug)
        seen_slugs.add(slug)
        episodes = webtoon.get("episodes")
        if not isinstance(episodes, list) or not episodes:
            result.fail("webtoon %r episodes must be a non-empty list"
                        % title)
            continue
        numbers = [e.get("episode_number") if isinstance(e, dict) else None
                   for e in episodes]
        if not all(_is_int(n) and n >= 1 for n in numbers):
            result.fail("webtoon %r episode_number values must be whole "
                        "numbers of 1 or more" % title)
        elif numbers != sorted(numbers) or len(set(numbers)) != len(numbers):
            result.fail("webtoon %r episodes must be listed once each, "
                        "in ascending episode_number order (got %s)"
                        % (title, numbers))
        for episode in episodes:
            if not isinstance(episode, dict):
                result.fail("webtoon %r episode entry must be an object"
                            % title)
                continue
            number = episode.get("episode_number")
            path = episode.get("path")
            label = "%s episode %s" % (title, number)
            if not isinstance(path, str) or not path:
                result.fail("%s has no folder path in library.json" % label)
                continue
            folder = (library / path).resolve()
            if library.resolve() not in folder.parents:
                result.fail("%s path %s points outside the library folder"
                            % (label, path))
                continue
            if not folder.is_dir():
                result.fail("%s folder does not exist: %s" % (label, path))
                continue
            sub = Result()
            meta = _validate_episode(folder, sub, library_episode=True)
            for failure in sub.failures:
                result.fail("%s: %s" % (label, failure))
            if meta is not None and _is_int(number) \
                    and meta.get("episode_number") != number:
                result.fail("%s: metadata episode_number is %r, library "
                            "says %s" % (label, meta.get("episode_number"),
                                         number))
            expected_links.append(
                ("%s reader" % label,
                 (folder / "reader" / "index.html").resolve()))
            cover = (meta or {}).get("cover")
            if isinstance(cover, str) and cover:
                expected_links.append(
                    ("%s cover" % label, (folder / cover).resolve()))
    page = library / "index.html"
    if not page.is_file():
        result.fail("library page is missing (index.html)")
    else:
        links = _resolved_links(page, result, "library page")
        expected_targets = [t for _, t in expected_links]
        actual = [t for _, t in links if t in expected_targets]
        _order_failure(result, "library page", expected_links, actual,
                       "webtoon by webtoon, episodes ascending, reader "
                       "with its cover")
    if len(result.failures) == before:
        result.ok("library links resolve in webtoon/episode order and "
                  "every episode passes")


def validate_series(series_dir):
    """Validate an episode folder, or a library folder (library.json)."""
    series = Path(series_dir)
    result = Result()
    if series.is_file() and series.suffix == ".json":
        result.mode = "plan"
        plan = _load_json(series, result, "segment plan")
        if plan is not None and not _check_form_plan(plan, result):
            result.fail("segment plan has no panels_detail; plan panels "
                        "before generating (see templates/segment-plan.json)")
        return result
    if not series.is_dir():
        result.fail("series folder does not exist: %s" % series)
        return result
    if (series / "library.json").is_file():
        _validate_library(series, result)
    else:
        _validate_episode(series, result)
    return result


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print("usage: python3 scripts/validate.py path/to/episode-or-"
              "library-folder")
        return 2
    try:
        result = validate_series(argv[0])
    except Exception as exc:  # fail closed, plain words, no traceback
        print("FAIL: could not validate %s: %s" % (argv[0], exc))
        print("RESULT: FAIL (0 passed, 1 failed)")
        return 1
    print(result.report())
    return 0 if result.passed else 1


if __name__ == "__main__":
    sys.exit(main())
