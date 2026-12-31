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
    job = plan.get("episode_job") or {}
    if profile_name is None and not job:
        result.fail("%s needs genre_profile + episode_job (STOP gate)" % label)
        return
    notes = " ".join(str(n.get("rule")) for n in (plan.get("adaptation_notes") or [])
                     if isinstance(n, dict) and len(str(n.get("reason") or "")) > 25
                     and n.get("compensation")).lower()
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
    recap = job.get("recap_panels") or 0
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
        words = sum(len(str(b.get("text") or "").split()) or (b.get("words") or 0) for x in panels for b in (x.get("bubbles") or []) if isinstance(b,dict))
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
    for sp in plan.get("secondary_profiles") or []:
        if sp not in GENRE_PROFILES:
            result.fail("%s secondary profile %r unknown" % (label, sp))
    if profile_name in ("fantasy", "sci-fi", "anime", "animation") or plan.get("setting_profile") in ("fantasy", "sci-fi"):
        wp = plan.get("world_profile") or {}
        if not (wp.get("rules") and wp.get("cost") and wp.get("limits")):
            result.fail("%s %s needs world_profile {rules, cost, limits}; magic/tech without limits breaks stakes" % (label, profile_name))
    for entry in plan.get("source_ledger") or []:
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
    if len(result.failures) == before:
        result.ok("%s genre profile %s + episode job" % (label, profile_name))


def _check_form_plan(plan, result, label="segment plan"):
    """Anti-stiff checks on panels_detail. Returns True if plan had detail."""
    segments = plan.get("segments") or []
    panels = []
    for seg in segments:
        if isinstance(seg, dict):
            panels += [x for x in seg.get("panels_detail") or []
                       if isinstance(x, dict)]
    if not panels:
        return False
    before = len(result.failures)
    preset = plan.get("form_preset") or "a-h-scroll"
    geometry = PANEL_GEOMETRY
    if isinstance(preset, dict):
        geo = preset.get("geometry") or {}
        if not preset.get("name") or set(geo) != set("ABCDEFGH"):
            result.fail("%s custom form_preset needs name + geometry for A-H" % label)
        else:
            geometry = {k: tuple(v) for k, v in geo.items()}
    elif preset not in FORM_PRESETS:
        result.fail("%s form_preset %r not one of %s (or a custom preset object with its own geometry)" % (label, preset, sorted(FORM_PRESETS)))
    elif FORM_PRESETS[preset]:
        geometry = FORM_PRESETS[preset]
    if _is_placeholder(str(plan)):
        result.fail("%s plan still holds placeholder text" % label)
    hook = plan.get("hook") or {}
    if not hook.get("image") or not hook.get("open_question"):
        result.fail("%s hook needs image + open_question in panels 1-3" % label)
    if plan.get("ending") == "cliffhanger":
        cliff = plan.get("cliffhanger") or {}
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
        height = sum((x.get("h") or 0) + (x.get("gap_after_px") or 0)
                     for x in detail if isinstance(x, dict))
        seg_h = (plan.get("canvas") or {}).get("segment_h", 3200)
        if _is_int(seg_h) and height > seg_h:
            result.fail("%s segment %s panels+gaps %dpx exceed segment "
                        "height %d; split, never shrink gaps"
                        % (label, seg.get("file"), height, seg_h))
        seg_pause.append(any((x.get("gap_after_px") or 0) >= 550 for x in detail if isinstance(x, dict)))
    if seg_pause and sum(seg_pause) < (len(seg_pause)+1)//2:
        result.fail("%s pause/scene gap in only %d/%d segments; white is story time" % (label,sum(seg_pause),len(seg_pause)))
    if plan.get("total_panels") not in (None,len(panels)):
        result.fail("%s total_panels %r != %d detail panels" % (label,plan.get("total_panels"),len(panels)))
    hp=(plan.get("hook") or {}).get("panels") or []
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
        sheets = x.get("sheets_attached") or []
        for c in chars:
            if not any(str(sh).split("@")[0]==c for sh in sheets):
                result.fail("%s panel %s character %s has no sheet attached"
                            % (label, pid, c))
        bubbles = x.get("bubbles") or []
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
            if actual_words > 12 or (b.get("lines") or 0) > 4:
                result.fail("%s panel %s bubble over 12 words / 4 lines; split with white" % (label, pid))
            if b.get("words") is not None and b.get("words") != actual_words:
                result.fail("%s panel %s bubble words %r != actual %d; word counts are derived, not declared" % (label, pid, b.get("words"), actual_words))
            if b.get("w") is not None and not 450 <= b["w"] <= 680:
                result.fail("%s panel %s bubble width %r outside 450-680" % (label, pid, b.get("w")))
            if not b.get("tail_target"):
                result.fail("%s panel %s bubble has no tail_target" % (label, pid))
            elif b["tail_target"] not in (b.get("speaker"), "none-overheard"):
                result.fail("%s panel %s tail_target %r is not its speaker" % (label, pid, b["tail_target"]))
            if b.get("speaker") and chars and b["speaker"] not in chars and b.get("tail_target") != "none-overheard":
                result.fail("%s panel %s speaker %s not in panel characters" % (label, pid, b["speaker"]))
        power = x.get("power")
        if power and not (power.get("cost") and power.get("state_change")):
            result.fail("%s panel %s power beat needs cost + state_change" % (label, pid))
    white_moment = any(b.get("placement") == "white" for x in panels for b in (x.get("bubbles") or []))
    if "H" not in types and not white_moment:
        result.fail("%s needs an H overheard or white-bubble moment; sound before source builds curiosity" % label)
    for x in panels:
        if x.get("type") == "H" and not any(b.get("type") in ("jagged", "spiky") and b.get("placement") == "white" for b in (x.get("bubbles") or [])):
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
    bubble_total = sum(len(x.get("bubbles") or []) for x in panels)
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
        proof = meta.get("render_proof") or {}
        for view in ("phone", "tablet", "desktop"):
            rel = proof.get(view)
            if not rel or not (series / str(rel)).is_file():
                result.fail("publish gate: render_proof.%s screenshot missing; code inspection is not render proof" % view)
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


