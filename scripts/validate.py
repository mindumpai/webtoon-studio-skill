#!/usr/bin/env python3
"""Validate a webtoon episode folder, or a whole library, before
review or publishing.

Usage:
    python3 scripts/validate.py path/to/episode-folder
    python3 scripts/validate.py path/to/library-folder
    python3 scripts/validate.py --checklist path/to/episode-folder
        (same checks, failures as a fix list grouped by gate)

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
from pathlib import Path as _P
# v1.5.1: `python3 -I scripts/validate.py` left the scripts folder off
# sys.path, so the lettering engine failed to import and the validator
# wrongly said "install Pillow" (fresh-agent run)
if str(_P(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(_P(__file__).resolve().parent))
sys.dont_write_bytecode = True   # keep the skill folder clean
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
SKILL_VERSION = "1.6.0"
# Episodes pinned to these skill versions validate; anything else needs
# the migration note in references/versioning-release.md first.
SUPPORTED_SKILL_VERSIONS = {"1.1.0", "1.1.1", "1.2.0", "1.3.0", "1.4.0", "1.4.1", "1.5.0", "1.5.1", "1.6.0"}
# Episode length classes (SKILL.md locks): name -> (floor, ceiling).
LENGTH_CLASSES = {"short": (8, 20), "indie": (20, 40), "standard": (40, 60),
                  "full-story": (48, 64), "long-drama": (60, 76)}
MAX_EPISODE_PANELS = 76
WAIVER_RULES = {"ending", "silent", "dialogue", "length",
                "caption-ratio", "group-wide"}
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
        self.pending = []
        self.mode = mode

    def pend(self, message):
        """A step that is neither passed nor failed yet: a simulated or
        missing neutral judgement in a draft. Printed as PENDING, never
        counted as a pass; SIMULATED-AUDIT fails it at audited status."""
        if message not in self.pending:   # one line per judgement
            self.pending.append(message)

    def ok(self, message):
        self.passes.append(message)

    def fail(self, message):
        self.failures.append(message)

    @property
    def passed(self):
        return not self.failures

    def report(self):
        lines = ["PASS: " + m for m in self.passes]
        lines += ["PENDING: " + m for m in self.pending]
        lines += ["FAIL: " + m for m in self.failures]
        label = {"plan": "PLAN PASS (art not checked)",
                 "demo": "DEMO PASS (structure only, not publishable)"}.get(
                     self.mode, "PASS") if self.passed else "FAIL"
        tail = (", %d pending neutral judgements" % len(self.pending)
                if self.pending else "")
        lines.append("RESULT: %s (%d passed, %d failed%s)"
                     % (label,
                        len(self.passes), len(self.failures), tail))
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
# Gutter = story time, px at 800 delivery width. Research bands
# (references/research-reader-creator-evidence.md, accessed
# 2026-12-31): continuous/cut/beat/breath/contemplation/scene/reveal.
# quick/normal/pause are house aliases kept for older plans; the
# intent named in the plan decides which band applies.
# Caption modes. v1.5.0: box-inside is the default after four of five
# neutral first-read audits read bare gutter captions as floating
# between panels (audit/v1.5.0/FIRST-READ-AUDITS.md); bare-gutter stays
# legal for a series that locks it, hugging its panel 0-70px.
FONT_FAMILY_NAMES = {"kalam-bold": "Kalam Bold", "balsamiq-bold":
                     "Balsamiq Sans Bold", "shantell": "Shantell Sans",
                     "patrick-hand": "Patrick Hand", "comic-neue-bold":
                     "Comic Neue Bold", "atma-semibold": "Atma SemiBold"}
CAPTION_MODES = ("box-inside", "bare-gutter", "capsule")
CAPTION_PLACEMENTS = {
    "box-inside": ("in-panel-corner", "in-panel-center"),
    "bare-gutter": ("gutter-above", "gutter-below"),
    "capsule": ("gutter-above", "gutter-below", "in-panel-corner")}
GAP_BANDS = {"continuous": (30, 50), "cut": (67, 119),
             "beat": (120, 206), "quick": (120, 200),
             "breath": (207, 326), "normal": (300, 550),
             "contemplation": (327, 599), "pause": (550, 700),
             "scene": (600, 1000), "reveal": (600, 1100)}
# Lettering law: the DEFAULT preset for every webtoon is
# nano-default (design reference section 2 owns it), extracted from
# the owner's Nano Tech segments as a VISUAL/STRUCTURE example only
# (form, bubbles/capsules, panel rhythm, rendering, lettering) --
# never as a storyline/story-building model; story comes from
# references/story-first.md. Geometry is fixed; colours and font
# adapt to the series LOCK. Shape = register, one shape per
# register, never reused for two registers. Rounded-rectangle
# speech pills are banned. v1.5.0: a caption is a light box in a
# corner of its own panel by default (box-inside); bare text hugging
# its panel (bare-gutter) or a capsule (dark/full-bleed LOCK) only
# when the series LOCK chooses it. See CAPTION_MODES below.
REGISTER_SHAPES = {
    "speech": "oval", "urgent-thought": "spike-rim",
    "quiet-thought": "scalloped-cloud", "shout": "jagged",
    "despair": "black-fuzzy", "system": "system-oval",
    "vote": "vote-oval", "whisper": "dashed", "weak": "wavy",
    "device": "angular",
    # v1.5.0: the lettering engine's name for a thought balloon
    "thought": "scalloped-cloud",
    # v1.6.0 registers (scripts/lettering_core.py REGISTERS)
    "tremble": "wavy", "flashback": "wavy", "electric": "zigzag",
    "fuzzy-thought": "fuzzy-cloud"}
BUBBLE_TYPES = set(REGISTER_SHAPES.values())
LEGACY_BUBBLE_TYPES = {
    "spiky": "jagged (shout) or spike-rim (urgent thought); "
             "shape = register in the nano-default preset",
    "cloud": "scalloped-cloud (quiet thought)",
    "dotted": "dashed (whisper)",
    "rounded-rect": "oval as the plan type; v1.6.0: put the container in the lettering layout (shape: box, pill, rect, cushion, cut)",
    "rounded_rect": "oval as the plan type; v1.6.0: put the container in the lettering layout (shape: box, pill, rect, cushion, cut)",
    "pill": "oval as the plan type; v1.6.0: put the container in the lettering layout (shape: pill)",
    "rectangle": "a caption (box-inside), never a speech shape",
    "rect": "a caption (box-inside), never a speech shape",
}
# HARD GATE (owner screenshots 2026-12-31): every dialogue /
# thought / shout / system bubble sits INSIDE the panel art area,
# adjacent to its speaker. A bubble stranded in the white gutter
# between panels FAILS, whatever the register. The only gutter
# text allowed is a bare narration caption (no bubble, no tail).
BUBBLE_PLACEMENTS = {"in-panel-top", "in-panel-left",
                     "in-panel-right", "in-panel-bottom"}
GUTTER_PLACEMENTS = {"gutter", "gutter-above", "gutter-below",
                     "straddle-top", "white", "white-before"}
# Registers whose shape is an exception look (black fill, spiky):
# allowed only when the series LOCK explicitly lists them in
# lettering.register_locks; otherwise FAIL (a black oval or a
# starburst for an ordinary line is a lettering failure).
# v1.5.0: shout is a normal register (engine and SKILL.md agree); only
# despair and urgent thought need a series lock.
LOCKED_REGISTERS = {"despair", "urgent-thought"}
NO_TAIL_REGISTERS = {"vote"}  # v1.5.0: urgent thought needs dots to its thinker
SFX_SIZE_BANDS = {"small": (34, 52), "medium": (56, 90),
                  "peak": (100, 170)}
CAPTION_KINDS = {"time", "place", "law", "narration", "clock"}
# v1.5.0: "off-camera" captions put a spoken line in the narration
# system, floating in the gutter with no speaker (failure F-N3). An
# off-panel voice is a bubble whose tail points at the panel edge.
LETTERING_MODES = {"text-free-post", "integrated-in-art"}
PRODUCTION_STAGES = {"plan", "sample", "batch", "episode", "scaling"}
BUBBLE_SPACE_ZONES = {"top-left", "top-center", "top-right",
                      "upper-left", "upper-right", "lower-left",
                      "lower-right", "white-gutter", "none"}
IN_PANEL_ZONES = BUBBLE_SPACE_ZONES - {"white-gutter", "none"}
TAIL_TO_BY_REGISTER = {"quiet-thought": "head",
                       "urgent-thought": "head",
                       "despair": "head", "device": "device"}
EPISODE_STATUSES = ["draft", "story-locked", "sample", "generated",
                    "audited", "approved", "published"]
CLOCK_RE = re.compile(r"\b\d{1,2}:\d{2}\b")
# SFX is a sound, not a caption in disguise: at most 4 words
# ("SLAM", "rip-rip-rip", "distant bell tolls" is already 3).
MAX_SFX_WORDS = 4
# Composition/story_beat text that contradicts the in-panel
# placement lock (design section 2): naming a banned placement in
# the plan prose fails even when the structured fields claim
# in-panel. A negated mention ("no pill, oval in panel") is a ban
# being obeyed, not a contradiction, and passes.
BANNED_PLACEMENT_RES = [
    ("pill", re.compile(r"\bpills?\b", re.IGNORECASE)),
    ("floating in white",
     re.compile(r"\bfloating in (?:the )?white\b", re.IGNORECASE)),
    ("rectangle caption",
     re.compile(r"\brectangle caption\b", re.IGNORECASE)),
    ("rounded rect",
     re.compile(r"\brounded[- ]rect(?:angle)?s?\b", re.IGNORECASE)),
]
_NEGATIONS = {"no", "not", "never", "without", "banned",
              "forbidden", "avoid", "avoids", "ban"}


def _identity_tokens(value):
    """Identity tokens: case, punctuation, spaces, and separators
    stripped, so gen-a / Gen-A. / gen_a are one identity."""
    return re.findall(r"[a-z0-9]+", str(value or "").lower())


def _same_identity(a, b):
    """True when two named identities are the same person/agent,
    including alias dressing: equal after normalization, or one
    token set a subset of the other ("gen-a" vs "gen-a (neutral
    auditor)" / "auditor-gen-a"). A neutral auditor must be a
    different identity, not the generator with a title added."""
    ta, tb = _identity_tokens(a), _identity_tokens(b)
    if not ta or not tb:
        return False
    if "".join(ta) == "".join(tb):
        return True
    sa, sb = set(ta), set(tb)
    return sa <= sb or sb <= sa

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
        # story_beat is the panel beat (required on every panel);
        # only an explicit change_reason justifies a place_state
        # change, otherwise every panel would self-justify.
        reason = item.get("change_reason") \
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


    # Structured waivers only: exact rule name, real reason,
    # compensation, and a named approver. A keyword-stuffed note
    # ("ending silent dialogue") waives nothing.

def _is_number(value):
    return (isinstance(value, (int, float))
            and not isinstance(value, bool))


def _real_date(value):
    """True only for a real YYYY-MM-DD date inside the value."""
    match = DATE_RE.search(str(value or ""))
    if not match:
        return False
    import datetime
    try:
        datetime.date.fromisoformat(match.group(0))
    except ValueError:
        return False
    return True


def _hex_rgb(value):
    match = re.fullmatch(r"#([0-9a-fA-F]{6})", str(value or ""))
    if not match:
        return None
    raw = match.group(1)
    return tuple(int(raw[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _contrast_ratio(foreground, background):
    """WCAG contrast ratio between two #rrggbb colours, or None."""
    pair = [_hex_rgb(foreground), _hex_rgb(background)]
    if None in pair:
        return None
    lum = []
    for rgb in pair:
        lin = [c / 12.92 if c <= 0.03928
               else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
        lum.append(0.2126 * lin[0] + 0.7152 * lin[1]
                   + 0.0722 * lin[2])
    hi, lo = max(lum), min(lum)
    return (hi + 0.05) / (lo + 0.05)


def _image_dimensions(path):
    """(width, height, format) from PNG/JPEG/WebP magic bytes and
    headers, stdlib only; None when the bytes are not a real image
    of a supported kind (a text file named .png returns None)."""
    try:
        data = Path(path).read_bytes()[:262144]
    except OSError:
        return None
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24 \
            and data[12:16] == b"IHDR":
        return (int.from_bytes(data[16:20], "big"),
                int.from_bytes(data[20:24], "big"), "png")
    if data[:3] == b"\xff\xd8\xff":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                return None
            marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2):
                return (int.from_bytes(data[i + 7:i + 9], "big"),
                        int.from_bytes(data[i + 5:i + 7], "big"),
                        "jpeg")
            length = int.from_bytes(data[i + 2:i + 4], "big")
            if length < 2:
                return None
            i += 2 + length
        return None
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP" \
            and len(data) >= 30:
        chunk = data[12:16]
        if chunk == b"VP8X":
            return (1 + int.from_bytes(data[24:27], "little"),
                    1 + int.from_bytes(data[27:30], "little"),
                    "webp")
        if chunk == b"VP8L" and data[20] == 0x2F:
            bits = int.from_bytes(data[21:25], "little")
            return ((bits & 0x3FFF) + 1,
                    ((bits >> 14) & 0x3FFF) + 1, "webp")
        if chunk == b"VP8 " and data[23:26] == b"\x9d\x01\x2a":
            return (int.from_bytes(data[26:28], "little") & 0x3FFF,
                    int.from_bytes(data[28:30], "little") & 0x3FFF,
                    "webp")
    return None


def _waived_rules(plan, result, label):
    """Structured waivers only: exact rule name, real reason,
    compensation, and a named approver. A keyword-stuffed note
    ("ending silent dialogue") waives nothing."""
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
                or not _meaningful_person(note.get("approved_by")):
            result.fail("%s adaptation_notes entry %r is not a structured "
                        "waiver: rule must be exactly one of %s, with a "
                        "reason over 25 characters, a compensation, and "
                        "approved_by naming who approved it"
                        % (label, note, sorted(WAIVER_RULES)))
        else:
            waived.add(note["rule"])
    # The length waiver also travels as one structured object
    # (divide_episodes.py flags; metadata length_waiver). Honour
    # that form here too, so plan, metadata, and divide agree:
    # a structured length waiver waives the ceiling everywhere,
    # a malformed one waives nothing anywhere.
    length_waiver = plan.get("length_waiver")
    if length_waiver is not None:
        if isinstance(length_waiver, dict) \
                and len(str(length_waiver.get("reason") or "")) > 25 \
                and length_waiver.get("compensation") \
                and _meaningful_person(length_waiver.get("approved_by")):
            waived.add("length")
        else:
            result.fail("%s length_waiver is not a structured waiver: "
                        "{reason over 25 characters, compensation, "
                        "approved_by} required; a malformed waiver "
                        "waives nothing" % label)
    return waived


def _check_gate_artifact(gate, result, label, name, required_pass,
                         base_dir=None, expected_base=None):
    """One sample/episode gate artifact. A PASS needs a file that
    exists (resolved relative to base_dir: the episode folder, or
    the plan file's folder for a plan-only check), a real date,
    phone-width check, zero exact-text diff, and an auditor who is
    not the generator, alias dressing included. A named file that
    does not exist fails at any status: a fabricated artifact path
    is not an artifact. Pending is honest; pending is not a pass."""
    if not isinstance(gate, dict):
        result.fail("%s gates.%s must be an object {status, file, "
                    "generator, auditor, date, phone_width_checked, "
                    "exact_text_diff}; the gate is a STOP with an "
                    "artifact, not prose" % (label, name))
        return False
    status = str(gate.get("status") or "").lower()
    if status not in ("pending", "pass", "fail"):
        result.fail("%s gates.%s.status %r must be pending, pass, or "
                    "fail" % (label, name, gate.get("status")))
        return False
    generator = str(gate.get("generator") or "").strip()
    auditor = str(gate.get("auditor") or "").strip()
    if generator and auditor and _same_identity(generator, auditor):
        result.fail("%s gates.%s auditor and generator are the same "
                    "identity (%r vs %r; punctuation, case, spaces, "
                    "and added titles like 'neutral auditor' do not "
                    "make a second person); neutral auditor != "
                    "generator, self-audit misses its own drift"
                    % (label, name, generator, auditor))
    gate_file = gate.get("file")
    if gate_file:
        if not isinstance(gate_file, str) \
                or Path(gate_file).is_absolute():
            result.fail("%s gates.%s.file %r must be a relative path "
                        "to the artifact inside the series workspace"
                        % (label, name, gate_file))
        elif base_dir is not None \
                and not (Path(base_dir) / gate_file).is_file():
            result.fail("%s gates.%s.file %s does not exist "
                        "(resolved relative to %s); a gate PASS "
                        "judges a real artifact file, a fabricated "
                        "path is not an artifact"
                        % (label, name, gate_file, base_dir))
    if status == "pass":
        if not gate.get("file"):
            result.fail("%s gates.%s PASS needs the artifact file it "
                        "judged" % (label, name))
        if not generator or not auditor:
            result.fail("%s gates.%s PASS needs generator and auditor "
                        "named (auditor != generator)" % (label, name))
        if not _real_date(gate.get("date")):
            result.fail("%s gates.%s PASS needs a real date "
                        "(YYYY-MM-DD)" % (label, name))
        if gate.get("phone_width_checked") is not True:
            result.fail("%s gates.%s PASS needs phone_width_checked "
                        "true (390px placement/tail/reading-order "
                        "audit)" % (label, name))
        if str(gate.get("exact_text_diff") or "").lower() != "zero":
            result.fail("%s gates.%s PASS needs exact_text_diff "
                        "'zero' against the locked script"
                        % (label, name))
        # The sample gate judges the LOCKED base by name, never a
        # clean-flat default assumed for every series: a painterly
        # or anime lock passes against its own named base.
        locked_base = str(gate.get("locked_base") or "").strip()
        if not _meaningful(locked_base, 3):
            result.fail("%s gates.%s PASS needs locked_base naming "
                        "the locked rendering base it judged (the "
                        "series LOCK style, not a clean-flat "
                        "default)" % (label, name))
        elif expected_base and locked_base != expected_base:
            result.fail("%s gates.%s locked_base %r != locked "
                        "style %r; the sample gate checks the "
                        "locked base by name"
                        % (label, name, locked_base, expected_base))
    elif required_pass:
        result.fail("%s STOP gate: gates.%s is %s, not PASS; no "
                    "batch/scaling past an unpassed gate"
                    % (label, name, status))
    return status == "pass"


