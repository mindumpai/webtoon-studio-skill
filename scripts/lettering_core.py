#!/usr/bin/env python3
"""Geometry-checked lettering engine (v1.5.0).

One module does three jobs so the rules cannot drift apart:
  1. auto-fit: size every bubble from real font metrics (diamond
     line breaks, text kept inside the ellipse, padding),
  2. auto-place: put each bubble INSIDE its own panel, next to its
     speaker, off every face and keep-clear box, in reading order,
     with a short tail aimed at the speaker's mouth,
  3. check: measure the finished layout and FAIL by name on every
     owner-reported lettering failure (plate 22, remnant sheets).

The layout file (templates/lettering-layout.json) is the contract:
panels (rects on the segment canvas), faces (box + mouth for every
visible character), keep_clear boxes, and items (bubble, caption,
sfx) that name their panel, speaker, register, exact text and the
reading order. Coordinates are canvas pixels at the 800px master.

Used by scripts/letter.py (place + check + render + proofs) and by
references/images/make_plates.py, so plates and tools share rules.
Needs Pillow (the checks measure real glyphs). Standard library
otherwise. No paid APIs.
"""
import math
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"

# v1.5.1 font library (GitHub issue #14: "use more fonts so agents have
# options"). Every face is bundled in assets/fonts/ with its licence file
# (SIL OFL 1.1, or Apache 2.0 for Luckiest Guy); CREDITS.md records the
# source. An agent picks by ROLE from references/font-library.md and the
# sample sheet (plate 27), never by guessing a name. script says which
# writing system the face covers: Bangla text in a Latin face FAILs.
FONT_LIBRARY = {
    # id: (file, axes or named instance, script, roles)
    "kalam-bold": ("kalam/Kalam-Bold.ttf", None, "latin",
                   ("dialogue", "shout", "title")),
    "kalam": ("kalam/Kalam-Regular.ttf", None, "latin",
              ("whisper", "thought", "caption")),
    "patrick-hand": ("patrickhand/PatrickHand-Regular.ttf", None, "latin",
                     ("dialogue", "whisper", "thought")),
    "comic-neue-bold": ("comicneue/ComicNeue-Bold.ttf", None, "latin",
                        ("dialogue", "shout")),
    "comic-neue-italic": ("comicneue/ComicNeue-Italic.ttf", None, "latin",
                          ("whisper", "thought")),
    "balsamiq-bold": ("balsamiqsans/BalsamiqSans-Bold.ttf", None, "latin",
                      ("dialogue", "shout")),
    "balsamiq-bold-italic": ("balsamiqsans/BalsamiqSans-BoldItalic.ttf", None,
                             "latin", ("whisper", "thought")),
    "shantell": ("shantellsans/ShantellSans.ttf",
                 {"Weight": 600, "Informality": 55}, "latin", ("dialogue",)),
    "shantell-heavy": ("shantellsans/ShantellSans.ttf",
                       {"Weight": 800, "Informality": 75}, "latin",
                       ("shout",)),
    "shantell-italic": ("shantellsans/ShantellSans-Italic.ttf",
                        {"Weight": 560, "Informality": 55}, "latin",
                        ("whisper", "thought")),
    "architects-daughter": ("architectsdaughter/ArchitectsDaughter-Regular"
                            ".ttf", None, "latin",
                            ("dialogue", "whisper", "thought")),
    "gloria-hallelujah": ("gloriahallelujah/GloriaHallelujah.ttf", None,
                          "latin", ("dialogue", "thought")),
    "neucha": ("neucha/Neucha.ttf", None, "latin",
               ("dialogue", "caption", "whisper")),
    "gaegu-bold": ("gaegu/Gaegu-Bold.ttf", None, "latin",
                   ("dialogue", "shout")),
    "gaegu": ("gaegu/Gaegu-Regular.ttf", None, "latin",
              ("whisper", "thought")),
    "caveat": ("caveat/Caveat.ttf", {"Weight": 600}, "latin",
               ("thought", "whisper", "caption")),
    "shadows-into-light": ("shadowsintolight/ShadowsIntoLight.ttf", None,
                           "latin", ("thought", "whisper")),
    "noto-sans": ("notosans/NotoSans.ttf", {"Weight": 650}, "latin",
                  ("caption", "system")),
    "source-serif": ("sourceserif4/SourceSerif4.ttf", b"SemiBold", "latin",
                     ("caption",)),
    "chakra-petch-bold": ("chakrapetch/ChakraPetch-Bold.ttf", None, "latin",
                          ("system", "title")),
    "chakra-petch": ("chakrapetch/ChakraPetch-SemiBold.ttf", None, "latin",
                     ("system", "caption")),
    "bangers": ("bangers/Bangers-Regular.ttf", None, "latin",
                ("sfx", "title", "shout")),
    "luckiest-guy": ("luckiestguy/LuckiestGuy-Regular.ttf", None, "latin",
                     ("sfx", "title", "shout")),
    "baloo2-heavy": ("baloo2/Baloo2.ttf", {"Weight": 800}, "latin",
                     ("sfx", "title", "shout")),
    "atma-semibold": ("atma/Atma-SemiBold.ttf", None, "bengali",
                      ("bn-dialogue",)),
    "atma-bold": ("atma/Atma-Bold.ttf", None, "bengali",
                  ("bn-dialogue", "bn-shout")),
    "atma": ("atma/Atma-Regular.ttf", None, "bengali",
             ("bn-whisper", "bn-thought")),
    "hind-siliguri-semibold": ("hindsiliguri/HindSiliguri-SemiBold.ttf", None,
                               "bengali", ("bn-dialogue", "bn-caption")),
    "hind-siliguri-bold": ("hindsiliguri/HindSiliguri-Bold.ttf", None,
                           "bengali", ("bn-shout", "bn-system",
                                       "bn-caption")),
    "noto-sans-bengali": ("notosansbengali/NotoSansBengali.ttf", b"Medium",
                          "bengali", ("bn-caption", "bn-system",
                                      "bn-dialogue")),
    "baloo-da2-heavy": ("balooda2/BalooDa2.ttf", b"ExtraBold", "bengali",
                        ("bn-sfx", "bn-shout", "bn-title")),
    "galada": ("galada/Galada-Regular.ttf", None, "bengali",
               ("bn-sfx", "bn-title")),
}
FONT_ROLES = ("dialogue", "shout", "whisper", "thought", "caption", "system",
              "sfx", "title")
FONT_ROLES = FONT_ROLES + tuple("bn-" + r for r in FONT_ROLES)
ROLE_ALIASES = {"dialogue-italic": "whisper", "dialogue-hand": "dialogue"}

# Type kits: one face per role (font ids above) plus the letter case.
# Lock ONE kit per series (controls.json type_kit); a series may swap a
# role with "fonts": {"dialogue": "patrick-hand"} and one line with an
# item "font". Default (owner's A/B/C pick, issue #14): Kalam Bold in
# capitals for dialogue.
TYPE_KITS = {
    "comic-caps": {"case": "upper", "dialogue": "kalam-bold",
                   "shout": "kalam-bold", "whisper": "kalam",
                   "thought": "kalam", "caption": "noto-sans",
                   "system": "chakra-petch-bold", "sfx": "bangers",
                   "title": "luckiest-guy"},
    "bold-caps": {"case": "upper", "dialogue": "balsamiq-bold",
                  "shout": "balsamiq-bold", "whisper": "balsamiq-bold-italic",
                  "thought": "balsamiq-bold-italic", "caption": "noto-sans",
                  "system": "chakra-petch-bold", "sfx": "bangers",
                  "title": "luckiest-guy"},
    "comic-mixed": {"case": None, "dialogue": "shantell",
                    "shout": "shantell-heavy", "whisper": "shantell-italic",
                    "thought": "shantell-italic", "caption": "noto-sans",
                    "system": "chakra-petch-bold", "sfx": "bangers",
                    "title": "luckiest-guy"},
    "hand": {"case": None, "dialogue": "patrick-hand", "shout": "kalam-bold",
             "whisper": "comic-neue-italic", "thought": "caveat",
             "caption": "kalam", "system": "chakra-petch",
             "sfx": "bangers", "title": "baloo2-heavy"},
    "classic": {"case": None, "dialogue": "comic-neue-bold",
                "shout": "comic-neue-bold", "whisper": "comic-neue-italic",
                "thought": "comic-neue-bold", "caption": "source-serif",
                "system": "comic-neue-bold", "sfx": "bangers",
                "title": "bangers"},
    "bn-comic": {"case": None, "dialogue": "atma-semibold",
                 "shout": "atma-bold", "whisper": "atma", "thought": "atma",
                 "caption": "hind-siliguri-semibold",
                 "system": "hind-siliguri-bold", "sfx": "baloo-da2-heavy",
                 "title": "galada"},
}
DEFAULT_KIT = {"en": "comic-caps", "bn": "bn-comic"}


def kit_name(layout_or_item, lang="en"):
    """The kit a layout (or an item measured from it) letters with."""
    k = (layout_or_item or {}).get("type_kit") or \
        (layout_or_item or {}).get("kit")
    if lang == "bn" and k not in ("bn-comic", "classic"):
        return "bn-comic"      # Latin kits have no Bangla glyphs
    return k if k in TYPE_KITS else DEFAULT_KIT.get(lang, "comic-caps")


def shown(text, kit):
    """The letters as drawn: a caps kit draws capitals; the stored text
    (what every diff compares) never changes."""
    t = str(text or "")
    if kit != "bn-comic":
        # typographer's apostrophe in a word (don't, you're); quotes at
        # a word edge stay as typed
        t = re.sub(r"(?<=\w)'(?=\w)", "\u2019", t)
    return t.upper() if TYPE_KITS.get(kit, {}).get("case") == "upper" \
        else t

# ---------------------------------------------------------------
# House numbers (at the 800px master). Phone = 390 CSS px, so the
# phone size is value * 390 / 800 (about 0.49). Sources and the
# reasoning are in references/lettering-law.md.
# ---------------------------------------------------------------
MIN_SIZE = {"dialogue": 34, "caption": 34, "sfx": 40}   # 16.6/16.6/19.5 at phone
DEFAULT_SIZE = {"dialogue": 44, "caption": 38, "sfx": 72}   # 44 Kalam Bold = cap 33 (real 17-34; owner: 36 "read weak")
BN_MIN_SIZE = {"dialogue": 36, "caption": 36, "sfx": 44}
OUTLINE_W = 3              # balloon outline at 800 (real: 2-8, median 3)
PANEL_MARGIN = 14          # bubble/tail keep this far inside the border
FACE_CLEAR = 6             # gap kept between lettering and any face box
MAX_TILT = 8              # degrees; a type E panel leans 2-6
MAX_BUBBLES_PER_PANEL = 3  # WEBTOON handbook: three or fewer is ideal
BOX_CIRCUM = math.sqrt(2)  # ellipse semi-axes that circumscribe a box
JOIN_MAX_GAP = 4           # joined balloons touch or overlap
MAX_WORDS_PER_BUBBLE = 15  # real max in 9 measured episodes; median 3-6
MAX_SENTENCES_PER_BUBBLE = 2
MAX_LINES = 5
TAIL_MIN, TAIL_MAX = 28, 60
TAIL_BASE = 26
TAIL_FACE_GAP = 12         # tail tip stops this far short of the face
MAX_SPEAKER_GAP = 160      # bubble edge -> speaker face box, px at 800
CAPTION_MAX_GAP = 70       # bare caption -> its own panel edge
# v1.5.0 iteration 2: a neutral first-read audit read bare gutter captions
# as "floating between panels"; the default is now a box inside a corner
# of its own panel. Bare styles stay available when chosen on purpose.
CAPTION_DEFAULT = "box-inside"
CAPTION_STYLES = ("box-inside", "bare-inside", "bare-above", "bare-below")
# the validator's LOCK mode "capsule" is a rounded box inside the panel:
# it is placed and checked exactly like box-inside (v1.5.1 review fix)
CAPTION_STYLE_ALIASES = {"capsule": "box-inside"}


def caption_style(item):
    """The caption style the engine places and checks by."""
    raw = item.get("style", CAPTION_DEFAULT)
    return CAPTION_STYLE_ALIASES.get(raw, raw)
# Staging gates added after the v1.5.0 neutral first-read audits
# (audit/v1.5.0/FIRST-READ-AUDITS.md). Numbers are 800px-canvas pixels.
OFFPANEL_TAIL_MIN = 48     # 23px on a phone; a shorter off-panel tail read as a notch
# v1.5.1 gutter balloons (GitHub issue #14, owner reference screenshots):
# a series that locks "gutter_balloons": true may set place:"gutter-above"
# on a line. The balloon sits wholly in the white gap above its panel and
# a SHORT tail crosses the border to the speaker below.
GUTTER_BORDER_CLEAR = 10   # balloon bottom this far above the border
GUTTER_TAIL_INTO = 18      # tail tip at least this far inside the panel
GUTTER_TAIL_MAX = 110      # 54px phone; longer reads as a spear (issue #14)
GUTTER_FACE_GAP = 70       # gutter tail tip to the speaker's head, at most
SPEAKER_FACE_MIN = 90      # 44px on a phone; smaller faces hide the expression
SUBJECT_MIN_SHARE = 0.04   # largest face/subject in a big panel vs panel area
BIG_PANEL_AREA = 300000    # panels this large need a subject worth the scroll
GAP_NEEDS_REASON = 240     # 117px phone gap between panels needs gap_reason
SFX_ANGLE_DEFAULT = -10    # degrees; real SFX lean (issue #14: "big, diagonal")
SFX_ANGLE_MAX = 35
SFX_STROKE = 0.10          # outline width as a share of the SFX size
SFX_SOURCE_GAP = 80        # SFX must sit this close to its named source (E3 audit: 150px read as floating)
# Research gutter bands (references/research-sources-2027.md 2.1, 2.5):
# a gap longer than GAP_NEEDS_REASON is a story beat only when the
# panel below names the intent and the gap sits inside its band. The
# house alias "normal" is not a story reason, so it is left out.
GAP_INTENT_BANDS = {"breath": (207, 326), "contemplation": (327, 599),
                    "pause": (550, 700), "scene": (600, 1000),
                    "reveal": (600, 1100)}
READING_TIE = 40           # items whose tops differ less read left-first
STAIR_TOL = 4              # a later item may not start higher than this

REGISTER_ALIASES = {"quiet-thought": "thought", "weak": "whisper"}
# v1.6.0 container shapes (owner, 2027-01-02: "it doesn't have to be a
# bubble always; rectangular or any shape that suits the design and the
# story"). A line (`shape`) or a series (`balloon_shape`) may put plain
# talk in one of these instead of the oval. Registers whose shape carries
# meaning (whisper, shout, thought, tremble, electric, system ...) keep
# their own shape. Box shapes are measured and checked by the ellipse
# that circumscribes the box, so no corner can hide on a face.
SHAPE_CHOICES = ("oval", "box", "rect", "pill", "cushion", "cut")
BOX_SHAPES = ("tinted-box", "angular", "box", "rect", "pill", "cushion",
              "cut")
SHAPE_OVERRIDABLE = ("speech", "vote", "device")

