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
      characters/registry.json one row per character: the single source,
                               incl. the main-character reference pack
                               (front/side/back/three-quarter, close
                               face, full body, expressions, poses/
                               actions, scale vs others, outfit
                               variants, signature details, do/don't
                               drift) tracking which references exist
      characters/sheets/*.md   one sheet per registered character
      places/registry.json     one row per place: the single source,
                               shared across episodes like characters/
      places/sheets/*.md       one locked reference sheet per place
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
place sheets first (locked registry + sheet per place, episode pins);
main-character reference packs complete in the character registry;
every panel/image/video/generation shot in a plan names place_id,
situation, visible background elements each with a relevance reason
(nothing irrelevant or random), place_state (time/weather/damage/
props/crowd/layout, changed only with a story_beat/change_reason),
and a minimal sufficient reference_selection (only characters in
frame at the needed angle/expression/outfit, the one place view
shown, relevant props; a specific why each; capped, never dump-all
or off-frame); background elements trace to the place registry and
the situation matches a registered situation; the place library for the entire story (planned_places:
top-view map, close-ups, angle views, interior/exterior, day/night
variants in shared places/) is complete before episode production;
movement between places follows map routes/landmarks with an
establishing beat, never a teleport;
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
SKILL_VERSION = "1.2.0"
# Episodes pinned to these skill versions validate; anything else needs
# the migration note in references/versioning-release.md first.
SUPPORTED_SKILL_VERSIONS = {"1.1.0", "1.1.1", "1.2.0"}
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
    if isinstance(value, dict):
        return any(_is_placeholder(v) for v in value.values())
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


# --- Place/background consistency + character reference packs ---
# Every panel/image/video/generation shot names place_id, a registered
# situation, visible background elements tracing to the place
# fixed/detail registry with relevance, angle/camera, and place_state.
# Reference selection is minimal sufficient: only in-frame characters
# at the needed angle/expression/outfit, the one place view shown,
# relevant props, specific why each; never dump-all. Place sheets and
# main-character packs live in the shared workspace (places/,
# characters/); a standalone plan embeds the same registries, and an
# episode plan must not shadow the shared registries with copies.
PLACE_STATE_FIELDS = ["time", "weather", "damage", "props", "crowd",
                      "layout"]
IRRELEVANT_RELEVANCE = {"irrelevant", "random", "decoration",
                        "decorative", "filler", "none", "n/a",
                        "background filler", "just decoration"}
SHOT_KEYS = ("video_shots", "animation_shots", "generation_shots",
             "generations", "image_shots", "shots")
MAX_REFERENCE_SELECTION = 8
CHARACTER_VIEWS = {"front", "side", "back", "three-quarter",
                   "close-face", "full-body"}
DUMP_ALL_MARKERS = ("all-refs", "all refs", "all references",
                    "full pack", "entire pack", "whole registry",
                    "dump-all", "dump all", "every reference",
                    "all sheets", "complete pack")
JUNK_VALUES = {"x", "xx", "xxx", "a", "b", "1", "2", "ref", "reference",
               "image", "file", "none", "n/a", "na", "test", "foo",
               "bar", "asdf", "placeholder", "tbd", "todo", "unknown",
               "thing", "stuff", "item", "element", "view", "angle"}
GENERIC_WHY_WORDS = {
    "consistency", "consistent", "general", "generally", "reference",
    "references", "needed", "required", "important", "for", "quality",
    "look", "style", "character", "characters", "place", "panel",
    "shot", "image", "generation", "attach", "attached", "selection",
    "selected", "use", "used", "using", "keep", "keeps", "maintain",
    "maintains", "ensure", "ensures", "same", "always", "every", "all",
    "the", "a", "an", "in", "of", "to", "and", "because", "it", "is",
    "this", "that", "with", "without", "good", "better", "best"}


def _norm(value):
    return re.sub(r"[^a-z0-9]+", " ", str(value).lower()).strip()


def _meaningful(value, min_len=3):
    if not isinstance(value, str):
        return False
    text = value.strip()
    return len(text) >= min_len and _norm(text) not in JUNK_VALUES \
        and not _is_placeholder(text)


def _meaningful_ref(value):
    """A pack/library reference: a real path/anchor or a descriptive
    name, never junk like 'x' or 'ref'."""
    if not _meaningful(value, 3):
        return False
    text = value.strip()
    return "/" in text or "#" in text or "@" in text or len(text) >= 10


def _distinct_meaningful(values, ref=False):
    if isinstance(values, dict):
        values = list(values.keys())
    if not isinstance(values, list) or not values:
        return None
    seen = []
    for value in values:
        if isinstance(value, dict):
            value = value.get("ref") or value.get("path") \
                or value.get("name")
        ok = _meaningful_ref(value) if ref else _meaningful(value)
        if not ok or _norm(value) in seen:
            return None
        seen.append(_norm(value))
    return values


def _trace_match(name, candidates):
    """Name traces to a registered candidate (exact or containment)."""
    target = _norm(name)
    if len(target) < 3:
        return False
    for candidate in candidates or []:
        cand = _norm(candidate)
        if cand and (target == cand or (len(target) >= 4
                                        and target in cand)
                     or (len(cand) >= 4 and cand in target)):
            return True
    return False


def _registered_element_match(name, candidates):
    """Background element traces to a registered element: the whole
    registered name, exact or as whole words inside the element name
    ('cracked storm bell' traces to 'storm bell'). A substring of a
    registered name ('bell', 'storm', 'bellpost') never traces, so a
    shortened or partial-word name cannot mask an unregistered
    element."""
    words = _norm(name).split()
    if not words:
        return False
    for candidate in candidates or []:
        cand = _norm(candidate).split()
        if cand and any(words[i:i + len(cand)] == cand
                        for i in range(len(words) - len(cand) + 1)):
            return True
    return False


# Words that name no change by themselves: a story_beat built only
# from these ('change', 'stuff happens', 'the state changes') does
# not name what changed.
GENERIC_CHANGE_WORDS = {
    "a", "an", "the", "it", "its", "this", "that", "thing", "things",
    "stuff", "something", "anything", "change", "changes", "changed",
    "changing", "state", "place", "story", "beat", "reason", "update",
    "updated", "now", "then", "different", "difference", "shift",
    "shifts", "shifted", "happens", "happened", "occurs", "occurred",
    "event", "scene", "panel", "moment"}


def _meaningful_reason(value, min_len=10):
    """A written reason, not a token: at least min_len characters and
    two words, never junk ('x', 'stuff') or a placeholder."""
    return _meaningful(value, min_len) \
        and len(_norm(value).split()) >= 2


def _meaningful_story_beat(value):
    """A story_beat/change_reason that names the change: a meaningful
    reason with at least one word beyond generic change words, so
    'x', 'stuff', and 'change' never justify a place_state change."""
    if not _meaningful_reason(value):
        return False
    return any(word not in GENERIC_CHANGE_WORDS
               for word in _norm(value).split())


def _registered_names(entry, *fields):
    names = []
    for field in fields:
        value = (entry or {}).get(field)
        if isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    item = item.get("name") or item.get("element") \
                        or item.get("id")
                if isinstance(item, str) and item:
                    names.append(item)
        elif isinstance(value, str) and value:
            names.append(value)
    return names


def _place_trace_names(entry):
    names = _registered_names(entry, "fixed_elements",
                              "detail_elements", "details",
                              "registered_elements",
                              "background_details")
    state = (entry or {}).get("state") \
        or (entry or {}).get("default_state") or {}
    if isinstance(state, dict) and isinstance(state.get("props"), list):
        names += [str(p) for p in state["props"]]
    return names


def _situation_names(entry):
    names = []
    for item in (entry or {}).get("situations") or []:
        if isinstance(item, dict):
            for key in ("id", "name", "description", "situation"):
                if item.get(key):
                    names.append(str(item[key]))
        elif isinstance(item, str) and item:
            names.append(item)
    return names


def _situation_matches(item, entry):
    registered = _situation_names(entry)
    if not registered:
        return False
    situation = _norm(item.get("situation"))
    situation = re.sub(r"\s+(wide|detail|close|medium|ecu|none|"
                       r"establishing) shot$", "", situation)
    sid = _norm(item.get("situation_id"))
    return any(situation == _norm(name) or (sid and sid == _norm(name))
               for name in registered)


def _check_ref_path(result, label, what, ref, base_dirs, path_mode):
    """Sheet/library/pack path existence where a path is given.
    path_mode 'strict' (episode/shared workspace) always checks;
    'workspace' (standalone plan) checks when that workspace folder
    sits beside the plan, so plan-only excerpts are not false-failed
    for a shared workspace they do not ship."""
    if not isinstance(ref, str) or "/" not in ref or not base_dirs:
        return
    rel = ref.split("#")[0]
    if not rel or "://" in rel:
        return
    if any((base / rel).is_file() for base in base_dirs):
        return
    if path_mode == "workspace":
        top = rel.split("/")[0]
        if not any((base / top).is_dir() for base in base_dirs):
            return
    result.fail("%s %s does not exist: %s" % (label, what, ref))


def _library_value(value, allow_na=False):
    """A place-library reference: path, {ref/path}, or declared
    not-applicable with a reason (interior/exterior only)."""
    if isinstance(value, dict):
        if allow_na and value.get("not_applicable"):
            reason = value.get("not_applicable")
            return "na" if isinstance(reason, str) \
                and len(reason) > 15 else None
        value = value.get("ref") or value.get("path")
    if isinstance(value, str) and value:
        if allow_na and value.lower().startswith(
                ("not-applicable", "not applicable", "n/a")):
            return "na" if len(value) > 15 else None
        return value if _meaningful_ref(value) else None
    return None


def _planned_variants(entry):
    variants = set()
    for field in ("planned_variants", "story_variants", "variants_used",
                  "planned_views"):
        for value in _registered_names(entry, field):
            for token in ("day", "night", "interior", "exterior"):
                if token in _norm(value).split():
                    variants.add(token)
    state = (entry or {}).get("state") \
        or (entry or {}).get("default_state") or {}
    when = str(state.get("time") or "").lower() \
        if isinstance(state, dict) else ""
    if any(w in when for w in ("night", "dusk", "evening")):
        variants.add("night")
    elif any(w in when for w in ("morning", "noon", "afternoon")):
        variants.add("day")
    return variants


def _place_library_missing(entry, needed_views=()):
    """Incomplete pieces of one place's story-start library. Day/night
    variants are required only as the story uses or plans them; a
    needed/planned variant that is missing fails."""
    library = entry.get("library")
    if not isinstance(library, dict):
        return ["library (top-view map, close-ups, angle views, "
                "interior/exterior, day/night variants the story "
                "uses)"]
    needed = set(needed_views or ()) | _planned_variants(entry)
    missing = []
    refs = []
    if not _library_value(library.get("top_view_map")
                          or library.get("map")):
        missing.append("top-view map")
    else:
        refs.append(_library_value(library.get("top_view_map")
                                   or library.get("map")))
    close_ups = library.get("close_ups") or library.get("closeups")
    if not _distinct_meaningful(close_ups, ref=True):
        missing.append("close-ups (distinct meaningful references)")
    else:
        refs += close_ups
    angles = library.get("angle_views") or library.get("angles")
    if not _distinct_meaningful(angles, ref=True) \
            or len(angles or []) < 2:
        missing.append("angle views (at least 2 distinct meaningful "
                       "references)")
    else:
        refs += angles
    for field, label in (("interior", "interior view"),
                         ("exterior", "exterior view")):
        value = _library_value(library.get(field), allow_na=True)
        if not value:
            missing.append(label)
        elif value == "na" and field in needed:
            missing.append("%s (needed by a planned panel/shot, but "
                           "declared not-applicable)" % label)
        elif value != "na":
            refs.append(value)
    for field, label in (("day_variant", "day variant"),
                         ("night_variant", "night variant")):
        token = label.split()[0]
        value = _library_value(library.get(field))
        if value:
            refs.append(value)
        elif token in needed:
            missing.append("%s (needed by a planned panel/shot or "
                           "planned variant)" % label)
    normalised = [_norm(ref) for ref in refs]
    if len(normalised) != len(set(normalised)):
        missing.append("distinct library references (the same "
                       "reference is listed for different views)")
    return missing


def _needed_place_views(items):
    """Interior/exterior + day/night variants planned items need."""
    needed = {}
    for item in items:
        if not isinstance(item, dict) or not item.get("place_id"):
            continue
        views = needed.setdefault(item["place_id"], set())
        state = item.get("place_state") or item.get("state") or {}
        when = str(state.get("time") or "").lower() \
            if isinstance(state, dict) else ""
        if any(w in when for w in ("night", "dusk", "evening")):
            views.add("night")
        elif any(w in when for w in ("day", "morning", "noon",
                                     "afternoon")):
            views.add("day")
        for sel in item.get("reference_selection") or []:
            if isinstance(sel, dict) and sel.get("kind") == "place":
                view = str(sel.get("view") or "").lower()
                if "top-view" in view or "situation" in view:
                    continue
                for token in ("interior", "exterior", "day", "night"):
                    if token in view:
                        views.add(token)
    return needed


PLACE_SHEET_REQUIRED = ["map", "entrances", "light", "palette",
                        "fixed", "scale", "screen direction", "state",
                        "version"]


def _entries_from(data, list_key, registry_key):
    """Registry entries from a plan/registry dict, or None if absent."""
    if not isinstance(data, dict):
        return None
    value = data.get(list_key)
    if value is None and registry_key:
        value = data.get(registry_key)
        if isinstance(value, dict):
            value = value.get(list_key)
    if isinstance(value, dict):  # mapping id/name -> entry
        out = []
        for key, entry in value.items():
            if isinstance(entry, dict):
                entry = dict(entry)
                entry.setdefault("place_id" if list_key == "places"
                                 else "name", key)
            out.append(entry)
        return out
    return value


def _is_main_character(entry):
    if not isinstance(entry, dict):
        return False
    if entry.get("main") is True:
        return True
    return bool(re.search(r"\b(main|lead|protagonist)\b",
                          str(entry.get("role") or ""), re.IGNORECASE))


def _pack_value(pack, *names):
    for name in names:
        if isinstance(pack, dict) and pack.get(name) not in (None, "", []):
            return pack[name]
    return None


PACK_VIEW_FIELDS = (("front", "front angle", ("front",)),
                    ("side", "side angle", ("side",)),
                    ("back", "back angle", ("back",)),
                    ("three_quarter", "three-quarter angle",
                     ("three_quarter", "three-quarter", "threeQuarter")),
                    ("close_face", "close face",
                     ("close_face", "close-face", "face_closeup")),
                    ("full_body", "full body",
                     ("full_body", "full-body")))


def _pack_missing(pack):
    """Missing/junk pieces of a main-character reference pack.
    Entries must be meaningful and distinct: the same junk value
    copied into every slot is not a pack."""
    if not isinstance(pack, dict):
        return ["reference_pack (front/side/back/three-quarter, close "
                "face, full body, at least 6 expressions, "
                "poses/actions, scale vs others, outfit variants, "
                "signature details, do/don't drift)"]
    missing = []
    view_refs = []
    for field, label, aliases in PACK_VIEW_FIELDS:
        value = _pack_value(pack, *aliases)
        if not _meaningful_ref(value):
            missing.append(label + " (meaningful reference)")
            continue
        anchor = _norm(value.split("#", 1)[1]) if "#" in value else ""
        known = {_norm(view) for view in CHARACTER_VIEWS}
        if anchor in known and anchor != _norm(field):
            missing.append("%s (reference points at %s)" % (label, anchor))
        view_refs.append(_norm(value))
    if len(view_refs) != len(set(view_refs)):
        missing.append("distinct angle references (the same reference "
                       "is listed for different angles)")
    expressions = _pack_value(pack, "expressions", "expression_set")
    if not _distinct_meaningful(expressions) \
            or len(expressions or []) < 6:
        missing.append("expressions (at least 6 distinct named "
                       "references for a main character)")
    poses = _pack_value(pack, "poses_actions", "poses", "actions",
                        "poses_and_actions")
    if not _distinct_meaningful(poses) or len(poses or []) < 3:
        missing.append("poses/actions (at least 3 distinct named "
                       "references)")
    scale = _pack_value(pack, "scale_vs_others", "scale",
                        "scale_comparison")
    if not _meaningful(scale, 10) or len(str(scale).split()) < 3:
        missing.append("scale vs others (a meaningful comparison)")
    for names, label in ((("outfit_variants", "outfits",
                           "wardrobe_variants"), "outfit variants"),
                         (("signature_details", "signature"),
                          "signature details"),
                         (("do_drift", "do", "dos"), "do drift rules"),
                         (("dont_drift", "don't_drift", "donts",
                           "do_not_drift"), "don't drift rules")):
        value = _pack_value(pack, *names)
        values = value if isinstance(value, list) else [value]
        if not _distinct_meaningful(values):
            missing.append(label + " (distinct meaningful entries)")
    return missing


def _check_pack_files(entry, root, result, label, base_dirs=None,
                      path_mode="strict"):
    """Pack references that name files must exist, placeholder-free."""
    pack = entry.get("reference_pack") or {}
    if not isinstance(pack, dict):
        return
    bases = list(base_dirs or ([root] if root is not None else []))
    if not bases:
        return
    for field in ("front", "side", "back", "three_quarter",
                  "three-quarter", "close_face", "full_body",
                  "scale_vs_others"):
        value = pack.get(field)
        if not isinstance(value, str) or "/" not in value:
            continue
        before = len(result.failures)
        _check_ref_path(result, label,
                        "main character %s reference pack %s file"
                        % (entry.get("name"), field),
                        value, bases, path_mode)
        if len(result.failures) == before and path_mode == "strict":
            rel = value.split("#")[0]
            for base in bases:
                path = base / rel
                if path.is_file() and _is_placeholder(
                        path.read_text(encoding="utf-8",
                                       errors="ignore")):
                    result.fail("%s main character %s reference pack "
                                "%s still holds TODO/EXAMPLE "
                                "placeholders: %s"
                                % (label, entry.get("name"), field,
                                   value))
                    break


def _check_reference_registries(result, label, place_entries,
                                character_entries, needed_characters,
                                base_dirs=(), planned_places=None,
                                library_complete=None,
                                needed_views=None, used_places=None,
                                path_mode="strict"):
    """Validate place registry + character packs; return lookup maps."""
    place_by_id, character_by_name = {}, {}
    if place_entries is None:
        result.fail("%s has no place registry (places list or "
                    "places/registry.json); place reference sheets "
                    "come before generation" % label)
    elif not isinstance(place_entries, list) or not place_entries:
        result.fail("%s place registry must be a non-empty list of "
                    "places with locked reference sheets" % label)
    else:
        for entry in place_entries:
            if not isinstance(entry, dict):
                result.fail("%s place registry entry must be an object, "
                            "not %r" % (label, entry))
                continue
            place_id = entry.get("place_id") or entry.get("id")
            if not place_id:
                result.fail("%s place registry entry has no place_id"
                            % label)
                continue
            if place_id in place_by_id:
                result.fail("%s place registry has duplicate place_id %s"
                            % (label, place_id))
            place_by_id[place_id] = entry
            sheet = entry.get("sheet") or entry.get("reference_sheet")
            if not _meaningful_ref(sheet):
                result.fail("%s place %s has no meaningful reference "
                            "sheet in the place registry; place "
                            "sheets first" % (label, place_id))
            else:
                _check_ref_path(result, label,
                                "place %s reference sheet" % place_id,
                                sheet, base_dirs, path_mode)
            if entry.get("status") != "locked":
                result.fail("%s place %s sheet status %r is not locked; "
                            "place sheets lock before generation"
                            % (label, place_id, entry.get("status")))
            if not _is_int(entry.get("version")) \
                    or entry.get("version", 0) < 1:
                result.fail("%s place %s needs a sheet version (whole "
                            "number >= 1)" % (label, place_id))
            if _is_placeholder(entry):
                result.fail("%s place %s registry entry still holds "
                            "TODO/EXAMPLE placeholders" % (label, place_id))
            if not _distinct_meaningful(entry.get("fixed_elements")):
                result.fail("%s place %s needs fixed_elements "
                            "(distinct meaningful background elements "
                            "that define the place); panel elements "
                            "must trace to them" % (label, place_id))
            for field in ("detail_elements", "details",
                          "registered_elements", "background_details"):
                if entry.get(field) is not None and not \
                        _distinct_meaningful(entry.get(field)):
                    result.fail("%s place %s %s must be distinct "
                                "meaningful registered elements"
                                % (label, place_id, field))
            if not _distinct_meaningful(_situation_names(entry)):
                result.fail("%s place %s needs registered situations "
                            "(situations list); panel/shot situation "
                            "must match one" % (label, place_id))
            missing_library = _place_library_missing(
                entry, (needed_views or {}).get(place_id, ()))
            if missing_library:
                result.fail("%s place %s library incomplete: %s; "
                            "complete the place/background library "
                            "for the entire story before episode "
                            "production" % (label, place_id,
                                            ", ".join(missing_library)))
            library = entry.get("library") or {}
            if isinstance(library, dict):
                refs = [library.get("top_view_map"),
                        library.get("interior"), library.get("exterior"),
                        library.get("day_variant"),
                        library.get("night_variant")]
                refs += library.get("close_ups") or []
                refs += library.get("angle_views") or []
                refs += library.get("situation_stills") or []
                for ref in refs:
                    value = _library_value(ref, allow_na=True)
                    if value and value != "na":
                        _check_ref_path(
                            result, label,
                            "place %s library reference" % place_id,
                            value, base_dirs, path_mode)
    if planned_places is None:
        if place_entries:
            result.fail("%s has no planned_places; list every "
                        "background/room for the entire story and "
                        "complete the place library before panels"
                        % label)
    elif not isinstance(planned_places, list) or not planned_places:
        result.fail("%s planned_places must list every background/"
                    "room for the entire story" % label)
    else:
        if len(planned_places) != len(set(map(str, planned_places))):
            result.fail("%s planned_places has duplicates" % label)
        for place_id in planned_places:
            if not _meaningful(place_id) \
                    or place_id not in place_by_id:
                result.fail("%s planned place %r has no place "
                            "registry entry; the place library must "
                            "be complete for planned places before "
                            "episode production" % (label, place_id))
        for place_id in sorted(used_places or ()):
            if place_id not in planned_places:
                result.fail("%s place %r is used by a panel/shot but "
                            "is not in planned_places; planned_places "
                            "must cover every place used"
                            % (label, place_id))
    if library_complete is not True and place_entries:
        result.fail("%s place library is not marked complete "
                    "(place_library_complete: true); all backgrounds/"
                    "rooms for the entire story come before episode "
                    "production" % label)
    if character_entries is None:
        if needed_characters:
            result.fail("%s has no character registry; main-character "
                        "reference packs come before generation" % label)
    elif not isinstance(character_entries, list) \
            or not character_entries:
        result.fail("%s character registry must be a non-empty list"
                    % label)
    else:
        mains = 0
        for entry in character_entries:
            if not isinstance(entry, dict):
                result.fail("%s character registry entry must be an "
                            "object, not %r" % (label, entry))
                continue
            name = entry.get("name")
            if not name:
                result.fail("%s character registry entry has no name"
                            % label)
                continue
            if name in character_by_name:
                result.fail("%s character registry has duplicate name %s"
                            % (label, name))
            character_by_name[name] = entry
            # One canonical character row everywhere: shared registry
            # rows and embedded plan rows carry the same fields.
            missing_row = [f for f in REGISTRY_FIELDS
                           if not entry.get(f)]
            if missing_row:
                result.fail("%s character %s registry entry is "
                            "missing: %s; character rows use one "
                            "canonical schema (%s) in the shared "
                            "registry and in embedded plan "
                            "characters[] alike"
                            % (label, name, ", ".join(missing_row),
                               ", ".join(REGISTRY_FIELDS)))
            sheet = entry.get("sheet")
            if sheet is not None:
                if not _meaningful_ref(sheet):
                    result.fail("%s character %s sheet %r is not a "
                                "meaningful reference"
                                % (label, name, sheet))
                else:
                    _check_ref_path(result, label,
                                    "character %s sheet" % name,
                                    sheet, base_dirs, path_mode)
            if _is_main_character(entry):
                mains += 1
                missing = _pack_missing(entry.get("reference_pack"))
                if missing:
                    result.fail("%s main character %s reference pack "
                                "missing: %s; complete the pack in the "
                                "shared workspace before generation"
                                % (label, name, ", ".join(missing)))
                elif _is_placeholder(entry.get("reference_pack")):
                    result.fail("%s main character %s reference pack "
                                "still holds TODO/EXAMPLE placeholders"
                                % (label, name))
                _check_pack_files(entry, None, result, label,
                                  base_dirs=base_dirs,
                                  path_mode=path_mode)
            elif isinstance(entry.get("reference_pack"), dict):
                pack = entry["reference_pack"]
                expressions = _pack_value(pack, "expressions",
                                          "expression_set")
                if expressions is not None and not \
                        _distinct_meaningful(expressions):
                    result.fail("%s character %s pack expressions "
                                "must be distinct meaningful names"
                                % (label, name))
        if needed_characters and not mains:
            result.fail("%s character registry flags no main character "
                        "(main: true or lead role) with a reference pack"
                        % label)
    return place_by_id, character_by_name


def _parse_ref(ref):
    """(base, version_or_None, anchor) for 'Name@v1#front' style refs."""
    text = str(ref).strip()
    base, _, anchor = text.partition("#")
    version = None
    match = re.search(r"@v(\d+)$", base)
    if match:
        version = int(match.group(1))
        base = base[:match.start()]
    return base, version, anchor


def _is_dump_all(ref):
    text = str(ref).strip().lower()
    return text in ("all", "*") or any(marker in text
                                       for marker in DUMP_ALL_MARKERS)


def _why_is_specific(why, subject, view, extra=()):
    """A why must name what this reference does in this frame;
    'consistency in general' and friends fail."""
    if not _meaningful(why, 8):
        return False
    words = _norm(why).split()
    if words and all(word in GENERIC_WHY_WORDS for word in words):
        return False
    haystack = " " + _norm(why) + " "
    needles = [_norm(subject), _norm(view)] + [_norm(x) for x in extra]
    needles += ["focal", "face", "signature", "scale", "route", "map",
                "layout", "situation", "visible", "shown", "frame",
                "angle", "expression", "outfit", "landmark",
                "entrance", "background element", "view shown"]
    return any(needle and needle in haystack for needle in needles)


def _character_ref_valid(ref, name, entry, view, expression=None):
    pack = (entry or {}).get("reference_pack") or {}
    if not isinstance(pack, dict):
        pack = {}
    field = view.replace("-", "_")
    pack_ref = _pack_value(pack, field, view)
    if pack_ref and str(ref) == str(pack_ref):
        return True
    base, version, anchor = _parse_ref(ref)
    if version is not None and version != (entry or {}).get("version"):
        return False
    bases = {name, str((entry or {}).get("sheet") or "")}
    if pack_ref:
        bases.add(str(pack_ref).split("#")[0])
    if base not in bases:
        return False
    anchors = {view, _norm(view)}
    if expression:
        anchors |= {_norm(expression), "expression-" + _norm(expression),
                    view + "-" + _norm(expression)}
    anchors |= {"signature", "scale", "close-face", "full-body"}
    return _norm(anchor) in {_norm(a) for a in anchors} and bool(anchor)


def _place_ref_valid(ref, place_id, entry, view):
    library = (entry or {}).get("library") or {}
    if not isinstance(library, dict):
        library = {}
    candidates = []
    for key in ("top_view_map", "interior", "exterior", "day_variant",
                "night_variant"):
        value = _library_value(library.get(key), allow_na=True)
        if value and value != "na":
            candidates.append(value)
    for key in ("close_ups", "angle_views", "situation_stills"):
        for item in library.get(key) or []:
            value = _library_value(item, allow_na=True)
            if value and value != "na":
                candidates.append(value)
    if str(ref) in candidates:
        return True
    base, version, anchor = _parse_ref(ref)
    if version is not None and version != (entry or {}).get("version"):
        return False
    bases = {place_id, str((entry or {}).get("sheet") or "")}
    bases |= {c.split("#")[0] for c in candidates}
    if base not in bases or not anchor:
        return False
    anchor_norm = _norm(anchor)
    if view in ("top-view-map", "map"):
        return anchor_norm in ("top view map", "map", "top view")
    if view.startswith("situation"):
        return anchor_norm.startswith("situation") and (
            anchor_norm == "situation still"
            or _trace_match(anchor_norm.replace("situation", "", 1),
                            _situation_names(entry)))
    tokens = set(view.split("-"))
    return anchor_norm == _norm(view) or bool(
        tokens & set(anchor_norm.split()))


def _check_legacy_refs(item, where, kind, characters, place_id, entry,
                       character_by_name, result):
    """Legacy *_attached fields are policed, not trusted: only the
    minimal selected in-frame refs, at the registry version, never
    dump-all or off-frame."""
    place_ref = item.get("place_reference_attached")
    if place_ref is None:
        place_ref = item.get("place_ref_attached")
    if not place_ref or not isinstance(place_ref, str):
        result.fail("%s has no place_reference_attached legacy ref; "
                    "list only the minimal selected place view at "
                    "the registry version (%s@v<version>)"
                    % (where, place_id or "place_id"))
    elif _is_dump_all(place_ref):
        result.fail("%s place_reference_attached %r is dump-all; "
                    "select only the place view shown"
                    % (where, place_ref))
    elif place_id and entry is not None:
        base, version, _anchor = _parse_ref(place_ref)
        sheet = entry.get("sheet") or entry.get("reference_sheet")
        if base not in (place_id, sheet) or (
                version is not None
                and version != entry.get("version")):
            result.fail("%s place_reference_attached %r does not "
                        "match place_id %r at registry version %r; "
                        "the version must match the registry"
                        % (where, place_ref, place_id,
                           entry.get("version")))
    attached = item.get("character_references_attached")
    if attached is None:
        attached = item.get("character_refs_attached")
    if not isinstance(attached, list):
        result.fail("%s has no character_references_attached legacy "
                    "list; list only the minimal selected refs for "
                    "characters in frame" % where)
        attached = []
    if len(attached) > max(0, 2 * len(characters)):
        result.fail("%s character_references_attached lists %d refs "
                    "for %d character(s) in frame; that is dump-all, "
                    "select minimal sufficient refs"
                    % (where, len(attached), len(characters)))
    if len(attached) != len(set(map(str, attached))):
        result.fail("%s character_references_attached has duplicates"
                    % where)
    anchors_by_character = {}
    covered = set()
    for ref in attached:
        if not isinstance(ref, str) or _is_dump_all(ref):
            result.fail("%s character_references_attached %r is "
                        "dump-all or not a reference; select only "
                        "minimal in-frame refs" % (where, ref))
            continue
        base, version, anchor = _parse_ref(ref)
        owner = None
        for name, char_entry in character_by_name.items():
            if base in (name, (char_entry or {}).get("sheet")):
                owner = name
                break
        if owner is None:
            result.fail("%s character_references_attached %r does "
                        "not trace to a registered character"
                        % (where, ref))
            continue
        if owner not in characters:
            result.fail("%s character_references_attached %r is "
                        "off-frame (%s is not in frame); select only "
                        "in-frame refs" % (where, ref, owner))
            continue
        char_entry = character_by_name.get(owner) or {}
        if version is not None and version != char_entry.get("version"):
            result.fail("%s character_references_attached %r version "
                        "does not match the registry version %r for %s"
                        % (where, ref, char_entry.get("version"), owner))
        if anchor and _norm(anchor) not in {
                _norm(v) for v in CHARACTER_VIEWS} | {
                "signature", "scale"}:
            result.fail("%s character_references_attached %r anchor "
                        "is not a pack angle/signature/scale reference"
                        % (where, ref))
        anchors_by_character.setdefault(owner, set()).add(_norm(anchor))
        covered.add(owner)
    for owner, anchors in anchors_by_character.items():
        if len(anchors) > 2:
            result.fail("%s character %s legacy refs list %d angles; "
                        "that is dump-all, select the angle shown "
                        "(plus at most one focal/signature/scale ref)"
                        % (where, owner, len(anchors)))
    for name in characters:
        if name not in covered:
            result.fail("%s character %s in frame is missing from "
                        "character_references_attached; list only "
                        "the minimal selected ref for in-frame "
                        "characters" % (where, name))
    sheets = item.get("sheets_attached")
    if sheets is not None:
        if not isinstance(sheets, list):
            result.fail("%s sheets_attached must list only in-frame "
                        "character sheets" % where)
        else:
            if len(sheets) > len(characters):
                result.fail("%s sheets_attached lists %d sheets for "
                            "%d character(s) in frame; that is "
                            "dump-all" % (where, len(sheets),
                                          len(characters)))
            for ref in sheets:
                if not isinstance(ref, str) or _is_dump_all(ref):
                    result.fail("%s sheets_attached %r is dump-all; "
                                "list only in-frame sheets"
                                % (where, ref))
                    continue
                base, version, _anchor = _parse_ref(ref)
                owner = next((name for name, char_entry
                              in character_by_name.items()
                              if base in (name, (char_entry or {})
                                          .get("sheet"))), None)
                if owner is None or owner not in characters:
                    result.fail("%s sheets_attached %r is off-frame "
                                "or unregistered; list only in-frame "
                                "character sheets" % (where, ref))
                elif version is not None and version != (
                        character_by_name.get(owner) or {}).get(
                            "version"):
                    result.fail("%s sheets_attached %r version does "
                                "not match the registry version for %s"
                                % (where, ref, owner))


def _check_place_items(items, kind, place_by_id, character_by_name,
                       result, label):
    """One sequence (panels, or shots): place/situation/background/
    state/selection checks per item, state tracked per place. A
    missing place_state fails that item but never skips the
    selection/transition checks or invents a teleport."""
    last_state = {}
    prev_place = None
    for entry_id, entry in place_by_id.items():
        state = entry.get("state") or entry.get("default_state")
        if isinstance(state, dict):
            last_state[entry_id] = state
    for index, item in enumerate(items, 1):
        if not isinstance(item, dict):
            result.fail("%s %s %d must be an object naming place_id, "
                        "situation, and background elements"
                        % (label, kind, index))
            continue
        item_id = item.get("id") or item.get("shot_id") \
            or item.get("clip") or index
        where = "%s %s %s" % (label, kind, item_id)
        place_id = item.get("place_id")
        entry = place_by_id.get(place_id) if place_id else None
        if not place_id:
            result.fail("%s has no place_id; every %s names its place"
                        % (where, kind))
        elif entry is None:
            result.fail("%s place_id %r has no place registry entry / "
                        "reference sheet; register and lock the place "
                        "sheet before generation" % (where, place_id))
        if not item.get("situation"):
            result.fail("%s has no situation; name what is happening "
                        "in this place in this %s" % (where, kind))
        elif entry is not None and not _situation_matches(item, entry):
            result.fail("%s situation %r does not match a registered "
                        "situation for place %s (%s); register the "
                        "situation in the place registry or fix the "
                        "%s" % (where, item.get("situation"), place_id,
                                ", ".join(_situation_names(entry))
                                or "none registered", kind))
        angle = item.get("angle") or item.get("camera_angle") \
            or item.get("camera")
        if not ((_norm(angle) == "none" and item.get("type") == "H")
                or _meaningful(angle)):
            result.fail("%s has no angle; every %s names its "
                        "angle/camera (angle 'none' only for an H "
                        "white-bubble panel)" % (where, kind))
        elements = item.get("background_elements")
        element_names = []
        if not isinstance(elements, list) or not elements:
            result.fail("%s has no background_elements; list the "
                        "visible background elements, each with its "
                        "relevance (nothing irrelevant in background)"
                        % where)
            elements = []
        for element in elements:
            if not isinstance(element, dict):
                result.fail("%s background element %r has no "
                            "relevance reason; use {element, "
                            "relevance}" % (where, element))
                continue
            name = element.get("element") or element.get("name") \
                or element.get("item")
            relevance = element.get("relevance") \
                or element.get("relevance_reason") \
                or element.get("reason") or element.get("why")
            if not name:
                result.fail("%s background element has no element name"
                            % where)
            else:
                element_names.append(str(name))
            if element.get("relevant") is False \
                    or not _meaningful_reason(relevance) \
                    or str(relevance).strip().lower() \
                    in IRRELEVANT_RELEVANCE \
                    or str(relevance).strip().lower().startswith(
                        ("irrelevant", "random")):
                result.fail("%s background element %r is marked "
                            "irrelevant/random or has no meaningful "
                            "relevance reason (relevance %r); "
                            "nothing irrelevant in background, "
                            "remove it or justify it in words"
                            % (where, name, relevance))
            elif name and entry is not None:
                white_void = "white void" in _norm(name) or \
                    "white space" in _norm(name)
                if white_void and (item.get("type") == "H"
                                   or item.get("shot") == "none"):
                    pass  # form void, not a place element
                elif not _registered_element_match(
                        name, _place_trace_names(entry)):
                    result.fail("%s background element %r does not "
                                "trace to place %s fixed_elements/"
                                "detail registry (%s); name the "
                                "registered element in full (exact "
                                "or whole words), register it there, "
                                "or remove it"
                                % (where, name, place_id,
                                   ", ".join(_place_trace_names(entry))))
        if kind != "panel" and "characters" not in item \
                and not item.get("character"):
            result.fail("%s does not name its characters; every shot "
                        "names who is in it (empty list if nobody)"
                        % where)
        characters = item.get("characters")
        if characters is None and item.get("character"):
            characters = [item["character"]]
        if characters is None:
            characters = []
        if not isinstance(characters, list):
            result.fail("%s characters must be a list of names" % where)
            characters = []
        if len(characters) != len(set(map(str, characters))):
            result.fail("%s characters lists duplicates %r; name each "
                        "character in frame once" % (where, characters))
            characters = list(dict.fromkeys(characters))
        for name in characters:
            if character_by_name and name not in character_by_name:
                result.fail("%s character %s has no character "
                            "registry entry / reference pack"
                            % (where, name))
        _check_legacy_refs(item, where, kind, characters, place_id,
                           entry, character_by_name, result)
        state = item.get("place_state") or item.get("state")
        reason = item.get("story_beat") or item.get("change_reason") \
            or item.get("place_change_reason")
        state_ok = isinstance(state, dict)
        if not state_ok:
            result.fail("%s has no place_state {%s}; the place stays "
                        "consistent unless a story beat changes it"
                        % (where, ", ".join(PLACE_STATE_FIELDS)))
            state = {}
        else:
            missing_state = [f for f in PLACE_STATE_FIELDS
                             if state.get(f) in (None, "", [])]
            if missing_state:
                result.fail("%s place_state is missing: %s"
                            % (where, ", ".join(missing_state)))
            declared_change = item.get("place_state_change") \
                or item.get("state_change")
            previous = last_state.get(place_id) if place_id else None
            changed = []
            if isinstance(previous, dict):
                changed = [f for f in PLACE_STATE_FIELDS
                           if f in previous and f in state
                           and previous[f] != state[f]]
            if (changed or declared_change) and not reason:
                result.fail("%s place %s state changes (%s) without a "
                            "story_beat/change_reason; place stays "
                            "consistent unless the story beat changes it"
                            % (where, place_id,
                               ", ".join(changed) or "declared change"))
            elif (changed or declared_change) \
                    and not _meaningful_story_beat(reason):
                result.fail("%s place %s state changes (%s) with "
                            "story_beat/change_reason %r that does "
                            "not name the change; name the meaningful "
                            "story beat that changes it (not 'x', "
                            "'stuff', or 'change')"
                            % (where, place_id,
                               ", ".join(changed) or "declared change",
                               reason))
            if place_id:
                last_state[place_id] = state

        # Minimal sufficient reference selection, never dump-all.
        selection = item.get("reference_selection")
        if not isinstance(selection, list) or not selection:
            result.fail("%s has no reference_selection; select the "
                        "minimal sufficient references (only in-frame "
                        "characters, the place view shown, relevant "
                        "props) and name a specific why each"
                        % where)
            selection = []
        cap = min(MAX_REFERENCE_SELECTION,
                  max(3, 2 * len(characters) + 3))
        if len(selection) > cap:
            result.fail("%s reference_selection has %d references, "
                        "over the cap of %d for %d character(s) in "
                        "frame; select minimal sufficient references, "
                        "never dump-all" % (where, len(selection), cap,
                                            len(characters)))
        prop_names = element_names + [str(x) for x in
                                      state.get("props") or []] \
            if isinstance(state.get("props"), list) else element_names
        seen_characters, seen_place, seen_props = {}, 0, set()
        for sel in selection:
            if not isinstance(sel, dict):
                result.fail("%s reference_selection entry %r must be "
                            "{ref, kind, subject, view, why}"
                            % (where, sel))
                continue
            ref = str(sel.get("ref") or "")
            kind_sel = sel.get("kind")
            subject = sel.get("subject")
            view = str(sel.get("view") or sel.get("angle") or "")
            view_norm = view.lower().replace("_", "-").replace(" ", "-")
            why = sel.get("why") or sel.get("reason")
            if not ref or not subject:
                result.fail("%s reference_selection entry needs ref "
                            "and subject" % where)
            if not view_norm:
                result.fail("%s selected reference %r has no view/"
                            "angle; select the angle/view shown"
                            % (where, ref))
            if not why:
                result.fail("%s selected reference %r has no why; "
                            "name why this reference is needed in "
                            "this %s" % (where, ref, kind))
            elif not _why_is_specific(
                    why, subject, view,
                    extra=[sel.get("expression"), sel.get("outfit"),
                           place_id]):
                result.fail("%s selected reference %r why %r is "
                            "generic; name the specific in-frame "
                            "need (angle/expression/outfit/view/"
                            "element shown), not consistency in "
                            "general" % (where, ref, why))
            if _is_dump_all(ref):
                result.fail("%s reference_selection %r is dump-all; "
                            "select only the minimal sufficient "
                            "references for this %s" % (where, ref, kind))
            if kind_sel == "character":
                if subject not in characters:
                    result.fail("%s selected character reference %s is "
                                "not in frame (characters: %s); "
                                "selected refs must be in frame"
                                % (where, subject,
                                   ", ".join(map(str, characters))
                                   or "none"))
                seen_characters.setdefault(subject, []).append(sel)
                if view_norm not in CHARACTER_VIEWS:
                    result.fail("%s character %s selected view %r is "
                                "not a pack angle %s; select the "
                                "angle shown" % (where, subject, view,
                                                 sorted(CHARACTER_VIEWS)))
                char_entry = character_by_name.get(subject) or {}
                pack = char_entry.get("reference_pack") or {}
                if not isinstance(pack, dict):
                    pack = {}
                expression = sel.get("expression")
                if expression:
                    expressions = _pack_value(pack, "expressions",
                                              "expression_set") or []
                    if _norm(expression) not in {
                            _norm(e) for e in expressions}:
                        result.fail("%s character %s expression %r "
                                    "is not in the reference pack "
                                    "expressions (%s)"
                                    % (where, subject, expression,
                                       ", ".join(map(str, expressions))
                                       or "no pack"))
                outfit = sel.get("outfit")
                if outfit:
                    outfits = _pack_value(pack, "outfit_variants",
                                          "outfits",
                                          "wardrobe_variants") or []
                    if isinstance(outfits, str):
                        outfits = [outfits]
                    if not _trace_match(outfit, outfits):
                        result.fail("%s character %s outfit %r is "
                                    "not a pack outfit variant (%s)"
                                    % (where, subject, outfit,
                                       ", ".join(map(str, outfits))
                                       or "no pack"))
                if ref and subject in character_by_name and not \
                        _character_ref_valid(ref, subject, char_entry,
                                             view_norm, expression):
                    result.fail("%s character %s selection ref %r "
                                "does not trace to the pack at the "
                                "registry version for view %r"
                                % (where, subject, ref, view))
            elif kind_sel == "place":
                seen_place += 1
                if subject != place_id:
                    result.fail("%s selected place reference %s is "
                                "not the place shown (%s); selected "
                                "refs must be in frame/place"
                                % (where, subject, place_id))
                if ref and entry is not None and not _place_ref_valid(
                        ref, place_id, entry, view_norm):
                    result.fail("%s place selection ref %r does not "
                                "trace to the place library/sheet at "
                                "the registry version for view %r"
                                % (where, ref, view))
                if view_norm in ("top-view-map", "map",
                                 "situation-still") or \
                        view_norm.startswith("situation-"):
                    if not any(word in _norm(why) for word in
                               ("map", "route", "layout", "situation",
                                "landmark", "entrance")):
                        result.fail("%s place selection view %r why "
                                    "must name the map/route/layout "
                                    "or situation need"
                                    % (where, view))
                else:
                    if not ({"interior", "exterior"} & set(
                            view_norm.split("-"))) or not (
                            {"day", "night"} & set(
                                view_norm.split("-"))):
                        result.fail("%s place selection view %r must "
                                    "name the view shown: interior/"
                                    "exterior and day/night variant "
                                    "(or top-view-map/situation-still)"
                                    % (where, view))
                    when = str(state.get("time") or "").lower()
                    expected = "night" if any(
                        w in when for w in ("night", "dusk",
                                            "evening")) else "day" \
                        if any(w in when for w in
                               ("day", "morning", "noon",
                                "afternoon")) else None
                    if expected and expected not in view_norm:
                        result.fail("%s place selection view %r is "
                                    "not the needed %s variant for "
                                    "time %r" % (where, view, expected,
                                                 state.get("time")))
                    library = (entry or {}).get("library") or {}
                    for token in ("interior", "exterior"):
                        if token in view_norm and _library_value(
                                library.get(token), allow_na=True) in (
                                None, "na"):
                            result.fail("%s place %s needs the %s "
                                        "variant but the place "
                                        "library has none; complete "
                                        "the library before production"
                                        % (where, place_id, token))
                    for token in ("day", "night"):
                        if token in view_norm and not _library_value(
                                library.get(token + "_variant")):
                            result.fail("%s place %s needs the %s "
                                        "variant but the place "
                                        "library has none; a planned/"
                                        "used variant must exist "
                                        "before production"
                                        % (where, place_id, token))
            elif kind_sel == "prop":
                if _norm(subject) in seen_props:
                    result.fail("%s prop %s selected more than once; "
                                "one reference is minimal sufficient"
                                % (where, subject))
                seen_props.add(_norm(subject))
                if not _trace_match(subject, prop_names):
                    result.fail("%s selected prop reference %s is not "
                                "in frame/place (visible elements: "
                                "%s)" % (where, subject,
                                         ", ".join(element_names)))
                base, version, anchor = _parse_ref(ref)
                library = (entry or {}).get("library") or {}
                close_bases = {str(c).split("#")[0] for c in
                               library.get("close_ups") or []
                               if isinstance(c, str)}
                if ref and base not in ({place_id} | close_bases) \
                        and not _trace_match(base, [subject]):
                    result.fail("%s prop selection ref %r does not "
                                "trace to place %s library close-ups"
                                % (where, ref, place_id))
                elif anchor and not _trace_match(
                        anchor, [subject] + prop_names) and \
                        _norm(anchor) not in ("close up", "detail"):
                    result.fail("%s prop selection ref %r does not "
                                "name the prop shown (%s)"
                                % (where, ref, subject))
            else:
                result.fail("%s reference_selection kind %r must be "
                            "character, place, or prop"
                            % (where, kind_sel))
        for subject, sels in seen_characters.items():
            if item.get("shot") in ("close", "ecu") and not any(
                    s.get("expression") for s in sels):
                result.fail("%s character %s close shot selection "
                            "needs the expression reference shown"
                            % (where, subject))
            if len(sels) > 2:
                result.fail("%s character %s selected %d times; that "
                            "is dump-all, select the angle shown "
                            "(plus at most one focal face/signature/"
                            "scale ref)" % (where, subject, len(sels)))
            elif len(sels) == 2:
                views = [str(s.get("view") or "").lower()
                         .replace("_", "-").replace(" ", "-")
                         for s in sels]
                justified = any(
                    view in ("close-face", "full-body")
                    or any(word in _norm(s.get("why")) for word in
                           ("focal", "face", "signature", "scale"))
                    for s, view in zip(sels, views))
                if len(set(views)) < 2 or not justified:
                    result.fail("%s character %s selected twice "
                                "without a focal face/signature/"
                                "scale need; one reference at the "
                                "needed angle/expression is minimal "
                                "sufficient" % (where, subject))
        if seen_place > 1:
            result.fail("%s place selected %d times; one place view "
                        "is minimal sufficient" % (where, seen_place))
        for name in characters:
            if name not in seen_characters:
                result.fail("%s character %s in frame has no "
                            "reference_selection entry at the needed "
                            "angle/expression" % (where, name))
        if place_id and not seen_place:
            result.fail("%s place %s has no reference_selection entry "
                        "for the view shown" % (where, place_id))
        # Movement follows the map: no teleport between places.
        if prev_place and place_id and place_id != prev_place:
            transition = item.get("transition")
            if not isinstance(transition, dict):
                result.fail("%s place changes %s -> %s with no "
                            "transition; movement follows map routes/"
                            "landmarks with an establishing beat, "
                            "never teleport" % (where, prev_place,
                                                place_id))
            else:
                if not transition.get("from") \
                        or not transition.get("to"):
                    result.fail("%s transition %s -> %s must name "
                                "from and to explicitly"
                                % (where, prev_place, place_id))
                elif transition.get("from") != prev_place \
                        or transition.get("to") != place_id:
                    result.fail("%s transition %r -> %r does not "
                                "match place change %s -> %s"
                                % (where, transition.get("from"),
                                   transition.get("to"), prev_place,
                                   place_id))
                known = []
                for pid in (prev_place, place_id):
                    known += _place_trace_names(place_by_id.get(pid))
                route = transition.get("route")
                if not _meaningful(route, 15):
                    result.fail("%s transition %s -> %s has no "
                                "meaningful route; name the map "
                                "route taken" % (where, prev_place,
                                                 place_id))
                elif not (_trace_match(route, [prev_place, place_id])
                          or any(_norm(name) in _norm(route)
                                 for name in known if name)):
                    result.fail("%s transition route %r does not "
                                "trace to the place maps (%s -> %s, "
                                "landmarks %s); movement follows "
                                "the map, not a teleport"
                                % (where, route, prev_place, place_id,
                                   ", ".join(known)))
                landmarks = transition.get("landmarks")
                if not isinstance(landmarks, list) or not landmarks:
                    result.fail("%s transition %s -> %s names no "
                                "landmarks from the place maps"
                                % (where, prev_place, place_id))
                else:
                    if len(landmarks) != len(set(map(
                            lambda x: _norm(x), landmarks))):
                        result.fail("%s transition landmarks %r has "
                                    "duplicates" % (where, landmarks))
                    for mark in landmarks:
                        if not _meaningful(mark) or not _trace_match(
                                mark, known):
                            result.fail("%s transition landmarks %r "
                                        "do not match the place "
                                        "maps/fixed elements %s; "
                                        "movement follows the map, "
                                        "not a teleport"
                                        % (where, landmarks, known))
                            break
                beat = transition.get("establishing_beat")
                if not (beat or transition.get("establishing") is True
                        or item.get("establishing_shot") is True):
                    result.fail("%s transition %s -> %s has no "
                                "establishing beat for the new place"
                                % (where, prev_place, place_id))
                elif beat and not _meaningful(beat, 10):
                    result.fail("%s transition %s -> %s establishing "
                                "beat %r is not meaningful; name "
                                "the establishing view of %s"
                                % (where, prev_place, place_id, beat,
                                   place_id))
        if place_id:
            prev_place = place_id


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
    if length_class is not None and (not isinstance(length_class, str)
            or length_class not in LENGTH_CLASSES):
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


def _resolve_embedded_registries(plan, result, label, place_entries,
                                 character_entries, planned_places,
                                 library_complete):
    """Shared registries win: embedded copies in an episode plan must
    not shadow places//characters/ to bypass the shared gates. Runs
    even when the plan has no panel/shot detail yet, so an
    episode-plan with only embedded places/characters cannot slip
    past. Returns the entries/planned/library values to check with
    (embedded ones only for a standalone plan)."""
    embedded_places = _entries_from(plan, "places", "place_registry")
    if embedded_places is not None \
            and not isinstance(embedded_places, list):
        result.fail("%s embedded place registry must be a list of "
                    "place rows, not %r; shared registry wins"
                    % (label, embedded_places))
        embedded_places = None
    if place_entries is not None and embedded_places is not None:
        shared = {e.get("place_id") or e.get("id"): e
                  for e in place_entries if isinstance(e, dict)} \
            if isinstance(place_entries, list) else {}
        for entry in embedded_places:
            if not isinstance(entry, dict):
                result.fail("%s embedded place registry entry %r "
                            "must be an object; shared registry wins"
                            % (label, entry))
                continue
            pid = entry.get("place_id") or entry.get("id")
            if pid not in shared:
                result.fail("%s embedded place registry entry %r "
                            "shadows the shared place registry "
                            "(not registered there); shared "
                            "registry wins, register it in "
                            "shared places/" % (label, pid))
            elif any(entry.get(field) != shared[pid].get(field)
                     for field in ("version", "status", "sheet",
                                   "fixed_elements", "situations",
                                   "library")
                     if field in entry):
                result.fail("%s embedded place registry entry %s "
                            "does not match the shared registry; "
                            "shared registry wins, remove the "
                            "embedded copy" % (label, pid))
    elif embedded_places is not None:
        place_entries = embedded_places
    embedded_characters = _entries_from(plan, "characters",
                                        "character_registry")
    if embedded_characters is not None \
            and not isinstance(embedded_characters, list):
        result.fail("%s embedded character registry must be a list "
                    "of character rows, not %r; shared registry wins"
                    % (label, embedded_characters))
        embedded_characters = None
    if character_entries is not None \
            and embedded_characters is not None:
        shared = {e.get("name"): e for e in character_entries
                  if isinstance(e, dict)} \
            if isinstance(character_entries, list) else {}
        for entry in embedded_characters:
            if not isinstance(entry, dict):
                result.fail("%s embedded character registry entry "
                            "%r must be an object; shared registry "
                            "wins" % (label, entry))
                continue
            name = entry.get("name")
            if name not in shared:
                result.fail("%s embedded character registry entry "
                            "%r shadows the shared character "
                            "registry (not registered there); "
                            "shared registry wins, register it "
                            "in shared characters/"
                            % (label, name))
            elif any(entry.get(field) != shared[name].get(field)
                     for field in ("version", "status", "sheet",
                                   "role", "identity_block",
                                   "palette", "voice",
                                   "reference_pack")
                     if field in entry):
                result.fail("%s embedded character registry "
                            "entry %s does not match the shared "
                            "registry; shared registry wins, "
                            "remove the embedded copy"
                            % (label, name))
    elif embedded_characters is not None:
        character_entries = embedded_characters
    if planned_places is not None \
            and plan.get("planned_places") is not None:
        if not isinstance(plan["planned_places"], list) \
                or not isinstance(planned_places, list) \
                or set(map(str, plan["planned_places"])) != \
                set(map(str, planned_places)):
            result.fail("%s planned_places %r does not match the "
                        "shared place registry %r; shared "
                        "registry wins"
                        % (label, plan.get("planned_places"),
                           planned_places))
    elif plan.get("planned_places") is not None and \
            planned_places is None:
        planned_places = plan.get("planned_places")
    if library_complete is not None and \
            plan.get("place_library_complete") is not None and \
            plan.get("place_library_complete") is not library_complete:
        result.fail("%s place_library_complete %r does not match "
                    "the shared place registry %r; shared registry "
                    "wins" % (label,
                              plan.get("place_library_complete"),
                              library_complete))
    elif plan.get("place_library_complete") is not None and \
            library_complete is None:
        library_complete = plan.get("place_library_complete")
    return (place_entries, character_entries, planned_places,
            library_complete)


def _check_form_plan(plan, result, label="segment plan",
                     place_entries=None, character_entries=None,
                     base_dirs=(), planned_places=None,
                     library_complete=None, path_mode="strict"):
    """Anti-stiff + place/character-reference checks on panels_detail
    and on video/animation/generation shots. Returns True if the plan
    had panel detail (shots alone do not satisfy the panel gate).
    Bad types (segments as a number, panels_detail as a number) fail
    in plain words, never with a traceback."""
    if not isinstance(plan, dict):
        result.fail("%s must be a JSON object, not %r"
                    % (label, plan))
        return False
    before = len(result.failures)
    segments = plan.get("segments")
    if segments is not None and not isinstance(segments, list):
        result.fail("%s segments must be a list of segment objects, "
                    "not %r" % (label, segments))
        segments = []
    segments = segments or []
    panels = []
    for seg in segments:
        if not isinstance(seg, dict):
            result.fail("%s segment %r must be an object" % (label, seg))
            continue
        detail = seg.get("panels_detail")
        if detail is not None and not isinstance(detail, list):
            result.fail("%s segment %s panels_detail must be a "
                        "list of panels, not %r"
                        % (label, seg.get("file"), detail))
            detail = []
        detail = detail or []
        if not all(isinstance(x, dict) for x in detail):
            result.fail("%s segment %s panels_detail must be a list of "
                        "panel objects" % (label, seg.get("file")))
        if detail and _is_int(seg.get("panels")) \
                and seg["panels"] != len(detail):
            result.fail("%s segment %s declares %d panels but "
                        "panels_detail has %d; counts are derived, "
                        "not declared" % (label, seg.get("file"),
                                           seg["panels"], len(detail)))
        panels += [x for x in detail if isinstance(x, dict)]
    shots = []
    for key in SHOT_KEYS:
        value = plan.get(key)
        if isinstance(value, list):
            kind = {"video_shots": "video shot",
                    "animation_shots": "video shot",
                    "image_shots": "image shot"}.get(
                        key, "generation shot")
            shots += [(kind, shot) for shot in value]
        elif value is not None:
            result.fail("%s %s must be a list of shots" % (label, key))
    # Shadow check before the no-detail return: an episode plan with
    # embedded places/characters but no panels_detail/shots yet must
    # still fail if the copies shadow the shared registries.
    (place_entries, character_entries, planned_places,
     library_complete) = _resolve_embedded_registries(
        plan, result, label, place_entries, character_entries,
        planned_places, library_complete)
    if not panels and not shots:
        return False
    needed = set()
    for item in panels + [shot for _, shot in shots
                          if isinstance(shot, dict)]:
        if isinstance(item.get("characters"), list):
            needed |= {name for name in item["characters"]
                       if isinstance(name, str)}
    used_places = {item.get("place_id") for item in
                   panels + [shot for _, shot in shots
                             if isinstance(shot, dict)]
                   if item.get("place_id")}
    place_by_id, character_by_name = _check_reference_registries(
        result, label, place_entries, character_entries, needed,
        base_dirs=base_dirs, planned_places=planned_places,
        library_complete=library_complete,
        needed_views=_needed_place_views(
            panels + [shot for _, shot in shots]),
        used_places=used_places, path_mode=path_mode)
    _check_place_items(panels, "panel", place_by_id,
                       character_by_name, result, label)
    for kind in ("video shot", "image shot", "generation shot"):
        _check_place_items([shot for k, shot in shots if k == kind],
                           kind, place_by_id, character_by_name,
                           result, label)
    if not panels:
        return False
    ids = [x.get("id") for x in panels]
    if len(ids) != len(set(map(str, ids))) or None in ids:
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
    elif not isinstance(preset, str) or preset not in FORM_PRESETS:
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
    hook_panels = hook.get("panels")
    if not isinstance(hook_panels, list) or not hook_panels \
            or not all(_is_int(n) for n in hook_panels) \
            or 1 not in hook_panels or min(hook_panels) < 1 \
            or max(hook_panels) > 3:
        result.fail("%s hook panels %r must include panel 1 and stay "
                    "within panels 1-3; the hook lands immediately"
                    % (label, hook_panels))
    if panels and panels[0].get("shot") not in ("wide", "establishing") \
            and panels[0].get("establishing_shot") is not True:
        result.fail("%s first panel %s is not an establishing shot "
                    "(wide/establishing); establish place before "
                    "close-ups" % (label, panels[0].get("id")))
    gap_intents = [x.get("gap_intent", "normal") for x in panels]
    if len(panels) >= 4 and len(set(gap_intents)) < 2:
        result.fail("%s pacing/gutter rhythm uses one gap intent %s; "
                    "vary quick/normal/pause/scene gutters with story "
                    "time" % (label, sorted(set(map(str, gap_intents)))))
    run = 1
    for prev_intent, intent in zip(gap_intents, gap_intents[1:]):
        run = run + 1 if intent == prev_intent else 1
        if run >= 4:
            result.fail("%s pacing/gutter rhythm repeats gap intent "
                        "%s 4+ panels in a row; gutters are story "
                        "time, vary the rhythm" % (label, intent))
            break
    if plan.get("ending") == "cliffhanger":
        cliff = plan.get("cliffhanger")
        if not isinstance(cliff, dict):
            cliff = {}
        if not cliff.get("unresolved") or cliff.get("resolution") is not False:
            result.fail("%s cliffhanger needs unresolved choice/threat "
                        "with resolution false" % label)
        cliff_panels = cliff.get("panels")
        if not isinstance(cliff_panels, list) or not cliff_panels \
                or not all(_is_int(n) for n in cliff_panels) \
                or min(cliff_panels) < len(panels) - 1 \
                or max(cliff_panels) > len(panels):
            result.fail("%s cliffhanger panels %r must sit in the "
                        "last 2 panels of %d; the unresolved beat "
                        "ends the episode" % (label, cliff_panels,
                                              len(panels)))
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
        detail = seg.get("panels_detail") if isinstance(seg, dict) else []
        detail = detail if isinstance(detail, list) else []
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
                result.fail("%s panel %s character %s has no "
                            "sheets_attached entry; list only "
                            "in-frame character sheets at the "
                            "registry version" % (label, pid, c))
        bubbles = x.get("bubbles") or []
        if not isinstance(bubbles, list) or \
                not all(isinstance(b, dict) for b in bubbles):
            result.fail("%s panel %s bubbles must be a list of bubble "
                        "objects" % (label, pid))
            bubbles = [b for b in bubbles if isinstance(b, dict)] \
                if isinstance(bubbles, list) else []
        if len(bubbles) > 3:
            result.fail("%s panel %s has %d bubbles; max 3" % (label, pid, len(bubbles)))
        if len(bubbles) > 1 and [b.get("reading_order")
                                 for b in bubbles
                                 if isinstance(b, dict)] != list(
                                     range(1, len(bubbles) + 1)):
            result.fail("%s panel %s bubbles need reading_order "
                        "1..%d in reading sequence; dialogue order "
                        "must be unambiguous" % (label, pid,
                                                 len(bubbles)))
        panel_words = sum(len(str(b.get("text") or "").split())
                          for b in bubbles if isinstance(b, dict))
        if panel_words > 18:
            result.fail("%s panel %s has %d dialogue words; max 18 "
                        "per panel for readable pacing"
                        % (label, pid, panel_words))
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
            if not str(b.get("text") or "").strip():
                result.fail("%s panel %s bubble has no text" % (label, pid))
            if len(str(b.get("text") or "")) > 80:
                result.fail("%s panel %s bubble over 80 characters; "
                            "split with white for phone readability"
                            % (label, pid))
            if actual_words / max(1, b["lines"] if _is_int(b.get("lines"))
                               and b["lines"] > 0 else 1) > 8:
                result.fail("%s panel %s bubble over 8 words per "
                            "line; narrow lines read faster on phone"
                            % (label, pid))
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
    elif not isinstance(skill_version, str) \
            or skill_version not in SUPPORTED_SKILL_VERSIONS:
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
        proof = proof if isinstance(proof, dict) else {}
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


def _silent_json(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


def _registry_context(series, meta):
    """Place/character entries + roots for plan checks in an episode.
    Silent: _check_places/_check_registry report registry problems."""
    meta = meta or {}
    place_rel = meta.get("place_registry") or "places/registry.json"
    char_rel = meta.get("character_registry") \
        or "characters/registry.json"
    place_data = _silent_json(series / place_rel) \
        if isinstance(place_rel, str) else None
    char_data = _silent_json(series / char_rel) \
        if isinstance(char_rel, str) else None
    roots = [series]
    for rel in (place_rel, char_rel):
        if isinstance(rel, str) and rel:
            roots.append((series / rel).resolve().parent.parent)
    return (_entries_from(place_data, "places", None),
            _entries_from(char_data, "characters", None), roots,
            (place_data or {}).get("planned_places"),
            (place_data or {}).get("library_complete"))


def _plan_items(plan):
    panels, shots = [], []
    if not isinstance(plan, dict):
        return panels, shots
    segments = plan.get("segments")
    for seg in segments if isinstance(segments, list) else []:
        if isinstance(seg, dict):
            detail = seg.get("panels_detail")
            panels += [x for x in detail
                       if isinstance(x, dict)] \
                if isinstance(detail, list) else []
    for key in SHOT_KEYS:
        if isinstance(plan.get(key), list):
            shots += [x for x in plan[key] if isinstance(x, dict)]
    return panels, shots


def _clip_plan_video_shots(series, meta):
    """Structured video_shots from a JSON block in clip-plan.md, if
    the author put them there; prose alone is not parseable proof."""
    rel = (meta or {}).get("video_plan")
    if not isinstance(rel, str) or not (series / rel).is_file():
        return None
    text = (series / rel).read_text(encoding="utf-8", errors="ignore")
    for block in re.findall(r"```(?:json)?\s*(\{.*?\})\s*```",
                            text, re.DOTALL):
        try:
            data = json.loads(block)
        except json.JSONDecodeError:
            continue
        if isinstance(data, dict) and isinstance(
                data.get("video_shots"), list):
            return data["video_shots"]
    return None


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
    (place_entries, character_entries, roots, planned_places,
     library_complete) = _registry_context(series, meta)
    # Both plans are checked when both are present: a good episode
    # plan must not shadow a bad segment plan, or the reverse.
    has_detail = _check_form_plan(
        plan, result, "episode plan", place_entries=place_entries,
        character_entries=character_entries, base_dirs=roots,
        planned_places=planned_places,
        library_complete=library_complete)
    seg_plan = None
    seg_path = series / "segment-plan.json"
    if seg_path.is_file():
        seg_plan = _load_json(seg_path, result, "segment plan")
        if seg_plan is not None:
            has_detail = _check_form_plan(
                seg_plan, result, "segment plan",
                place_entries=place_entries,
                character_entries=character_entries, base_dirs=roots,
                planned_places=planned_places,
                library_complete=library_complete) or has_detail
    # Video gate: JSON video_shots with place/selection (in either
    # plan, or a JSON block in clip-plan.md). Prose clip-plan.md
    # alone does not prove place/selection for any clip.
    video_shots = []
    for candidate in (plan, seg_plan):
        if isinstance(candidate, dict) and isinstance(
                candidate.get("video_shots"), list):
            video_shots += candidate["video_shots"]
    clip_shots = _clip_plan_video_shots(series, meta)
    if clip_shots:
        video_shots += clip_shots
        _check_form_plan({"video_shots": clip_shots}, result,
                         "video clip plan",
                         place_entries=place_entries,
                         character_entries=character_entries,
                         base_dirs=roots,
                         planned_places=planned_places,
                         library_complete=library_complete)
    demo = bool((meta or {}).get("structure_demo"))
    if demo:
        result.mode = "demo"
    if not video_shots and (meta or {}).get("video_planned") is not False:
        if demo:
            result.ok("structure demo: video clip plan has no JSON "
                      "video_shots with place/selection; DEMO only, "
                      "not a video pass")
        else:
            result.fail("video gate: no JSON video_shots with "
                        "place_id/situation/reference_selection in "
                        "episode-plan.json, segment-plan.json, or a "
                        "JSON block in the clip plan; prose "
                        "clip-plan.md alone is not checked for "
                        "place/selection (or set video_planned: "
                        "false if no video is planned)")
    if not has_detail:
        if demo:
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
    cover = meta.get("cover") if meta else None
    for rel in files + ([cover] if isinstance(cover, str)
                        and cover else []):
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
        if _is_main_character(entry):
            missing_pack = _pack_missing(entry.get("reference_pack"))
            if missing_pack:
                result.fail("main character %s reference pack missing: "
                            "%s; complete the pack in the shared "
                            "characters/ workspace before generation"
                            % (name, ", ".join(missing_pack)))
            elif _is_placeholder(entry.get("reference_pack")):
                result.fail("main character %s reference pack still "
                            "holds TODO/EXAMPLE placeholders" % name)
            _check_pack_files(entry, root, result, "character registry")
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
    if entries and not any(_is_main_character(e) for e in entries
                           if isinstance(e, dict)):
        result.fail("character registry flags no main character "
                    "(main: true or lead role) with a reference pack")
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
                  "main-character reference packs complete, registry "
                  "v%s, episode pins match" % (len(entries), reg_version))


def _check_places(series, meta, result, needed_views=None,
                  used_places=None):
    """Place-sheet-first gate: locked place reference sheets in the
    shared places/ workspace, pinned per episode, like characters."""
    before = len(result.failures)
    meta = meta or {}
    reg_rel = meta.get("place_registry") or "places/registry.json"
    if not isinstance(reg_rel, str) or not reg_rel:
        result.fail("metadata place_registry must be a path to the "
                    "shared workspace place registry")
        return
    reg_path = (series / reg_rel).resolve()
    root = reg_path.parent.parent
    if not reg_path.is_file():
        result.fail("place registry is missing (%s); place reference "
                    "sheets come before generation, shared across "
                    "episodes in places/" % reg_rel)
        return
    data = _load_json(reg_path, result, "place registry")
    if data is None:
        return
    reg_version = data.get("registry_version")
    if not _is_int(reg_version) or reg_version < 1:
        result.fail("place registry needs registry_version (whole "
                    "number >= 1); place sheets are versioned in the "
                    "shared workspace")
    if meta.get("place_registry_version") != reg_version:
        result.fail("episode must pin place_registry_version %r "
                    "(metadata has %r); reuse the shared place sheets, "
                    "pinned" % (reg_version,
                                meta.get("place_registry_version")))
    entries = data.get("places")
    if not isinstance(entries, list) or not entries:
        result.fail("place registry places must be a non-empty list")
        return
    if data.get("library_complete") is not True:
        result.fail("place library is not marked complete "
                    "(library_complete: true in places/registry.json); "
                    "all backgrounds/rooms for the entire story come "
                    "before episode production")
    planned = data.get("planned_places")
    if not isinstance(planned, list) or not planned:
        result.fail("place registry needs planned_places listing "
                    "every background/room for the entire story")
        planned = []
    registered_ids = {e.get("place_id") or e.get("id")
                      for e in entries if isinstance(e, dict)}
    for place_id in planned:
        if place_id not in registered_ids:
            result.fail("planned place %r has no place registry "
                        "entry; the place library must be complete "
                        "for planned places before panels" % place_id)
    for place_id in sorted(used_places or ()):
        if place_id not in planned:
            result.fail("place %r is used by a panel/shot but is not "
                        "in planned_places; planned_places must cover "
                        "every place used" % place_id)
    pins = meta.get("place_versions")
    if not isinstance(pins, dict) or not pins:
        result.fail("episode metadata must pin place_versions "
                    "{place_id: sheet_version} for every place used")
        pins = {}
    ids, registered_sheets = [], set()
    for entry in entries:
        if not isinstance(entry, dict):
            result.fail("place registry entry must be an object, not %r"
                        % (entry,))
            continue
        place_id = entry.get("place_id") or entry.get("id")
        ids.append(place_id)
        if not place_id:
            result.fail("place registry entry has no place_id")
            continue
        if _is_placeholder(entry):
            result.fail("place %s registry entry still holds "
                        "TODO/EXAMPLE placeholders" % place_id)
        if entry.get("status") != "locked":
            result.fail("place %s sheet status %r is not locked; all "
                        "place sheets lock before generation"
                        % (place_id, entry.get("status")))
        if not _is_int(entry.get("version")) \
                or entry.get("version", 0) < 1:
            result.fail("place %s needs a sheet version (whole number "
                        ">= 1)" % place_id)
        elif pins.get(place_id) != entry.get("version"):
            result.fail("episode pin for place %s is %r, registry sheet "
                        "version is %r"
                        % (place_id, pins.get(place_id),
                           entry.get("version")))
        fixed = entry.get("fixed_elements")
        if not _distinct_meaningful(fixed):
            result.fail("place %s registry entry needs fixed_elements "
                        "(the background elements that define the "
                        "place); nothing irrelevant gets added later"
                        % place_id)
        state = entry.get("state") or entry.get("default_state")
        if not isinstance(state, dict) or any(
                state.get(f) in (None, "", [])
                for f in PLACE_STATE_FIELDS):
            result.fail("place %s registry entry needs state {%s}; "
                        "panels stay consistent with it unless a story "
                        "beat changes it"
                        % (place_id, ", ".join(PLACE_STATE_FIELDS)))
        if not _distinct_meaningful(_situation_names(entry)):
            result.fail("place %s needs registered situations "
                        "(situations list); panel/shot situation must "
                        "match one" % place_id)
        missing_library = _place_library_missing(
            entry, (needed_views or {}).get(place_id, ()))
        if missing_library:
            result.fail("place %s library incomplete: %s; complete "
                        "the place/background library in shared "
                        "places/ before episode production"
                        % (place_id, ", ".join(missing_library)))
        else:
            library = entry.get("library") or {}
            refs = [library.get("top_view_map"),
                    library.get("interior"), library.get("exterior"),
                    library.get("day_variant"),
                    library.get("night_variant")]
            refs += library.get("close_ups") or []
            refs += library.get("angle_views") or []
            for ref in refs:
                value = _library_value(ref, allow_na=True)
                if not value or value == "na" or "/" not in value:
                    continue
                rel = value.split("#")[0].split("@")[0]
                if not rel.startswith("places/"):
                    result.fail("place %s library reference %r must "
                                "live in shared places/"
                                % (place_id, value))
                elif not (root / rel).is_file():
                    result.fail("place %s library reference does not "
                                "exist: %s" % (place_id, value))
                elif _is_placeholder((root / rel).read_text(
                        encoding="utf-8", errors="ignore")):
                    result.fail("place %s library reference still "
                                "holds TODO/EXAMPLE placeholders: %s"
                                % (place_id, value))
        sheet = entry.get("sheet") or entry.get("reference_sheet")
        if not isinstance(sheet, str) or not sheet:
            result.fail("place %s has no reference sheet in the place "
                        "registry; place sheets first" % place_id)
            continue
        if not sheet.startswith("places/sheets/"):
            result.fail("place %s sheet %r must live in the shared "
                        "workspace places/sheets/" % (place_id, sheet))
        registered_sheets.add(Path(sheet).name)
        sheet_path = root / sheet
        if not sheet_path.is_file():
            result.fail("place reference sheet does not exist for %s: %s"
                        % (place_id, sheet))
            continue
        text = _read_text(sheet_path, result,
                          "place sheet " + str(place_id)) or ""
        low = text.lower().replace("-", " ")
        if str(place_id).lower() not in text.lower():
            result.fail("place sheet %s does not name its place_id %s"
                        % (sheet, place_id))
        for need in PLACE_SHEET_REQUIRED:
            if need not in low:
                result.fail("place sheet %s is not detailed: missing "
                            "%r (place sheets first, before generation)"
                            % (place_id, need))
        if _is_placeholder(text):
            result.fail("place sheet %s still holds TODO/EXAMPLE "
                        "placeholders" % place_id)
        vm = re.search(r"version:?\s*(\d+)", low)
        if not vm or int(vm.group(1)) != entry.get("version"):
            result.fail("place sheet %s version does not match "
                        "registry version %r"
                        % (place_id, entry.get("version")))
    if len(ids) != len(set(ids)):
        result.fail("place registry has duplicate place_id values")
    sheets_dir = root / "places" / "sheets"
    if sheets_dir.is_dir():
        for sheet_file in sorted(sheets_dir.glob("*.md")):
            if sheet_file.name not in registered_sheets \
                    and "-v" not in sheet_file.stem:
                result.fail("place sheet file %s is not in the place "
                            "registry" % sheet_file.name)
    if len(result.failures) == before:
        result.ok("place library complete before production: %d "
                  "locked places with maps/views/variants, registry "
                  "v%s, episode pins match" % (len(entries),
                                               reg_version))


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
    if (meta or {}).get("structure_demo"):
        result.mode = "demo"
    segment_files = _check_division(series, meta, result)
    _check_registry(series, meta, result, library_episode)
    items = []
    for name in ("episode-plan.json", "segment-plan.json"):
        plan = _silent_json(series / name)
        panels, shots = _plan_items(plan)
        items += panels + shots
    _check_places(series, meta, result,
                  needed_views=_needed_place_views(items),
                  used_places={item.get("place_id") for item in items
                               if item.get("place_id")})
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
    demo_episodes = 0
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
        shared_registries = {}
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
            for copy_dir in ("characters", "places"):
                if (folder / copy_dir).is_dir():
                    result.fail("%s has a per-episode %s/ copy; "
                                "characters/places live in the "
                                "shared webtoon workspace, reused "
                                "by every episode, never copied "
                                "per episode" % (label, copy_dir))
            sub = Result()
            meta = _validate_episode(folder, sub, library_episode=True)
            if sub.mode == "demo" or (meta or {}).get("structure_demo"):
                demo_episodes += 1
            for field in ("character_registry", "place_registry"):
                rel = (meta or {}).get(field)
                if isinstance(rel, str) and rel:
                    resolved = (folder / rel).resolve()
                    if folder.resolve() in resolved.parents:
                        result.fail("%s %s %r points inside the "
                                    "episode folder; use the shared "
                                    "webtoon workspace registry"
                                    % (label, field, rel))
                    if field in shared_registries and \
                            shared_registries[field] != resolved:
                        result.fail("%s %s does not match the shared "
                                    "registry used by the other "
                                    "episodes (%s); one shared "
                                    "characters/places workspace per "
                                    "webtoon" % (label, field,
                                                 shared_registries[field]))
                    shared_registries.setdefault(field, resolved)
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
    if demo_episodes:
        result.mode = "demo"
    if len(result.failures) == before:
        result.ok("library links resolve in webtoon/episode order and "
                  "every episode passes%s"
                  % (" (%d structure-demo episode(s): DEMO only, "
                     "not publishable)" % demo_episodes
                     if demo_episodes else ""))


def validate_series(series_dir):
    """Validate an episode folder, or a library folder (library.json)."""
    series = Path(series_dir)
    result = Result()
    if series.is_file() and series.suffix == ".json":
        result.mode = "plan"
        plan = _load_json(series, result, "segment plan")
        if plan is not None and not _check_form_plan(
                plan, result, base_dirs=[series.resolve().parent],
                path_mode="workspace"):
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
    except (TypeError, ValueError, KeyError, AttributeError,
            IndexError) as exc:
        # Bad input shapes fail in plain words, never a traceback.
        print("FAIL: %s holds a value of the wrong shape (%s: %s); "
              "fix the field types and re-run"
              % (argv[0], type(exc).__name__, exc))
        print("RESULT: FAIL (0 passed, 1 failed)")
        return 1
    print(result.report())
    return 0 if result.passed else 1


if __name__ == "__main__":
    sys.exit(main())