def _check_locks_and_gates(plan, panels, result, label, base_dir=None,
                           folder_mode=False):
    """Series LOCK sheet + lettering law + rendering lock + sample /
    episode STOP gates (SKILL.md governing order, design section 2).
    Machine subset only: a PASS here never claims art quality."""
    before = len(result.failures)
    stage = plan.get("production_stage")
    if stage not in PRODUCTION_STAGES:
        result.fail("%s production_stage %r must be one of %s; gates "
                    "bind to the stage (sample PASS before batch, "
                    "one episode PASS before scaling)"
                    % (label, stage, sorted(PRODUCTION_STAGES)))
        stage = "plan"
    lock = plan.get("series_lock")
    if not isinstance(lock, dict):
        result.fail("%s series_lock is required: one LOCK sheet per "
                    "series (templates/series-lock.md) copied verbatim "
                    "into every prompt; patched per-file locks are "
                    "how lettering/style drift" % label)
        lock = {}
    if not _is_int(lock.get("version")) or lock.get("version", 0) < 1:
        result.fail("%s series_lock.version must be a whole number "
                    ">= 1; a lock change is a new version plus sample "
                    "re-pass, never a mid-episode patch" % label)
    if not lock.get("file") or _is_placeholder(lock.get("file")):
        result.fail("%s series_lock.file must name the LOCK sheet "
                    "file in the series workspace" % label)
    elif folder_mode and base_dir is not None:
        # Folder validation: the LOCK sheet is a real file in the
        # episode folder (world/series-lock.md), not a named path.
        # Plan-only checks skip this: a standalone plan may be
        # checked before its workspace exists.
        if not isinstance(lock["file"], str) \
                or Path(lock["file"]).is_absolute() \
                or not (Path(base_dir) / lock["file"]).is_file():
            result.fail("%s series_lock.file %s does not exist in "
                        "the episode folder; the LOCK sheet must be "
                        "a real file (world/series-lock.md), a "
                        "fabricated path locks nothing"
                        % (label, lock.get("file")))
    if lock.get("locked_before_batch") is not True:
        result.fail("%s series_lock.locked_before_batch must be true; "
                    "locks settle before batch generation" % label)
    preset = plan.get("form_preset")
    if isinstance(preset, str) and lock.get("form_preset") != preset:
        result.fail("%s series_lock.form_preset %r != plan "
                    "form_preset %r; one form lock per series"
                    % (label, lock.get("form_preset"), preset))
    if lock.get("style_lock") != plan.get("style_lock"):
        result.fail("%s series_lock.style_lock %r != plan style_lock "
                    "%r; one style lock per series"
                    % (label, lock.get("style_lock"),
                       plan.get("style_lock")))
    # --- lettering law ---
    lettering = plan.get("lettering")
    if not isinstance(lettering, dict):
        result.fail("%s lettering lock is required (one lettering "
                    "system per series in the LOCK sheet): mode, "
                    "named font + fallback + licence, sizes, shapes, "
                    "in-panel placement, tail rule" % label)
        lettering = {}
    if lettering.get("system_id") != lock.get("lettering_system_id") \
            or not lettering.get("system_id"):
        result.fail("%s lettering.system_id %r must match "
                    "series_lock.lettering_system_id %r; one "
                    "lettering system per series, never per batch"
                    % (label, lettering.get("system_id"),
                       lock.get("lettering_system_id")))
    mode = lettering.get("mode")
    if mode not in LETTERING_MODES:
        result.fail("%s lettering.mode %r must be text-free-post "
                    "(default: text-free art, lettering as a post "
                    "layer) or integrated-in-art (only if the sample "
                    "proves exact text)" % (label, mode))
    if lettering.get("dialogue_locked_before_layout") is not True:
        result.fail("%s lettering.dialogue_locked_before_layout must "
                    "be true; dialogue locks BEFORE layout so bubble "
                    "space is reserved, not squeezed in after art"
                    % label)
    if not lettering.get("script_ref") \
            or _is_placeholder(lettering.get("script_ref")):
        result.fail("%s lettering.script_ref must name the locked "
                    "dialogue script the lettering diffs against"
                    % label)
    font = lettering.get("font")
    if not isinstance(font, dict):
        result.fail("%s lettering.font lock is required before batch: "
                    "{name, fallback, licence, fallback_licence, "
                    "licence_checked, checked_date}; an unnamed font "
                    "is how lettering changes between batches" % label)
        font = {}
    for field in ("name", "fallback", "licence", "fallback_licence"):
        if not font.get(field) or _is_placeholder(font.get(field)):
            result.fail("%s lettering.font.%s is required (named font "
                        "+ fallback + licence locked before batch)"
                        % (label, field))
    licence = str(font.get("licence") or "").strip()
    if licence and (LICENCE_BLOCKED_RE.search(licence.upper())
                    or not any(pat.fullmatch(licence)
                               for pat in LICENCE_ALLOWED_RES)):
        result.fail("%s lettering.font.licence %r is not on the "
                    "allowlist (SIL OFL 1.1, Apache License 2.0, "
                    "MIT License, Blambot indie licence, original); "
                    "check the font licence before batch"
                    % (label, licence))
    fallback_licence = str(font.get("fallback_licence") or "").strip()
    if fallback_licence and (
            LICENCE_BLOCKED_RE.search(fallback_licence.upper())
            or not any(pat.fullmatch(fallback_licence)
                       for pat in LICENCE_ALLOWED_RES)):
        result.fail("%s lettering.font.fallback_licence %r is not on "
                    "the allowlist; the fallback font's licence is "
                    "checked too, a fallback that cannot ship is "
                    "not a fallback" % (label, fallback_licence))
    if font.get("licence_checked") is not True \
            or not _real_date(font.get("checked_date")):
        result.fail("%s lettering.font needs licence_checked true "
                    "with a real checked_date (YYYY-MM-DD)" % label)
    # Caption face is its own LOCK pick (serif default in the
    # preset), licensed like the dialogue face; caption font drift
    # inside an episode is a named Nano flaw, not a style.
    caption_font = lettering.get("caption_font")
    if not isinstance(caption_font, dict):
        result.fail("%s lettering.caption_font lock is required "
                    "{name, fallback, licence, fallback_licence, "
                    "licence_checked, checked_date}; one caption "
                    "face per series, no drift" % label)
        caption_font = {}
    for field in ("name", "fallback", "licence", "fallback_licence"):
        if not caption_font.get(field) \
                or _is_placeholder(caption_font.get(field)):
            result.fail("%s lettering.caption_font.%s is required"
                        % (label, field))
    for key in ("licence", "fallback_licence"):
        value = str(caption_font.get(key) or "").strip()
        if value and (LICENCE_BLOCKED_RE.search(value.upper())
                      or not any(pat.fullmatch(value)
                                 for pat in LICENCE_ALLOWED_RES)):
            result.fail("%s lettering.caption_font.%s %r is not "
                        "on the allowlist" % (label, key, value))
    if caption_font.get("licence_checked") is not True \
            or not _real_date(caption_font.get("checked_date")):
        result.fail("%s lettering.caption_font needs "
                    "licence_checked true with a real checked_date"
                    % label)
    # --- script check (Bangla side feature, references/
    # bangla-lettering.md): a bengali lock needs a Bangla-capable
    # named font; Latin-only faces silently tofu conjuncts. ---
    if lettering.get("script") == "bengali":
        bangla_fonts = ("hind siliguri", "noto sans bengali",
                        "noto serif bengali", "baloo da 2",
                        "anek bangla", "tiro bangla", "galada",
                        "atma", "mina")
        for face, fname in ((font, "font"), (caption_font,
                                            "caption_font")):
            name = str(face.get("name") or "").lower()
            if not any(b in name for b in bangla_fonts):
                result.fail("%s lettering.%s.name %r is not a "
                            "known Bangla-capable font; use Hind "
                            "Siliguri / Noto Sans Bengali / Baloo "
                            "Da 2 (SIL OFL 1.1) or prove conjunct "
                            "coverage" % (label, fname,
                                          face.get("name")))
        if lettering.get("zero_latin_headline") is True:
            pass  # enforced at lettering diff, named in LOCK
    # --- nano-default preset geometry (fixed; LOCK adapts only
    # colours/font) ---
    if lettering.get("preset") != "nano-default":
        result.fail("%s lettering.preset %r must be nano-default; "
                    "it is the DEFAULT lettering preset for all "
                    "webtoons (visual/structure example only, "
                    "never a story model). A geometry change is "
                    "a new preset with its own plate + approval, "
                    "not a per-series variant"
                    % (label, lettering.get("preset")))
    sizes = lettering.get("sizes_px_at_800")
    if not isinstance(sizes, dict):
        result.fail("%s lettering.sizes_px_at_800 is required "
                    "{dialogue, whisper, shout, caption, "
                    "sfx_small, sfx_medium, sfx_peak} at 800px"
                    % label)
        sizes = {}
    # No text below 34px nominal at 800 (390px phone floor);
    # widen the bubble or split the line, never shrink the font.
    # v1.5.1: dialogue up to 48 (the default kit letters 44, owner's
    # pick in GitHub issue #14: 36 "read weak")
    size_bands = {"dialogue": (34, 48), "whisper": (34, 46),
                  "shout": (46, 60), "caption": (36, 42),
                  "sfx_small": (34, 52), "sfx_medium": (56, 90),
                  "sfx_peak": (100, 170)}
    dialogue = sizes.get("dialogue")
    for role, (lo, hi) in size_bands.items():
        value = sizes.get(role)
        if not _is_number(value) or not lo <= value <= hi \
                or (role == "shout" and _is_number(dialogue)
                    and value <= dialogue):
            result.fail("%s lettering %s size %r outside %d-%dpx "
                        "at 800 for the nano-default preset%s"
                        % (label, role, value, lo, hi,
                           " and larger than dialogue"
                           if role == "shout" else ""))
    shapes = lettering.get("shapes")
    if not isinstance(shapes, list) or not shapes:
        result.fail("%s lettering.shapes must list the locked "
                    "register shapes %s"
                    % (label, sorted(BUBBLE_TYPES)))
        shapes = []
    for shape in shapes:
        if shape in LEGACY_BUBBLE_TYPES:
            result.fail("%s lettering.shapes holds banned/legacy "
                        "shape %r; use %s"
                        % (label, shape, LEGACY_BUBBLE_TYPES[shape]))
        elif shape not in BUBBLE_TYPES:
            result.fail("%s lettering.shapes shape %r is not in "
                        "the nano-default register vocabulary"
                        % (label, shape))
    registers = lettering.get("registers")
    if not isinstance(registers, dict) or not registers:
        result.fail("%s lettering.registers must map register -> "
                    "shape (shape = register, one shape per "
                    "register)" % label)
        registers = {}
    seen_shapes = {}
    for register, shape in registers.items():
        if REGISTER_SHAPES.get(register) != shape:
            result.fail("%s lettering.registers[%r] %r must be %r; "
                        "register shapes are fixed geometry, "
                        "colours/font adapt to the LOCK"
                        % (label, register, shape,
                           REGISTER_SHAPES.get(register)))
        if shape in seen_shapes:
            result.fail("%s lettering.registers reuses shape %r "
                        "for %s and %s; one shape per register, "
                        "never two registers one shape"
                        % (label, shape, seen_shapes[shape],
                           register))
        seen_shapes[shape] = register
    used = {b.get("type") for x in panels
            for b in (x.get("bubbles") or []) if isinstance(b, dict)}
    for shape in sorted(str(t) for t in used - set(shapes)):
        result.fail("%s bubble shape %s is used but not in the "
                    "locked lettering.shapes; shape meaning is "
                    "locked per series" % (label, shape))
    if lettering.get("placement") != "in-panel-first":
        result.fail("%s lettering.placement must be "
                    "in-panel-first (every bubble inside the "
                    "panel art area, adjacent to its speaker; "
                    "gutter/straddle bubbles FAIL, only a bare "
                    "narration caption may sit in the gutter)"
                    % label)
    locks = lettering.get("register_locks")
    if not isinstance(locks, list) or not all(
            isinstance(x, str) for x in locks):
        result.fail("%s lettering.register_locks must list the "
                    "exception registers this series LOCK "
                    "explicitly allows (subset of shout, "
                    "despair, urgent-thought; [] if none); "
                    "black-fill and spiky bubbles without a "
                    "lock FAIL" % label)
    elif set(locks) - (LOCKED_REGISTERS | {"shout"}):
        result.fail("%s lettering.register_locks %r holds "
                    "non-exception registers; only despair and "
                    "urgent-thought need a lock (shout may be listed)"
                    % (label, locks))
    if lettering.get("bubble_width_px") != [220, 680]:
        result.fail("%s lettering.bubble_width_px %r must be "
                    "[220, 680]; width follows text, clamped"
                    % (label, lettering.get("bubble_width_px")))
    if lettering.get("bubble_aspect") != [1.25, 2.3]:
        result.fail("%s lettering.bubble_aspect %r must be "
                    "[1.25, 2.3]; smooth horizontal oval, wider "
                    "than tall" % (label,
                                   lettering.get("bubble_aspect")))
    padding = lettering.get("padding_px")
    if not isinstance(padding, dict) \
            or padding.get("side_min") != 40 \
            or padding.get("vertical_min") != 28:
        result.fail("%s lettering.padding_px %r must be "
                    "{side_min: 40, vertical_min: 28}"
                    % (label, padding))
    tail = lettering.get("tail")
    if not isinstance(tail, dict):
        result.fail("%s lettering.tail rule is required "
                    "{form, length_px, base_px, tip_gap_px, "
                    "cross_faces, cross_tails, cross_bubbles}"
                    % label)
        tail = {}
    if tail.get("form") != "stubby-triangle" \
            or tail.get("length_px") != [28, 60] \
            or tail.get("base_px") != [18, 36] \
            or tail.get("tip_gap_px") != [12, 45]:
        result.fail("%s lettering.tail must be stubby-triangle "
                    "length 28-60, base 18-36, tip stopping "
                    "12-45px short of the head (indicating, "
                    "never touching)" % label)
    if tail.get("cross_faces") is not False \
            or tail.get("cross_tails") is not False \
            or tail.get("cross_bubbles") is not False:
        result.fail("%s lettering.tail cross_faces/cross_tails/"
                    "cross_bubbles must be false; tails never "
                    "cross faces, tails, or bubbles" % label)
    if lettering.get("reading_order") != "top-bottom":
        result.fail("%s lettering.reading_order must be "
                    "top-bottom (caption, straddle bubble, "
                    "in-panel left-before-right, SFX at source, "
                    "gutter beat, next panel)" % label)
    caption_mode = lettering.get("caption_mode")
    if caption_mode not in CAPTION_MODES:
        result.fail("%s lettering.caption_mode %r must be "
                    "box-inside (v1.5.0 default: a light box in a "
                    "corner of its own panel), bare-gutter (bare text "
                    "hugging its panel, 0-70px) or capsule (badged "
                    "adapted fallback, dark/full-bleed LOCK "
                    "only)" % (label, caption_mode))
    elif caption_mode == "capsule" and \
            lettering.get("page_gutter") not in ("dark",
                                                 "full-bleed"):
        result.fail("%s lettering.caption_mode capsule needs "
                    "page_gutter dark or full-bleed in the LOCK; "
                    "the capsule is an ADAPTED fallback, not "
                    "Nano geometry, and a light gutter takes "
                    "bare caption text" % label)
    if lettering.get("caption_alignment") not in ("center",
                                                  "panel-edge-left"):
        result.fail("%s lettering.caption_alignment %r must be "
                    "center or panel-edge-left, one per series, "
                    "never mixed in an episode"
                    % (label, lettering.get("caption_alignment")))
    contrast = lettering.get("contrast_min_ratio")
    if not _is_number(contrast) or contrast < 4.5:
        result.fail("%s lettering.contrast_min_ratio %r must be "
                    "at least 4.5" % (label, contrast))
    colours = lettering.get("colours")
    if not isinstance(colours, dict):
        result.fail("%s lettering.colours is required {page, "
                    "bubble_fill, bubble_border, text, "
                    "caption_ink, system_fill, despair_fill, "
                    "despair_text, sfx_ink} as #rrggbb; colours "
                    "adapt to the LOCK, geometry does not"
                    % label)
        colours = {}
    for field in ("page", "bubble_fill", "bubble_border", "text",
                  "caption_ink", "system_fill", "despair_fill",
                  "despair_text", "sfx_ink"):
        if _hex_rgb(colours.get(field)) is None:
            result.fail("%s lettering.colours.%s %r must be a "
                        "#rrggbb LOCK colour"
                        % (label, field, colours.get(field)))
    for fg, bg, what in (("text", "bubble_fill", "bubble text"),
                         ("caption_ink", "page", "caption"),
                         ("despair_text", "despair_fill",
                          "despair text"),
                         ("text", "system_fill", "system text")):
        ratio = _contrast_ratio(colours.get(fg), colours.get(bg))
        if ratio is not None and ratio < 4.5:
            result.fail("%s lettering %s contrast %.2f:1 under "
                        "4.5:1 (%s on %s); LOCK colours adapt, "
                        "contrast does not"
                        % (label, what, ratio, colours.get(fg),
                           colours.get(bg)))
    if colours.get("system_fill") == colours.get("bubble_fill") \
            and colours.get("system_fill"):
        result.fail("%s lettering.colours.system_fill equals "
                    "bubble_fill; system voice must read distinct "
                    "from speech at thumbnail size" % label)
    if colours.get("despair_fill") == colours.get("bubble_fill") \
            and colours.get("despair_fill"):
        result.fail("%s lettering.colours.despair_fill equals "
                    "bubble_fill; despair must read distinct "
                    "from speech at thumbnail size" % label)
    # --- rendering lock ---
    rendering = plan.get("rendering_lock")
    if not isinstance(rendering, dict):
        result.fail("%s rendering_lock is required: one style lock "
                    "per series, lock change = regenerate, patch/"
                    "overlay only for defined minor fixes" % label)
        rendering = {}
    if rendering.get("style") != plan.get("style_lock"):
        result.fail("%s rendering_lock.style %r != style_lock %r; "
                    "one rendering lock per series"
                    % (label, rendering.get("style"),
                       plan.get("style_lock")))
    if rendering.get("single_style") is not True:
        result.fail("%s rendering_lock.single_style must be true; "
                    "blending two rendering locks in one episode "
                    "is drift" % label)
    if not rendering.get("forbidden_drift"):
        result.fail("%s rendering_lock.forbidden_drift must name "
                    "what drift is banned away from the lock" % label)
    if rendering.get("lock_change") != "regenerate-not-patch":
        result.fail("%s rendering_lock.lock_change must be "
                    "regenerate-not-patch; changing the lock means "
                    "new lock version + regenerate + sample "
                    "re-pass, never patching old panels into the "
                    "new look" % label)
    if rendering.get("patch_policy") != "minor-fixes-only":
        result.fail("%s rendering_lock.patch_policy must be "
                    "minor-fixes-only (crop, lettering/SFX replace, "
                    "colour balance, small-prop inpaint, tail fix); "
                    "patch/overlay restyling is banned" % label)
    # --- STOP gates with artifacts ---
    gates = plan.get("gates")
    if not isinstance(gates, dict):
        result.fail("%s gates object is required {sample_segment, "
                    "episode_gate}; sample PASS before batch, one "
                    "episode PASS before scaling/swarm/inserts"
                    % label)
        gates = {}
    sample_pass = _check_gate_artifact(
        gates.get("sample_segment"), result, label, "sample_segment",
        required_pass=stage in ("batch", "episode", "scaling"),
        base_dir=base_dir,
        expected_base=plan.get("style_lock"))
    episode_pass = _check_gate_artifact(
        gates.get("episode_gate"), result, label, "episode_gate",
        required_pass=stage == "scaling", base_dir=base_dir,
        expected_base=plan.get("style_lock"))
    if mode == "integrated-in-art" and stage in ("batch", "episode",
                                                 "scaling") \
            and not sample_pass:
        result.fail("%s integrated-in-art lettering needs the sample "
                    "segment to prove exact text first; default is "
                    "text-free art + post lettering layer" % label)
    if plan.get("batch_allowed") is True and not sample_pass:
        result.fail("%s batch_allowed true but sample segment has "
                    "no neutral PASS; STOP before batch" % label)
    if plan.get("scaling_allowed") is True and not episode_pass:
        result.fail("%s scaling_allowed true but one episode has "
                    "no neutral PASS; STOP before scaling/swarm/"
                    "inserts" % label)
    if gates.get("inserts_declared") and stage == "scaling" \
            and gates.get("reaudit_after_inserts") is not True:
        result.fail("%s inserts into an audited episode need "
                    "reaudit_after_inserts true (fresh reaudit "
                    "from segment 1)" % label)
    if len(result.failures) == before:
        result.ok("%s series LOCK + lettering/rendering locks + "
                  "stage gates (%s)" % (label, stage))