REGISTERS = {
    # register: (shape, font role, tail kind, needs lock)
    "speech": ("oval", "dialogue", "triangle", False),
    # a vote pair is two equal ovals with no tail (validate.py
    # NO_TAIL_REGISTERS); v1.5.0 drew a tail on it (review fix)
    "vote": ("oval", "dialogue", "none", False),
    "whisper": ("dashed-oval", "whisper", "triangle", False),
    "shout": ("burst", "dialogue", "triangle", False),
    # thought: upright bold; the cloud carries the register. The thin
    # italic read as the weakest text on the page (E4 audit).
    "thought": ("cloud", "dialogue", "dots", False),
    "system": ("tinted-box", "dialogue", "none", False),
    "device": ("angular", "dialogue", "triangle", False),
    "despair": ("black-oval", "dialogue", "triangle", True),
    # v1.5.0: urgent thought keeps its spike rim but always has dots to
    # the thinker (v1.4.1 taught "no tail, alone in the gutter": readers
    # could not tell whose thought it was)
    "urgent-thought": ("spike-rim", "shout", "dots", True),
    # v1.6.0 more scenes: a shaking voice (fear, cold, sobbing), a voice
    # through a speaker (phone, radio, TV, intercom), a flashback line,
    # and a restless thought edged with fine radiating lines (seen in
    # True Beauty, references/real-webtoon-studies)
    "tremble": ("wobble", "dialogue", "triangle", False),
    "electric": ("zigzag", "dialogue", "triangle", False),
    "flashback": ("wobble", "dialogue", "triangle", False),
    "fuzzy-thought": ("fuzzy", "dialogue", "dots", False),
}

SENTENCE_END = re.compile(r"[.!?\u0964]+(\s|$)")

# v1.6.0 chains (owner, 2027-01-02: "I don't want to consider the
# length of the narration"). A long line is never cut to fit: it is
# split, word for word, into a chain of short pieces. A bubble chain is
# one speaker's joined balloons (join_prev); a caption chain is boxes
# stacked top to bottom in one panel. Every piece after the first has
# "cont": true, and the script keeps the WHOLE line: chain_texts()
# rejoins the pieces for every text diff.
CHAIN_BUBBLE_WORDS = 12    # aim per balloon piece (cap 15)
CHAIN_CAPTION_WORDS = 18   # a caption box over this is split
LEAD_IN = {"the", "a", "an", "to", "of", "in", "on", "at", "is", "and",
           "or", "but", "for", "with", "my", "your", "his", "her", "their",
           "our", "its", "that", "this"}