SHEET_REQUIRED = ["brief", "identity block", "silhouette",
                  "turnaround", "expression", "poses", "palette",
                  "drift", "checks", "version history"]


def _check_registry(series, meta, result):
    """Character-sheet-first gate: detailed locked versioned sheets for
    the whole cast, kept in the shared workspace, pinned per episode."""
    before = len(result.failures)
    meta = meta or {}
    reg_rel = meta.get("character_registry") or "characters/registry.json"
    if not isinstance(reg_rel, str) or not reg_rel:
        result.fail("metadata character_registry must be a path to the "
                    "shared workspace registry")
        return
    reg_path = (series / reg_rel).resolve()
    # workspace root = parent of characters/ ; sheets resolve from there
    root = reg_path.parent.parent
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
            if not sheet.startswith("characters/sheets/"):
                result.fail("character %s sheet %r must live in the "
                            "shared workspace characters/sheets/"
                            % (name, sheet))
            registered_sheets.add(Path(sheet).name)
            sheet_path = root / sheet
            if not sheet_path.is_file():
                result.fail("character sheet does not exist for %s: %s"
                            % (name, sheet))
            else:
                text = _read_text(sheet_path, result,
                                  "character sheet " + str(name)) or ""
                low = text.lower()
                for need in SHEET_REQUIRED:
                    if need not in low:
                        result.fail("character sheet %s is not detailed: "
                                    "missing %r (sheets first, more "
                                    "detail than the examples)"
                                    % (name, need))
                if _is_placeholder(text):
                    result.fail("character sheet %s still holds "
                                "TODO/EXAMPLE placeholders" % name)
                vm = re.search(r"version:?\s*(\d+)", low)
                if not vm or int(vm.group(1)) != entry.get("version"):
                    result.fail("character sheet %s version does not "
                                "match registry version %r"
                                % (name, entry.get("version")))
                ident = str(entry.get("identity_block") or "")
                norm = lambda s: re.sub(r"\s+", " ", s).strip().lower()
                if ident and norm(ident) not in norm(text):
                    result.fail("character sheet %s does not contain the "
                                "registry identity block verbatim" % name)
        elif sheet is not None:
            result.fail("registry entry %r sheet must be a file path" % (name,))
    if len(names) != len(set(names)):
        result.fail("registry has duplicate character names")
    cast = meta.get("cast")
    pins = meta.get("character_versions")
    if not isinstance(pins, dict) or not pins:
        result.fail("episode metadata must pin character_versions "
                    "{name: sheet_version} for the whole cast")
        pins = {}
    if isinstance(cast, list):
        for person in cast:
            if person not in names:
                result.fail("cast member %s has no character sheet in "
                            "the registry (all sheets first)" % person)
            elif pins.get(person) != by_name[person].get("version"):
                result.fail("episode pin for %s is %r, registry sheet "
                            "version is %r"
                            % (person, pins.get(person),
                               by_name[person].get("version")))
    script = series / "script" / "dialogue-script.md"
    if not script.is_file():
        result.fail("dialogue script is missing (script/dialogue-script.md)")
    else:
        text = _read_text(script, result, "dialogue script")
        if text is not None:
            speakers = set(SPEAKER_RE.findall(text))
            unregistered = [s for s in sorted(speakers) if s not in names]
            for speaker in unregistered:
                result.fail("speaker %s speaks in the script but has no "
                            "character sheet (all sheets first)" % speaker)
            if speakers and not unregistered:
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


def _validate_episode(series, result):
    meta = _check_metadata(series, result)
    segment_files = _check_division(series, meta, result)
    _check_registry(series, meta, result)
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
            meta = _validate_episode(folder, sub)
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
    except OSError as exc:
        print("FAIL: could not read %s: %s" % (argv[0], exc))
        print("RESULT: FAIL (0 passed, 1 failed)")
        return 1
    print(result.report())
    return 0 if result.passed else 1


if __name__ == "__main__":
    sys.exit(main())