MOOD_ADJECTIVES = {"epic", "moody", "sad", "happy", "beautiful",
                   "stunning", "dramatic", "emotional", "tense",
                   "atmospheric", "cinematic-feeling"}


def _check_story(plan, result, label="segment plan"):
    """Story-first gate (references/story-first.md): premise,
    theme/feeling, want/need/flaw/price, episode sentence, cause
    chain, thread ledger, retell/mute/text-only/combined relay.
    Machine subset: it checks the record exists and is coherent;
    it never claims the story is good."""
    before = len(result.failures)
    story = plan.get("story") if isinstance(plan, dict) else None
    if not isinstance(story, dict):
        result.fail("%s story lock is required before form: story "
                    "{premise, theme, feeling, lead, "
                    "episode_sentence, beats, threads, retell} "
                    "(references/story-first.md); no sheets or art "
                    "before story lock" % label)
        return False
    for field, floor in (("premise", 40), ("theme", 20),
                         ("feeling", 20)):
        if not _meaningful(story.get(field), floor) or \
                len(str(story.get(field) or "").split()) < 4 or \
                _is_placeholder(story.get(field)):
            result.fail("%s story.%s must be one plain meaningful "
                        "sentence, not %r" % (label, field,
                                              story.get(field)))
    lead = story.get("lead")
    if not isinstance(lead, dict):
        result.fail("%s story.lead {name, want, need, flaw, price} "
                    "is required" % label)
        lead = {}
    for field in ("name", "want", "need", "flaw", "price"):
        floor = 3 if field == "name" else 15
        if not _meaningful(lead.get(field), floor) or \
                (field != "name" and len(
                    str(lead.get(field) or "").split()) < 3) or \
                _is_placeholder(lead.get(field)):
            result.fail("%s story.lead.%s is required (want drives "
                        "plot, need drives change, flaw blocks need, "
                        "price is what choice costs)"
                        % (label, field))
    sent = story.get("episode_sentence")
    if not isinstance(sent, dict):
        result.fail("%s story.episode_sentence {who, wants, "
                    "blocked_by, changes, open_question} is "
                    "required" % label)
        sent = {}
    for field in ("who", "wants", "blocked_by", "changes",
                  "open_question"):
        floor = 3 if field == "who" else 12
        if not _meaningful(sent.get(field), floor) or \
                (field != "who" and len(
                    str(sent.get(field) or "").split()) < 3) or \
                _is_placeholder(sent.get(field)):
            result.fail("%s story.episode_sentence.%s is required; "
                        "who wants what, blocked by what, what "
                        "changes, what question stays open"
                        % (label, field))
    beats = story.get("beats")
    if not isinstance(beats, list) or len(beats) < 3:
        result.fail("%s story.beats needs at least 3 beats with "
                    "cause links (because/therefore/but); and-then "
                    "chains fail" % label)
        beats = beats if isinstance(beats, list) else []
    prev_id = None
    for beat in beats:
        if not isinstance(beat, dict):
            result.fail("%s story beat %r must be an object"
                        % (label, beat))
            continue
        bid = beat.get("id")
        link = str(beat.get("cause_link") or "").strip().lower()
        if link in ("and-then", "and then", "then", "and"):
            result.fail("%s story beat %s cause_link %r is "
                        "and-then; beats connect with because, "
                        "therefore, or but, never and-then"
                        % (label, bid, beat.get("cause_link")))
        elif prev_id is None:
            if link not in ("opening", "because", "therefore",
                            "but"):
                result.fail("%s story beat %s cause_link %r must "
                            "be opening for the first beat"
                            % (label, bid, beat.get("cause_link")))
        elif link not in ("because", "therefore", "but"):
            result.fail("%s story beat %s cause_link %r must be "
                        "because, therefore, or but"
                        % (label, bid, beat.get("cause_link")))
        if prev_id is not None and beat.get("cause_from") != prev_id:
            result.fail("%s story beat %s cause_from %r must name "
                        "the previous beat %r; shuffleable beats "
                        "have no causality"
                        % (label, bid, beat.get("cause_from"),
                           prev_id))
        if not _meaningful(beat.get("text"), 25) or \
                len(str(beat.get("text") or "").split()) < 5:
            result.fail("%s story beat %s needs text naming the "
                        "try, complication, and price"
                        % (label, bid))
        prev_id = bid
    threads = story.get("threads")
    if not isinstance(threads, list) or not threads:
        result.fail("%s story.threads ledger is required: setup/"
                    "payoff pairs and subplots (B + max 2)"
                    % label)
        threads = threads if isinstance(threads, list) else []
    subplot_b = subplot_c = 0
    for thread in threads:
        if not isinstance(thread, dict):
            result.fail("%s story thread %r must be an object"
                        % (label, thread))
            continue
        kind = thread.get("kind")
        if kind == "subplot-b":
            subplot_b += 1
        elif kind == "subplot-c":
            subplot_c += 1
        elif kind not in ("setup", "payoff"):
            result.fail("%s story thread %s kind %r must be setup, "
                        "payoff, subplot-b, or subplot-c"
                        % (label, thread.get("id"), kind))
        if kind in ("setup", "payoff", "subplot-b", "subplot-c"):
            if not thread.get("setup_episode") or \
                    not thread.get("payoff_episode"):
                result.fail("%s story thread %s setup/payoff must "
                            "be paired: setup_episode and "
                            "payoff_episode both named; orphan "
                            "setups and unplanted payoffs fail"
                            % (label, thread.get("id")))
        if thread.get("status") not in ("planted", "paid",
                                        "open-declared"):
            result.fail("%s story thread %s status %r must be "
                        "planted, paid, or open-declared"
                        % (label, thread.get("id"),
                           thread.get("status")))
    if subplot_b > 1 or subplot_c > 2:
        result.fail("%s story subplots exceed B + 2 cap (B=%d, "
                    "C=%d); cut or merge threads"
                    % (label, subplot_b, subplot_c))
    retell = story.get("retell")
    if not isinstance(retell, dict):
        result.fail("%s story.retell {author, auditors, mute_test, "
                    "text_only_test, combined_relay} is required; "
                    "blind retell at ages 10/15/20 by auditors "
                    "who are not the author" % label)
        retell = {}
    author = str(retell.get("author") or "").strip()
    if not author:
        result.fail("%s story.retell.author is required so auditor "
                    "independence can be checked" % label)
    auditors = retell.get("auditors")
    if not isinstance(auditors, list):
        auditors = []
    ages = {}
    for entry in auditors:
        if isinstance(entry, dict) and _is_int(entry.get("age")):
            ages[entry["age"]] = entry
    for age in (10, 15, 20):
        entry = ages.get(age)
        if entry is None:
            result.fail("%s story.retell needs an age-%d blind "
                        "retell auditor with a score"
                        % (label, age))
            continue
        auditor = str(entry.get("auditor") or "").strip()
        if "simulated" in auditor.lower() and hasattr(result, "pend"):
            result.pend("%s story.retell age-%d is simulated (%r): a "
                        "placeholder that counts for nothing until a "
                        "person or a separate agent session retells it"
                        % (label, age, auditor))
        if not auditor or (author and _same_identity(author,
                                                     auditor)):
            result.fail("%s story.retell age-%d auditor %r must "
                        "differ from author %r; auditor != author"
                        % (label, age, auditor, author))
        score = entry.get("score")
        if str(entry.get("status") or "").lower().startswith("pending") \
                and score is None and hasattr(result, "pend"):
            result.pend("%s story.retell age-%d is pending: a person or "
                        "a separate agent session must retell it"
                        % (label, age))
            continue
        if not _is_number(score) or not 0 <= score <= 5:
            result.fail("%s story.retell age-%d score %r must be "
                        "0-5" % (label, age, score))
        elif score < 4:
            result.fail("%s story.retell age-%d score %s under 4/5; "
                        "fix signposts and retell again"
                        % (label, age, score))
        confusion = entry.get("confusion") or []
        if not isinstance(confusion, list):
            confusion = [confusion]
        for item in confusion:
            if isinstance(item, dict):
                if not item.get("resolved"):
                    result.fail("%s story.retell age-%d unresolved "
                                "confusion %r; unresolved "
                                "confusion is a FAIL"
                                % (label, age, item.get("text")))
            elif str(item).strip():
                result.fail("%s story.retell age-%d unresolved "
                            "confusion %r; record it resolved "
                            "with its fix or it fails"
                            % (label, age, item))
    for test_name in ("mute_test", "text_only_test",
                      "combined_relay"):
        test = retell.get(test_name)
        if isinstance(test, dict) and str(test.get("status") or "") \
                .lower().startswith("pending") and hasattr(result, "pend"):
            # v1.5.1 (fresh-agent run): SKILL.md tells a lone agent to
            # record these as PENDING; a pending test is listed, never
            # counted as a pass, and blocks status sample and later
            result.pend("%s story.retell.%s is pending: a person or a "
                        "separate agent session must run it"
                        % (label, test_name))
            continue
        if not isinstance(test, dict) or \
                str(test.get("status") or "").lower() != "pass":
            result.fail("%s story.retell.%s must record status "
                        "pass with an auditor; mute, text-only, "
                        "and combined relay are story gates"
                        % (label, test_name))
        elif author and _same_identity(
                author, str(test.get("auditor") or "")):
            result.fail("%s story.retell.%s auditor must differ "
                        "from author" % (label, test_name))
    if len(result.failures) == before:
        result.ok("%s story lock: premise, episode sentence, cause "
                  "chain, thread ledger, retell 10/15/20 + relay"
                  % label)
    return len(result.failures) == before


_SPEC_STOP = {"with", "that", "this", "from", "into", "shot", "panel",
              "scene", "over", "their", "they", "them", "then", "when",
              "what", "where", "here", "there", "about", "have", "says",
              "said", "still", "just", "only", "back", "wide", "close",
              "medium", "detail"}


def _content_words(text):
    return {w for w in re.findall(r"[^\W\d_]{4,}", str(text or "").lower())
            if w not in _SPEC_STOP}


def _panel_spec_agrees(panel, spec, result, label):
    """v1.5.1 (found in review): the reference episode's panel_spec
    still described another story ("rain falls upward over night
    market"), a "none shot, panel 0x0", and a subject who was not in
    the panel. prompt_builder feeds panel_spec to the image model, so a
    stale spec draws the wrong picture. STALE-PANEL-SPEC fails it."""
    pid = panel.get("id")
    frame = str(spec.get("spatial_framing") or "")
    shot, w, h = panel.get("shot"), panel.get("w"), panel.get("h")
    if shot and not frame.lower().startswith("n/a") and \
            not frame.lower().startswith(str(shot).lower()):
        result.fail("%s panel %s STALE-PANEL-SPEC: spatial_framing %r "
                    "does not name the panel's shot %r" % (label, pid,
                                                          frame, shot))
    if _is_int(w) and _is_int(h) and not frame.lower().startswith("n/a") \
            and "%dx%d" % (w, h) not in frame.replace(" ", ""):
        result.fail("%s panel %s STALE-PANEL-SPEC: spatial_framing %r "
                    "does not give the panel size %dx%d" % (label, pid,
                                                           frame, w, h))
    scene = str(spec.get("scene") or "")
    beat_words = set()
    for key in ("story_beat", "situation", "beat"):
        beat_words |= _content_words(panel.get(key))
    for b in panel.get("bubbles") or []:
        if isinstance(b, dict):
            beat_words |= _content_words(b.get("text"))
    if isinstance(panel.get("caption"), dict):
        beat_words |= _content_words(panel["caption"].get("text"))
    desc = scene.split(" - ", 1)[1] if " - " in scene else scene
    if beat_words and not scene.lower().startswith("n/a") and \
            not (_content_words(desc) & beat_words):
        result.fail("%s panel %s STALE-PANEL-SPEC: scene %r shares no "
                    "word with the panel's story_beat; the image model "
                    "would draw another scene" % (label, pid, scene))
    chars = [str(c).strip().lower() for c in panel.get("characters") or []]
    subj = str(spec.get("subject") or "").lower()
    if chars and subj and not subj.startswith(("no character", "n/a")) \
            and not any(c and c in subj for c in chars):
        result.fail("%s panel %s STALE-PANEL-SPEC: subject %r names "
                    "nobody in the panel's characters %s"
                    % (label, pid, spec.get("subject"),
                       panel.get("characters")))


def _check_panel_specs(panels, result, label="segment plan"):
    """5-aspect panel spec + visual-cause lint + reference role
    numbering. Method ideas restated in plain words; see CREDITS
    for sources and licences."""
    for panel in panels:
        pid = panel.get("id")
        spec = panel.get("panel_spec")
        if not isinstance(spec, dict):
            result.fail("%s panel %s panel_spec is required "
                        "{subject, subject_motion, scene, "
                        "spatial_framing, camera}; explicit "
                        "'n/a: reason' allowed, silent omission "
                        "fails" % (label, pid))
        else:
            for aspect in ("subject", "subject_motion", "scene",
                           "spatial_framing", "camera"):
                value = spec.get(aspect)
                if not _meaningful(value, 3) or \
                        _is_placeholder(value):
                    result.fail("%s panel %s panel_spec.%s is "
                                "required (or 'n/a: reason')"
                                % (label, pid, aspect))
                elif str(value).strip().lower().startswith("n/a") \
                        and len(str(value).strip()) < 10:
                    result.fail("%s panel %s panel_spec.%s n/a "
                                "needs a reason" % (label, pid,
                                                    aspect))
            _panel_spec_agrees(panel, spec, result, label)
        prose = " ".join(str(panel.get(k) or "") for k in
                         ("story_beat", "composition",
                          "camera_purpose")).lower()
        mood = sorted(w for w in MOOD_ADJECTIVES
                      if re.search(r"\b%s\b" % re.escape(w), prose))
        if mood and not _meaningful(panel.get("visual_cause"), 10):
            result.fail("%s panel %s uses mood adjective(s) %s "
                        "without visual_cause; name the concrete "
                        "choices that cause the feeling (shot, "
                        "light, palette, panel height, gutter, "
                        "silence)" % (label, pid, ", ".join(mood)))
        selection = panel.get("reference_selection")
        if isinstance(selection, list) and selection:
            numbers = [entry.get("role_number")
                       for entry in selection
                       if isinstance(entry, dict)]
            if numbers != list(range(1, len(selection) + 1)):
                result.fail("%s panel %s reference_selection "
                            "role_number must run 1..%d in order; "
                            "every attached image is numbered "
                            "with one job" % (label, pid,
                                              len(selection)))


# v1.5.1 copied-block gates: a plan made by copying another plan kept
# the source story's lead, a speaker or power user from the source
# cast, and a panel repeating another panel's beat. Voices that are
# not cast members by convention: offpanel:* bubbles (their `voice`,
# when named, is still checked), device/system/vote registers, and a
# named narrator/system voice.
_NON_CAST_VOICES = {"narrator", "narration", "system", "device"}
_NON_CAST_REGISTERS = ("device", "system", "vote")