def split_text(text, max_words):
    """Split text into pieces of at most max_words, at sentence ends
    first, then at commas, then at balanced word counts never ending a
    piece on a lead-in word. The pieces rejoined with one space are the
    text exactly (same words, same order)."""
    words = text.split()
    if len(words) <= max_words and len(SENTENCE_END.findall(text + " ")) <= 2:
        return [text.strip()]
    # sentences
    sents, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r"[.!?\u0964]+[\"')\]]*$", w):
            sents.append(cur)
            cur = []
    if cur:
        sents.append(cur)
    pieces = []
    for snt in sents:
        if len(snt) <= max_words:
            pieces.append(snt)
            continue
        # commas
        parts, cur = [], []
        for w in snt:
            cur.append(w)
            if w.endswith((",", ";", ":", "\u2014")) and len(cur) >= 3:
                parts.append(cur)
                cur = []
        if cur:
            parts.append(cur)
        for pt in parts:
            while len(pt) > max_words:
                n = -(-len(pt) // -(-len(pt) // max_words))   # balanced
                cut = min(n, len(pt) - 1)
                while cut > 2 and pt[cut - 1].lower().strip(",.") in LEAD_IN:
                    cut -= 1
                pieces.append(pt[:cut])
                pt = pt[cut:]
            pieces.append(pt)
    # merge tiny neighbours back while they fit
    out = []
    for pc in pieces:
        ends = bool(out) and bool(SENTENCE_END.search(" ".join(out[-1]) + " "))
        room = max_words if not ends else max_words * 0.6
        if out and len(out[-1]) + len(pc) <= room and \
                len(SENTENCE_END.findall(" ".join(out[-1] + pc) + " ")) <= 2:
            out[-1] = out[-1] + pc
        else:
            out.append(pc)
    return [" ".join(p) for p in out]


def chain_texts(items):
    """[(first item, whole text)] with every "cont": true piece joined
    to the item before it (same kind, panel and speaker)."""
    out = []
    for it in items:
        if it.get("cont") and out:
            first, txt = out[-1]
            # a piece may move on to a later panel (the story gets more
            # room); it stays the same kind and the same speaker
            if first.get("kind", "bubble") == it.get("kind", "bubble") and \
                    first.get("speaker") == it.get("speaker"):
                out[-1] = (first, (txt + " " + str(it.get("text") or "")
                                   .strip()).strip())
                continue
        out.append((it, str(it.get("text") or "").strip()))
    return out


def chain_layout(data):
    """Split every over-long bubble or caption in a layout dict into a
    chain. Returns (new data, [(where, old text, [pieces])])."""
    items = list(data.get("items") or [])
    new, changed = [], []
    for it in items:
        kind = it.get("kind", "bubble")
        txt = str(it.get("text") or "")
        cap = CHAIN_BUBBLE_WORDS if kind == "bubble" else CHAIN_CAPTION_WORDS
        too_long = (kind == "bubble" and (
            len(txt.split()) > MAX_WORDS_PER_BUBBLE or
            len(SENTENCE_END.findall(txt + " ")) > MAX_SENTENCES_PER_BUBBLE)) \
            or (kind == "caption" and len(txt.split()) > CHAIN_CAPTION_WORDS)
        if kind not in ("bubble", "caption") or not too_long:
            new.append(it)
            continue
        pieces = split_text(txt, cap)
        changed.append(("%s %s panel %s" % (kind, it.get("id", ""),
                                             it.get("panel")), txt, pieces))
        base = it.get("order", 99)
        for k, pc in enumerate(pieces):
            n = dict(it, text=pc, order=base + k * 0.01)
            for key in ("cx", "cy", "rx", "ry", "x", "y", "w", "h", "lines",
                        "tail"):
                n.pop(key, None)
            if k:
                n["cont"] = True
                n.pop("id", None)
                # the second piece joins the first (one shape); a third
                # or later piece is its own balloon from the same speaker
                if kind == "bubble" and k == 1:
                    n["join_prev"] = True
            new.append(n)
    out = dict(data)
    out["items"] = new
    return out, changed


class Fail(object):
    """One named failure, with where it happened and the fix."""

    def __init__(self, code, where, detail, fix):
        self.code, self.where, self.detail, self.fix = \
            code, where, detail, fix

    def __str__(self):
        return "FAIL %s [%s]: %s. Fix: %s" % (
            self.code, self.where, self.detail, self.fix)


def has_bengali(text):
    return any("\u0980" <= ch <= "\u09ff" for ch in str(text))


def pil():
    try:
        from PIL import Image, ImageDraw, ImageFont, features
    except ImportError:
        raise SystemExit("STOP: the lettering engine needs Pillow "
                         "(python3 -m pip install Pillow). Nothing "
                         "was written.")
    return Image, ImageDraw, ImageFont, features


_FONT_CACHE = {}


def font_id_for(role, lang="en", kit=None, fonts=None, item_font=None):
    """The font id a role letters in: an item's own font, else the
    series "fonts" lock for the role, else the kit's face."""
    role = ROLE_ALIASES.get(role, role)
    if item_font:
        return item_font
    key = ("bn-" + role) if lang == "bn" else role
    if fonts and fonts.get(key):
        return fonts[key]
    kit = kit if kit in TYPE_KITS else DEFAULT_KIT.get(lang, "comic-caps")
    if lang == "bn" and kit not in ("bn-comic",):
        kit = "bn-comic"
    table = TYPE_KITS[kit]
    return table.get(role) or table.get("dialogue")


def font_problems(font_id, text="", role=None):
    """Plain reasons a font choice cannot be used (unknown, no licence
    file, Latin face for Bangla text)."""
    out = []
    if font_id not in FONT_LIBRARY:
        return ["FONT-UNKNOWN: %r is not a bundled font; pick one from "
                "references/font-library.md" % (font_id,)]
    rel, _, script, _roles = FONT_LIBRARY[font_id]
    folder = (FONTS / rel).parent
    if not (FONTS / rel).is_file():
        out.append("FONT-FILE-MISSING: %s" % rel)
    if not any((folder / n).is_file() for n in ("OFL.txt", "LICENSE.txt")):
        out.append("FONT-LICENCE-MISSING: %s has no licence file beside it"
                   % rel)
    if has_bengali(text) and script != "bengali":
        out.append("FONT-SCRIPT-MISMATCH: Bangla text in the Latin face %r; "
                   "use a bengali font (atma-semibold, hind-siliguri-semibold)"
                   % font_id)
    elif text and not has_bengali(text) and script == "bengali" and \
            any(c.isalpha() for c in text):
        out.append("FONT-SCRIPT-MISMATCH: Latin text in the Bangla face %r"
                   % font_id)
    return out


def font(role, size, lang="en", kit=None, font_id=None, fonts=None):
    """Load a bundled font at a size for a role (see font_id_for)."""
    _, _, ImageFont, features = pil()
    fid = font_id_for(role, lang, kit, fonts, font_id)
    if fid not in FONT_LIBRARY:
        fid = font_id_for(role, lang, kit)       # check() names the error
    rel, style, script, _ = FONT_LIBRARY[fid]
    key = (fid, int(size))
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    engine = ImageFont.Layout.RAQM if features.check("raqm") \
        else ImageFont.Layout.BASIC
    if script == "bengali" and engine != ImageFont.Layout.RAQM:
        raise SystemExit("STOP: Bangla lettering needs Pillow built "
                         "with raqm (HarfBuzz shaping); without it "
                         "conjuncts break. Install a Pillow wheel "
                         "with raqm, nothing was written.")
    f = ImageFont.truetype(str(FONTS / rel), int(size),
                           layout_engine=engine)
    if isinstance(style, dict):
        try:
            vals = []
            for ax in f.get_variation_axes():
                name = ax["name"].decode() if isinstance(ax["name"], bytes) \
                    else str(ax["name"])
                vals.append(style.get(name, ax["default"]))
            f.set_variation_by_axes(vals)
        except (OSError, ValueError, AttributeError, KeyError):
            pass
    elif style:
        try:
            f.set_variation_by_name(style)
        except (OSError, ValueError, AttributeError):
            pass
    _FONT_CACHE[key] = f
    return f


def text_w(f, s):
    return f.getlength(s)


_BN_FACES = ("atma", "hindsiliguri", "notosansbengali", "balooda2",
             "galada")
LATIN_PITCH = 1.62         # line pitch / cap height (real: 1.4-1.9)


def line_height(f):
    """Line box height; callers multiply by 1.12 for the pitch. Bangla
    keeps the full ascent+descent (matras and below-base signs need the
    air); Latin faces use the measured real-webtoon pitch of about 1.6x
    the cap height, because tall font metrics spread comic lines too far
    apart (v1.5.1, references/real-webtoon-typography.md)."""
    asc, desc = f.getmetrics()
    path = str(getattr(f, "path", "") or "")
    if any(b in path for b in _BN_FACES):
        return asc + desc
    box = f.getbbox("H")
    cap = box[3] - box[1]
    return min(asc + desc, cap * LATIN_PITCH / 1.12) if cap > 0 \
        else asc + desc


PUNCT_END = ",.!?;:\u2026\u0964"


def wrap_score(lines, f, n_words, widths=None):
    """How a professional letterer would rate a set of balloon lines
    (lower is better). Used for every candidate break, so the best
    phrase break wins over the merely narrowest one."""
    widths = widths or [text_w(f, l) for l in lines]
    n = len(lines)
    lh = line_height(f) * 1.12
    widest = max(widths)
    r = (widest / 2 + 26) / (n * lh / 2 + 18)
    # real two-line balloons run wider than tall ones (measured ovals
    # 1.3-2.1 on the drawn shape; the text block alone runs wider)
    hi = 2.8 if n <= 2 else 2.4
    score = max(0.0, 1.35 - r, r - hi) * (1.0 if n <= 2 else 1.5) + 0.06 * n
    wpl = n_words / float(n)
    if wpl < 2 and n_words >= 4:
        score += 0.35
    if n >= 4 and n_words < 14:
        score += 0.4
    if n >= 3 and max(widths[1:-1]) < max(widths[0], widths[-1]) * 0.92:
        score += 0.15                 # not a lozenge
    if n > 1:
        # ragged pairs: a line much shorter than its neighbour
        for a, b in zip(widths, widths[1:]):
            if min(a, b) < 0.45 * max(a, b):
                score += 0.12
    if n > 1 and n_words > 3 and len(lines[-1].split()) == 1:
        score += 0.5 if lines[-2][-1:] in PUNCT_END else 0.7    # widow
    for k, ln in enumerate(lines[:-1]):
        toks = ln.split()
        last = toks[-1]
        if last[-1:] in PUNCT_END:
            score -= 0.14             # break at a phrase end
        elif last.lower().strip("\"'\u2019") in LEAD_IN_WORDS:
            score += 0.75             # "...THE / RULE" reads broken
        if len(toks) == 1 and n_words > 3:
            # a lone word on an upper line ("Wait," / "Then") looks stray
            score += 0.3 if last[-1:] not in PUNCT_END else 0.14
    return score


def diamond_wrap(text, f, max_w, min_lines=1):
    """Break text into lines that fit max_w and make a balloon a
    professional letterer would draw: an oval about 1.5x as wide as
    tall, lines in a lozenge, breaks at phrase ends, never after a
    lead-in word, no widow. Every break is scored (wrap_score), not just
    the narrowest. Returns the best line list, or None when nothing
    fits."""
    import itertools
    words = str(text).split()
    if not words:
        return [""]
    wcache = {}

    def w_of(a, b):
        if (a, b) not in wcache:
            wcache[(a, b)] = text_w(f, " ".join(words[a:b]))
        return wcache[(a, b)]
    best = None
    top = min(2, len(words)) if len(words) <= 3 else \
        min(MAX_LINES, len(words))
    for n in range(max(1, min(min_lines, top)), top + 1):
        for cuts in itertools.combinations(range(1, len(words)), n - 1):
            idx = (0,) + cuts + (len(words),)
            widths = [w_of(idx[k], idx[k + 1]) for k in range(n)]
            if max(widths) > max_w:
                continue
            lines = [" ".join(words[idx[k]:idx[k + 1]]) for k in range(n)]
            if n > 1 and min(len(l) for l in lines) <= 3:
                continue        # never strand "I" or "a" on its own line
            sc = wrap_score(lines, f, len(words), widths)
            if best is None or sc < best[0]:
                best = (sc, lines)
    if best is None:
        return None
    return best[1]


def wide_wrap(text, f, max_w):
    """Captions: fewest balanced lines that fit max_w."""
    words = str(text).split()
    for n in range(1, min(MAX_LINES, max(1, len(words))) + 1):
        lines = _balanced(words, n, f) if words else [""]
        if lines and max(text_w(f, l) for l in lines) <= max_w:
            return lines
    return None


LEAD_IN_WORDS = {"a", "an", "the", "to", "of", "in", "on", "at", "for",
                 "and", "or", "but", "is", "are", "was", "my", "your",
                 "his", "her", "their", "our", "its", "i", "with", "from",
                 "by", "as", "if", "so", "that", "this", "not", "no",
                 "be", "am", "we", "you", "it"}


def _balanced(words, n, f):
    """Split words into n lines: minimise the widest line, then
    prefer a lozenge (middle lines not narrower than the ends) and
    no one-word line between longer ones."""
    if n == 1:
        return [" ".join(words)]
    if n > len(words):
        return None
    import itertools
    best = None
    for cuts in itertools.combinations(range(1, len(words)), n - 1):
        idx = (0,) + cuts + (len(words),)
        lines = [" ".join(words[idx[i]:idx[i + 1]]) for i in range(n)]
        widths = [text_w(f, l) for l in lines]
        widest = max(widths)
        penalty = 0.0
        if n >= 3:
            mid = widths[1:-1]
            if min(mid) < min(widths[0], widths[-1]):
                penalty += 0.25 * widest
        for i, l in enumerate(lines):
            if len(l.split()) == 1 and (0 < i < n - 1 or len(l) <= 3):
                penalty += 0.3 * widest
        if len(words) > 3 and len(lines[-1].split()) == 1:
            penalty += 0.35 * widest      # widow: a lone last word
        # v1.5.1 phrase-aware breaks (professional lettering practice):
        # break after punctuation where possible, and never end a line
        # on a word that leads into the next (the, a, to, is, of...)
        for i in range(n - 1):
            last = lines[i].split()[-1]
            if last[-1:] in ",.!?;:\u2026\u0964":
                penalty -= 0.16 * widest
            elif last.lower().strip("\"'") in LEAD_IN_WORDS:
                penalty += 0.22 * widest
        score = widest + penalty
        if best is None or score < best[0]:
            best = (score, lines)
    return best[1]


def fit_ellipse(lines, f, pad_x=22, pad_y=16):
    """Smallest comfortable ellipse semi-axes (a, b) that hold every
    line's box with padding (exact corner test). v1.5.1: the height is
    searched, not fixed, so a two-line balloon becomes a generous oval
    (about 1.3-2.1 wide per unit of height, as measured on real pages)
    instead of a flat slab three times wider than tall."""
    lh = line_height(f) * 1.12
    n = len(lines)
    block_h = lh * n
    b_min = block_h / 2 + pad_y
    best = None
    for k in range(0, 61):
        b = b_min * (1.05 + k * 0.025)
        a = 0.0
        for i, line in enumerate(lines):
            half_w = text_w(f, line) / 2 + pad_x
            top = -block_h / 2 + i * lh
            y = max(abs(top), abs(top + lh)) + pad_y * 0.5
            ratio = min(0.97, (y / b) ** 2)
            a = max(a, half_w / math.sqrt(1 - ratio))
        a = max(a, b * 1.15)
        r = a / b
        cost = a * b * (1.0 + max(0.0, r - 2.1) * 0.8 +
                        max(0.0, 1.3 - r) * 0.8)
        if best is None or cost < best[0]:
            best = (cost, a, b)
    return best[1], best[2]


def text_fits(item, f):
    """True when every line box sits inside the drawn ellipse."""
    lines = item["lines"]
    lh = line_height(f) * 1.12
    cx, cy = item["cx"], item["cy"]
    a, b = item["rx"], item["ry"]
    block_h = lh * len(lines)
    for i, line in enumerate(lines):
        half_w = text_w(f, line) / 2
        top = cy - block_h / 2 + i * lh
        for x in (cx - half_w, cx + half_w):
            for y in (top + lh * 0.15, top + lh * 0.9):
                if ((x - cx) / a) ** 2 + ((y - cy) / b) ** 2 > 1.0:
                    return False
    return True


# ---------------- geometry helpers ----------------

def rect(box):
    x, y, w, h = box
    return (x, y, x + w, y + h)


def inflate(r, d):
    return (r[0] - d, r[1] - d, r[2] + d, r[3] + d)


def rects_hit(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def ellipse_hits_rect(cx, cy, a, b, r):
    """True if the ellipse overlaps rect r (sampled boundary +
    nearest-point test)."""
    nx = min(max(cx, r[0]), r[2])
    ny = min(max(cy, r[1]), r[3])
    return ((nx - cx) / a) ** 2 + ((ny - cy) / b) ** 2 <= 1.0


ROUND_TOL = 0.25   # placed.json stores 0.1px; never fail on its rounding


def ellipse_inside_rect(cx, cy, a, b, r):
    t = ROUND_TOL
    return (cx - a >= r[0] - t and cx + a <= r[2] + t
            and cy - b >= r[1] - t and cy + b <= r[3] + t)


def ellipses_hit(e1, e2):
    for k in range(48):
        t = 2 * math.pi * k / 48
        x = e1[0] + e1[2] * math.cos(t)
        y = e1[1] + e1[3] * math.sin(t)
        if ((x - e2[0]) / e2[2]) ** 2 + ((y - e2[1]) / e2[3]) ** 2 <= 1:
            return True
    return ((e1[0] - e2[0]) / e2[2]) ** 2 + \
        ((e1[1] - e2[1]) / e2[3]) ** 2 <= 1


def ellipse_edge_toward(cx, cy, a, b, tx, ty):
    ang = math.atan2((ty - cy) / b, (tx - cx) / a)
    return cx + a * math.cos(ang), cy + b * math.sin(ang), ang


def seg_hits_rect(p, q, r, steps=40):
    for k in range(steps + 1):
        t = k / steps
        x = p[0] + (q[0] - p[0]) * t
        y = p[1] + (q[1] - p[1]) * t
        if r[0] <= x <= r[2] and r[1] <= y <= r[3]:
            return True
    return False


def ray_rect_distance(o, d, r):
    """Distance along ray o + t*d (d unit) to rect r, or None."""
    tmin, tmax = 0.0, float("inf")
    for i, (lo, hi) in enumerate(((r[0], r[2]), (r[1], r[3]))):
        if abs(d[i]) < 1e-9:
            if not lo <= o[i] <= hi:
                return None
        else:
            t1, t2 = (lo - o[i]) / d[i], (hi - o[i]) / d[i]
            t1, t2 = min(t1, t2), max(t1, t2)
            tmin, tmax = max(tmin, t1), min(tmax, t2)
            if tmin > tmax:
                return None
    return tmin


# ---------------- layout model ----------------

def tilt_scale(w, h, deg):
    """The scale at which a w x h frame leaned by deg fits inside its
    own w x h rectangle (the drawn frame of a type E panel)."""
    a = math.radians(abs(deg))
    c, sn = math.cos(a), math.sin(a)
    return min(w / (w * c + h * sn), h / (w * sn + h * c))


def tilt_pad(w, h, deg):
    """How far letters keep in from the rectangle so they stay inside
    the leaning frame (largest axis-aligned box inside it)."""
    if not deg:
        return 0
    a = math.radians(abs(deg))
    c, sn = math.cos(a), math.sin(a)
    k = tilt_scale(w, h, deg)
    W, H = w * k / 2.0, h * k / 2.0
    # hx = w/2 - p, hy = h/2 - p must satisfy hx*c + hy*sn <= W and
    # hx*sn + hy*c <= H
    p1 = (w / 2.0 * c + h / 2.0 * sn - W) / (c + sn)
    p2 = (w / 2.0 * sn + h / 2.0 * c - H) / (c + sn)
    return int(math.ceil(max(0.0, p1, p2)))


def load_layout(data):
    """Normalise a layout dict; returns (layout, [Fail])."""
    fails = []
    for it in data.get("items") or []:
        if it.get("register") in REGISTER_ALIASES:
            it["register"] = REGISTER_ALIASES[it["register"]]
    lang = data.get("lang", "en")
    if data.get("type_kit") is not None and \
            data["type_kit"] not in TYPE_KITS:
        fails.append(Fail("TYPE-KIT-UNKNOWN", "layout", "type_kit %r is not "
                          "one of %s" % (data["type_kit"],
                                         ", ".join(TYPE_KITS)),
                          "use the kit controls.json names"))
    panels = {}
    for p in data.get("panels") or []:
        if not all(isinstance(p.get(k), (int, float))
                   for k in ("x", "y", "w", "h")) or not p.get("id"):
            fails.append(Fail("LAYOUT", "panels", "panel %r needs id, x, "
                              "y, w, h" % p.get("id"), "give every "
                              "panel its rectangle on the canvas"))
            continue
        panels[p["id"]] = dict(p, rect=rect((p["x"], p["y"], p["w"],
                                             p["h"])))
        tilt = p.get("tilt_deg") or 0
        if not isinstance(tilt, (int, float)) or abs(tilt) > MAX_TILT:
            fails.append(Fail("PANEL-TILT", p["id"], "tilt_deg %r is not a "
                              "number within +-%d" % (tilt, MAX_TILT),
                              "a type E tilt is a small lean (2-6 degrees)"))
            tilt = 0
        # a tilted frame cuts the corners of its rectangle: letters keep
        # inside the square that survives the lean (type E, v1.5.1)
        panels[p["id"]]["tilt_pad"] = tilt_pad(p["w"], p["h"], tilt)
    if not panels:
        fails.append(Fail("LAYOUT", "panels", "no panels listed",
                          "list every panel rectangle; lettering is "
                          "checked against its own panel, never the "
                          "whole canvas"))
    faces = []
    for fc in data.get("faces") or []:
        if fc.get("panel") not in panels or not isinstance(
                fc.get("box"), list) or len(fc["box"]) != 4:
            fails.append(Fail("LAYOUT", "faces", "face %r needs a known "
                              "panel and box [x,y,w,h]" % fc.get("who"),
                              "mark every visible face, speaking or not"))
            continue
        box = rect(fc["box"])
        mouth = fc.get("mouth") or [(box[0] + box[2]) / 2,
                                    box[1] + 0.72 * (box[3] - box[1])]
        faces.append(dict(fc, rect=box, mouth=mouth))
    keep = []
    for kc in data.get("keep_clear") or []:
        if kc.get("panel") in panels and isinstance(kc.get("box"), list):
            keep.append(dict(kc, rect=rect(kc["box"])))
    return {"lang": lang, "panels": panels, "faces": faces,
            "keep": keep, "items": list(data.get("items") or []),
            "canvas": data.get("canvas") or {"w": 800, "h": 1280},
            "register_locks": set(data.get("register_locks") or []),
            "sizes": data.get("sizes") or {},
            "fonts": data.get("fonts") or {},
            "gutter_balloons": bool(data.get("gutter_balloons")),
            "balloon_look": data.get("balloon_look"),
            "balloon_shape": data.get("balloon_shape"),
            "caption_look": data.get("caption_look"),
            "speaker_fills": data.get("speaker_fills") or {},
            "type_kit": data.get("type_kit")}, fails


BN_DEFAULT_SIZE = {"dialogue": 38, "caption": 38, "sfx": 64}


def _size(layout, role, lang="en"):
    key = "sfx" if role == "sfx" else (
        "caption" if role == "caption" else "dialogue")
    base = BN_DEFAULT_SIZE if lang == "bn" else DEFAULT_SIZE
    return layout["sizes"].get(key, base[key])


def shape_of(item, layout=None):
    """The container shape drawn for a bubble: the line's `shape`, else
    the series `balloon_shape`, for plain-talk registers; otherwise the
    register's own shape."""
    reg = item.get("register", "speech")
    base = REGISTERS.get(reg, REGISTERS["speech"])[0]
    if reg in SHAPE_OVERRIDABLE:
        want = item.get("shape") or (layout or {}).get("balloon_shape")
        if want in SHAPE_CHOICES and want != "oval":
            return want
    return base


def measure(layout, item):
    """Fill lines/rx/ry (bubbles) or w/h (captions, sfx)."""
    kind = item.get("kind", "bubble")
    lang = layout["lang"] if not has_bengali(item.get("text")) else "bn"
    if kind == "bubble":
        reg = item.get("register", "speech")
        _, role, _, _ = REGISTERS.get(reg, REGISTERS["speech"])
        shape = shape_of(item, layout)
        item["shape_drawn"] = shape
        size = item.get("size") or _size(layout, "dialogue", lang)
        kit = kit_name(layout, lang)
        if reg == "shout":
            # 1.25x the dialogue size, inside the validator's 46-60px shout band
            size = min(60, max(46, int(size * 1.25)))
            role = "shout"
        elif reg == "system":
            role = "system"
        item["kit"], item["font_role"] = kit, role
        item["font_id"] = font_id_for(role, lang, kit, layout.get("fonts"),
                                      item.get("font"))
        f = font(role, size, lang, kit, item["font_id"])
        panel = layout["panels"].get(item.get("panel"))
        # text block at most half the panel (real balloons: 15-61 % of
        # the canvas), so two speakers share a panel side by side
        pw = panel["w"] if panel else 800
        speakers = {i.get("speaker") for i in layout["items"]
                    if i.get("panel") == item.get("panel") and
                    i.get("kind", "bubble") == "bubble"}
        if len(speakers) > 1:   # two voices share the width
            max_w = min(400, max(pw * 0.5, min(pw - 2 * PANEL_MARGIN - 60,
                                               280)))
        else:                   # one voice: real blocks reach ~470 px
            max_w = min(480, max(pw * 0.6, min(pw - 2 * PANEL_MARGIN - 60,
                                               280)))
        txt = shown(item.get("text", ""), kit)
        lines = diamond_wrap(txt, f, max_w, item.get("_min_lines", 1))
        # a letterer widens a balloon a little rather than strand a word
        roomy = min(max_w * 1.2, pw - 2 * PANEL_MARGIN - 60)
        if lines and roomy > max_w and not item.get("_min_lines"):
            wide = diamond_wrap(txt, f, roomy)
            if wide and wrap_score(wide, f, len(txt.split())) + 0.15 < \
                    wrap_score(lines, f, len(txt.split())):
                lines = wide
        if lines is None:
            return f, None
        # Bangla: matras and below-base signs need more air (bangla-lettering.md)
        # roomy padding: the text block floats in the oval with about one
        # cap height of air at the sides (real: 20-70 px)
        a, b = fit_ellipse(lines, f, *((30, 20) if lang == "bn" else (26, 18)))
        if shape in ("burst", "cloud", "spike-rim", "fuzzy"):
            a, b = a * 1.18, b * 1.22
        elif shape in ("wobble", "zigzag"):
            a, b = a * 1.06, b * 1.08
        if shape in BOX_SHAPES:
            # a box holds the text block directly; the geometry checks
            # use the ellipse that circumscribes the box, so no corner
            # can sit on a face, a panel edge or another balloon (v1.5.1:
            # a system window's corner overlapped a balloon on plate 26)
            lh = line_height(f) * 1.12
            hw = max(text_w(f, l) for l in lines) / 2 + 30
            hh = lh * len(lines) / 2 + 22
            a, b = hw * BOX_CIRCUM, hh * BOX_CIRCUM
        item.update(lines=lines, rx=a, ry=b, size=size, lang=lang)
        return f, lines
    role = "caption" if kind == "caption" else "sfx"
    size = item.get("size") or _size(layout, role, lang)
    kit = kit_name(layout, lang)
    item["kit"] = kit
    item["font_id"] = font_id_for(role, lang, kit, layout.get("fonts"),
                                  item.get("font"))
    f = font(role, size, lang, kit, item["font_id"])
    panel = layout["panels"].get(item.get("panel"))
    if kind == "caption" and str(caption_style(item)).startswith(
            "bare-") and caption_style(item) != "bare-inside":
        max_w = layout["canvas"].get("w", 800) * 0.88
    else:
        max_w = (panel["w"] if panel else 800) * 0.86
    lines = wide_wrap(shown(item.get("text", ""), kit), f, max_w) if \
        kind == "caption" else [item.get("text", "")]
    if lines is None:
        return f, None
    lh = line_height(f) * 1.12
    tw, th = max(text_w(f, l) for l in lines), lh * len(lines)
    if kind == "sfx":
        # an SFX is drawn big, white, outlined and tilted; its box is the
        # tilted word's bounding box plus the outline
        pad = 2 * SFX_STROKE * size
        ang = math.radians(sfx_angle(item))
        w0, h0 = tw + pad, size * 1.1 + pad
        item.update(tw0=w0, th0=h0)
        tw = w0 * abs(math.cos(ang)) + h0 * abs(math.sin(ang))
        th = w0 * abs(math.sin(ang)) + h0 * abs(math.cos(ang))
    item.update(lines=lines, size=size, lang=lang, tw=tw, th=th)
    return f, lines


def sfx_angle(item):
    a = item.get("angle", SFX_ANGLE_DEFAULT)
    return a if isinstance(a, (int, float)) else SFX_ANGLE_DEFAULT


def body_rects(layout, panel_id):
    """Where each character's body is: a face's own "body" box when the
    layout gives one, else the torso under the face (face width plus 30 %
    a side, from the chin to the panel bottom)."""
    out = []
    panel = layout["panels"].get(panel_id)
    for fc in layout["faces"]:
        if fc.get("panel") != panel_id:
            continue
        if fc.get("body_rect"):
            out.append((fc.get("who"), fc["body_rect"]))
            continue
        if fc.get("kind") == "device":
            continue            # a screen or speaker has no body
        fr = fc["rect"]
        fw = fr[2] - fr[0]
        bottom = panel["rect"][3] if panel else fr[3] + 3 * (fr[3] - fr[1])
        if isinstance(fc.get("floor_y"), (int, float)):
            bottom = min(bottom, fc["floor_y"])   # where the figure stands
        out.append((fc.get("who"), (fr[0] - fw * 0.3, fr[3] + 4,
                                    fr[2] + fw * 0.3, bottom)))
    return out


def bubble_rect(item):
    return (item["cx"] - item["rx"], item["cy"] - item["ry"],
            item["cx"] + item["rx"], item["cy"] + item["ry"])


def _speaker_face(layout, item):
    for fc in layout["faces"]:
        if fc.get("who") == item.get("speaker") and \
                fc.get("panel") == item.get("panel"):
            return fc
    return None


def place(layout):
    """Auto-place every bubble/caption that has no cx/cy. Returns
    [Fail] for lines that cannot fit legibly (the fix is to split
    the line, re-stage, or reserve more space - never to shrink)."""
    fails = []
    placed = []
    by_order = sorted(layout["items"], key=lambda i: (
        i.get("panel", ""), i.get("order", 99)))
    for item in by_order:
        where = "%s #%s" % (item.get("panel"), item.get("order"))
        f, lines = measure(layout, item)
        if lines is None:
            fails.append(Fail("NO-FIT", where, "%r cannot wrap inside "
                              "the panel at a legible size"
                              % item.get("text"), "shorten or split the "
                              "line; never shrink the font"))
            continue
        kind = item.get("kind", "bubble")
        panel = layout["panels"].get(item.get("panel"))
        if panel is None:
            fails.append(Fail("NO-PANEL", where, "item names panel %r "
                              "that is not in panels" % item.get("panel"),
                              "every item belongs to one panel"))
            continue
        if kind == "bubble" and "cx" not in item and item.get("join_prev"):
            spot = _join_spot(layout, item, panel, placed)
            if spot is None:
                fails.append(Fail("JOIN-NO-ROOM", where, "no room inside %s "
                                  "to join %r under the balloon before it"
                                  % (panel["id"], item.get("text")),
                                  "split the speech across panels, or give "
                                  "the panel more empty space above the "
                                  "speaker"))
                continue
            item["cx"], item["cy"] = spot
        if kind == "bubble" and "cx" not in item and \
                item.get("place") == "gutter-above":
            spot = _gutter_spot(layout, item, panel, placed)
            if spot is None:
                fails.append(Fail("GUTTER-NO-ROOM", where, "the gap above "
                                  "%s cannot hold %r with a short tail to %s"
                                  % (panel["id"], item.get("text"),
                                     item.get("speaker")),
                                  "widen the gap above the panel, stage the "
                                  "speaker's head near the top border, or "
                                  "letter the line inside the panel"))
                continue
            item["cx"], item["cy"] = spot
        if kind == "bubble" and "cx" not in item:
            spot = _best_bubble_spot(layout, item, panel, placed)
            tried = len(lines)
            while spot is None and tried < MAX_LINES:
                # reshape before giving up: a letterer narrows a balloon
                # into more, shorter lines to fit the space beside a head
                tried += 1
                item["_min_lines"] = tried
                _, again = measure(layout, item)
                if again is None or len(again) < tried:
                    break
                spot = _best_bubble_spot(layout, item, panel, placed)
            item.pop("_min_lines", None)
            if spot is None:
                fails.append(Fail("NO-ROOM", where, "no spot inside %s "
                                  "holds %r next to %s without covering "
                                  "a face or another bubble"
                                  % (panel["id"], item.get("text"),
                                     item.get("speaker")),
                                  "split the line across two panels, "
                                  "re-stage with reserved bubble space "
                                  "(prompt the art with an empty zone), "
                                  "or give the scene a taller panel"))
                continue
            item["cx"], item["cy"] = spot
        if kind == "caption" and "x" not in item:
            _place_caption(item, panel, layout)
        if kind == "sfx" and "x" not in item:
            if not _place_sfx(layout, item, panel, placed):
                fails.append(Fail("NO-ROOM", where, "no spot beside %r "
                                  "holds SFX %r inside %s" % (
                                      item.get("source"), item.get("text"),
                                      panel["id"]),
                                  "name a source drawn in this panel, or "
                                  "give x/y by hand"))
                continue
        if kind == "bubble":
            _make_tail(layout, item, panel)
        placed.append(item)
    _assign_join_tails(layout)
    return fails


def _join_spot(layout, item, panel, placed):
    """Set a joined balloon just below the one before it, overlapping by
    a quarter of the smaller height and staggered toward the speaker, the
    way letterers chain one speaker's lines (Tower of God, Return-style
    murim titles: two or three balloons read as one shape)."""
    prev = [p for p in placed if p.get("panel") == item.get("panel")
            and p.get("kind", "bubble") == "bubble" and "cx" in p]
    if not prev or prev[-1].get("speaker") != item.get("speaker"):
        return None
    p = prev[-1]
    a, b = item["rx"], item["ry"]
    pr = inflate(panel["rect"], -PANEL_MARGIN - panel.get("tilt_pad", 0))
    face = _speaker_face(layout, item)
    side = 1.0
    if face:
        side = 1.0 if (face["rect"][0] + face["rect"][2]) / 2 >= p["cx"] \
            else -1.0
    dy = p["ry"] + b - 0.25 * min(p["ry"], b)
    blockers = [fc["rect"] for fc in layout["faces"]
                if fc.get("panel") == panel["id"]] + \
        [k["rect"] for k in layout["keep"] if k.get("panel") == panel["id"]]
    # v1.6.0: a lifted pair must not climb onto a caption or sound that
    # is already placed (a narration chain above a speech chain)
    texts = [(q["x"], q["y"], q["x"] + q.get("w", q.get("tw", 0)),
              q["y"] + q.get("h", q.get("th", 0)))
             for q in placed if q.get("panel") == panel["id"] and
             q.get("kind") in ("caption", "sfx") and "x" in q]
    others = [q for q in prev[:-1]]

    head = face["rect"] if face else None

    def free(cx, cy, aa, bb):
        if cx - aa < pr[0] or cx + aa > pr[2] or cy - bb < pr[1] or \
                cy + bb > pr[3]:
            return False
        # leave the speaker's head a full tail's length of air
        if head and ellipse_hits_rect(cx, cy, aa, bb, inflate(
                head, TAIL_MIN + TAIL_FACE_GAP)):
            return False
        if any(ellipse_hits_rect(cx, cy, aa, bb, inflate(r, FACE_CLEAR))
               for r in blockers):
            return False
        if any(ellipse_hits_rect(cx, cy, aa, bb, inflate(r, 8))
               for r in texts):
            return False
        return not any(ellipses_hit((cx, cy, aa, bb), (q["cx"], q["cy"],
                                                       q["rx"], q["ry"]))
                       for q in others)
    # lift the balloon before it (never above the panel) until the pair
    # fits: a joined pair needs its height together, above the speaker
    # and, if that is not enough, slide the pair sideways (v1.5.1 demo:
    # the first balloon sat beside the head with no room under it)
    base_cx0, base_cy = p["cx"], p["cy"]
    for dx in (0, -40, 40, -80, 80, -120, 120, -160, 160, -220, 220):
        base_cx = base_cx0 + dx
        if dx and (base_cx - p["rx"] < pr[0] or base_cx + p["rx"] > pr[2] or
                   centre_ambiguous(layout, p, base_cx, panel["id"])):
            continue
        lift = 0
        while base_cy - lift - p["ry"] >= pr[1]:
            pcy = base_cy - lift
            if (lift == 0 and dx == 0) or free(base_cx, pcy, p["rx"],
                                               p["ry"]):
                for f in (0.45, 0.25, 0.0, -0.25, -0.45):
                    cx, cy = base_cx + side * f * p["rx"], pcy + dy
                    if free(cx, cy, a, b):
                        if lift or dx:
                            p["cx"], p["cy"] = base_cx, pcy
                            _make_tail(layout, p, panel)
                        return cx, cy
            lift += 10
    return None


def _assign_join_tails(layout):
    """One tail per joined shape, on the member nearest the speaker."""
    for g in _join_groups(layout["items"]):
        face = _speaker_face(layout, g[0])
        if face:
            mx, my = face["mouth"]
            lead = min(g, key=lambda m: math.hypot(m["cx"] - mx,
                                                   m["cy"] - my))
        else:
            lead = g[-1]
        for m in g:
            if m is not lead:
                m["tail"] = None


def _place_sfx(layout, item, panel, placed):
    """Put an SFX right beside its named source (fresh agents had to
    type SFX x/y by hand). Tries the four sides of the source, nearest
    first, inside the panel, off faces and off earlier text."""
    src = str(item.get("source") or "")
    things = [fc["rect"] for fc in layout["faces"]
              if fc.get("panel") == panel["id"] and fc.get("who") == src] + \
        [k["rect"] for k in layout["keep"]
         if k.get("panel") == panel["id"] and k.get("what") == src]
    if not things:
        return False
    r = things[0]
    w, h = item["tw"], item["th"]
    inner = inflate(panel["rect"], -PANEL_MARGIN - panel.get("tilt_pad", 0))
    gap = 10
    spots = [(r[2] + gap, (r[1] + r[3]) / 2 - h / 2),
             (r[0] - gap - w, (r[1] + r[3]) / 2 - h / 2),
             ((r[0] + r[2]) / 2 - w / 2, r[1] - gap - h),
             ((r[0] + r[2]) / 2 - w / 2, r[3] + gap),
             (r[2] + gap, r[1]), (r[0] - gap - w, r[1]),
             (r[2] + gap, r[3] - h), (r[0] - gap - w, r[3] - h),
             # on the source itself (a splash sits on its puddle)
             ((r[0] + r[2]) / 2 - w / 2, (r[1] + r[3]) / 2 - h / 2),
             ((r[0] + r[2]) / 2 - w / 2, r[1] - h * 0.6),
             (r[0], r[1] - h * 0.6), (r[2] - w, r[1] - h * 0.6)]
    taken = [fc["rect"] for fc in layout["faces"]
             if fc.get("panel") == panel["id"]]
    taken += [inflate(r_, -4) for _, r_ in body_rects(layout, panel["id"])]
    for p in placed:
        if p.get("panel") == panel["id"]:
            tr = _text_rect(p)
            if tr:
                taken.append(tr)
    # v1.5.1 demo audit: BLIP between a character and its machine read
    # as orphaned. Among the free spots beside the source, take the one
    # farthest from any other character, so the sound clearly belongs to
    # its source (first listed wins a tie).
    others = [((fc["rect"][0] + fc["rect"][2]) / 2.0,
               (fc["rect"][1] + fc["rect"][3]) / 2.0)
              for fc in layout["faces"] if fc.get("panel") == panel["id"]
              and fc.get("who") != src]
    best = None
    for k, (x, y) in enumerate(spots):
        box = (x, y, x + w, y + h)
        if box[0] < inner[0] or box[2] > inner[2] or box[1] < inner[1] \
                or box[3] > inner[3]:
            continue
        if any(rects_hit(box, t) for t in taken):
            continue
        cx, cy = x + w / 2.0, y + h / 2.0
        far = min([math.hypot(cx - ox, cy - oy) for ox, oy in others] or
                  [1e9])
        key = (-min(far, 400), k)
        if best is None or key < best[0]:
            best = (key, (x, y))
    if best is None:
        return False
    item["x"], item["y"] = best[1]
    return True


def _best_bubble_spot(layout, item, panel, placed):
    pr = inflate(panel["rect"], -PANEL_MARGIN - panel.get("tilt_pad", 0))
    a, b = item["rx"], item["ry"]
    if pr[2] - pr[0] < 2 * a or pr[3] - pr[1] < 2 * b:
        return None
    face = _speaker_face(layout, item)
    off = str(item.get("speaker", "")).startswith("offpanel")
    if face:
        target = face["mouth"]
        head = face["rect"]
    elif off:
        target = None
        head = None
    else:
        return None
    blockers = [fc["rect"] for fc in layout["faces"]
                if fc.get("panel") == panel["id"]] + \
        [k["rect"] for k in layout["keep"] if k.get("panel") == panel["id"]]
    blockers += [inflate(br, -12) for who, br in body_rects(
        layout, panel["id"]) if who != item.get("speaker")]
    prev = [p for p in placed if p.get("panel") == panel["id"]
            and p.get("kind", "bubble") == "bubble" and "cx" in p]
    # captions and SFX that read earlier: the bubble starts below their
    # top (staircase) and never sits on them
    earlier = []
    for p in placed:
        if p.get("panel") != panel["id"] or p.get("kind") not in (
                "caption", "sfx") or "x" not in p:
            continue
        w = p.get("w") or p.get("tw") or p.get("size", 64) * 0.6 * len(
            str(p.get("text", "")))
        h = p.get("h") or p.get("th") or p.get("size", 64)
        earlier.append((p["x"], p["y"], p["x"] + w, p["y"] + h))
    later = sum(1 for it in layout["items"]
                if it.get("panel") == panel["id"]
                and it.get("kind", "bubble") == "bubble"
                and it.get("order", 0) > item.get("order", 0))
    best = None
    step = 8
    y = pr[1] + b
    while y <= pr[3] - b:
        x = pr[0] + a
        while x <= pr[2] - a:
            ok = True
            for r in blockers:
                if ellipse_hits_rect(x, y, a + FACE_CLEAR,
                                     b + FACE_CLEAR, r):
                    ok = False
                    break
            if ok:
                for p in prev:
                    if ellipses_hit((x, y, a + 10, b + 10),
                                    (p["cx"], p["cy"], p["rx"], p["ry"])):
                        ok = False
                        break
                    # reading order: later bubble lower, or level and
                    # to the right
                    if (y - b) < p["cy"] - p["ry"] + 12 or not (
                            y - b > p["cy"] - p["ry"] + READING_TIE
                            or x > p["cx"]):
                        ok = False
                        break
            if ok and head and y - b >= head[3] - 4 and \
                    not item.get("below_ok"):
                ok = False
            if ok:
                for r in earlier:
                    if y - b < r[1] + 12 or ellipse_hits_rect(
                            x, y, a + 8, b + 8, r):
                        ok = False
                        break
            if ok and head and centre_ambiguous(layout, item, x,
                                                panel["id"]) is not None:
                ok = False
            if ok and off:
                target = offpanel_target(panel, item["speaker"], x, y)
            if ok:
                ex, ey, _ = ellipse_edge_toward(x, y, a, b, *target)
                dist = math.hypot(target[0] - ex, target[1] - ey)
                gap = _gap_to_face(x, y, a, b, head) if head else dist
                room = dist
                if head:
                    u = ((target[0] - ex) / max(dist, 1e-6),
                         (target[1] - ey) / max(dist, 1e-6))
                    room = ray_rect_distance(
                        (ex, ey), u, inflate(head, TAIL_FACE_GAP))
                    if room is None:
                        room = 0
                if gap > MAX_SPEAKER_GAP or room < TAIL_MIN:
                    ok = False
                if off and not (OFFPANEL_TAIL_MIN <= dist <= TAIL_MAX):
                    ok = False
                else:
                    # the tail line must not cross another face
                    for r in blockers:
                        if head and r == head:
                            continue
                        if seg_hits_rect((ex, ey), target, r):
                            ok = False
                            break
            if ok:
                above = 0 if (head and y + b <= head[1] + 4) else 60
                body = 0
                for fc in layout["faces"]:
                    if fc.get("panel") != panel["id"]:
                        continue
                    fr = fc["rect"]
                    fw = fr[2] - fr[0]
                    torso = (fr[0] - fw * 0.3, fr[3], fr[2] + fw * 0.3,
                             panel["rect"][3])
                    if ellipse_hits_rect(x, y, a, b, torso):
                        body += 90
                side = abs(x - (head[0] + head[2]) / 2) * 0.35 if head \
                    else 0
                for fc in layout["faces"]:
                    if head and fc.get("panel") == panel["id"] and \
                            fc["rect"] != head and _gap_to_face(
                                x, y, a, b, fc["rect"]) + 12 < gap:
                        ok = False
                if not ok:
                    x += step
                    continue
                # leave room below for the lines that read later in this
                # panel: an early bubble placed low strands the next one
                score = gap + above + body + side + (
                    0.15 + 1.2 * later) * (y - pr[1])
                if best is None or score < best[0]:
                    best = (score, (x, y))
            x += step
        y += step
    return best[1] if best else None


def gutter_zone(layout, panel):
    """The white gap above a panel: from the bottom of the panel above
    it (or the canvas top) to GUTTER_BORDER_CLEAR above its border."""
    pr = panel["rect"]
    top = 0
    for q in layout["panels"].values():
        r = q["rect"]
        if q is panel or r[3] > pr[1] + 1:
            continue
        if r[2] > pr[0] and r[0] < pr[2]:
            top = max(top, r[3])
    return (pr[0] + PANEL_MARGIN, top + PANEL_MARGIN, pr[2] - PANEL_MARGIN,
            pr[1] - GUTTER_BORDER_CLEAR)


def _gutter_tail_length(item, panel, face, ex, ey, ux, uy):
    """(length a gutter tail needs to cross into the panel, the room
    before the face) along the aim."""
    if uy <= 0.2:
        return None, 0
    need = (panel["rect"][1] + GUTTER_TAIL_INTO - ey) / uy
    room = ray_rect_distance((ex, ey), (ux, uy),
                             inflate(face["rect"], TAIL_FACE_GAP))
    return need, (room if room is not None else 1e9)


def _gutter_spot(layout, item, panel, placed):
    z = gutter_zone(layout, panel)
    a, b = item["rx"], item["ry"]
    face = _speaker_face(layout, item)
    if not face or z[3] - z[1] < 2 * b or z[2] - z[0] < 2 * a:
        return None
    cy = z[3] - b
    prev = [p for p in placed if p.get("panel") == panel["id"]
            and p.get("place") == "gutter-above" and "cx" in p]
    mouth = face["mouth"]
    best = None
    x = z[0] + a
    while x <= z[2] - a:
        ok = all(not ellipses_hit((x, cy, a + 10, b + 10),
                                  (p["cx"], p["cy"], p["rx"], p["ry"]))
                 and x > p["cx"] for p in prev)
        if ok:
            ex, ey, _ = ellipse_edge_toward(x, cy, a, b, *mouth)
            dist = max(1e-6, math.hypot(mouth[0] - ex, mouth[1] - ey))
            ux, uy = (mouth[0] - ex) / dist, (mouth[1] - ey) / dist
            need, room = _gutter_tail_length(item, panel, face, ex, ey,
                                             ux, uy)
            if need is None or need > GUTTER_TAIL_MAX or need > room or \
                    room - GUTTER_TAIL_MAX > GUTTER_FACE_GAP:
                ok = False
        if ok:
            score = abs(x - (face["rect"][0] + face["rect"][2]) / 2)
            if best is None or score < best[0]:
                best = (score, (x, cy))
        x += 8
    return best[1] if best else None


def offpanel_target(panel, speaker, cx, cy):
    """Where an off-panel voice's tail ends: on the inner border on
    the named side, level with the bubble (Blambot: the tail butts
    the panel border)."""
    side = str(speaker).split(":")[-1]
    pr = inflate(panel["rect"], -3)   # butts the border line itself
    return {"left": (pr[0], cy), "right": (pr[2], cy),
            "top": (cx, pr[1]), "bottom": (cx, pr[3])}.get(side,
                                                          (pr[0], cy))


def centre_ambiguous(layout, item, x, panel_id):
    """The other face whose centre is about as near the balloon's
    centre as the speaker's (horizontally), or None. v1.5.1 demo audit:
    a wide shout centred between two open mouths was read as either
    character's, though its tail was correct."""
    face = _speaker_face(layout, item)
    if not face:
        return None
    own = abs(x - (face["rect"][0] + face["rect"][2]) / 2.0)
    for fc in layout["faces"]:
        if fc.get("panel") != panel_id or fc is face or \
                fc.get("who") == face.get("who") or fc.get("kind") == "device":
            continue
        other = abs(x - (fc["rect"][0] + fc["rect"][2]) / 2.0)
        if other < 1.25 * own and own > 60:
            return fc
    return None


def _gap_to_face(cx, cy, a, b, r):
    nx = min(max(cx, r[0]), r[2])
    ny = min(max(cy, r[1]), r[3])
    ex, ey, _ = ellipse_edge_toward(cx, cy, a, b, nx, ny)
    return max(0.0, math.hypot(nx - ex, ny - ey))


def _place_caption(item, panel, layout=None):
    style = caption_style(item)
    if style not in CAPTION_STYLES:
        style = "box-inside"      # check() names the unknown style
    pr = panel["rect"]
    pad = 18 if style == "box-inside" else 6
    w = item["tw"] + 2 * pad
    h = item["th"] + 2 * pad
    if style == "box-inside" and panel.get("narration_only"):
        # a beat panel with no art: the box sits in its middle
        item["x"] = (pr[0] + pr[2]) / 2 - w / 2
        item["y"] = (pr[1] + pr[3]) / 2 - h / 2
    elif style == "box-inside":
        m = PANEL_MARGIN
        corners = [(pr[0] + m, pr[1] + m), (pr[2] - m - w, pr[1] + m),
                   (pr[0] + m, pr[3] - m - h), (pr[2] - m - w, pr[3] - m - h)]
        faces = [fc["rect"] for fc in (layout or {}).get("faces", [])
                 if fc.get("panel") == panel["id"]] + \
            [k["rect"] for k in (layout or {}).get("keep", [])
             if k.get("panel") == panel["id"]]
        # v1.6.0 narration chains: a later caption in the same panel
        # stacks under the one before it (a long narration split into
        # short boxes reads as one voice, top to bottom), and never sits
        # on an earlier caption
        prev = [i for i in (layout or {}).get("items", [])
                if i is not item and i.get("kind") == "caption"
                and i.get("panel") == panel["id"] and "x" in i
                and "w" in i and i.get("order", 99) <= item.get("order", 99)]
        blockers = faces + [(i["x"], i["y"], i["x"] + i["w"], i["y"] + i["h"])
                            for i in prev]
        if prev:
            last = max(prev, key=lambda i: (i.get("order", 99), i["y"]))
            lx = last["x"] if last["x"] + w <= pr[2] - m else pr[2] - m - w
            corners = [(max(pr[0] + m, lx), last["y"] + last["h"] + 10),
                       (pr[0] + m, last["y"] + last["h"] + 10)] + corners
        item["x"], item["y"] = corners[0]
        for cx, cy in corners:
            if cy + h > pr[3] - m:
                continue
            if not any(rects_hit((cx, cy, cx + w, cy + h), r)
                       for r in blockers):
                item["x"], item["y"] = cx, cy
                break
    elif style == "bare-inside":
        item["x"] = (pr[0] + pr[2]) / 2 - w / 2
        item["y"] = (pr[1] + pr[3]) / 2 - h / 2
    elif style == "bare-below":
        item["x"], item["y"] = (pr[0] + pr[2]) / 2 - w / 2, pr[3] + 8
    else:
        item["x"], item["y"] = (pr[0] + pr[2]) / 2 - w / 2, pr[1] - h - 8
    item["w"], item["h"] = w, h


def _make_tail(layout, item, panel):
    reg = item.get("register", "speech")
    kind = REGISTERS.get(reg, REGISTERS["speech"])[2]
    item["tail"] = None
    if kind == "none":
        return
    face = _speaker_face(layout, item)
    if face:
        target = face["mouth"]
    elif str(item.get("speaker", "")).startswith("offpanel"):
        target = offpanel_target(panel, item["speaker"], item["cx"],
                                 item["cy"])
    else:
        return
    cx, cy, a, b = item["cx"], item["cy"], item["rx"], item["ry"]
    ex, ey, ang = ellipse_edge_toward(cx, cy, a, b, *target)
    dx, dy = target[0] - ex, target[1] - ey
    dist = max(1.0, math.hypot(dx, dy))
    ux, uy = dx / dist, dy / dist
    length = min(TAIL_MAX, max(TAIL_MIN, 0.55 * dist))
    if face and item.get("place") == "gutter-above":
        need, room = _gutter_tail_length(item, panel, face, ex, ey, ux, uy)
        if need is not None:
            # reach toward the head (stopping TAIL_FACE_GAP short), never
            # past the cap; at least far enough to cross the border
            length = max(min(GUTTER_TAIL_MAX, room), min(need, room))
    elif face:
        # stop short of the face box
        hit = ray_rect_distance((ex, ey), (ux, uy),
                                inflate(face["rect"], TAIL_FACE_GAP))
        if hit is not None:
            length = min(length, hit)
    else:
        # off-panel voice: the tail butts the panel border
        length = dist
    tip = (ex + ux * length, ey + uy * length)
    px, py = -uy, ux
    inset = 6
    bx, by = ex - ux * inset, ey - uy * inset
    if kind == "dots":
        dots = []
        for k, r in enumerate((11, 8, 5)):
            t = (k + 1) / 3.5
            dots.append((ex + ux * length * t * 1.2,
                         ey + uy * length * t * 1.2, r))
        item["tail"] = {"kind": "dots", "dots": dots, "tip": dots[-1][:2],
                        "base": (ex, ey), "target": target}
        return
    item["tail"] = {"kind": "triangle",
                    "poly": [(bx + px * TAIL_BASE / 2, by + py * TAIL_BASE / 2),
                             (bx - px * TAIL_BASE / 2, by - py * TAIL_BASE / 2),
                             tip],
                    "tip": tip, "base": (ex, ey), "target": target,
                    "length": length}


# ---------------- the checker ----------------

def check(layout):
    """Measure the finished layout. Returns [Fail]. Every owner
    failure (plate 22, remnant sheets) maps to a code here; see
    references/failure-gate-map.md."""
    fails = []
    items = layout["items"]
    panels = layout["panels"]
    locks = layout["register_locks"]
    per_panel = {}
    # joined balloons (join_prev): one shape, one tail, counted once
    groups = _join_groups(items)
    group_of = {}
    for g in groups:
        for m in g:
            group_of[id(m)] = g
        tails = [m for m in g if m.get("tail")]
        if len(tails) != 1:
            fails.append(Fail("JOIN-TAILS", "%s #%s" % (g[0].get("panel"),
                                                         g[0].get("order")),
                              "joined balloons carry %d tails" % len(tails),
                              "one tail per joined shape, from the balloon "
                              "nearest the speaker (letter.py place does this)"))
        for m in g:
            if m not in tails[:1]:
                m["_joined_no_tail"] = True
        for a_, b_ in zip(g, g[1:]):
            if _ellipse_gap(a_, b_) > JOIN_MAX_GAP:
                fails.append(Fail("JOIN-TOO-FAR", "%s #%s" % (
                    b_.get("panel"), b_.get("order")), "%r is %dpx from the "
                    "balloon it joins" % (b_.get("text"), _ellipse_gap(a_, b_)),
                    "joined balloons touch or overlap (letter.py place)"))
    for g in groups:
        if len(g) > 1 and all("cx" in m and "rx" in m for m in g):
            if mask_components(union_mask(g, 0.5)[0]) != 1:
                fails.append(Fail("JOIN-OUTLINE-OPEN", "%s #%s" % (
                    g[0].get("panel"), g[0].get("order")), "the joined "
                    "lobes do not make one closed shape",
                    "joined lobes touch and share one outline (letter.py "
                    "place and render do this)"))
    for item in items:
        if item.get("join_prev") and id(item) not in group_of:
            fails.append(Fail("JOIN-BROKEN", "%s #%s" % (item.get("panel"),
                                                          item.get("order")),
                              "join_prev, but the balloon before it is not "
                              "the same speaker in the same panel",
                              "join only consecutive lines of one speaker"))
    import lettering_looks
    fails.extend(lettering_looks.look_problems(layout))
    for role, fid in (layout.get("fonts") or {}).items():
        if ROLE_ALIASES.get(role, role) not in FONT_ROLES:
            fails.append(Fail("FONT-ROLE-UNKNOWN", "layout fonts", "%r is "
                              "not a font role" % role, "roles: %s"
                              % ", ".join(FONT_ROLES)))
        for msg in font_problems(fid):
            fails.append(Fail(msg.split(":")[0], "layout fonts[%s]" % role,
                              msg.split(": ", 1)[1], "pick a bundled font "
                              "from references/font-library.md"))
    for item in items:
        kind = item.get("kind", "bubble")
        where = "%s #%s" % (item.get("panel"), item.get("order"))
        text = str(item.get("text") or "").strip()
        panel = panels.get(item.get("panel"))
        if text and (item.get("font") or item.get("font_id")):
            for msg in font_problems(item.get("font") or item["font_id"],
                                     text):
                fails.append(Fail(msg.split(":")[0], where,
                                  msg.split(": ", 1)[1], "pick a bundled "
                                  "font for this role and script "
                                  "(references/font-library.md)"))
        if not text:
            fails.append(Fail("NO-TEXT", where, "item has no exact text",
                              "copy the locked script line verbatim"))
            continue
        if panel is None:
            fails.append(Fail("NO-PANEL", where, "item is not tied to "
                              "a listed panel", "name the panel it "
                              "belongs to"))
            continue
        per_panel.setdefault(panel["id"], []).append(item)
        lang = "bn" if has_bengali(text) else "en"
        role = {"bubble": "dialogue", "caption": "caption",
                "sfx": "sfx"}.get(kind, "dialogue")
        floor = (BN_MIN_SIZE if lang == "bn" else MIN_SIZE)[role]
        size = item.get("size") or _size(layout, role, lang)
        if size < floor:
            fails.append(Fail("TEXT-TOO-SMALL", where, "%s text is %gpx "
                              "at 800 (%.1fpx on a 390px phone); floor is "
                              "%dpx" % (kind, size, size * 390 / 800, floor),
                              "raise the size; if it no longer fits, "
                              "split the line - never shrink"))
        pr = panel["rect"]
        inner = inflate(pr, -PANEL_MARGIN - panel.get("tilt_pad", 0))
        blockers = [fc for fc in layout["faces"]
                    if fc.get("panel") == panel["id"]]
        if kind == "bubble":
            fails += _check_bubble(layout, item, panel, inner, blockers,
                                   locks, where, text)
        elif kind == "caption":
            fails += _check_caption(layout, item, panel, blockers, where)
        elif kind == "sfx":
            fails += _check_sfx(item, panel, inner, blockers, where, layout)
            fails += _check_sfx_source(layout, item, panel, where)
    fails += _check_staging(layout)
    # per panel: count, overlap, reading order, tails crossing
    for pid, group in per_panel.items():
        # the first speaker stands on the left (Blambot; E5 audit: a
        # right-then-left zig-zag "half makes sense" either way)
        talk = sorted([i for i in group if i.get("kind", "bubble") ==
                       "bubble" and "order" in i], key=lambda i: i["order"])
        heads = []
        for i in talk:
            fc = _speaker_face(layout, i)
            if fc and fc.get("who") not in [h[0] for h in heads]:
                heads.append((fc.get("who"), (fc["rect"][0] +
                                              fc["rect"][2]) / 2))
        for k in range(1, len(heads)):
            if heads[k][1] < heads[k - 1][1] - 20 and \
                    not panels[pid].get("speaker_order_ok"):
                fails.append(Fail("FIRST-SPEAKER-RIGHT", pid, "%s speaks "
                                  "after %s but stands to the left"
                                  % (heads[k][0], heads[k - 1][0]),
                                  "stage the first speaker on the left, or "
                                  "move the later line to the next panel"))
                break
        bubbles = [i for i in group if i.get("kind", "bubble") == "bubble"
                   and "cx" in i]
        shapes = len({id(group_of.get(id(i), [i])[0]) for i in bubbles})
        if shapes > MAX_BUBBLES_PER_PANEL:
            fails.append(Fail("TOO-MANY-BUBBLES", pid, "%d bubbles in one "
                              "panel (cap %d)" % (shapes,
                                                  MAX_BUBBLES_PER_PANEL),
                              "move lines to the next panel; a crowded "
                              "panel reads as a wall of text"))
        for i in range(len(bubbles)):
            for j in range(i + 1, len(bubbles)):
                a, c = bubbles[i], bubbles[j]
                if group_of.get(id(a)) is not None and \
                        group_of.get(id(a)) is group_of.get(id(c)):
                    continue            # one joined shape
                if ellipses_hit((a["cx"], a["cy"], a["rx"], a["ry"]),
                                (c["cx"], c["cy"], c["rx"], c["ry"])):
                    fails.append(Fail("BUBBLE-OVERLAP", pid, "%r and %r "
                                      "overlap" % (a["text"], c["text"]),
                                      "stagger them, or split across "
                                      "panels"))
                ta, tc = a.get("tail"), c.get("tail")
                if ta and tc and ta.get("kind") == "triangle" and \
                        tc.get("kind") == "triangle" and _segs_cross(
                            ta["base"], ta["tip"], tc["base"], tc["tip"]):
                    fails.append(Fail("TAILS-CROSS", pid, "tails of %r and "
                                      "%r cross" % (a["text"], c["text"]),
                                      "swap bubble sides so each sits on "
                                      "its speaker's side"))
                for t, other in ((ta, c), (tc, a)):
                    if t and _seg_hits_ellipse(t["base"], t["tip"], other):
                        fails.append(Fail("TAIL-CROSSES-BUBBLE", pid,
                                          "a tail runs through %r"
                                          % other["text"],
                                          "re-place the bubbles"))
        # every text block keeps clear of every other one (E4: an SFX
        # drawn over a caption box passed, since only bubbles were compared)
        boxes = []
        for i in group:
            r = _text_rect(i)
            if r:
                boxes.append((r, i))
        for m in range(len(boxes)):
            for n in range(m + 1, len(boxes)):
                (ra, ia), (rb, ib) = boxes[m], boxes[n]
                if ia.get("kind", "bubble") == ib.get("kind", "bubble") \
                        == "bubble":
                    continue   # bubble pairs use the exact ellipse test
                if rects_hit(ra, rb):
                    fails.append(Fail("TEXT-OVERLAP", pid, "%r and %r "
                                      "overlap" % (ia.get("text"),
                                                   ib.get("text")),
                                      "move one clear of the other"))
        ordered = sorted([i for i in group if "order" in i],
                         key=lambda i: i["order"])
        tops = [(_top(i), _left(i), i) for i in ordered if _top(i) is not None]
        for k in range(1, len(tops)):
            (t0, l0, i0), (t1, l1, i1) = tops[k - 1], tops[k]
            # staircase: a later item never starts higher than the one
            # before it (E2 audit: a right balloon 20px higher did not
            # force left-first reading), and a level pair reads left first
            if t1 < t0 - STAIR_TOL or (abs(t1 - t0) <= READING_TIE
                                       and l1 < l0 - 10):
                fails.append(Fail("READING-ORDER", pid, "item %d (%r) sits "
                                  "above/left of item %d (%r) but reads "
                                  "later" % (i1["order"], i1["text"],
                                             i0["order"], i0["text"]),
                                  "the eye reads top-to-bottom then "
                                  "left-to-right: reorder or move"))
    for item in items:
        item.pop("_joined_no_tail", None)
    return fails


def _check_sfx_source(layout, item, panel, where):
    """A sound needs a visible source in its own panel (audits A, C, D:
    'BIP', 'creak' and radio static floated with nothing making them)."""
    src = str(item.get("source") or "").strip()
    if not src:
        return [Fail("SFX-NO-SOURCE", where, "SFX %r names no source"
                     % item.get("text"), "set source to the face 'who' or "
                     "keep_clear 'what' that makes the sound, and draw it")]
    things = [fc for fc in layout["faces"] if fc.get("panel") == panel["id"]
              and fc.get("who") == src] + \
        [k for k in layout["keep"] if k.get("panel") == panel["id"]
         and k.get("what") == src]
    if not things:
        return [Fail("SFX-SOURCE-NOT-SHOWN", where, "SFX %r says its source "
                     "is %r, which is not drawn in panel %s"
                     % (item.get("text"), src, panel["id"]),
                     "draw the source in this panel (face or keep_clear)")]
    if "x" in item:
        w = item.get("tw", item.get("size", 64) * 0.6 * len(item["text"]))
        h = item.get("th", item.get("size", 64))
        sr = (item["x"], item["y"], item["x"] + w, item["y"] + h)
        r = things[0]["rect"]
        dx = max(r[0] - sr[2], sr[0] - r[2], 0)
        dy = max(r[1] - sr[3], sr[1] - r[3], 0)
        if math.hypot(dx, dy) > SFX_SOURCE_GAP:
            return [Fail("SFX-FAR-FROM-SOURCE", where, "SFX %r is %dpx from "
                         "%s (cap %d)" % (item.get("text"), math.hypot(dx, dy),
                                          src, SFX_SOURCE_GAP),
                         "put the sound beside what makes it")]
    return []


def _check_staging(layout):
    """Staging that lettering cannot rescue. Each code maps to a finding
    of the neutral first-read audits (audit/v1.5.0/FIRST-READ-AUDITS.md)."""
    fails = []
    items = layout["items"]
    panels = layout["panels"]
    speakers = {(i.get("panel"), i.get("speaker")) for i in items
                if i.get("kind", "bubble") == "bubble"}
    for fc in layout["faces"]:
        if fc.get("kind") == "device":
            continue
        w = fc["rect"][2] - fc["rect"][0]
        talks = (fc.get("panel"), fc.get("who")) in speakers
        if talks and w < SPEAKER_FACE_MIN:
            fails.append(Fail("SPEAKER-FACE-TOO-SMALL", fc.get("panel"),
                              "%s speaks with a face %dpx wide (%.0fpx on a "
                              "phone; floor %d)" % (fc.get("who"), w,
                                                    w * 390 / 800,
                                                    SPEAKER_FACE_MIN),
                              "frame the speaker closer (medium shot), or "
                              "move the line to a closer panel"))
        if talks and not str(fc.get("expression") or "").strip():
            fails.append(Fail("EXPRESSION-MISSING", fc.get("panel"),
                              "%s speaks but the layout gives no expression"
                              % fc.get("who"), "state the face the beat "
                              "needs (calm, smile, sad, angry, shock, "
                              "worried...): a default smile on a refusal "
                              "read as a contradiction"))
    for pid, p in panels.items():
        if p.get("narration_only"):
            continue
        pr = p["rect"]
        area = (pr[2] - pr[0]) * (pr[3] - pr[1])
        if area < BIG_PANEL_AREA or p.get("establishing"):
            continue
        subs = [fc["rect"] for fc in layout["faces"] if fc.get("panel") == pid]
        subs += [k["rect"] for k in layout["keep"] if k.get("panel") == pid]
        best = max([(r[2] - r[0]) * (r[3] - r[1]) for r in subs] or [0])
        if best < SUBJECT_MIN_SHARE * area:
            fails.append(Fail("SUBJECT-TOO-SMALL", pid, "largest subject is "
                              "%.1f%% of a %dx%d panel" % (
                                  100.0 * best / area, pr[2] - pr[0],
                                  pr[3] - pr[1]),
                              "shorten the panel or frame the subject "
                              "bigger; mark establishing: true only for a "
                              "real place-setting shot"))
    order = sorted(panels.values(), key=lambda q: q["rect"][1])
    for a, b in zip(order, order[1:]):
        gap = b["rect"][1] - a["rect"][3]
        band = GAP_INTENT_BANDS.get(str(b.get("gap_intent") or ""))
        by_intent = band is not None and band[0] <= gap <= band[1]
        holds_balloon = any(it.get("place") == "gutter-above" and
                            it.get("panel") == b["id"] for it in items)
        if gap > GAP_NEEDS_REASON and not by_intent and not holds_balloon \
                and not str(b.get("gap_reason") or "").strip():
            fails.append(Fail("GAP-NO-REASON", b["id"], "%dpx of empty "
                              "scroll before %s (%.0fpx on a phone)"
                              % (gap, b["id"], gap * 390 / 800),
                              "close the gap, or set gap_reason (time "
                              "skip, reveal, silence) on %s" % b["id"]))
    faces_by_panel = {}
    for fc in layout["faces"]:
        faces_by_panel.setdefault(fc.get("panel"), set()).add(fc.get("who"))
    ids = [q["id"] for q in order]
    for it in items:
        if not str(it.get("speaker", "")).startswith("offpanel"):
            continue
        voice = str(it.get("voice") or "").strip()
        where = "%s #%s" % (it.get("panel"), it.get("order"))
        if not voice:
            fails.append(Fail("OFFPANEL-NO-VOICE", where, "off-panel line "
                              "%r names no voice" % it.get("text"),
                              "set voice to the character, and show them "
                              "in the next panel"))
            continue
        k = ids.index(it["panel"]) if it.get("panel") in ids else -1
        # only a reveal in the NEXT panel counts: a voice seen in the
        # panel before was still read as "could be anyone" (E6 audit)
        near = ids[k + 1:k + 2] if k >= 0 else []
        shown = [n for n in near if voice in faces_by_panel.get(n, ())]
        if shown and len(faces_by_panel.get(shown[0], ())) > 1 and \
                not it.get("voice_named_in_line"):
            # v1.5.1 demo audit: the next panel showed BOTH characters,
            # and the reader could not tell which one had whispered
            fails.append(Fail("OFFPANEL-AMBIGUOUS", where, "off-panel voice "
                              "%s is revealed in %s beside %s; the reader "
                              "cannot tell who spoke" % (
                                  voice, shown[0], ", ".join(sorted(
                                      faces_by_panel[shown[0]] - {voice}))),
                              "show the speaker in this panel, reveal them "
                              "alone next, or name them in the line "
                              "(voice_named_in_line: true)"))
        if not any(voice in faces_by_panel.get(n, ()) for n in near) and \
                not it.get("voice_named_in_line"):
            fails.append(Fail("OFFPANEL-UNSEEN", where, "off-panel voice %s "
                              "is not shown in the next panel"
                              % voice, "show the speaker arriving in the "
                              "next panel, or name them in the line and "
                              "set voice_named_in_line: true"))
    return fails


def _text_rect(i):
    kind = i.get("kind", "bubble")
    if kind == "bubble" and "cx" in i:
        # the inscribed box of the ellipse: overlap with a caption or
        # SFX that touches only the curved rim is not counted
        k = 0.70
        return (i["cx"] - i["rx"] * k, i["cy"] - i["ry"] * k,
                i["cx"] + i["rx"] * k, i["cy"] + i["ry"] * k)
    if "x" not in i or "y" not in i:
        return None
    w = i.get("w") or i.get("tw") or i.get("size", 64) * 0.6 * len(
        str(i.get("text", "")))
    h = i.get("h") or i.get("th") or i.get("size", 64)
    return (i["x"], i["y"], i["x"] + w, i["y"] + h)


def _top(i):
    if "cy" in i:
        return i["cy"] - i["ry"]
    return i.get("y")


def _left(i):
    if "cx" in i:
        return i["cx"] - i["rx"]
    return i.get("x", 0)


def _segs_cross(p1, p2, p3, p4):
    def o(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return (o(p1, p2, p3) * o(p1, p2, p4) < 0 and
            o(p3, p4, p1) * o(p3, p4, p2) < 0)


def _seg_hits_ellipse(p, q, e):
    for k in range(1, 30):
        t = k / 30.0
        x = p[0] + (q[0] - p[0]) * t
        y = p[1] + (q[1] - p[1]) * t
        if ((x - e["cx"]) / e["rx"]) ** 2 + ((y - e["cy"]) / e["ry"]) ** 2 < 0.92:
            return True
    return False


def _check_bubble(layout, item, panel, inner, blockers, locks, where, text):
    fails = []
    reg = item.get("register", "speech")
    if reg not in REGISTERS:
        fails.append(Fail("REGISTER", where, "register %r is not one of %s"
                          % (reg, sorted(REGISTERS)), "pick one register"))
        return fails
    if REGISTERS[reg][3] and reg not in locks:
        fails.append(Fail("REGISTER-LOCK", where, "%s bubble without a "
                          "series lock" % reg, "add it to register_locks "
                          "only if the series uses it on purpose"))
    words = len(text.split())
    if words > MAX_WORDS_PER_BUBBLE:
        fails.append(Fail("TOO-MANY-WORDS", where, "%d words in one bubble "
                          "(cap %d)" % (words, MAX_WORDS_PER_BUBBLE),
                          "run letter.py chain to split it word for word "
                          "into joined balloons (the script keeps the whole "
                          "line), or split it across two panels"))
    sentences = len(SENTENCE_END.findall(text + " "))
    if sentences > MAX_SENTENCES_PER_BUBBLE:
        fails.append(Fail("TOO-MANY-SENTENCES", where, "%d sentences in one "
                          "bubble (cap %d)" % (sentences,
                                               MAX_SENTENCES_PER_BUBBLE),
                          "run letter.py chain, or split the line"))
    if "cx" not in item or "rx" not in item:
        fails.append(Fail("UNPLACED", where, "bubble %r has no position"
                          % text, "run scripts/letter.py place"))
        return fails
    cx, cy, a, b = item["cx"], item["cy"], item["rx"], item["ry"]
    gutter = item.get("place") == "gutter-above"
    if item.get("place") not in (None, "inside", "gutter-above"):
        fails.append(Fail("PLACE-UNKNOWN", where, "place %r is not inside "
                          "or gutter-above" % item.get("place"),
                          "leave place out (inside) or use gutter-above"))
    if gutter and not layout.get("gutter_balloons"):
        fails.append(Fail("GUTTER-NOT-LOCKED", where, "%r asks for the gap "
                          "above the panel, but the series has not locked "
                          "gutter_balloons" % text, "lock \"gutter_balloons\": "
                          "true in the layout (and controls.json lettering) "
                          "for the whole series, or letter inside the panel"))
    if gutter and item.get("join_prev"):
        fails.append(Fail("GUTTER-JOIN", where, "a gutter balloon cannot "
                          "join another balloon", "join inside the panel, "
                          "or give each line its own gutter balloon"))
    if gutter:
        z = gutter_zone(layout, panel)
        if not ellipse_inside_rect(cx, cy, a, b, inflate(z, 2)):
            fails.append(Fail("GUTTER-BALLOON-OUT", where, "%r is not wholly "
                              "in the white gap above %s (it touches the "
                              "border or the panel above)" % (text,
                                                              panel["id"]),
                              "letter.py place sets it %dpx above the border"
                              % GUTTER_BORDER_CLEAR))
    elif not ellipse_inside_rect(cx, cy, a, b, inner):
        inside_canvas = ellipse_inside_rect(cx, cy, a, b, panel["rect"])
        fails.append(Fail("BUBBLE-OUTSIDE-PANEL", where, "%r is not fully "
                          "inside panel %s%s" % (text, panel["id"],
                                                 "" if inside_canvas else
                                                 " (it sits in the gutter "
                                                 "or straddles the border)"),
                          "bubbles live inside their own panel art, %dpx "
                          "clear of the border; gutter and straddle "
                          "bubbles fail" % PANEL_MARGIN))
    for fc in blockers:
        if ellipse_hits_rect(cx, cy, a, b, fc["rect"]):
            fails.append(Fail("BUBBLE-COVERS-FACE", where, "%r covers "
                              "%s's face" % (text, fc.get("who")),
                              "move it off the face or re-stage"))
    # v1.5.1 (fresh-agent run): a balloon parked on ANOTHER character's
    # chest reads as that character's line; the engine placed one and
    # no gate failed it. The speaker's own body is a soft cost only.
    for who, br in body_rects(layout, panel["id"]):
        if who != item.get("speaker") and \
                ellipse_hits_rect(cx, cy, a, b, inflate(br, -12)):
            fails.append(Fail("BUBBLE-ON-OTHER-BODY", where, "%r sits on "
                              "%s's body" % (text, who),
                              "move it beside its own speaker, off every "
                              "other character"))
            break
    for kc in layout["keep"]:
        if kc.get("panel") == panel["id"] and \
                ellipse_hits_rect(cx, cy, a, b, kc["rect"]):
            fails.append(Fail("BUBBLE-COVERS-KEY-ART", where, "%r covers "
                              "%s" % (text, kc.get("what", "key art")),
                              "move it; key art reads first"))
    f = font(item.get("font_role") or REGISTERS[reg][1], item.get("size") or
             _size(layout, "dialogue", item.get("lang", "en")),
             item.get("lang", "en"),
             item.get("kit"))
    if item.get("lines") and not text_fits(item, f):
        fails.append(Fail("TEXT-OVERFLOW", where, "text of %r spills past "
                          "the bubble outline" % text,
                          "let the tool fit the bubble (letter.py place)"))
    if "fill" in item and not (_valid_fill(item["fill"]) and
                               fill_luminance(item["fill"]) >= 0.72):
        fails.append(Fail("BUBBLE-FILL-DARK", where, "fill %r is not a pale "
                          "[r,g,b] tint; dark ink on it loses contrast at "
                          "phone width" % (item.get("fill"),),
                          "use a pale tint such as [233,220,214] (real "
                          "speaker tints are pale: references/"
                          "real-webtoon-typography.md)"))
    if " ".join(item.get("lines") or [text]).lower().replace(
            "\u2019", "'").split() != text.lower().split():
        fails.append(Fail("TEXT-DIFF", where, "rendered lines differ from "
                          "the locked text %r" % text,
                          "lettering copies the script exactly"))
    kind = REGISTERS[reg][2]
    face = _speaker_face(layout, item)
    off = str(item.get("speaker", "")).startswith("offpanel")
    if not item.get("speaker"):
        fails.append(Fail("NO-SPEAKER", where, "bubble %r names no speaker"
                          % text, "every line names who says it"))
        return fails
    if not face and not off:
        fails.append(Fail("SPEAKER-NOT-IN-PANEL", where, "speaker %r has no "
                          "face in panel %s" % (item.get("speaker"),
                                                panel["id"]),
                          "mark the speaker's face, or use "
                          "offpanel:left/right/top for an off-panel voice"))
        return fails
    other = centre_ambiguous(layout, item, cx, panel["id"]) if face and \
        not item.get("_joined_no_tail") else None
    if other is not None:
        fails.append(Fail("BUBBLE-CENTRE-AMBIGUOUS", where, "%r is centred "
                          "about as near %s as its speaker %s; readers give "
                          "a balloon to the face under its middle" % (
                              text, other.get("who"), face.get("who")),
                          "move it over its speaker, or narrow it into more "
                          "lines (letter.py place does both)"))
    if face and cy - b >= face["rect"][3] - 4 and not item.get("below_ok"):
        fails.append(Fail("BUBBLE-BELOW-FACE", where, "%r sits under %s's "
                          "face, on the body" % (text, face.get("who")),
                          "readers look above and beside a head for its "
                          "words: re-stage with room above the speaker, or "
                          "set below_ok for a deliberate low shot"))
    if face:
        gap = _gap_to_face(cx, cy, a, b, face["rect"])
        for fc in blockers:
            if fc is not face and fc.get("who") != face.get("who") and \
                    _gap_to_face(cx, cy, a, b, fc["rect"]) + 12 < gap:
                fails.append(Fail("CLOSER-TO-WRONG-FACE", where, "%r sits "
                                  "nearer %s than its speaker %s" % (
                                      text, fc.get("who"), face.get("who")),
                                  "readers give a bubble to the nearest "
                                  "face: move it to the speaker's side"))
                break
        if gap > MAX_SPEAKER_GAP and not item.get("_joined_no_tail") \
                and not gutter:
            fails.append(Fail("FAR-FROM-SPEAKER", where, "%r is %dpx from "
                              "%s (cap %d)" % (text, gap, face.get("who"),
                                               MAX_SPEAKER_GAP),
                              "put the bubble next to the speaker"))
    tail = item.get("tail")
    if kind == "none":
        return fails
    if not tail and item.get("_joined_no_tail"):
        return fails            # its joined partner carries the tail
    if not tail:
        fails.append(Fail("NO-TAIL", where, "%s bubble %r has no tail"
                          % (reg, text), "a tail names the speaker at a "
                          "glance"))
        return fails
    tip, base = tail["tip"], tail["base"]
    edge = ((base[0] - cx) / a) ** 2 + ((base[1] - cy) / b) ** 2
    if not 0.8 <= edge <= 1.25:
        fails.append(Fail("DETACHED-TAIL", where, "tail of %r does not "
                          "start on the bubble outline" % text,
                          "one connected tail from the bubble rim"))
    if tail.get("poly"):
        far = max(math.hypot(q[0] - tip[0], q[1] - tip[1])
                  for q in tail["poly"][:2])
        near = min(((q[0] - cx) / a) ** 2 + ((q[1] - cy) / b) ** 2
                   for q in tail["poly"][:2])
        if near > 1.3 or far > (GUTTER_TAIL_MAX if gutter else TAIL_MAX) \
                + TAIL_BASE:
            fails.append(Fail("DETACHED-TAIL", where, "tail shape of %r "
                              "floats away from the bubble" % text,
                              "one connected tail from the bubble rim"))
    # an off-panel voice's tail tip may reach the border itself
    box = inflate(panel["rect"], -2) if off else inflate(inner, 2)
    if gutter:
        # the tail starts in the gap and must end inside the panel
        if not (box[0] <= tip[0] <= box[2] and
                panel["rect"][1] + GUTTER_TAIL_INTO - 4 <= tip[1] <= box[3]):
            fails.append(Fail("GUTTER-TAIL-SHORT", where, "the tail of "
                              "gutter balloon %r does not cross into %s"
                              % (text, panel["id"]),
                              "the tip ends %dpx inside the border, aimed "
                              "at the speaker" % GUTTER_TAIL_INTO))
        if face and _gap_to_face(tip[0], tip[1], 0.5, 0.5, face["rect"]) > \
                GUTTER_FACE_GAP + TAIL_FACE_GAP:
            fails.append(Fail("GUTTER-FAR-FROM-SPEAKER", where, "the tail of "
                              "gutter balloon %r stops %dpx from %s's head "
                              "(cap %d)" % (text, _gap_to_face(
                                  tip[0], tip[1], 0.5, 0.5, face["rect"]),
                                  face.get("who"), GUTTER_FACE_GAP +
                                  TAIL_FACE_GAP),
                              "stage the speaker's head near the top border "
                              "or letter the line inside the panel"))
    for p in ([] if gutter else [tip] + list(tail.get("poly") or [])):
        if not (box[0] <= p[0] <= box[2] and box[1] <= p[1] <= box[3]):
            fails.append(Fail("TAIL-OUTSIDE-PANEL", where, "tail of %r "
                              "leaves the panel" % text,
                              "keep the tail inside the panel"))
            break
    if tail["kind"] == "triangle":
        length = math.hypot(tip[0] - base[0], tip[1] - base[1])
        if length < TAIL_MIN - 6:
            fails.append(Fail("TAIL-TOO-SHORT", where, "tail of %r is %dpx; "
                              "readers cannot see whom it names" % (text,
                                                                  length),
                              "leave %d-%dpx between bubble and speaker"
                              % (TAIL_MIN, TAIL_MAX)))
        if gutter and length > GUTTER_TAIL_MAX + 1:
            fails.append(Fail("GUTTER-TAIL-LONG", where, "tail of gutter "
                              "balloon %r is %dpx (cap %d): a long spear "
                              "into the panel" % (text, length,
                                                  GUTTER_TAIL_MAX),
                              "stage the speaker's head near the top border "
                              "or letter inside the panel"))
        elif length > TAIL_MAX + 1 and not gutter:
            fails.append(Fail("TAIL-TOO-LONG", where, "tail of %r is %dpx "
                              "(cap %d)" % (text, length, TAIL_MAX),
                              "move the bubble closer instead of "
                              "stretching the tail"))
    for fc in blockers:
        r = fc["rect"]
        if seg_hits_rect(base, tip, r):
            fails.append(Fail("TAIL-STABS-FACE", where, "tail of %r enters "
                              "%s's face" % (text, fc.get("who")),
                              "stop the tail short of the head"))
    if face:
        # who does the tail point at? the first face the ray meets
        d = (tip[0] - base[0], tip[1] - base[1])
        n = max(1e-6, math.hypot(*d))
        u = (d[0] / n, d[1] / n)
        hits = []
        for fc in blockers:
            t = ray_rect_distance(tip, u, fc["rect"])
            if t is not None:
                hits.append((t, fc.get("who")))
        hits.sort()
        if not hits or hits[0][1] != face.get("who"):
            fails.append(Fail("TAIL-WRONG-SPEAKER", where, "tail of %r "
                              "points at %s, not %s" % (
                                  text, hits[0][1] if hits else "nobody",
                                  face.get("who")),
                              "aim the tail at the speaker's mouth"))
    return fails


def _check_caption(layout, item, panel, blockers, where):
    fails = []
    if not item.get("beat") or item.get("beat") != panel.get("beat"):
        fails.append(Fail("CAPTION-BEAT", where, "caption beat %r does not "
                          "match panel %s beat %r" % (item.get("beat"),
                                                      panel["id"],
                                                      panel.get("beat")),
                          "narration says what THIS panel shows or the "
                          "time/place of it; move it to the panel it "
                          "belongs to"))
    if item.get("on_prop"):
        fails.append(Fail("TEXT-ON-PROP", where, "narration drawn on a "
                          "prop", "narration lives in the caption system"))
    if not all(isinstance(item.get(k), (int, float))
               for k in ("x", "y", "w", "h")):
        fails.append(Fail("UNPLACED", where, "caption has no box",
                          "run scripts/letter.py place"))
        return fails
    r = rect((item["x"], item["y"], item["w"], item["h"]))
    pr = panel["rect"]
    style = caption_style(item)
    if style not in CAPTION_STYLES:
        fails.append(Fail("CAPTION-STYLE-UNKNOWN", where, "caption style %r "
                          "is not one of %s (or capsule)"
                          % (item.get("style"), ", ".join(CAPTION_STYLES)),
                          "use box-inside, the default"))
        return fails
    for kc in layout.get("keep", []):
        if kc.get("panel") == panel["id"] and rects_hit(r, kc["rect"]):
            fails.append(Fail("TEXT-ON-PROP", where, "narration sits on %s"
                              % (kc.get("what") or "a key prop"),
                              "narration lives in the caption system, never "
                              "on a page, sign or prop the scene does not "
                              "show written"))
    if style == "bare-inside" and not panel.get("narration_only"):
        fails.append(Fail("CAPTION-ON-ART", where, "bare text over panel "
                          "art is unreadable on busy art", "use "
                          "box-inside, or bare-inside only in a "
                          "narration_only beat panel"))
    if style in ("box-inside", "bare-inside"):
        if not (r[0] >= pr[0] and r[2] <= pr[2] and r[1] >= pr[1]
                and r[3] <= pr[3]):
            fails.append(Fail("CAPTION-OUTSIDE-PANEL", where, "boxed "
                              "caption leaves its panel", "keep it in "
                              "a corner inside the panel"))
        for fc in blockers:
            if rects_hit(r, fc["rect"]):
                fails.append(Fail("CAPTION-COVERS-FACE", where, "caption "
                                  "covers %s" % fc.get("who"),
                                  "use the other corner"))
    else:
        gap = pr[1] - r[3] if style == "bare-above" else r[1] - pr[3]
        if gap < 0 or gap > CAPTION_MAX_GAP:
            fails.append(Fail("CAPTION-UNANCHORED", where, "bare caption "
                              "sits %dpx from panel %s (0-%d allowed)"
                              % (gap, panel["id"], CAPTION_MAX_GAP),
                              "hug the panel it narrates"))
        for other in layout["panels"].values():
            if other["id"] != panel["id"] and rects_hit(r, other["rect"]):
                fails.append(Fail("CAPTION-ON-OTHER-PANEL", where,
                                  "caption overlaps panel %s" % other["id"],
                                  "captions never sit on another panel"))
        if r[0] < 0 or r[2] > layout["canvas"].get("w", 800) or r[1] < 0 \
                or r[3] > layout["canvas"].get("h", 10 ** 6):
            fails.append(Fail("CAPTION-CLIPPED", where, "caption leaves the "
                              "canvas", "shorten or wrap it"))
    return fails


def _check_sfx(item, panel, inner, blockers, where, layout=None):
    layout = layout or {"faces": [], "panels": {}}
    fails = []
    if not all(isinstance(item.get(k), (int, float)) for k in ("x", "y")):
        return [Fail("UNPLACED", where, "SFX has no position",
                     "place it beside its source")]
    w = item.get("tw", item.get("size", 64) * 0.6 * len(item["text"]))
    h = item.get("th", item.get("size", 64))
    r = (item["x"], item["y"], item["x"] + w, item["y"] + h)
    # an SFX keeps half the balloon margin off the border (B3 audit: an
    # SFX flush with the border read as running off the panel)
    # v1.5.1 demo audit: a leaning SFX 7px off the border read as
    # clipped; it now keeps the full balloon margin
    half = 0
    if not (r[0] >= inner[0] - half and r[2] <= inner[2] + half
            and r[1] >= inner[1] - half and r[3] <= inner[3] + half):
        fails.append(Fail("SFX-OUTSIDE-PANEL", where, "SFX %r leaves its "
                          "panel" % item["text"], "SFX sits on the art "
                          "beside its source"))
    for fc in blockers:
        if rects_hit(r, fc["rect"]):
            fails.append(Fail("SFX-COVERS-FACE", where, "SFX %r covers %s's "
                              "face" % (item["text"], fc.get("who")),
                              "move it beside the sound source"))
    for who, br in body_rects(layout, panel["id"]):
        if rects_hit(inflate(r, -4), br):
            fails.append(Fail("SFX-COVERS-BODY", where, "SFX %r covers %s's "
                              "body" % (item["text"], who),
                              "put the sound at its source (the puddle, the "
                              "cup, the door), clear of every character "
                              "(issue #14)"))
            break
    if abs(sfx_angle(item)) > SFX_ANGLE_MAX:
        fails.append(Fail("SFX-ANGLE", where, "SFX %r leans %s degrees (cap "
                          "%d); it stops reading as a word"
                          % (item["text"], sfx_angle(item), SFX_ANGLE_MAX),
                          "lean it between -%d and %d degrees"
                          % (SFX_ANGLE_MAX, SFX_ANGLE_MAX)))
    return fails


# ---------------- drawing ----------------

INK = (20, 24, 31)
WHITE = (255, 255, 255)


def lettering_layer(layout, size):
    """The lettering alone, as an RGBA layer at the art size. Since
    v1.6.0 every balloon, caption and sound is drawn alone at 4x and
    scaled down (scripts/lettering_looks.py): smooth edges, one seamless
    outline per shape, looks (soft, gradient, glow, neon...). Used by
    draw() and by art_check.py diff, whose mask is this layer's alpha."""
    import lettering_looks
    return lettering_looks.lettering_layer(layout, size)


def draw(image, layout, proof=False):
    """Letter the layout onto a PIL image (the text-free art).
    Lettering is drawn on a transparent 2x layer, downsampled, and
    composited, so art pixels outside the lettering never change
    (scripts/art_check.py diff relies on this)."""
    Image, ImageDraw, _, _ = pil()
    base = image.convert("RGB")
    W, H = base.size
    small = lettering_layer(layout, (W, H))
    out = base.copy()
    out.paste(small, (0, 0), small)
    if proof:
        k = W / float((layout.get("canvas") or {}).get("w", W) or W)
        dd = ImageDraw.Draw(out)
        for fc in layout["faces"]:
            dd.rectangle([v * k for v in fc["rect"]], outline=(0, 160, 255),
                         width=max(1, int(k)))
    return out


def _tail_to_box(poly, item):
    """Slide a tail's base from the circumscribing ellipse in to the
    drawn box edge, so a device balloon's tail stays attached."""
    (b0, b1, tip) = [tuple(p) for p in poly[:3]]
    cx, cy = item["cx"], item["cy"]
    ba, bb = item["rx"] / BOX_CIRCUM, item["ry"] / BOX_CIRCUM
    mx, my = (b0[0] + b1[0]) / 2 - cx, (b0[1] + b1[1]) / 2 - cy
    k = min(ba / abs(mx) if mx else 9e9, bb / abs(my) if my else 9e9, 1.0)
    dx, dy = mx * (k - 1.0), my * (k - 1.0)
    return [(b0[0] + dx, b0[1] + dy), (b1[0] + dx, b1[1] + dy), tip]


def _valid_fill(v):
    return isinstance(v, (list, tuple)) and len(v) == 3 and \
        all(isinstance(c, int) and 0 <= c <= 255 for c in v)


def fill_luminance(v):
    r, g, b = [c / 255.0 for c in v]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _curved_tail(poly, bow=0.18, steps=8):
    """A hand-lettered tail: both sides bow slightly inward, so the
    tail tapers like an inked wedge instead of a ruler spike. The curve
    stays inside the measured triangle, so every tail check and the
    lettering mask still hold."""
    (b0, b1, tip) = [tuple(p) for p in poly[:3]]
    mid = ((b0[0] + b1[0]) / 2, (b0[1] + b1[1]) / 2)
    out = []
    for a_, z in ((b0, tip), (tip, b1)):
        m = ((a_[0] + z[0]) / 2, (a_[1] + z[1]) / 2)
        axis = ((mid[0] + tip[0]) / 2, (mid[1] + tip[1]) / 2)
        c = (m[0] + (axis[0] - m[0]) * bow * 2, m[1] + (axis[1] - m[1]) * bow * 2)
        for k in range(steps + 1):
            t = k / steps
            if out and k == 0:
                continue
            out.append(((1 - t) ** 2 * a_[0] + 2 * (1 - t) * t * c[0] + t * t * z[0],
                        (1 - t) ** 2 * a_[1] + 2 * (1 - t) * t * c[1] + t * t * z[1]))
    return out


def _ellipse_gap(a_, b_):
    """Approximate gap between two balloons along their centre line
    (negative when they overlap)."""
    dx, dy = b_["cx"] - a_["cx"], b_["cy"] - a_["cy"]
    d = math.hypot(dx, dy) or 1.0
    ux, uy = dx / d, dy / d

    def r(it, x, y):
        return 1.0 / math.sqrt((x / it["rx"]) ** 2 + (y / it["ry"]) ** 2)
    return d - r(a_, ux, uy) - r(b_, ux, uy)


def _join_groups(items):
    """Chains of balloons joined into one shape (join_prev: true on each
    follower). Returns lists of items, first member first."""
    groups, cur = [], None
    for it in sorted(items, key=lambda i: (i.get("panel", ""),
                                           i.get("order", 99))):
        if it.get("kind", "bubble") != "bubble" or "cx" not in it:
            continue
        if it.get("join_prev") and cur and cur[-1].get("panel") == \
                it.get("panel") and cur[-1].get("speaker") == \
                it.get("speaker"):
            cur.append(it)
        else:
            cur = [it]
            groups.append(cur)
    return [g for g in groups if len(g) > 1]


def _neck(a_, b_, s, shrink=0.0):
    """A band joining two balloon centres, as wide as half the smaller
    balloon (the joined-balloon neck real letterers draw)."""
    x1, y1, x2, y2 = a_["cx"] * s, a_["cy"] * s, b_["cx"] * s, b_["cy"] * s
    w = (0.5 * min(a_["ry"], b_["ry"]) - shrink) * s
    dx, dy = x2 - x1, y2 - y1
    n = math.hypot(dx, dy) or 1.0
    px, py = -dy / n * w / 2, dx / n * w / 2
    return [(x1 + px, y1 + py), (x2 + px, y2 + py),
            (x2 - px, y2 - py), (x1 - px, y1 - py)]


def union_mask(group, s=1.0, pad=None):
    """The joined shape as ONE filled mask: every lobe, the necks
    between them and the one tail. Returns (mask, (ox, oy)). Drawing the
    outline from this mask makes one continuous closed outline by
    construction (GitHub issue #14: never disconnected lobes, never an
    outline with a seam erased open)."""
    Image, ImageDraw, _, _ = pil()
    lw = OUTLINE_W * s
    pad = pad if pad is not None else lw * 2 + 4
    pts = []
    for it in group:
        pts += [((it["cx"] - it["rx"]) * s, (it["cy"] - it["ry"]) * s),
                ((it["cx"] + it["rx"]) * s, (it["cy"] + it["ry"]) * s)]
        t = it.get("tail")
        if t and t.get("poly"):
            pts += [(x * s, y * s) for x, y in t["poly"]]
    ox = int(min(p[0] for p in pts) - pad)
    oy = int(min(p[1] for p in pts) - pad)
    w = int(max(p[0] for p in pts) + pad) - ox
    h = int(max(p[1] for p in pts) + pad) - oy
    mask = Image.new("L", (max(1, w), max(1, h)), 0)
    md = ImageDraw.Draw(mask)
    for it in group:
        cx, cy = it["cx"] * s - ox, it["cy"] * s - oy
        a, b = it["rx"] * s, it["ry"] * s
        md.ellipse([cx - a, cy - b, cx + a, cy + b], fill=255)
        t = it.get("tail")
        if t and t.get("kind") == "triangle":
            md.polygon([(x * s - ox, y * s - oy)
                        for x, y in _curved_tail(t["poly"])], fill=255)
    for a_, b_ in zip(group, group[1:]):
        md.polygon([(x - ox, y - oy) for x, y in _neck(a_, b_, s)],
                   fill=255)
    return mask, (ox, oy)


def mask_components(mask):
    """How many separate filled pieces a mask has (4-connected)."""
    w, h = mask.size
    px = mask.load()
    seen = bytearray(w * h)
    count = 0
    for y0 in range(0, h, 2):
        for x0 in range(0, w, 2):
            if px[x0, y0] < 128 or seen[y0 * w + x0]:
                continue
            count += 1
            stack = [(x0, y0)]
            seen[y0 * w + x0] = 1
            while stack:
                x, y = stack.pop()
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1),
                               (x, y - 1)):
                    if 0 <= nx < w and 0 <= ny < h and \
                            not seen[ny * w + nx] and px[nx, ny] >= 128:
                        seen[ny * w + nx] = 1
                        stack.append((nx, ny))
    return count


# ---------------- verify before deliver (GitHub issue #14) ----------------
# The owner was once sent a sample nobody had looked at (disconnected
# lobes, an open outline, a huge tail). A render is delivered or claimed
# as proof only after the builder has OPENED each proof image and
# written what it saw, check by check, into proof-review.json. The
# record names each image by its SHA-256, so any re-render after the
# review makes the record stale and the gate fails again.
PROOF_REVIEW_CHECKS = (
    ("outline_closed", "every balloon and joined shape has one closed "
                       "outline; no lobe floats apart"),
    ("tails_short", "every tail is short, connected and points at its "
                    "speaker; none is a long spear"),
    ("text_fits", "every line sits inside its balloon with air around it"),
    ("sfx_clear", "every sound sits at its source, off faces and bodies"),
    ("reading_order", "balloons read top to bottom, left to right"),
    ("phone_first_read", "at phone width, who speaks and what changed "
                         "reads on the first pass"),
)
PROOF_VIEWS = ("phone", "tablet", "desktop")


def file_sha256(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def review_template(proof_dir):
    """A proof-review.json skeleton: hashes filled, every check TODO."""
    d = Path(proof_dir)
    return {
        "viewer": "TODO: who opened the images (the builder's name/role)",
        "viewed_at": "TODO: ISO date-time after the last render",
        "images_sha256": {v: file_sha256(d / ("%s.png" % v))
                          for v in PROOF_VIEWS if (d / ("%s.png" % v)).is_file()},
        "checks": {k: {"result": "TODO: PASS or FAIL",
                       "note": "TODO: what you saw, naming panels: " + q}
                   for k, q in PROOF_REVIEW_CHECKS},
    }


def proof_review_problems(proof_dir, review_path=None):
    """Reasons the proofs in proof_dir are not verified. Empty = PASS."""
    d = Path(proof_dir)
    rp = Path(review_path) if review_path else d / "proof-review.json"
    out = []
    if not rp.is_file():
        return ["PROOF-NOT-VIEWED: %s is missing; open every proof image, "
                "then write what you saw (letter.py review-template %s)"
                % (rp, d)]
    try:
        rev = json.loads(rp.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return ["PROOF-NOT-VIEWED: %s is not JSON (%s)" % (rp, e)]
    def filled(v, words=1):
        t = str(v or "").strip()
        return t and not t.upper().startswith("TODO") and \
            len(t.split()) >= words
    if not filled(rev.get("viewer"), 1):
        out.append("PROOF-NOT-VIEWED: viewer is empty")
    if not filled(rev.get("viewed_at"), 1):
        out.append("PROOF-NOT-VIEWED: viewed_at is empty")
    hashes = rev.get("images_sha256") or {}
    found = 0
    for v in PROOF_VIEWS:
        f = d / ("%s.png" % v)
        if not f.is_file():
            continue
        found += 1
        if hashes.get(v) != file_sha256(f):
            out.append("PROOF-REVIEW-STALE: %s.png changed after the review "
                       "(or was never reviewed); open it again and update "
                       "the record" % v)
    if not found:
        out.append("PROOF-NOT-VIEWED: no phone/tablet/desktop proof images "
                   "in %s" % d)
    checks = rev.get("checks") or {}
    notes = []
    for k, q in PROOF_REVIEW_CHECKS:
        c = checks.get(k) or {}
        res = str(c.get("result") or "").strip().upper()
        if res == "FAIL":
            out.append("PROOF-REVIEW-FAIL: %s failed in the review: %s"
                       % (k, c.get("note")))
        elif res != "PASS":
            out.append("PROOF-NOT-VIEWED: check %s has no PASS/FAIL (%s)"
                       % (k, q))
        if not filled(c.get("note"), 6):
            out.append("PROOF-NOT-VIEWED: check %s needs a note of six or "
                       "more words saying what you saw" % k)
        notes.append(str(c.get("note") or "").strip().lower())
    if len([n for n in notes if n]) > 1 and len(set(notes)) < len(notes):
        out.append("PROOF-NOT-VIEWED: two checks share the same note; say "
                   "what you saw for each")
    return out