def _cast_key(name):
    return re.sub(r"\s+", " ", str(name or "")).strip().lower()


def _in_cast(name, cast):
    """Case-insensitive; 'Mina Park' matches a cast row 'Mina'."""
    key = _cast_key(name)
    if not key:
        return True
    return key in cast or any(
        tok in cast for tok in re.findall(r"[^\W\d_]+", key))


def _beat_key(text):
    return re.sub(r"[\s.!?,;:]+$", "",
                  re.sub(r"\s+", " ", str(text or "")).strip().lower())


def _check_copied_blocks(plan, panels, result, label="segment plan",
                         character_by_name=None):
    before = len(result.failures)
    cast = set()
    rows = _entries_from(plan, "characters", "character_registry")
    for entry in rows if isinstance(rows, list) else []:
        if isinstance(entry, dict) and entry.get("name"):
            cast.add(_cast_key(entry["name"]))
        elif isinstance(entry, str):
            cast.add(_cast_key(entry))
    for name in (character_by_name or {}):
        cast.add(_cast_key(name))
    for panel in panels:
        for name in panel.get("characters") or []:
            if isinstance(name, str):
                cast.add(_cast_key(name))
    cast.discard("")
    story = plan.get("story") if isinstance(plan, dict) else None
    if cast and isinstance(story, dict):
        lead = story.get("lead")
        sent = story.get("episode_sentence")
        for where, name in (
                ("story.lead.name", lead.get("name")
                 if isinstance(lead, dict) else None),
                ("story.episode_sentence.who", sent.get("who")
                 if isinstance(sent, dict) else None)):
            if name and not _in_cast(name, cast):
                result.fail("%s STORY-LEAD-NOT-IN-CAST: %s %r is not in "
                            "the plan's cast %s; the story block belongs "
                            "to another story (copied plan?). Fix: "
                            "rewrite the story block for this plan's "
                            "own lead and panels" % (
                                label, where, name, sorted(cast)))
    if cast:
        for panel in panels:
            pid = panel.get("id")
            for b in panel.get("bubbles") or []:
                if not isinstance(b, dict) or not b.get("speaker"):
                    continue
                speaker = str(b["speaker"])
                register = str(b.get("register") or "speech")
                if register in _NON_CAST_REGISTERS or b.get("device") \
                        or _cast_key(speaker) in _NON_CAST_VOICES:
                    continue
                if speaker.startswith("offpanel"):
                    who = b.get("voice")
                    if not who:
                        continue
                else:
                    who = speaker
                if not _in_cast(who, cast):
                    result.fail("%s panel %s SPEAKER-NOT-IN-CAST: "
                                "speaker %r is not in the plan's cast "
                                "%s and is not an offpanel, device or "
                                "system voice. Fix: give the line to a "
                                "cast member, or add the character to "
                                "the cast with a sheet" % (
                                    label, pid, who, sorted(cast)))
            power = panel.get("power")
            if isinstance(power, dict) and power.get("user") and \
                    not _in_cast(power["user"], cast):
                result.fail("%s panel %s POWER-USER-NOT-IN-CAST: power "
                            "user %r is not in the plan's cast %s. Fix: "
                            "name the cast member (or registered "
                            "character) who uses the power"
                            % (label, pid, power["user"],
                               sorted(cast)))
    seen_beat, seen_spec, seen_line = {}, {}, {}
    for panel in panels:
        pid = panel.get("id")
        key = _beat_key(panel.get("story_beat"))
        if key:
            if key in seen_beat and seen_beat[key] != pid:
                result.fail("%s panel %s DUPLICATE-PANEL-BEAT: "
                            "story_beat %r repeats panel %s word for "
                            "word. Fix: give each panel its own beat "
                            "(what changes here), or cut the repeat"
                            % (label, pid, panel.get("story_beat"),
                               seen_beat[key]))
            seen_beat.setdefault(key, pid)
        spec = panel.get("panel_spec")
        if isinstance(spec, dict):
            skey = (_beat_key(spec.get("scene")),
                    _beat_key(spec.get("subject_motion")))
            if all(skey) and not skey[1].startswith("n/a"):
                if skey in seen_spec and seen_spec[skey] != pid:
                    result.fail("%s panel %s DUPLICATE-PANEL-BEAT: "
                                "panel_spec scene + subject_motion "
                                "repeat panel %s word for word. Fix: "
                                "write this panel's own scene and "
                                "action" % (label, pid, seen_spec[skey]))
                seen_spec.setdefault(skey, pid)
        for b in panel.get("bubbles") or []:
            if not isinstance(b, dict):
                continue
            line = _beat_key(_norm_line(b.get("text")))
            if len(line.split()) < 3:
                continue
            # repeat_of may sit on the bubble or on the panel (SKILL.md
            # documents the panel; fresh-agent run found the mismatch)
            if line in seen_line and seen_line[line] != pid \
                    and not b.get("repeat_of") \
                    and not panel.get("repeat_of"):
                result.fail("%s panel %s DUPLICATE-PANEL-LINE: bubble "
                            "%r repeats panel %s word for word. Fix: "
                            "write this panel's own line, or mark a "
                            "deliberate callback with repeat_of: %r"
                            % (label, pid, b.get("text"),
                               seen_line[line], seen_line[line]))
            seen_line.setdefault(line, pid)
    if len(result.failures) == before:
        result.ok("%s cast and beats: story lead, speakers and power "
                  "users in cast; no repeated panel beat or line"
                  % label)
    return len(result.failures) == before


def _check_profile(plan, panels, result, label, waived=None):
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
    if waived is None:
        waived = _waived_rules(plan, result, label)
    notes = waived
    if profile_name not in GENRE_PROFILES:
        result.fail("%s genre_profile %r is not one of %s"
                    % (label, profile_name, sorted(GENRE_PROFILES)))
        return
    prof = GENRE_PROFILES[profile_name]
    # Meaningful-text floors: nonsense one-word question/change
    # used to pass on presence alone (ops audit). Question,
    # change, ending, and causality beats are structured story
    # fields with floors like the sheets.
    if not _meaningful(job.get("question"), 15) \
            or len(str(job.get("question") or "").split()) < 4 \
            or not _meaningful(job.get("change"), 15) \
            or len(str(job.get("change") or "").split()) < 3:
        result.fail("%s episode_job needs a meaningful question "
                    "(4+ words) + change (3+ words); an episode "
                    "where nothing changes is filler" % label)
    if not _meaningful(job.get("ending"), 25) \
            or len(str(job.get("ending") or "").split()) < 5:
        result.fail("%s episode_job.ending must say in a real "
                    "sentence how the ending lands (5+ words), "
                    "not only ending_type" % label)
    causality = job.get("causality")
    if not isinstance(causality, list) or len(causality) < 3 \
            or any(not _meaningful(v, 20)
                   or len(str(v).split()) < 4
                   for v in causality):
        result.fail("%s episode_job.causality needs 3+ "
                    "meaningful because/therefore/but beats "
                    "(4+ words each); causality is structured, "
                    "not prose-only" % label)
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
        # Silent means no bubbles, no caption, no SFX: a caption
        # panel is not silence (caption-heavy plans hid there).
        silent = sum(1 for x in panels if not x.get("bubbles")
                     and not x.get("caption") and not x.get("sfx"))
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
        words += sum(len(str((x.get("caption") or {}).get("text")
                             or "").split())
                     for x in panels
                     if isinstance(x.get("caption"), dict))
        # SFX words count too: narration smuggled into sfx.text
        # is still words on the page (and capped per panel).
        words += sum(len(str(v.get("text") or "").split())
                     for x in panels
                     for v in (x.get("sfx")
                               if isinstance(x.get("sfx"), list)
                               else [x.get("sfx")])
                     if isinstance(v, dict))
        if words / len(panels) > prof["max_words_per_panel"] \
                and "dialogue" not in notes:
            result.fail("%s %s profile dialogue %.1f words/panel over "
                        "%d; cut lines repeating the image"
                        % (label, profile_name, words / len(panels),
                           prof["max_words_per_panel"]))
    for field, allowed in (("setting_profile", SETTING_PROFILES),
                           ("style_lock", STYLE_LOCKS), ("medium", MEDIUMS)):
        v = plan.get(field)
        if v is None:
            result.fail("%s %s is required; genre/setting/style/"
                        "medium are four locked axes, style is one "
                        "lock per series" % (label, field))
        elif v not in allowed:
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
    # v1.5.0: a path string is a pointer to the shared registry (what
    # the scaffold writes), not an embedded copy
    if isinstance(embedded_places, str) and embedded_places.endswith(".json"):
        embedded_places = None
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
    if isinstance(embedded_characters, str) and \
            embedded_characters.endswith(".json"):
        embedded_characters = None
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



# v1.5.0: "measured, not declared". When a plan hands its lettering to
# the engine (lettering.measured_by == "scripts/letter.py" and
# lettering.layouts lists the layout files), the engine measures every
# balloon, tail and caption from geometry; the plan no longer types
# pixel numbers, and the old declared-geometry checks (which disagreed
# with the engine on padding, aspect, caption gap and overlap) are
# replaced by the engine's own check on each layout.
GEOMETRY_MARKERS = (
    "BUBBLE-COORDS-OUTSIDE", "CLIPPED/GUTTER BUBBLE", "DETACHED TAIL",
    "BUBBLE BLOB", "speaker_distance_px", "bubble width", "bubble height",
    "bubble aspect", "padding_side_px", "padding_vertical_px",
    "tail_length_px", "tail_base_px", "tail_tip_gap_px", "BUBBLE OVERLAP",
    "every bubble needs x/y", "caption placement", "clearance_px",
    "bubble placement", "tail_kind", "tail_to ",
    "bubble has no tail_target", "bubbles need reading_order",
    "bubble lines", "caption lines")
# Deliberately NOT in the list (v1.5.1 review fix): banned/legacy
# bubble types, register/shape mismatches, a tail_target that names
# someone other than the speaker, and gutter bubble_space zones. Those
# are story or lettering-grammar errors the engine does not re-measure,
# so they still FAIL in engine-measured mode.


class _EngineMeasured(object):
    """Result proxy: drops declared-geometry failures (the engine owns
    them) and forwards everything else."""

    def __init__(self, inner):
        self._inner = inner

    def fail(self, msg):
        if any(m in msg for m in GEOMETRY_MARKERS):
            return
        self._inner.fail(msg)

    def __getattr__(self, name):
        return getattr(self._inner, name)


def _episode_staging(files, base_dir, result, label):
    """Episode-wide staging gates found by the E2 neutral audit
    (audit/v1.5.0/FIRST-READ-AUDITS.md): two characters keep their
    left/right sides from panel to panel (180-degree rule) unless a
    panel says crosses_line, and everyone who speaks is named on the
    page by the end of their second speaking panel."""
    panels, faces, texts, speaks = [], {}, [], {}
    for rel in files:
        data = _silent_json(Path(base_dir or ".") / rel)
        if not isinstance(data, dict):
            continue
        for p in sorted(data.get("panels") or [],
                        key=lambda q: q.get("y", 0)):
            panels.append(p)
        for fc in data.get("faces") or []:
            if fc.get("kind") != "device":
                faces.setdefault(fc.get("panel"), []).append(fc)
        for it in data.get("items") or []:
            texts.append((it.get("panel"), str(it.get("text") or "")))
            if it.get("kind", "bubble") == "bubble":
                speaks.setdefault(it.get("speaker"), [])
                if it.get("panel") not in speaks[it.get("speaker")]:
                    speaks[it.get("speaker")].append(it.get("panel"))
    order = [p.get("id") for p in panels]
    last = {}
    for p in panels:
        fs = faces.get(p.get("id"), [])
        xs = {fc.get("who"): fc["box"][0] + fc["box"][2] / 2
              for fc in fs if isinstance(fc.get("box"), list)}
        names = sorted(xs)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                a, b = names[i], names[j]
                now = xs[a] < xs[b]
                key = (a, b)
                if key in last and last[key][0] != now and \
                        not p.get("crosses_line"):
                    result.fail("%s SIDE-SWAP panel %s: %s and %s swap "
                                "left/right since panel %s; keep each on "
                                "their side, or set crosses_line: true on a "
                                "panel that shows the camera move"
                                % (label, p.get("id"), a, b, last[key][1]))
                last[key] = (now, p.get("id"))
    for who, pids in speaks.items():
        if not who or str(who).startswith("offpanel"):
            continue
        name = who
        for fs in faces.values():
            for fc in fs:
                if fc.get("who") == who and fc.get("name_on_page"):
                    name = fc["name_on_page"]
        upto = pids[1] if len(pids) > 1 else pids[-1]
        cut = order.index(upto) if upto in order else len(order) - 1
        allowed = set(order[:cut + 1])
        pat = re.compile(r"(?<!\w)%s(?!\w)" % re.escape(str(name)),
                         re.I)
        if not any(pat.search(t) for pid, t in texts if pid in allowed):
            result.fail("%s NAME-NOT-ON-PAGE: %s speaks in %s but is never "
                        "named in a line or caption by panel %s; readers "
                        "called them by coat colour. Name them in a line, or "
                        "set name_on_page on the face to the written form"
                        % (label, who, ", ".join(pids[:2]), upto))


def _engine_lettering(plan, base_dir, result, label):
    """Run scripts/letter.py's checks on every layout the plan names.
    Returns True when the plan is in engine-measured mode."""
    let = plan.get("lettering") if isinstance(plan, dict) else None
    if not isinstance(let, dict) or \
            let.get("measured_by") != "scripts/letter.py":
        return False
    files = let.get("layouts") or []
    if not files:
        result.fail("%s lettering.measured_by is scripts/letter.py but "
                    "lettering.layouts lists no layout files" % label)
        return True
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    try:
        import lettering_core as core
        import letter as letter_cli
    except ImportError as exc:
        result.fail("%s lettering engine unavailable (%s)" % (label, exc))
        return True
    plan_texts = {}
    for seg in plan.get("segments") or []:
        for x in (seg.get("panels_detail") or []) if isinstance(seg, dict) else []:
            for b in x.get("bubbles") or []:
                plan_texts.setdefault(x.get("id"), []).append(
                    str(b.get("text") or "").strip())
            cap = x.get("caption")
            if isinstance(cap, dict):
                plan_texts.setdefault(x.get("id"), []).append(
                    str(cap.get("text") or "").strip())
    seen = {}
    kits = {}
    for rel in files:
        path = Path(base_dir or ".") / rel
        data = _silent_json(path)
        if isinstance(data, dict):
            kits.setdefault(data.get("type_kit") or "(default)", []).append(rel)
        if not isinstance(data, dict):
            result.fail("%s lettering layout %s is missing or not JSON"
                        % (label, rel))
            continue
        if data.get("placed_by"):
            # a file letter.py wrote: restore its measured geometry
            layout, fails = letter_cli._restore(data)
            fails = fails or core.check(layout)
        else:
            # a raw layout, even one with some hand-placed items:
            # place() leaves positioned items alone (as letter.py does)
            layout, fails = core.load_layout(data)
            fails = fails or core.place(layout) or core.check(layout)
        for f in fails:
            result.fail("%s LETTERING %s: %s" % (label, rel, f))
        for it, whole in core.chain_texts(data.get("items") or []):
            if it.get("kind") in ("bubble", "caption", None):
                seen.setdefault(it.get("panel"), []).append(whole)
    # v1.5.1 (fresh-agent run): the plan named Patrick Hand while the
    # layouts lettered in the default kit's Kalam. The plan's dialogue
    # font must be the face the engine actually draws.
    pfont = str(((let.get("font") or {}).get("name")) or "").strip()
    if pfont and len(kits) == 1:
        kit = next(iter(kits))
        kit = kit if kit in core.TYPE_KITS else core.DEFAULT_KIT["en"]
        fid = core.TYPE_KITS[kit]["dialogue"]
        stem = Path(core.FONT_LIBRARY[fid][0]).stem.split("-")[0].lower()
        if re.sub(r"[^a-z]", "", pfont.lower().split()[0]) not in \
                re.sub(r"[^a-z]", "", stem):
            result.fail("%s FONT-PLAN-MISMATCH: lettering.font.name %r but "
                        "the layouts letter dialogue in %s (kit %s). Fix: "
                        "name the kit's face in the plan, or set the kit / "
                        "fonts lock in the layouts"
                        % (label, pfont, FONT_FAMILY_NAMES.get(fid, fid),
                           kit))
    if len(kits) > 1:
        result.fail("%s TYPE-KIT-MIXED: layouts use different type kits %s; "
                    "lock ONE kit per series (controls.json type_kit)"
                    % (label, "; ".join("%s: %s" % (k, ", ".join(v))
                                        for k, v in sorted(kits.items()))))
    # the art must show the face the plan asked the image model for
    # (the reference episode planned "shock" and drew a calm smile)
    plan_expr = {}
    for seg in plan.get("segments") or []:
        for x in (seg.get("panels_detail") or []) if isinstance(seg, dict) else []:
            for r in x.get("reference_selection") or []:
                if isinstance(r, dict) and r.get("kind") == "character" \
                        and r.get("expression"):
                    plan_expr[(x.get("id"), r.get("subject"))] = \
                        str(r["expression"]).strip().lower()
    for rel in files:
        data = _silent_json(Path(base_dir or ".") / rel)
        for fc in (data or {}).get("faces") or [] if isinstance(
                data, dict) else []:
            want = plan_expr.get((fc.get("panel"), fc.get("who")))
            got = str(fc.get("expression") or "").strip().lower()
            if want and got and want != got:
                result.fail("%s EXPRESSION-PLAN-MISMATCH %s panel %s: plan "
                            "asks %s for %r, the layout draws %r"
                            % (label, rel, fc.get("panel"), fc.get("who"),
                               want, got))
    _episode_staging(files, base_dir, result, label)
    for pid, texts in plan_texts.items():
        for t in texts:
            if t and t not in seen.get(pid, []):
                result.fail("%s LETTERING-TEXT-DIFF panel %s: plan line "
                            "%r is not in its lettering layout"
                            % (label, pid, t))
    return True

def _check_form_plan(plan, result, label="segment plan",
                     place_entries=None, character_entries=None,
                     base_dirs=(), planned_places=None,
                     library_complete=None, path_mode="strict",
                     base_dir=None, folder_mode=False):
    """Anti-stiff + place/character-reference checks on panels_detail
    and on video/animation/generation shots. Returns True if the plan
    had panel detail (shots alone do not satisfy the panel gate).
    Bad types (segments as a number, panels_detail as a number) fail
    in plain words, never with a traceback."""
    if isinstance(plan, dict) and _engine_lettering(plan, base_dir,
                                                     result, label):
        result = _EngineMeasured(result)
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
    # v1.5.0 (fresh-agent finding): the variety quotas are episode
    # quotas. A short plan (a sample, an opening, a 4-8 panel piece)
    # scales them instead of forcing filler panels into it.
    n_pan = len(panels)
    short_plan = n_pan < 12
    need_types = min(n_pan, 5, max(2, n_pan - 2)) if short_plan else 5
    need_d = (1 if n_pan >= 4 else 0) if short_plan else 2
    if len(set(types)) < need_types:
        result.fail("%s uses only %d panel types %s; use at least %d of "
                    "A-H (uniform grid is stiff)" % (label, len(set(types)), sorted(set(str(t) for t in types)), need_types))
    if types.count("D") < need_d:
        result.fail("%s needs at least %d detail insert(s) (type D)"
                    % (label, need_d))
    if not short_plan and not ({"F", "G"} & set(types)):
        result.fail("%s needs a tall peak (F) or fade/memory (G) panel" % label)
    waived = _waived_rules(plan, result, label)
    _check_locks_and_gates(plan, panels, result, label,
                           base_dir=base_dir,
                           folder_mode=folder_mode)
    _check_story(plan, result, label)
    _check_panel_specs(panels, result, label)
    _check_copied_blocks(plan, panels, result, label, character_by_name)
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
        # Anti-"tagged AI image" test: every panel must prove it is a
        # story panel, not a pretty picture with a tag. Missing any
        # field is a FAIL, not a style opinion.
        for field in ("story_beat", "composition", "continuity_link",
                      "camera_purpose"):
            if not isinstance(x.get(field), str) \
                    or len(x[field].strip()) < 8:
                result.fail("%s panel %s missing %s; anti-tagged-AI-"
                            "image test fails (story_beat, composition, "
                            "continuity_link, bubble_space, "
                            "camera_purpose are all required)"
                            % (label, pid, field))
        for field in ("story_beat", "composition"):
            text = x.get(field)
            if not isinstance(text, str):
                continue
            for phrase, pattern in BANNED_PLACEMENT_RES:
                for match in pattern.finditer(text):
                    before_words = _identity_tokens(
                        text[:match.start()])[-3:]
                    if _NEGATIONS & set(before_words):
                        continue  # naming the ban to obey it
                    result.fail(
                        "%s panel %s %s says %r, which contradicts "
                        "the nano-default placement lock (no pill, no "
                        "floating in white, no rectangle caption, "
                        "no rounded rect; every speech bubble sits "
                        "fully inside its panel next to its speaker, "
                        "caption is bare text hugging its own "
                        "panel); structured placement cannot "
                        "claim the preset while the plan "
                        "prose stages a banned placement"
                        % (label, pid, field, phrase))
        chars = x.get("characters") or []
        if not isinstance(chars, list) or \
                not all(isinstance(c, str) for c in chars):
            result.fail("%s panel %s characters must be a list of "
                        "names" % (label, pid))
            chars = []
        if len(chars) != len(set(chars)):
            result.fail("%s panel %s characters list duplicates a "
                        "character; counts are derived, not padded"
                        % (label, pid))
        if x.get("subjects") != len(chars):
            result.fail("%s panel %s subjects %r != %d named "
                        "characters; subjects cannot hide a crowd"
                        % (label, pid, x.get("subjects"), len(chars)))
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
        shot = x.get("shot")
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
        # Character-count / face-size floors (face gate is an
        # inferred house gate, labelled as such in the references:
        # speaking face >=120px, emotional >=200px at 800).
        if shot in ("ecu", "close", "medium", "detail") \
                and len(chars) > 3:
            result.fail("%s panel %s has %d named characters in a "
                        "%s shot; max 3 named characters in "
                        "close/medium (group wide is establishing "
                        "only)" % (label, pid, len(chars), shot))
        if shot == "wide" and len(chars) > 3 and bubbles \
                and "group-wide" not in waived:
            result.fail("%s panel %s group wide shot carries "
                        "dialogue with %d named characters; group "
                        "wide is establishing with no dialogue, or "
                        "record a structured group-wide waiver"
                        % (label, pid, len(chars)))
        if shot == "wide" and len(chars) > 3 \
                and x.get("establishing") is not True \
                and "group-wide" not in waived:
            result.fail("%s panel %s group wide shot is not marked "
                        "establishing; wide group panels establish "
                        "place, they do not carry the scene"
                        % (label, pid))
        if t == "H" and (chars or bubbles):
            result.fail("%s panel %s type H is the narration-alone "
                        "beat: no art panel, no speech bubbles, one "
                        "caption only" % (label, pid))
        face = x.get("face_px_at_800")
        # planned head height of the nearest PERSON speaking; a radio,
        # console or off-panel voice has no face to size (iteration-2
        # fresh agent). The engine's measured floor is the face-box
        # width, 90px (lettering_core.SPEAKER_FACE_MIN); this planned
        # 120px head height is the target the art is prompted for.
        people = [b for b in bubbles if isinstance(b, dict)
                  and str(b.get("register") or "speech") not in
                  ("device", "system", "vote")
                  and not str(b.get("speaker") or "").startswith(
                      "offpanel")]
        if people and (not _is_int(face) or face < 120):
            result.fail("%s panel %s speaking face %r under 120px "
                        "at 800 (planned head height; the engine also "
                        "measures the face box, floor 90px wide); crop "
                        "closer, do not caption over a tiny face"
                        % (label, pid, face))
        if x.get("emotional_turn") is True \
                and (not _is_int(face) or face < 200):
            result.fail("%s panel %s emotional-turn face %r under "
                        "200px at 800 (inferred face gate); the "
                        "reaction must read at phone 390px"
                        % (label, pid, face))
        # Caption: mode from the LOCK (CAPTION_MODES); box-inside by
        # default, bare-gutter or capsule only when the LOCK says so.
        # Law/place/time only, 1-2 lines, clearance >=56px.
        caption = x.get("caption")
        if caption is not None and not isinstance(caption, dict):
            result.fail("%s panel %s caption must be one object or "
                        "null (max 1 caption per panel)"
                        % (label, pid))
            caption = None
        caption_words = 0
        if isinstance(caption, dict):
            caption_words = len(str(caption.get("text") or "").split())
            lock_mode = (plan.get("lettering") or {}).get(
                "caption_mode") or "box-inside"
            if caption.get("mode") != lock_mode:
                result.fail("%s panel %s caption mode %r != LOCK "
                            "caption_mode %r; never mix bare + "
                            "capsule captions in one series"
                            % (label, pid, caption.get("mode"),
                               lock_mode))
            if lock_mode == "bare-gutter" \
                    and caption.get("shape") != "bare":
                result.fail("%s panel %s caption shape %r must be "
                            "bare; caption is bare text in the "
                            "white gutter, no box, no capsule, "
                            "no rectangle" % (label, pid,
                                              caption.get("shape")))
            if lock_mode == "box-inside" \
                    and caption.get("shape") != "box":
                result.fail("%s panel %s caption shape %r must be box "
                            "under a box-inside LOCK" % (
                                label, pid, caption.get("shape")))
            if lock_mode == "capsule" \
                    and caption.get("shape") != "capsule":
                result.fail("%s panel %s caption shape %r must be "
                            "capsule under a dark/full-bleed LOCK "
                            "(adapted fallback, badged as such)"
                            % (label, pid, caption.get("shape")))
            if caption.get("speaker") or caption.get("kind") == \
                    "off-camera":
                result.fail("%s panel %s DIALOGUE-AS-CAPTION: caption "
                            "carries a spoken line (speaker %r); narration "
                            "never speaks for a character. Use a bubble "
                            "with speaker offpanel:left/right/top"
                            % (label, pid, caption.get("speaker")))
            if caption.get("kind") not in CAPTION_KINDS:
                result.fail("%s panel %s caption kind %r not in %s"
                            % (label, pid, caption.get("kind"),
                               sorted(CAPTION_KINDS)))
            if caption_words > 12:
                result.fail("%s panel %s caption is %d words; "
                            "caption max 12 words, cut it or show "
                            "it in art" % (label, pid, caption_words))
            if caption.get("words") is not None \
                    and caption.get("words") != caption_words:
                result.fail("%s panel %s caption words %r != actual "
                            "%d; word counts are derived"
                            % (label, pid, caption.get("words"),
                               caption_words))
            if not _is_int(caption.get("lines")) \
                    or not 1 <= caption["lines"] <= 2:
                result.fail("%s panel %s caption lines %r outside "
                            "1-2; split a long caption, never "
                            "shrink it to one long line"
                            % (label, pid, caption.get("lines")))
            if caption.get("text_on_prop") and not caption.get(
                    "diegetic_sign_locked"):
                result.fail("%s panel %s TEXT-ON-PROP FAIL: "
                            "narration printed on a book/prop "
                            "page with no caption system; "
                            "narration is a caption (box-inside, "
                            "bare-gutter or capsule per the LOCK) "
                            "(or locked capsule) only, diegetic "
                            "sign text only when locked"
                            % (label, pid))
            allowed = CAPTION_PLACEMENTS.get(lock_mode,
                                             ("gutter-above",
                                              "gutter-below"))
            if caption.get("placement") not in allowed:
                result.fail("%s panel %s caption placement %r must be "
                            "one of %s under caption_mode %r; a box "
                            "sits inside its own panel, bare text hugs "
                            "its panel from the gutter"
                            % (label, pid, caption.get("placement"),
                               list(allowed), lock_mode))
            # v1.5.0: one rule with the engine: a caption hugs the
            # panel it narrates (0-70px), it never floats between panels
            if not _is_number(caption.get("clearance_px")) \
                    or not 0 <= caption["clearance_px"] <= 70:
                result.fail("%s panel %s caption clearance_px %r "
                            "outside 0-70; narration hugs the panel it "
                            "narrates and never floats between panels "
                            "(CAPTION-UNANCHORED)"
                            % (label, pid,
                               caption.get("clearance_px")))
            lock_align = (plan.get("lettering") or {}).get(
                "caption_alignment")
            if caption.get("alignment") not in ("center",
                                                "panel-edge-left") \
                    or (lock_align
                        and caption.get("alignment") != lock_align):
                result.fail("%s panel %s caption alignment %r "
                            "must match the LOCK alignment %r; "
                            "never mix alignments in one episode"
                            % (label, pid, caption.get("alignment"),
                               lock_align))
            # Narration must match its panel (owner: narration
            # not matching is the main problem). Beat-match audit
            # fields are required; mismatch FAILS.
            if caption.get("caption_beat_id") != pid \
                    or caption.get("panel_beat_id") != pid:
                result.fail("%s panel %s NARRATION MISMATCH "
                            "FAIL: caption_beat_id %r / "
                            "panel_beat_id %r must both equal "
                            "the panel id %r; narration is "
                            "placed with its own panel beat, "
                            "never floating or on the next panel"
                            % (label, pid,
                               caption.get("caption_beat_id"),
                               caption.get("panel_beat_id"), pid))
            audit = caption.get("caption_audit")
            if isinstance(audit, dict) and str(audit.get("status") or "") \
                    .lower().startswith("pending") and hasattr(result,
                                                               "pend"):
                result.pend("%s panel %s caption_audit is pending: a "
                            "neutral reader must check the caption "
                            "against the panel" % (label, pid))
            elif not isinstance(audit, dict) or audit.get(
                    "beat_match") is not True or audit.get(
                    "visual_match") is not True or audit.get(
                    "time_place_match") is not True \
                    or not audit.get("auditor"):
                result.fail("%s panel %s NARRATION AUDIT FAIL: "
                            "caption_audit {beat_match, "
                            "visual_match, time_place_match, "
                            "auditor} all true/named required; "
                            "caption must match the panel "
                            "visual beat, time, place, speaker"
                            % (label, pid))
            if caption.get("kind") == "clock" \
                    and caption.get("time_change") is not True:
                result.fail("%s panel %s clock caption without a "
                            "time change; clock captions only on "
                            "time change, never as decoration"
                            % (label, pid))
            if CLOCK_RE.search(str(caption.get("text") or "")) \
                    and caption.get("time_change") is not True:
                result.fail("%s panel %s caption shows a clock time "
                            "but time_change is not true; clock "
                            "captions only on time change"
                            % (label, pid))
        if t == "H" and not isinstance(caption, dict):
            result.fail("%s panel %s H narration-alone beat needs "
                        "exactly one caption"
                        % (label, pid))
        # Bubbles (nano-default): shape = register, width
        # text-driven clamped 220-680, aspect 1.25-2.3, padding
        # side >=40 / vertical >=28, stubby triangle tail
        # stopping short of the head, target named per bubble.
        for b in bubbles:
            bubble_types.add(b.get("type"))
            btype = b.get("type")
            register = b.get("register")
            if register not in REGISTER_SHAPES:
                result.fail("%s panel %s bubble register %r not "
                            "in %s; shape = register"
                            % (label, pid, register,
                               sorted(REGISTER_SHAPES)))
            elif btype in LEGACY_BUBBLE_TYPES:
                result.fail("%s panel %s bubble type %r is "
                            "banned/legacy; use %s"
                            % (label, pid, btype,
                               LEGACY_BUBBLE_TYPES[btype]))
            elif btype != REGISTER_SHAPES[register]:
                result.fail("%s panel %s bubble type %r does not "
                            "match register %r (must be %r); one "
                            "shape per register, wrong register "
                            "once = segment FAIL"
                            % (label, pid, btype, register,
                               REGISTER_SHAPES[register]))
            placement = b.get("placement")
            if placement in GUTTER_PLACEMENTS:
                result.fail("%s panel %s GUTTER BUBBLE FAIL: "
                            "placement %r strands the bubble in "
                            "the white gutter between panels; "
                            "every bubble sits inside the panel "
                            "art area adjacent to its speaker "
                            "(only a bare narration caption may "
                            "use the gutter)"
                            % (label, pid, placement))
            elif placement not in BUBBLE_PLACEMENTS:
                result.fail("%s panel %s bubble placement %r "
                            "must be in-panel-top, in-panel-left, "
                            "in-panel-right, or in-panel-bottom"
                            % (label, pid, placement))
            # v1.5.0 (bypass B03): never trust a typed in_panel_pct.
            # Bubble x/y/w/h are panel-local; the whole box must lie
            # inside the panel rectangle.
            pw0, ph0 = x.get("w"), x.get("h")
            if all(_is_number(b.get(k)) for k in ("x", "y", "w", "h")) \
                    and _is_number(pw0) and _is_number(ph0) \
                    and pw0 > 0 and ph0 > 0:
                if b["x"] < 0 or b["y"] < 0 or \
                        b["x"] + b["w"] > pw0 or b["y"] + b["h"] > ph0:
                    result.fail("%s panel %s BUBBLE-COORDS-OUTSIDE: "
                                "bubble box x=%s y=%s w=%s h=%s does not "
                                "fit inside the %sx%s panel; the measured "
                                "box wins over any declared in_panel_pct"
                                % (label, pid, b["x"], b["y"], b["w"],
                                   b["h"], pw0, ph0))
            elif pw0 and ph0:
                result.fail("%s panel %s BUBBLE-COORDS-OUTSIDE: bubble "
                            "needs panel-local x, y, w, h so in-panel "
                            "placement is measured, not declared"
                            % (label, pid))
            # Measured phone-audit fields (390px audit records
            # them): bubble area inside panel art, and bubble
            # edge distance to the speaker head/mouth.
            pct = b.get("in_panel_pct")
            if not _is_number(pct) or pct < 100:
                result.fail("%s panel %s CLIPPED/GUTTER BUBBLE "
                            "FAIL: in_panel_pct %r must be 100; "
                            "the whole bubble sits inside the "
                            "panel art, never clipped by the "
                            "panel edge or stranded in the "
                            "gutter" % (label, pid, pct))
            if b.get("tail_connected") is not True \
                    and register not in NO_TAIL_REGISTERS:
                result.fail("%s panel %s DETACHED TAIL FAIL: "
                            "tail_connected must be true; the "
                            "tail is one connected triangle from "
                            "the bubble rim to near the speaker "
                            "mouth, never a floating spear"
                            % (label, pid))
            if b.get("text_on_prop") and not b.get(
                    "diegetic_sign_locked"):
                result.fail("%s panel %s TEXT-ON-PROP FAIL: "
                            "dialogue/narration printed on a "
                            "prop/object; narration lives in "
                            "the caption system only, diegetic "
                            "sign text only when locked"
                            % (label, pid))
            pw, ph = x.get("w"), x.get("h")
            if _is_number(pw) and _is_number(ph) \
                    and _is_number(b.get("w")) \
                    and _is_number(b.get("h")) \
                    and b["w"] * b["h"] > 0.35 * pw * ph:
                result.fail("%s panel %s BUBBLE BLOB FAIL: "
                            "bubble covers over 35%% of the "
                            "panel; a huge white blob covering "
                            "the art fails, split the line or "
                            "restage" % (label, pid))
            dist = b.get("speaker_distance_px")
            if not _is_number(dist) or not 0 <= dist <= 160:
                result.fail("%s panel %s bubble "
                            "speaker_distance_px %r outside "
                            "0-160 at 800; the bubble sits "
                            "adjacent to the speaker head/mouth, "
                            "never far away with a long antenna "
                            "tail" % (label, pid, dist))
            locks = (plan.get("lettering") or {}).get(
                "register_locks") or []
            if register in LOCKED_REGISTERS \
                    and register not in locks:
                result.fail("%s panel %s %s bubble (%s) has no "
                            "series LOCK: black-fill and spiky "
                            "bubbles FAIL unless "
                            "lettering.register_locks explicitly "
                            "lists %r and the line truly is a "
                            "shout/despair/urgent thought"
                            % (label, pid, register, btype,
                               register))
            fill = str(b.get("fill") or "").lower()
            if fill in ("black", "#000", "#000000") \
                    and register != "despair":
                result.fail("%s panel %s BLACK-FILL FAIL: "
                            "dialogue bubble fill %r; black "
                            "filled oval with white text is "
                            "despair register only, with a lock"
                            % (label, pid, b.get("fill")))
            actual_words = len(str(b.get("text") or "").split())
            if actual_words > 35:
                result.fail("%s panel %s bubble is %d words; hard "
                            "ceiling 35 words per bubble, split "
                            "across panels" % (label, pid,
                                                actual_words))
            elif actual_words > 20 and "dialogue" not in waived:
                result.fail("%s panel %s bubble flagged at %d "
                            "words (target <=14, flag >20, hard "
                            "<=35); split it or record a structured "
                            "dialogue waiver" % (label, pid,
                                                 actual_words))
            if not _is_int(b.get("lines")) or not 1 <= b["lines"] <= 4:
                result.fail("%s panel %s bubble lines %r outside "
                            "1-4; split long lines, never shrink "
                            "type" % (label, pid, b.get("lines")))
            if not str(b.get("text") or "").strip():
                result.fail("%s panel %s bubble has no text"
                            % (label, pid))
            if b.get("words") is not None \
                    and b.get("words") != actual_words:
                result.fail("%s panel %s bubble words %r != "
                            "actual %d; word counts are derived, "
                            "not declared" % (label, pid,
                                              b.get("words"),
                                              actual_words))
            if not _is_int(b.get("w")) or not 220 <= b["w"] <= 680:
                result.fail("%s panel %s bubble width %r outside "
                            "220-680 at 800 canvas; width follows "
                            "text, clamped" % (label, pid, b.get("w")))
            if not _is_int(b.get("h")) or b["h"] < 80:
                result.fail("%s panel %s bubble height %r too "
                            "small; height = lines x line-height "
                            "+ vertical padding" % (label, pid,
                                                   b.get("h")))
            elif _is_int(b.get("w")) and b["h"]:
                aspect = b["w"] / b["h"]
                floor = 1.0 if (_is_int(b.get("lines"))
                                and b["lines"] >= 3) else 1.25
                if not floor <= aspect <= 2.3:
                    result.fail("%s panel %s bubble aspect %.2f "
                                "outside %.2f-2.3; smooth "
                                "horizontal oval, wider than tall "
                                "(near-round only for 3+ short "
                                "stacked lines)"
                                % (label, pid, aspect, floor))
            if not _is_number(b.get("padding_side_px")) \
                    or b["padding_side_px"] < 40:
                result.fail("%s panel %s bubble padding_side_px "
                            "%r under 40; text never touches the "
                            "rim, widen the bubble"
                            % (label, pid, b.get("padding_side_px")))
            if not _is_number(b.get("padding_vertical_px")) \
                    or b["padding_vertical_px"] < 28:
                result.fail("%s panel %s bubble "
                            "padding_vertical_px %r under 28"
                            % (label, pid,
                               b.get("padding_vertical_px")))
            if not b.get("tail_target"):
                result.fail("%s panel %s bubble has no tail_target; "
                            "the script names the tail target per "
                            "bubble" % (label, pid))
            elif register not in ("system", "vote") \
                    and b["tail_target"] != b.get("speaker") \
                    and not (str(b.get("speaker", "")).startswith(
                        "offpanel") and str(b["tail_target"]).startswith(
                            ("offpanel", "panel-edge"))):
                result.fail("%s panel %s tail_target %r is not "
                            "its speaker; tail_target names who "
                            "the tail aims at"
                            % (label, pid, b["tail_target"]))
            want_tail_to = TAIL_TO_BY_REGISTER.get(register,
                                                   "mouth")
            if b.get("tail_to") != want_tail_to:
                result.fail("%s panel %s bubble tail_to %r must "
                            "be %s (speech to mouth/head area, "
                            "thought to head, device to device)"
                            % (label, pid, b.get("tail_to"),
                               want_tail_to))
            tail_kind = b.get("tail_kind")
            if register in NO_TAIL_REGISTERS:
                if tail_kind not in ("none", None):
                    result.fail("%s panel %s %s bubble tail_kind "
                                "%r must be none; urgent thought "
                                "and vote pairs carry no tail"
                                % (label, pid, register, tail_kind))
            elif register == "quiet-thought":
                if tail_kind not in ("dotted-chain", "none"):
                    result.fail("%s panel %s quiet-thought "
                                "tail_kind %r must be dotted-chain "
                                "(shrinking circles to the thinker) "
                                "or none alone in the gutter"
                                % (label, pid, tail_kind))
                elif tail_kind == "dotted-chain" and \
                        b.get("tail_circles_px") != [18, 12, 8]:
                    result.fail("%s panel %s quiet-thought "
                                "tail_circles_px %r must be "
                                "[18, 12, 8] shrinking toward the "
                                "thinker" % (label, pid,
                                             b.get("tail_circles_px")))
            elif register == "system":
                if tail_kind not in ("triangle", "none"):
                    result.fail("%s panel %s system bubble "
                                "tail_kind %r must be triangle or "
                                "none" % (label, pid, tail_kind))
            else:
                if tail_kind != "triangle":
                    result.fail("%s panel %s bubble tail_kind %r "
                                "must be triangle; one straight "
                                "stubby triangle per speech/shout "
                                "bubble" % (label, pid, tail_kind))
            if tail_kind == "triangle":
                for field, lo, hi in (("tail_length_px", 28, 60),
                                      ("tail_base_px", 18, 36),
                                      ("tail_tip_gap_px", 12, 45)):
                    value = b.get(field)
                    if not _is_number(value) \
                            or not lo <= value <= hi:
                        result.fail("%s panel %s bubble %s %r "
                                    "outside %d-%d; stubby tail "
                                    "stops short of the head, "
                                    "indicating, never touching"
                                    % (label, pid, field, value,
                                       lo, hi))
            if register == "vote" and \
                    str(b.get("text") or "") != \
                    str(b.get("text") or "").upper():
                result.fail("%s panel %s vote bubble text must "
                            "be ALL-CAPS bold choice text"
                            % (label, pid))
            if b.get("speaker") and b["speaker"] not in chars \
                    and register not in ("device", "system") \
                    and not b.get("overheard") \
                    and not str(b["speaker"]).startswith("offpanel") \
                    and placement not in ("gutter",
                                          "gutter-above",
                                          "gutter-below"):
                result.fail("%s panel %s speaker %s not in panel "
                            "characters" % (label, pid,
                                            b["speaker"]))
            if register == "device" and not b.get("device"):
                result.fail("%s panel %s device bubble needs "
                            "device named (phone/radio/TV/robot)"
                            % (label, pid))
        # No bubble overlap: declared boxes (x, y, w, h at 800)
        # must not intersect; overlapping ovals FAIL.
        boxes = [b for b in bubbles if all(
            _is_number(b.get(k)) for k in ("x", "y", "w", "h"))]
        if len(boxes) != len(bubbles):
            result.fail("%s panel %s every bubble needs x/y "
                        "box coordinates at 800 so overlap and "
                        "clipping can be audited" % (label, pid))
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                a, c = boxes[i], boxes[j]
                if (a["x"] < c["x"] + c["w"]
                        and c["x"] < a["x"] + a["w"]
                        and a["y"] < c["y"] + c["h"]
                        and c["y"] < a["y"] + a["h"]):
                    result.fail("%s panel %s BUBBLE OVERLAP "
                                "FAIL: bubbles %d and %d "
                                "overlap; stagger them inside "
                                "the panel, never stack ovals"
                                % (label, pid, i + 1, j + 1))
        # Reading order across caption + bubbles: unique, sequential.
        orders = []
        if isinstance(caption, dict):
            orders.append(caption.get("reading_order"))
        orders += [b.get("reading_order") for b in bubbles]
        if orders and orders != list(range(1, len(orders) + 1)):
            result.fail("%s panel %s reading_order %r must run "
                            "1..%d top-to-bottom; height decides "
                            "reading order" % (label, pid, orders,
                                                len(orders)))
        # Reserved bubble space: dialogue locked before layout
        # means the space is planned (straddle zone / gutter beat
        # included), clear of faces, big enough.
        space = x.get("bubble_space")
        if not isinstance(space, dict):
            result.fail("%s panel %s missing bubble_space; "
                            "reserved bubble space is required per "
                            "panel (dialogue locked before layout)"
                            % (label, pid))
        else:
            has_text = bool(bubbles) or isinstance(caption, dict)
            if has_text:
                if space.get("reserved") is not True:
                    result.fail("%s panel %s bubble_space.reserved "
                                    "must be true where text sits; "
                                    "reserve the space before art"
                                    % (label, pid))
                zone = space.get("zone")
                if zone not in BUBBLE_SPACE_ZONES or zone == "none":
                    result.fail("%s panel %s bubble_space.zone %r "
                                    "must name an in-panel zone "
                                    "(top/upper/lower) for bubbles; "
                                    "white-gutter is caption-only"
                                    % (label, pid, zone))
                if bubbles and zone not in IN_PANEL_ZONES:
                    result.fail("%s panel %s GUTTER BUBBLE FAIL: "
                                    "bubble_space.zone %r reserves "
                                    "gutter space for bubbles; "
                                    "reserve space inside the "
                                    "panel art, adjacent to the "
                                    "speaker" % (label, pid, zone))
                if space.get("clear_of_faces") is not True:
                    result.fail("%s panel %s bubble_space."
                                    "clear_of_faces must be true; "
                                    "lettering never covers a face"
                                    % (label, pid))
                text_widths = [b.get("w") for b in bubbles
                               if _is_int(b.get("w"))]
                if isinstance(caption, dict) \
                        and _is_int(caption.get("w")):
                    text_widths.append(caption["w"])
                if text_widths and (not _is_int(space.get("w"))
                                    or space["w"] < max(text_widths)):
                    result.fail("%s panel %s bubble_space width %r "
                                    "smaller than its widest text "
                                    "%d; reserved space must fit "
                                    "the bubbles" % (label, pid,
                                                     space.get("w"),
                                                     max(text_widths)))
                if not _is_int(space.get("h")) or space["h"] < 60:
                    result.fail("%s panel %s bubble_space height "
                                    "%r too small for lettering; "
                                    "reserve real height"
                                    % (label, pid, space.get("h")))
            else:
                if space.get("reserved") is not False \
                        or not space.get("reason"):
                    result.fail("%s panel %s bubble_space on a "
                                    "text-free panel must be "
                                    "{reserved: false, reason: ...}; "
                                    "silence is written, not blank"
                                    % (label, pid))
        # SFX (nano-default): hand-lettered on art beside its
        # visible source, size by volume band, lowercase small /
        # ALL-CAPS peak, one per source, max 2 per panel (plan
        # field is one object or a list of up to two).
        sfx_raw = x.get("sfx")
        sfx_items = sfx_raw if isinstance(sfx_raw, list) else \
            ([sfx_raw] if sfx_raw is not None else [])
        if sfx_raw is not None and not all(
                isinstance(v, dict) for v in sfx_items):
            result.fail("%s panel %s sfx must be one object, a "
                            "list of up to two, or null"
                            % (label, pid))
            sfx_items = [v for v in sfx_items
                         if isinstance(v, dict)]
        if len(sfx_items) > 2:
            result.fail("%s panel %s has %d SFX; max 2 per panel, "
                            "one per visible source"
                            % (label, pid, len(sfx_items)))
        for sfx in sfx_items:
            sfx_words = len(str(sfx.get("text") or "").split())
            if not sfx.get("text"):
                result.fail("%s panel %s sfx needs exact text "
                            "from the script" % (label, pid))
            elif sfx_words > MAX_SFX_WORDS:
                result.fail("%s panel %s sfx is %d words; sfx max "
                            "%d words, SFX is a sound not "
                            "narration in disguise (caption "
                            "budget cannot be bypassed through "
                            "sfx.text; use a caption or dialogue "
                            "bubble)" % (label, pid, sfx_words,
                                         MAX_SFX_WORDS))
            if sfx.get("placement") not in (
                    "in-panel-at-source", "gutter-before"):
                result.fail("%s panel %s sfx placement %r must "
                                    "be in-panel-at-source (beside "
                                    "its visible source) or "
                                    "gutter-before (sound first, "
                                    "source next panel)"
                                    % (label, pid,
                                       sfx.get("placement")))
            if sfx.get("placement") == "gutter-before" \
                    and sfx.get("source_next_panel") is not True:
                result.fail("%s panel %s sound-first sfx needs "
                                    "source_next_panel true; sound "
                                    "before source, never after"
                                    % (label, pid))
            band = sfx.get("size_band")
            if band not in SFX_SIZE_BANDS:
                result.fail("%s panel %s sfx size_band %r must "
                            "be small, medium, or peak"
                            % (label, pid, band))
            elif not _is_number(sfx.get("size_px")) or not \
                    SFX_SIZE_BANDS[band][0] <= sfx["size_px"] \
                    <= SFX_SIZE_BANDS[band][1]:
                result.fail("%s panel %s sfx size_px %r outside "
                            "%s band %d-%d at 800; SFX readable "
                            "at 390px, never shrunk"
                            % (label, pid, sfx.get("size_px"),
                               band, SFX_SIZE_BANDS[band][0],
                               SFX_SIZE_BANDS[band][1]))
            if not _meaningful(sfx.get("source"), 8):
                result.fail("%s panel %s sfx needs source naming "
                            "the visible sound source it sits "
                            "beside; no SFX without a source"
                            % (label, pid))
            text = str(sfx.get("text") or "")
            # v1.5.0: case rules apply only to scripts that have case
            # (Bangla has none), and small SFX case follows the locked
            # SFX font (the bundled Bangers is capitals only); size
            # band carries the volume.
            cased = any(c.isalpha() and c.lower() != c.upper()
                        for c in text)
            if band == "peak" and cased and text != text.upper():
                result.fail("%s panel %s peak sfx %r must be "
                            "ALL-CAPS (large/violent sound)"
                            % (label, pid, text))
        power = x.get("power")
        if power and not (isinstance(power, dict) and power.get("cost")
                          and power.get("state_change")):
            result.fail("%s panel %s power beat needs cost + state_change" % (label, pid))
    vote_bubbles = [b for x in panels
                    for b in (x.get("bubbles") or [])
                    if isinstance(b, dict)
                    and b.get("register") == "vote"]
    if vote_bubbles and len(vote_bubbles) != 2:
        result.fail("%s vote register needs an equal pair of "
                    "choice ovals side by side in the gutter "
                    "(found %d); a lone vote bubble is not a "
                    "choice" % (label, len(vote_bubbles)))
    elif len(vote_bubbles) == 2 and \
            vote_bubbles[0].get("w") != vote_bubbles[1].get("w"):
        result.fail("%s vote pair widths %r/%r must be equal; "
                    "paired equal size, read left then right"
                    % (label, vote_bubbles[0].get("w"),
                       vote_bubbles[1].get("w")))
    narration_moment = "H" in types or any(
        isinstance(v, dict)
        and (v.get("placement") == "gutter-before"
             or v.get("sound_first") is True)
        for x in panels
        for v in (x.get("sfx") if isinstance(x.get("sfx"), list)
                  else [x.get("sfx")]))
    if not narration_moment and len(panels) >= 12:
        result.fail("%s needs an H narration-alone beat or a "
                    "sound-first SFX moment; the gutter holds "
                    "caption/thought/system/vote beats and "
                    "sound-first SFX, read top-to-bottom"
                    % label)
    for x in panels:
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
    # v1.5.0: the old "use at least 2-3 bubble shapes" quota was
    # removed (finding F-D7). It forced decorative shape variety onto
    # plain conversation; a shape must match the line's register,
    # never a quota. Readability beats decoration.
    del bubble_total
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
    if len(panels) >= 6:
        gap_values = {x.get("gap_after_px") for x in panels}
        if len(gap_values) < 3:
            result.fail("%s uniform gutters: only %d distinct gap "
                        "values; gutter is story time and must vary "
                        "(continuous/cut/beat/breath/scene)"
                        % (label, len(gap_values)))
        heights = {x.get("h") for x in panels if x.get("type") != "H"}
        if len(heights) < 3:
            result.fail("%s uniform panels: only %d distinct panel "
                        "heights; panel size is importance and must "
                        "vary" % (label, len(heights)))
    # No clock-box / caption repetition: same caption text or
    # more than 2 clock captions in an episode FAILS.
    cap_texts = [str(x["caption"].get("text") or "").strip().lower()
                 for x in panels if isinstance(x.get("caption"), dict)]
    dupes = sorted({t for t in cap_texts if t and cap_texts.count(t) > 1})
    if dupes:
        result.fail("%s CAPTION REPETITION FAIL: repeated "
                    "narration %r; one narration system, each "
                    "caption matches its own panel beat only"
                    % (label, dupes))
    clocks = sum(1 for x in panels if isinstance(x.get("caption"), dict)
                 and x["caption"].get("kind") == "clock")
    if clocks > 2:
        result.fail("%s CLOCK-BOX FAIL: %d clock captions; max 2 "
                    "per episode, time shown in art otherwise"
                    % (label, clocks))
    dialogue_panels = sum(1 for x in panels if x.get("bubbles"))
    caption_panels = sum(1 for x in panels if x.get("caption"))
    silent_panels = sum(1 for x in panels if not x.get("bubbles")
                        and not x.get("caption") and not x.get("sfx"))
    if panels and dialogue_panels / len(panels) < 0.5 \
            and "caption-ratio" not in waived:
        result.fail("%s caption+silence ratio too high: dialogue "
                    "panels %d/%d under 50%% (caption panels %d, "
                    "silent %d); captions narrating over silent "
                    "panels is the caption-heavy failure, or record "
                    "a structured caption-ratio waiver"
                    % (label, dialogue_panels, len(panels),
                       caption_panels, silent_panels))
    _check_profile(plan, panels, result, label, waived)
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



NOT_A_PERSON = re.compile(r"\b(not approved|unapproved|pending|absent|"
                          r"nobody|none|tbd|todo|simulated|"
                          r"same as (author|generator))\b|n/a|"
                          r"^\s*(na|self)\s*$", re.I)
# v1.5.1 review fix: "n/?a" rejected real names such as "Na"; only a
# literal "n/a", or a whole value of "na" or "self", means nobody.


def _meaningful_person(value):
    """A named approver/person: real name, never 'x', junk, or words
    that say nobody approved (v1.5.0: 'not approved (owner absent)'
    passed as an approver; fresh-agent finding)."""
    return _meaningful(value, 3) and len(
        str(value).strip()) >= 3 and not NOT_A_PERSON.search(str(value))


def _check_sample_gate_record(meta, result, required):
    """metadata.sample_gate {segment, verdict, by, generator,
    date, locked_base}: the sample-segment record. Required PASS
    before an audit PASS counts; the gate judges the locked base
    by name, never a clean-flat default."""
    gate = meta.get("sample_gate")
    if gate is None:
        if required:
            result.fail("sample gate: metadata.sample_gate record "
                        "is required {segment, verdict, by, "
                        "generator, date, locked_base}; a sample "
                        "PASS must be recorded before audit pass")
        return False
    if not isinstance(gate, dict):
        result.fail("metadata.sample_gate must be an object "
                    "{segment, verdict, by, generator, date, "
                    "locked_base}")
        return False
    verdict = str(gate.get("verdict") or "").lower()
    if verdict not in ("pending", "pass", "fail"):
        result.fail("metadata.sample_gate.verdict %r must be "
                    "pending, pass, or fail" % gate.get("verdict"))
        return False
    if verdict == "pass":
        if not _meaningful(gate.get("segment"), 3):
            result.fail("sample gate PASS needs segment naming "
                        "the sample segment judged")
        by = str(gate.get("by") or "").strip()
        generator = str(gate.get("generator") or "").strip()
        if not _meaningful_person(by) \
                or not _meaningful_person(generator):
            result.fail("sample gate PASS needs by + generator "
                        "named (auditor != generator)")
        elif _same_identity(by, generator):
            result.fail("sample gate by and generator are the "
                        "same identity (%r vs %r); neutral "
                        "auditor != generator" % (by, generator))
        if not _real_date(gate.get("date")):
            result.fail("sample gate PASS needs a real date "
                        "(YYYY-MM-DD)")
        if not _meaningful(gate.get("locked_base"), 3):
            result.fail("sample gate PASS needs locked_base "
                        "naming the locked rendering base judged, "
                        "not a clean-flat default")
    elif required:
        result.fail("sample gate: sample_gate verdict is %s, not "
                    "pass; sample PASS is required before audit "
                    "pass / batch" % verdict)
    return verdict == "pass"


def _check_companions(meta, result, required):
    """companions_used[]: which companion skills actually ran,
    with versions when known. Empty list = none ran, honestly."""
    companions = meta.get("companions_used")
    if companions is None:
        if required:
            result.fail("metadata.companions_used is required "
                        "(list, empty when no companion ran); an "
                        "agent must be able to prove a companion "
                        "ran, never claim one that did not")
        return
    if not isinstance(companions, list):
        result.fail("metadata.companions_used must be a list")
        return
    for entry in companions:
        if isinstance(entry, dict):
            if not _meaningful(entry.get("name"), 3) \
                    or _is_placeholder(entry):
                result.fail("companions_used entry %r needs a "
                            "meaningful name (and version when "
                            "known)" % (entry,))
        elif not _meaningful(entry, 3) or _is_placeholder(entry):
            result.fail("companions_used entry %r must name the "
                        "companion skill that ran" % (entry,))


def _check_render_proof(series, meta, result, required):
    """Render proof is real images: magic bytes + minimum width
    per view (phone 390 / tablet 768 / desktop 1280). A text file
    named .png fails; code inspection is not render proof."""
    proof = meta.get("render_proof")
    if proof is not None and not isinstance(proof, dict):
        result.fail("metadata.render_proof must be an object "
                    "{phone, tablet, desktop}")
        return
    proof = proof or {}
    for view, min_w in (("phone", 390), ("tablet", 768),
                        ("desktop", 1280)):
        rel = proof.get(view)
        if not rel:
            if required:
                result.fail("publish gate: render_proof.%s "
                            "screenshot missing; code inspection "
                            "is not render proof" % view)
            continue
        path = series / str(rel)
        if Path(str(rel)).is_absolute() or not path.is_file():
            result.fail("render_proof.%s file does not exist: %s"
                        % (view, rel))
            continue
        dims = _image_dimensions(path)
        if dims is None:
            result.fail("render_proof.%s %s is not a real "
                        "PNG/JPEG/WebP image (magic bytes "
                        "checked); a text file named .png is "
                        "not a screenshot" % (view, rel))
        elif dims[0] < min_w or dims[1] < 100:
            result.fail("render_proof.%s is %dx%d, under the "
                        "%dpx-wide minimum for that view; "
                        "screenshot at the real viewport"
                        % (view, dims[0], dims[1], min_w))
        else:
            _check_proof_content(series, meta, path, view, dims,
                                 result)
    _check_proof_review(series, proof, result)


def _check_proof_review(series, proof, result):
    """v1.5.1 verify-before-deliver (GitHub issue #14): listed proof
    images must carry a proof-review.json written after the builder
    opened them; a re-render after the review makes it stale."""
    views = [proof.get(v) for v in ("phone", "tablet", "desktop")
             if proof.get(v)]
    if not views:
        return
    first = series / str(views[0])
    if not first.is_file():
        return
    try:
        import lettering_core as _lc
    except ImportError:
        result.fail("render_proof review could not be checked "
                    "(scripts/lettering_core.py missing)")
        return
    review = proof.get("review")
    rp = (series / str(review)) if review else None
    for p in _lc.proof_review_problems(first.parent, rp):
        result.fail("render_proof %s" % p)


def _proof_stats(path):
    """(stddev of luminance, None) via Pillow, or (None, reason)."""
    try:
        from PIL import Image, ImageStat
    except ImportError:
        return None, "Pillow is not installed"
    try:
        with Image.open(path) as im:
            stat = ImageStat.Stat(im.convert("L").resize(
                (max(1, im.width // 4), max(1, im.height // 4))))
            return stat.stddev[0], None
    except OSError as exc:
        return None, str(exc)


def _episode_segment_images(series):
    plan = _silent_json(series / "episode-plan.json") or {}
    out = []
    for seg in plan.get("segments") or []:
        if isinstance(seg, dict) and isinstance(seg.get("file"), str):
            out.append(series / seg["file"])
    return out


def _check_proof_content(series, meta, path, view, dims, result):
    """v1.5.0 (bypasses B05/B06): a proof must show art (not a blank
    canvas) and the WHOLE episode, not the cover plus segment 1."""
    std, why = _proof_stats(path)
    if std is None:
        result.fail("render_proof.%s PROOF-BLANK check could not run (%s); "
                    "install Pillow so proofs are measured" % (view, why))
        return
    if std < 6:
        result.fail("render_proof.%s PROOF-BLANK: %s is a near-uniform "
                    "image (luminance stddev %.1f); a proof shows the "
                    "lettered episode" % (view, path.name, std))
    column = {"phone": 390, "tablet": 768, "desktop": 800}[view]
    need = 0
    for seg in _episode_segment_images(series):
        sd = _image_dimensions(seg) if seg.is_file() else None
        if sd and sd[0]:
            need += sd[1] * column / sd[0]
    if need and dims[1] < 0.97 * need:
        result.fail("render_proof.%s PROOF-INCOMPLETE: %dpx tall but the "
                    "episode's segments stack to about %dpx at that "
                    "width; the proof must show every segment (run "
                    "scripts/letter.py proofs with all segments)"
                    % (view, dims[1], need))


LETTERING_REQUIRED_STATUSES = {"audited", "approved", "published"}


def _check_lettering_evidence(series, meta, result):
    """v1.5.0 (bypasses B07/B08): from 'audited' on, every lettered
    segment carries its measured layout (lettering/NN.placed.json,
    passes scripts/letter.py check) and its text-free master
    (art/NN.textfree.png); the lettered file may differ from the
    master only inside the lettering shapes."""
    status = (meta or {}).get("status")
    has_dir = (series / "lettering").is_dir()
    if status not in LETTERING_REQUIRED_STATUSES and not has_dir:
        return
    segs = _episode_segment_images(series)
    if not segs:
        return
    try:
        import lettering_core as core
        import art_check
        core.pil()
    except (ImportError, SystemExit) as exc:
        result.fail("LETTERING-EVIDENCE could not be measured (%s); "
                    "install Pillow" % exc)
        return
    before = len(result.failures)
    for seg in segs:
        stem = seg.stem
        placed = series / "lettering" / ("%s.placed.json" % stem)
        master = series / "art" / ("%s.textfree.png" % stem)
        if not placed.is_file():
            result.fail("LETTERING-EVIDENCE: %s has no measured layout "
                        "lettering/%s.placed.json; letter it with "
                        "scripts/letter.py place and keep the file"
                        % (seg.name, stem))
            continue
        data = _silent_json(placed)
        if not isinstance(data, dict):
            result.fail("LETTERING-EVIDENCE: %s is not readable JSON"
                        % placed.name)
            continue
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import letter as letter_cli
        layout, fails = letter_cli._restore(data)
        fails = fails or core.check(layout)
        for f in fails:
            result.fail("LETTERING-EVIDENCE %s: %s" % (placed.name, f))
        if not master.is_file():
            result.fail("LETTERING-EVIDENCE: %s has no text-free master "
                        "art/%s.textfree.png; keep the master so repairs "
                        "can be checked" % (seg.name, stem))
            continue
        if not seg.is_file():
            continue
        from PIL import Image
        a = Image.open(master).convert("RGB")
        b = Image.open(seg).convert("RGB")
        if a.size != b.size:
            result.fail("ART-CHANGED-OUTSIDE-LETTERING: %s size %s differs "
                        "from its master %s" % (seg.name, b.size, a.size))
            continue
        mask = art_check._mask_lettering(data, layout, a.size)
        pa, pb, pm = a.load(), b.load(), mask.load()
        changed = total = 0
        for yy in range(0, a.height, 3):
            for xx in range(0, a.width, 3):
                if pm[xx, yy]:
                    continue
                total += 1
                ca, cb = pa[xx, yy], pb[xx, yy]
                if max(abs(ca[i] - cb[i]) for i in range(3)) > \
                        art_check.DIFF_TOL:
                    changed += 1
        if changed / max(1, total) > art_check.DIFF_MAX:
            result.fail("ART-CHANGED-OUTSIDE-LETTERING: %s differs from its "
                        "text-free master outside the lettering (%.2f%%); "
                        "repaint/clone repairs are banned, fix the master "
                        "and re-letter" % (seg.name,
                                           100.0 * changed / total))
    # v1.5.0: an audited episode cannot rest on simulated readers (the
    # author imagining an auditor); fresh-agent finding.
    if status in LETTERING_REQUIRED_STATUSES:
        for name in ("segment-plan.json", "episode-plan.json"):
            pj = series / name
            if pj.is_file() and re.search(
                    r'"(auditor|by|auditors?)"\s*:\s*"[^"]*simulated',
                    pj.read_text(encoding="utf-8"), re.I):
                result.fail("SIMULATED-AUDIT: %s names a simulated "
                            "auditor; an audited episode needs a real "
                            "person or a separate agent session given "
                            "only the proof" % name)
    # v1.5.0: the first-read audit (references/audit-first-read.md) must
    # exist for every lettered segment once the episode is audited.
    if status in LETTERING_REQUIRED_STATUSES:
        audit = series / "webtoon" / "blind-audit.md"
        text = audit.read_text(encoding="utf-8") if audit.is_file() else ""
        m = re.search(r"^##\s*First-read table\s*$(.*?)(?=^##\s|\Z)", text,
                      re.M | re.S)
        if not m:
            result.fail("FIRST-READ-MISSING: webtoon/blind-audit.md has no "
                        "'## First-read table' (references/"
                        "audit-first-read.md); a neutral reader must answer "
                        "who spoke / where / what changed at 390px")
        else:
            rows = [r for r in m.group(1).splitlines()
                    if r.strip().startswith("|") and not
                    re.match(r"^\|\s*-", r.strip())]
            for seg in segs:
                row = next((r for r in rows if re.match(
                    r"^\|\s*%s\s*\|" % re.escape(seg.stem), r.strip())),
                    None)
                if not row:
                    result.fail("FIRST-READ-MISSING: no first-read row for "
                                "segment %s" % seg.stem)
                    continue
                cells = [c.strip() for c in row.strip().strip("|").split("|")]
                if len(cells) < 6 or any(not c or "TODO" in c
                                         for c in cells[1:]):
                    result.fail("FIRST-READ-EMPTY: segment %s row must fill "
                                "who spoke, where, what changed, why the "
                                "last panel matters and a verdict"
                                % seg.stem)
                elif cells[-1].upper() != "PASS":
                    result.fail("FIRST-READ-FAIL: segment %s verdict is %r"
                                % (seg.stem, cells[-1]))
    script_texts = _script_exact_texts(series)
    if script_texts is not None:
        from collections import Counter
        lettered = Counter()
        for seg in segs:
            data = _silent_json(series / "lettering" /
                                ("%s.placed.json" % seg.stem)) or {}
            for it, whole in core.chain_texts(data.get("items") or []):
                lettered[_norm_line(whole)] += 1
        want = Counter(script_texts)
        for text, n in sorted((want - lettered).items()):
            result.fail("LETTERING-TEXT-DIFF: script line %r is not in the "
                        "measured lettering" % text)
        for text, n in sorted((lettered - want).items()):
            result.fail("LETTERING-TEXT-DIFF: lettered text %r is not in "
                        "the locked script" % text)
    if len(result.failures) == before:
        result.ok("lettering measured for every segment; lettered art "
                  "equals its text-free master outside the lettering")


def _check_status_machine(series, meta, result):
    """Handoff state machine: status draft -> story-locked ->
    sample -> generated -> audited -> approved -> published.
    Each transition needs its evidence and a revision_log entry;
    no jump to published in one edit. Structure demos carry a
    valid status but are exempt from evidence (labelled demo)."""
    demo = bool(meta.get("structure_demo"))
    status = meta.get("status")
    publish = str(meta.get("publish_status") or "").lower()
    audit = str(meta.get("audit_status") or "").lower()
    publishing = publish.startswith(("published", "scheduled"))
    if status is None:
        if not demo:
            result.fail("metadata.status is required, one of %s; "
                        "the handoff state machine records where "
                        "the episode actually is"
                        % " -> ".join(EPISODE_STATUSES))
        status = "draft"
    if status not in EPISODE_STATUSES:
        result.fail("metadata.status %r must be one of %s"
                    % (status, EPISODE_STATUSES))
        return
    index = EPISODE_STATUSES.index(status)
    # revision_log: validated entries, chain proves no jump.
    log = meta.get("revision_log")
    if log is None:
        if not demo:
            result.fail("metadata.revision_log is required "
                        "(list of {date, from_status, to_status, "
                        "by, note}); the audit trail is validated, "
                        "not decorative")
        log = []
    if not isinstance(log, list):
        result.fail("metadata.revision_log must be a list")
        log = []
    transitions = []
    last_date = None
    for entry in log:
        if not isinstance(entry, dict):
            result.fail("revision_log entry %r must be an object "
                        "{date, from_status, to_status, by, note}"
                        % (entry,))
            continue
        frm, to = entry.get("from_status"), entry.get("to_status")
        if frm not in EPISODE_STATUSES \
                or to not in EPISODE_STATUSES:
            result.fail("revision_log entry %r has unknown "
                        "from/to status" % (entry,))
            continue
        step = EPISODE_STATUSES.index(to) \
            - EPISODE_STATUSES.index(frm)
        if step not in (0, 1):
            result.fail("revision_log transition %s -> %s jumps "
                        "the state machine; move one state at a "
                        "time with its evidence" % (frm, to))
        if not _real_date(entry.get("date")):
            result.fail("revision_log entry %s -> %s needs a "
                        "real date" % (frm, to))
        else:
            import datetime
            when = datetime.date.fromisoformat(
                DATE_RE.search(str(entry["date"])).group(0))
            if last_date and when < last_date:
                result.fail("revision_log dates run backwards "
                            "at %s -> %s" % (frm, to))
            last_date = when
        if not _meaningful_person(entry.get("by")):
            result.fail("revision_log entry %s -> %s needs by "
                        "naming who moved it" % (frm, to))
        if not _meaningful(entry.get("note"), 10):
            result.fail("revision_log entry %s -> %s needs a "
                        "note naming the evidence" % (frm, to))
        if step == 1:
            transitions.append((frm, to))
    if not demo:
        expected = [(EPISODE_STATUSES[i], EPISODE_STATUSES[i + 1])
                    for i in range(index)]
        pos = 0
        for trans in transitions:
            if pos < len(expected) and trans == expected[pos]:
                pos += 1
        if pos < len(expected):
            result.fail("status %s has no revision_log chain "
                        "through %s; no jump to %s without each "
                        "transition recorded with evidence"
                        % (status,
                           " -> ".join(EPISODE_STATUSES[:index + 1]),
                           status))
    if publishing and status != "published" and not demo:
        result.fail("publish gate: publish_status %r but status "
                    "is %r; move through the state machine to "
                    "published, never jump"
                    % (meta.get("publish_status"), status))
    if status == "published" and not publishing:
        result.fail("status published but publish_status is %r; "
                    "the two records must agree"
                    % meta.get("publish_status"))
    audited = index >= EPISODE_STATUSES.index("audited")
    approved = index >= EPISODE_STATUSES.index("approved")
    sample_required = (not demo) and (
        audited or audit.startswith("pass") or publishing
        or index >= EPISODE_STATUSES.index("sample"))
    _check_sample_gate_record(meta, result, sample_required)
    _check_companions(meta, result, required=not demo)
    if audited and not audit.startswith("pass"):
        result.fail("status %s needs audit_status pass with "
                    "date; audited means the blind audit passed"
                    % status)
    _check_render_proof(series, meta, result,
                        required=(approved or publishing)
                        and not demo)
    if (approved or publishing) and not demo:
        approver = meta.get("owner_approver")
        if not _meaningful_person(approver):
            result.fail("publish gate: owner_approver must name "
                        "the owner who approves (a named "
                        "approver field, never 'x')")
        approved_by = meta.get("owner_approved_by")
        if not _meaningful_person(approved_by):
            result.fail("publish gate: owner_approved_by must "
                        "name who approved, matching "
                        "owner_approver")
        elif _meaningful_person(approver) and not _same_identity(
                str(approver), str(approved_by)):
            result.fail("publish gate: owner_approved_by %r is "
                        "not the named owner_approver %r"
                        % (approved_by, approver))
        owner_date = str(meta.get("owner_approved_date") or "")
        match = DATE_RE.search(owner_date)
        if not match:
            result.fail("publish gate: owner_approved_date "
                        "(YYYY-MM-DD) is required")
        else:
            import datetime
            try:
                when = datetime.date.fromisoformat(match.group(0))
            except ValueError:
                result.fail("publish gate: owner_approved_date "
                            "%s is not a real date"
                            % match.group(0))
            else:
                if when > datetime.date.today():
                    result.fail("publish gate: "
                                "owner_approved_date %s is in "
                                "the future; approval must "
                                "already be given" % match.group(0))

def _check_metadata(series, result):
    before = len(result.failures)
    meta = _load_json(series / "metadata.json", result, "metadata")
    if meta is None:
        return None
    # video_planned: false closes video honestly; no video_plan
    # path is required (an empty string records "no video").
    required = [f for f in METADATA_FIELDS
                if not (f == "video_plan"
                        and meta.get("video_planned") is False)]
    missing = [f for f in required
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
    # The ceiling honours a structured length waiver recorded in
    # metadata (adaptation_notes rule "length", or a length_waiver
    # object), exactly as the plan check does: one rule, both
    # places, no contradiction where the plan passes and the
    # metadata fails the same approved episode.
    meta_waived = set()
    if meta.get("adaptation_notes") is not None \
            or meta.get("length_waiver") is not None:
        meta_waived = _waived_rules(meta, result, "metadata")
    if _is_int(meta.get("panels")) \
            and meta["panels"] > MAX_EPISODE_PANELS \
            and "length" not in meta_waived:
        result.fail("metadata panels %d is over the %d-panel "
                    "single-episode ceiling; divide the episode "
                    "or record a structured length waiver in "
                    "metadata (adaptation_notes rule 'length' or "
                    "length_waiver, with reason, compensation, "
                    "approved_by)"
                    % (meta["panels"], MAX_EPISODE_PANELS))
    for field in METADATA_FIELDS:
        if _is_placeholder(meta.get(field)):
            result.fail("metadata %s still holds a TODO/EXAMPLE "
                        "placeholder: %r" % (field, meta.get(field)))
    for field in METADATA_PATH_FIELDS:
        value = meta.get(field)
        if value is None or (field == "video_plan" and value == ""
                             and meta.get("video_planned") is False):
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
        # Render proof (real images, min widths), named owner
        # approver, and the status state machine are checked in
        # _check_status_machine below.
        disclosure = str(meta.get("ai_disclosure") or "").strip()
        if len(disclosure) < 40 or len(disclosure.split()) < 8:
            result.fail("publish gate: ai_disclosure must say in plain "
                        "words what AI made and what a person made "
                        "(a full sentence, not a token)")
        _check_asset_manifest(series, meta, result)
        # Sample + episode STOP gates travel in metadata so publish
        # cannot skip them: sample neutral PASS before batch, one
        # episode neutral PASS before scaling/publishing.
        gates = meta.get("gates")
        if not isinstance(gates, dict):
            result.fail("publish gate: metadata gates {sample_segment, "
                        "episode_gate} are required; sample PASS "
                        "before batch, one episode PASS before "
                        "scaling/publishing")
        else:
            plan_style = (_silent_json(
                series / "segment-plan.json") or {}).get(
                    "style_lock")
            _check_gate_artifact(gates.get("sample_segment"), result,
                                 "publish gate", "sample_segment",
                                 required_pass=True, base_dir=series,
                                 expected_base=plan_style)
            _check_gate_artifact(gates.get("episode_gate"), result,
                                 "publish gate", "episode_gate",
                                 required_pass=True, base_dir=series,
                                 expected_base=plan_style)
    _check_status_machine(series, meta, result)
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
        library_complete=library_complete,
        base_dir=series)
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
                library_complete=library_complete,
                base_dir=series) or has_detail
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
    has_detail = _check_form_plan(plan, result, "episode plan",
                                  base_dir=series,
                                  folder_mode=True)
    if not has_detail:
        seg_path = series / "segment-plan.json"
        if seg_path.is_file():
            seg_plan = _load_json(seg_path, result, "segment plan")
            has_detail = bool(seg_plan) and _check_form_plan(
                seg_plan, result, "segment plan", base_dir=series,
                folder_mode=True)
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
            elif _same_identity(auditor.group(1),
                                generator.group(1)):
                result.fail("blind audit auditor and generator are "
                            "the same identity (%r vs %r; alias "
                            "dressing does not make a second "
                            "person); self-audit misses its own "
                            "drift" % (auditor.group(1).strip(),
                                       generator.group(1).strip()))
            # Audit CONTENT, not only verdict: unticked items,
            # empty retell/criteria, missing ids all fail. An
            # audit that claims pass/fail must show its work.
            unticked = [ln.strip() for ln in text.splitlines()
                        if ln.strip().startswith("- [ ]")]
            for item in unticked:
                result.fail("blind audit checklist item not "
                            "done: " + item)
            for field in ("Generator ID", "Auditor ID"):
                match = re.search(r"^%s:\s*(.+)$" % field, text,
                                  re.MULTILINE | re.IGNORECASE)
                if not match or not _meaningful_person(
                        match.group(1)):
                    result.fail("blind audit must record %s: "
                                "(auditor/generator ids are "
                                "recorded, not only names)"
                                % field)
            gen_id = re.search(r"^Generator ID:\s*(.+)$", text,
                               re.MULTILINE | re.IGNORECASE)
            aud_id = re.search(r"^Auditor ID:\s*(.+)$", text,
                               re.MULTILINE | re.IGNORECASE)
            if gen_id and aud_id and _same_identity(
                    gen_id.group(1), aud_id.group(1)):
                result.fail("blind audit auditor ID and "
                            "generator ID are the same identity; "
                            "same person under two names is not "
                            "a blind audit")
            def _section(name):
                match = re.search(
                    r"^#{1,3}\s*[^\n]*%s[^\n]*\n(.*?)(?=^#{1,3}\s|\Z)"
                    % name, text,
                    re.MULTILINE | re.IGNORECASE | re.DOTALL)
                return match.group(1) if match else ""
            retell = _section("retell")
            if len(retell.split()) < 40 or _is_placeholder(retell):
                result.fail("blind audit retell section must be "
                            "a real blind retell (40+ words, "
                            "who/where/want/cause/consequence), "
                            "not empty or placeholder")
            criteria_body = _section("criteria")
            if len(criteria_body.split()) < 20 \
                    or _is_placeholder(criteria_body):
                result.fail("blind audit criteria section must "
                            "score the reader criteria per "
                            "segment (20+ words of real scores), "
                            "not empty or placeholder")
            for check in ("H1", "H2", "H3", "H4", "H5", "H6"):
                if not re.search(r"- \[[xX]\][^\n]*\b%s\b"
                                 % check, text):
                    result.fail("blind audit lettering check %s "
                                "must be present and ticked "
                                "(H1 tail target, H2 register, "
                                "H3 reading order, H4 no face "
                                "covered, H5 390px legibility, "
                                "H6 caption law/place/time)"
                                % check)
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



def _check_story_files(series, meta, result):
    """Story-first enforced on files: intake.md + world/
    story-bible.md must exist, non-placeholder, with real
    content floors. Deleting them FAILs episode validation;
    story is not prose-only guidance."""
    before = len(result.failures)
    for rel, label, floor in (
            ("intake.md", "intake", 60),
            ("world/story-bible.md", "story bible", 80)):
        path = series / rel
        if not path.is_file():
            result.fail("%s is missing (%s); story lock comes "
                        "before form, sheets, or art, and the "
                        "validator reads it" % (label, rel))
            continue
        text = _read_text(path, result, label)
        if text is None:
            continue
        if _is_placeholder(text):
            result.fail("%s still holds TODO/EXAMPLE "
                        "placeholders (%s)" % (label, rel))
        words = re.findall(r"[A-Za-z']+", text)
        if len(words) < floor:
            result.fail("%s holds only %d words of real content "
                        "(need %d+); a stub is not a story lock"
                        % (label, len(words), floor))
        elif len(set(w.lower() for w in words)) / len(words) < 0.35:
            result.fail("%s is filler: %d words but few unique; "
                        "write the real story lock"
                        % (label, len(words)))
    intake = series / "intake.md"
    if intake.is_file():
        text = intake.read_text(encoding="utf-8",
                                errors="ignore").lower()
        if "rights" not in text:
            result.fail("intake.md must record rights status; "
                        "a quality pass is never a rights pass")
    if len(result.failures) == before:
        result.ok("story files present: intake + story bible "
                  "with real content (story-first enforced)")


_QUOTE_PAIRS = (('"', '"'), ("\u201c", "\u201d"), ("'", "'"),
                ("\u2018", "\u2019"))


def _norm_line(text):
    """One text form for every script/plan/lettering diff: trimmed, and
    one pair of wrapping quotes removed (a script may quote its lines;
    the balloon never shows the quote marks). v1.5.1 review fix."""
    t = str(text or "").strip()
    for a, b in _QUOTE_PAIRS:
        if len(t) >= 2 and t.startswith(a) and t.endswith(b):
            return t[len(a):-len(b)].strip()
    return t


def _script_exact_texts(series):
    """Exact-text lines from the dialogue script: **Name:** line,
    Caption: text, SFX: text. Returns list or None."""
    script = series / "script" / "dialogue-script.md"
    if not script.is_file():
        return None
    texts = []
    for line in script.read_text(encoding="utf-8",
                                 errors="ignore").splitlines():
        match = re.search(r"\*\*[^*:\n]+:\*\*\s*(.+?)\s*$",
                          line)
        if match:
            texts.append(_norm_line(match.group(1)))
            continue
        match = re.search(r"\b(?:Caption|SFX):\s*(.+?)\s*$",
                          line)
        if match:
            texts.append(_norm_line(match.group(1)))
    return texts


def _check_script_plan_diff(series, meta, result):
    """Derived diff: plan bubble/caption/SFX texts == script
    exact-text lines, as multisets. An extra script line or an
    unscripted plan line FAILs; exact text is not checklist-only."""
    plan = _silent_json(series / "segment-plan.json")
    if not plan:
        return
    panels, _shots = _plan_items(plan)
    if not panels:
        return
    script_texts = _script_exact_texts(series)
    if script_texts is None:
        return
    plan_texts = []
    for panel in panels:
        for bubble in panel.get("bubbles") or []:
            if isinstance(bubble, dict):
                plan_texts.append(_norm_line(bubble.get("text")))
        caption = panel.get("caption")
        if isinstance(caption, dict):
            plan_texts.append(_norm_line(caption.get("text")))
        sfx = panel.get("sfx")
        for item in (sfx if isinstance(sfx, list) else [sfx]):
            if isinstance(item, dict):
                plan_texts.append(_norm_line(item.get("text")))
    from collections import Counter
    missing = Counter(script_texts) - Counter(plan_texts)
    extra = Counter(plan_texts) - Counter(script_texts)
    for text, count in sorted(missing.items()):
        result.fail("script/plan text diff: script line %r x%d "
                    "is not lettered in the plan; plan bubble "
                    "texts must equal script lines"
                    % (text, count))
    for text, count in sorted(extra.items()):
        result.fail("script/plan text diff: plan text %r x%d "
                    "is not in the locked script; no unscripted "
                    "text anywhere" % (text, count))
    if not missing and not extra:
        result.ok("script/plan exact-text diff zero (%d lines)"
                  % len(plan_texts))
    # v1.5.0 (bypass B15): the same words given to a different
    # speaker passed the text-only diff. Compare (panel, speaker,
    # text) wherever the script names the panel.
    script_lines = _script_speaker_lines(series)
    plan_lines = Counter()
    for panel in panels:
        for bubble in panel.get("bubbles") or []:
            if isinstance(bubble, dict):
                who = str(bubble.get("speaker") or "").strip()
                if who.startswith("offpanel") and bubble.get("voice"):
                    # an off-panel voice is still its character's line
                    who = str(bubble["voice"]).strip()
                plan_lines[(panel.get("id"), who,
                            _norm_line(bubble.get("text")))] += 1
    want = Counter(script_lines)
    for key, count in sorted((want - plan_lines).items()):
        result.fail("SPEAKER-DIFF: script gives %s line %r to %s but the "
                    "plan does not; the same words from another mouth "
                    "change the story" % (key[0], key[2], key[1]))
    for key, count in sorted((plan_lines - want).items()):
        if script_lines and any(k[0] == key[0] for k in script_lines):
            result.fail("SPEAKER-DIFF: plan gives %s line %r to %s; the "
                        "locked script does not" % (key[0], key[2],
                                                    key[1]))


def _script_speaker_lines(series):
    """(panel_id, speaker, text) for script lines shaped
    '- P08 C: **Mina:** text'."""
    script = series / "script" / "dialogue-script.md"
    if not script.is_file():
        return []
    out = []
    for line in script.read_text(encoding="utf-8",
                                 errors="ignore").splitlines():
        m = re.search(r"\b(P\d{2,3})\b[^*]*\*\*([^*:\n]+):\*\*\s*(.+?)\s*$",
                      line)
        if m:
            out.append((m.group(1), m.group(2).strip(),
                        _norm_line(m.group(3))))
    return out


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
    state_path = series / "production-state.json"
    if state_path.is_file():
        state = _load_json(state_path, result, "production state")
        if isinstance(state, dict):
            if state.get("stage") not in PRODUCTION_STAGES:
                result.fail("production-state stage %r must be "
                            "one of %s; checkpoint state binds to "
                            "the stage gates"
                            % (state.get("stage"),
                               sorted(PRODUCTION_STAGES)))
            if not isinstance(state.get("completed_segments"),
                              list):
                result.fail("production-state completed_segments "
                            "must be a list of finished segment "
                            "ids; resume checks the checkpoint "
                            "first")
    _check_story_files(series, meta, result)
    _check_script_plan_diff(series, meta, result)
    _check_criteria_plates_audit(series, meta, result)
    _check_reader(series, meta, segment_files, result)
    _check_lettering_evidence(series, meta, result)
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
                path_mode="workspace",
                base_dir=series.resolve().parent):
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
        _pending_blocks_status(series, result)
    return result


def _pending_blocks_status(series, result):
    """A pending story gate (retell, mute/text-only/relay test, option
    scoring) is honest at draft and story-locked; from sample on, the
    work has moved past the gate, so it must be closed."""
    meta = _load_json(series / "metadata.json", Result(), "metadata") \
        if (series / "metadata.json").is_file() else None
    status = str((meta or {}).get("status") or "")
    if status not in EPISODE_STATUSES or meta.get("structure_demo"):
        return
    if EPISODE_STATUSES.index(status) < EPISODE_STATUSES.index("sample"):
        return
    for line in result.pending:
        if "story.retell." in line and "is pending" in line:
            result.fail("STORY-GATE-PENDING: status %r but %s" % (
                status, line))


CHECKLIST_GROUPS = [
    ("Story first (intake, bible, story lock)",
     ("intake", "story bible", "story.", "story lock",
      "episode_job", "retell")),
    ("Lettering (nano-default preset)",
     ("lettering", "bubble", "caption", "sfx", "tail",
      "padding", "register", "contrast", "script/plan")),
    ("Characters, places, references",
     ("character", "place", "sheet", "registry", "reference",
      "cast", "speaker", "pin")),
    ("Form and plan",
     ("panel", "segment", "gutter", "gap", "uniform", "stiff",
      "form", "genre", "profile", "division", "hook")),
    ("Audit and gates",
     ("audit", "gate", "sample", "auditor", "generator",
      "continuity", "criteria")),
    ("Status, publish, render proof",
     ("status", "revision_log", "publish", "render_proof",
      "owner", "manifest", "licence", "disclosure",
      "companions")),
    ("Reader and metadata",
     ("reader", "library", "metadata", "link", "cover")),
]


def checklist_report(result):
    """Ordered fix list grouped by gate, for a fresh scaffold
    whose first validate is honest but long."""
    lines = ["Fix list, grouped by gate (fix top group first):"]
    remaining = list(result.failures)
    for title, keys in CHECKLIST_GROUPS:
        group = [f for f in remaining
                 if any(k in f.lower() for k in keys)
                 and not (title.startswith("Story")
                          and "blind audit" in f.lower())]
        remaining = [f for f in remaining if f not in group]
        if group:
            lines.append("")
            lines.append("## %s (%d)" % (title, len(group)))
            lines += ["- [ ] " + f for f in group]
    if remaining:
        lines.append("")
        lines.append("## Other (%d)" % len(remaining))
        lines += ["- [ ] " + f for f in remaining]
    if not result.failures:
        lines.append("Nothing to fix.")
    label = result.report().splitlines()[-1]
    lines.append("")
    lines.append(label)
    return "\n".join(lines)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    checklist = "--checklist" in argv
    argv = [a for a in argv if a != "--checklist"]
    if len(argv) != 1:
        print("usage: python3 scripts/validate.py [--checklist] "
              "path/to/episode-or-library-folder")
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
    print(checklist_report(result) if checklist
          else result.report())
    return 0 if result.passed else 1


if __name__ == "__main__":
    sys.exit(main())
