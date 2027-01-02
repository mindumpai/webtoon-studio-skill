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
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"

# Bundled OFL fonts. Role -> file. Variable fonts get a named style.
FONT_FILES = {
    # legacy roles (kit "classic", and the fallback for any role a kit
    # does not name)
    "dialogue": ("comicneue/ComicNeue-Bold.ttf", None),
    "dialogue-italic": ("comicneue/ComicNeue-Italic.ttf", None),
    "dialogue-hand": ("patrickhand/PatrickHand-Regular.ttf", None),
    "caption": ("sourceserif4/SourceSerif4.ttf", b"SemiBold"),
    "sfx": ("bangers/Bangers-Regular.ttf", None),
    "bn-dialogue": ("hindsiliguri/HindSiliguri-SemiBold.ttf", None),
    "bn-caption": ("notosansbengali/NotoSansBengali.ttf", b"Medium"),
    "bn-sfx": ("balooda2/BalooDa2.ttf", b"ExtraBold"),
}

# v1.5.1 type kits, chosen from nine measured real episodes
# (references/real-webtoon-typography.md). A kit names one face per
# role, the variable-font axes, and the letter case. Every file is SIL
# OFL 1.1 (assets/fonts/README.md). Lock ONE kit per series.
#   comic-mixed: mixed-case comic hand (Lore Olympus, True Beauty,
#                unOrdinary letter mixed case); clean sans captions
#   comic-caps:  the same faces in capitals (Tower of God, Sweet Home,
#                Omniscient Reader, Eleceed letter all caps)
#   hand:        softer handwriting for gentle slice-of-life
#   classic:     the v1.5.0 faces (Comic Neue + Source Serif)
#   bn-comic:    Bangla comic hand (Atma) with Hind Siliguri captions
_SHANTELL = "shantellsans/ShantellSans.ttf"
_SHANTELL_I = "shantellsans/ShantellSans-Italic.ttf"
TYPE_KITS = {
    "comic-mixed": {
        "case": None,
        "dialogue": (_SHANTELL, {"Weight": 600, "Informality": 55}),
        "dialogue-italic": (_SHANTELL_I, {"Weight": 560,
                                          "Informality": 55}),
        "shout": (_SHANTELL, {"Weight": 800, "Informality": 75}),
        "system": ("chakrapetch/ChakraPetch-Bold.ttf", None),
        "caption": ("notosans/NotoSans.ttf", {"Weight": 600}),
        "sfx": ("bangers/Bangers-Regular.ttf", None)},
    "comic-caps": {
        "case": "upper",
        "dialogue": (_SHANTELL, {"Weight": 640, "Informality": 70}),
        "dialogue-italic": (_SHANTELL_I, {"Weight": 600,
                                          "Informality": 70}),
        "shout": (_SHANTELL, {"Weight": 800, "Informality": 85}),
        "system": ("chakrapetch/ChakraPetch-Bold.ttf", None),
        "caption": ("notosans/NotoSans.ttf", {"Weight": 650}),
        "sfx": ("bangers/Bangers-Regular.ttf", None)},
    "hand": {
        "case": None,
        "dialogue": ("patrickhand/PatrickHand-Regular.ttf", None),
        "dialogue-italic": ("comicneue/ComicNeue-Italic.ttf", None),
        "shout": ("kalam/Kalam-Bold.ttf", None),
        "system": ("chakrapetch/ChakraPetch-SemiBold.ttf", None),
        "caption": ("kalam/Kalam-Regular.ttf", None),
        "sfx": ("bangers/Bangers-Regular.ttf", None)},
    "classic": {"case": None},
    "bn-comic": {
        "case": None,
        "dialogue": ("atma/Atma-SemiBold.ttf", None),
        "dialogue-italic": ("atma/Atma-Regular.ttf", None),
        "shout": ("atma/Atma-Bold.ttf", None),
        "system": ("hindsiliguri/HindSiliguri-Bold.ttf", None),
        "caption": ("hindsiliguri/HindSiliguri-SemiBold.ttf", None),
        "sfx": ("balooda2/BalooDa2.ttf", b"ExtraBold")},
}
DEFAULT_KIT = {"en": "comic-mixed", "bn": "bn-comic"}


def kit_name(layout_or_item, lang="en"):
    """The kit a layout (or an item measured from it) letters with."""
    k = (layout_or_item or {}).get("type_kit") or \
        (layout_or_item or {}).get("kit")
    if lang == "bn" and k not in ("bn-comic", "classic"):
        return "bn-comic"      # Latin kits have no Bangla glyphs
    return k if k in TYPE_KITS else DEFAULT_KIT.get(lang, "comic-mixed")


def shown(text, kit):
    """The letters as drawn: a caps kit draws capitals; the stored text
    (what every diff compares) never changes."""
    t = str(text or "")
    return t.upper() if TYPE_KITS.get(kit, {}).get("case") == "upper" \
        else t

# ---------------------------------------------------------------
# House numbers (at the 800px master). Phone = 390 CSS px, so the
# phone size is value * 390 / 800 (about 0.49). Sources and the
# reasoning are in references/lettering-law.md.
# ---------------------------------------------------------------
MIN_SIZE = {"dialogue": 34, "caption": 34, "sfx": 40}   # 16.6/16.6/19.5 at phone
DEFAULT_SIZE = {"dialogue": 36, "caption": 36, "sfx": 64}
BN_MIN_SIZE = {"dialogue": 36, "caption": 36, "sfx": 44}
OUTLINE_W = 4              # balloon outline at 800 (real: 2-8, median 3-4)
PANEL_MARGIN = 14          # bubble/tail keep this far inside the border
FACE_CLEAR = 6             # gap kept between lettering and any face box
MAX_BUBBLES_PER_PANEL = 3  # WEBTOON handbook: three or fewer is ideal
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
SPEAKER_FACE_MIN = 90      # 44px on a phone; smaller faces hide the expression
SUBJECT_MIN_SHARE = 0.04   # largest face/subject in a big panel vs panel area
BIG_PANEL_AREA = 300000    # panels this large need a subject worth the scroll
GAP_NEEDS_REASON = 240     # 117px phone gap between panels needs gap_reason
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

REGISTERS = {
    # register: (shape, font role, tail kind, needs lock)
    "speech": ("oval", "dialogue", "triangle", False),
    # a vote pair is two equal ovals with no tail (validate.py
    # NO_TAIL_REGISTERS); v1.5.0 drew a tail on it (review fix)
    "vote": ("oval", "dialogue", "none", False),
    "whisper": ("dashed-oval", "dialogue-italic", "triangle", False),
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
    "urgent-thought": ("spike-rim", "dialogue-italic", "dots", True),
}

SENTENCE_END = re.compile(r"[.!?\u0964]+(\s|$)")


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


def font(role, size, lang="en", kit=None):
    """Load a bundled font at a size for a role. kit (a TYPE_KITS name)
    picks the face; a role the kit does not name falls back to the
    legacy FONT_FILES (Bangla roles when lang=bn)."""
    _, _, ImageFont, features = pil()
    kit = kit if kit in TYPE_KITS else DEFAULT_KIT.get(lang, "classic")
    spec = TYPE_KITS[kit].get(role)
    if spec is None:
        if role in ("shout",):
            role = "dialogue"
        elif role == "system":
            role = "dialogue"
        if lang == "bn":
            base = "dialogue" if role.startswith("dialogue") else role
            role = "bn-" + base
        spec = FONT_FILES[role]
    key = (spec[0], repr(spec[1]), int(size))
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    rel, style = spec
    engine = ImageFont.Layout.RAQM if features.check("raqm") \
        else ImageFont.Layout.BASIC
    if lang == "bn" and engine != ImageFont.Layout.RAQM:
        raise SystemExit("STOP: Bangla lettering needs Pillow built "
                         "with raqm (HarfBuzz shaping); without it "
                         "conjuncts break. Install a Pillow wheel "
                         "with raqm, nothing was written.")
    f = ImageFont.truetype(str(FONTS / rel), int(size),
                           layout_engine=engine)
    if isinstance(style, dict):
        try:
            axes = f.get_variation_axes()
            vals = []
            for ax in axes:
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


def diamond_wrap(text, f, max_w):
    """Break text into balanced lines that fit max_w and make a balloon
    a professional letterer would draw: an oval about 1.5x as wide as
    tall, lines in a lozenge (middle longest), breaks at phrase ends,
    no stranded short word, and no more lines than the words need.
    Returns the best line list, or None when nothing fits."""
    words = str(text).split()
    if not words:
        return [""]
    best = None
    top = min(2, len(words)) if len(words) <= 3 else min(MAX_LINES, len(words))
    for n in range(1, top + 1):
        lines = _balanced(words, n, f)
        if lines is None:
            continue
        widths = [text_w(f, l) for l in lines]
        if max(widths) > max_w:
            continue
        if len(lines) > 1 and min(len(l) for l in lines) <= 3:
            continue            # never strand "I" or "a" on its own line
        a, b = fit_ellipse(lines, f)
        r = a / b
        # a comfortable oval is 1.35-2.4 wide per unit of height
        score = max(0.0, 1.35 - r, r - 2.4) + 0.06 * len(lines)
        # words per line: 2-4 reads best on a phone (real median 3-5
        # words per balloon); a line of one word in a long balloon or
        # a fourth line for a short line both cost
        wpl = len(words) / float(len(lines))
        if wpl < 2 and len(words) >= 4:
            score += 0.35
        if len(lines) >= 4 and len(words) < 14:
            score += 0.4
        if len(lines) >= 3:
            mid = max(widths[1:-1])
            if mid < max(widths[0], widths[-1]):
                score += 0.15
        if len(lines) > 1 and len(words) > 3 and \
                len(lines[-1].split()) == 1 and \
                lines[-2][-1:] not in ",.!?;:\u2026\u0964":
            score += 0.3        # a widow: one word left over at the end
        for ln in lines[:-1]:
            if len(ln.split()) == 1 and ln[-1:] not in ",.!?;:\u2026\u0964":
                score += 0.25   # a lone lead-in word ("Then") on top
        for i in range(len(lines) - 1):
            last = lines[i].split()[-1]
            if last[-1:] in ",.!?;:\u2026\u0964":
                score -= 0.12
            elif last.lower().strip("\"'") in LEAD_IN_WORDS:
                score += 0.2
        if best is None or score < best[0]:
            best = (score, lines)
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
    """Smallest ellipse semi-axes (a, b) that hold every line's box
    with padding. Exact corner test, not a width guess."""
    lh = line_height(f) * 1.12
    n = len(lines)
    block_h = lh * n
    b = (block_h / 2 + pad_y) * 1.32
    a = 0.0
    for i, line in enumerate(lines):
        half_w = text_w(f, line) / 2 + pad_x
        top = -block_h / 2 + i * lh
        y = max(abs(top), abs(top + lh)) + pad_y * 0.5
        ratio = min(0.97, (y / b) ** 2)
        a = max(a, half_w / math.sqrt(1 - ratio))
    a = max(a, b * 1.15)
    return a, b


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
            "type_kit": data.get("type_kit")}, fails


def _size(layout, role):
    key = "sfx" if role == "sfx" else (
        "caption" if role == "caption" else "dialogue")
    return layout["sizes"].get(key, DEFAULT_SIZE[key])


def measure(layout, item):
    """Fill lines/rx/ry (bubbles) or w/h (captions, sfx)."""
    kind = item.get("kind", "bubble")
    lang = layout["lang"] if not has_bengali(item.get("text")) else "bn"
    if kind == "bubble":
        reg = item.get("register", "speech")
        shape, role, _, _ = REGISTERS.get(reg, REGISTERS["speech"])
        size = item.get("size") or _size(layout, "dialogue")
        kit = kit_name(layout, lang)
        if reg == "shout":
            # 1.25x the dialogue size, inside the validator's 46-60px shout band
            size = min(60, max(46, int(size * 1.25)))
            role = "shout"
        elif reg == "system":
            role = "system"
        item["kit"], item["font_role"] = kit, role
        f = font(role, size, lang, kit)
        panel = layout["panels"].get(item.get("panel"))
        max_w = min(560, (panel["w"] if panel else 800) * 0.62)
        lines = diamond_wrap(shown(item.get("text", ""), kit), f, max_w)
        if lines is None:
            return f, None
        # Bangla: matras and below-base signs need more air (bangla-lettering.md)
        a, b = fit_ellipse(lines, f, *((30, 20) if lang == "bn" else (22, 16)))
        if shape in ("burst", "cloud", "spike-rim"):
            a, b = a * 1.18, b * 1.22
        if shape in ("tinted-box", "angular"):
            a, b = a * 0.92, b * 0.95
        item.update(lines=lines, rx=a, ry=b, size=size, lang=lang)
        return f, lines
    role = "caption" if kind == "caption" else "sfx"
    size = item.get("size") or _size(layout, role)
    kit = kit_name(layout, lang)
    item["kit"] = kit
    f = font(role, size, lang, kit)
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
    item.update(lines=lines, size=size, lang=lang,
                tw=max(text_w(f, l) for l in lines), th=lh * len(lines))
    return f, lines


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
        if kind == "bubble" and "cx" not in item:
            spot = _best_bubble_spot(layout, item, panel, placed)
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
    return fails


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
    inner = inflate(panel["rect"], -PANEL_MARGIN)
    gap = 10
    spots = [(r[2] + gap, (r[1] + r[3]) / 2 - h / 2),
             (r[0] - gap - w, (r[1] + r[3]) / 2 - h / 2),
             ((r[0] + r[2]) / 2 - w / 2, r[1] - gap - h),
             ((r[0] + r[2]) / 2 - w / 2, r[3] + gap),
             (r[2] + gap, r[1]), (r[0] - gap - w, r[1]),
             (r[2] + gap, r[3] - h), (r[0] - gap - w, r[3] - h)]
    taken = [fc["rect"] for fc in layout["faces"]
             if fc.get("panel") == panel["id"]]
    for p in placed:
        if p.get("panel") == panel["id"]:
            tr = _text_rect(p)
            if tr:
                taken.append(tr)
    for x, y in spots:
        box = (x, y, x + w, y + h)
        if box[0] < inner[0] or box[2] > inner[2] or box[1] < inner[1] \
                or box[3] > inner[3]:
            continue
        if any(rects_hit(box, t) for t in taken):
            continue
        item["x"], item["y"] = x, y
        return True
    return False


def _best_bubble_spot(layout, item, panel, placed):
    pr = inflate(panel["rect"], -PANEL_MARGIN)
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


def offpanel_target(panel, speaker, cx, cy):
    """Where an off-panel voice's tail ends: on the inner border on
    the named side, level with the bubble (Blambot: the tail butts
    the panel border)."""
    side = str(speaker).split(":")[-1]
    pr = inflate(panel["rect"], -3)   # butts the border line itself
    return {"left": (pr[0], cy), "right": (pr[2], cy),
            "top": (cx, pr[1]), "bottom": (cx, pr[3])}.get(side,
                                                          (pr[0], cy))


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
        item["x"], item["y"] = corners[0]
        for cx, cy in corners:
            if not any(rects_hit((cx, cy, cx + w, cy + h), r) for r in faces):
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
    if face:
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
    for item in items:
        kind = item.get("kind", "bubble")
        where = "%s #%s" % (item.get("panel"), item.get("order"))
        text = str(item.get("text") or "").strip()
        panel = panels.get(item.get("panel"))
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
        size = item.get("size") or _size(layout, role)
        if size < floor:
            fails.append(Fail("TEXT-TOO-SMALL", where, "%s text is %gpx "
                              "at 800 (%.1fpx on a 390px phone); floor is "
                              "%dpx" % (kind, size, size * 390 / 800, floor),
                              "raise the size; if it no longer fits, "
                              "split the line - never shrink"))
        pr = panel["rect"]
        inner = inflate(pr, -PANEL_MARGIN)
        blockers = [fc for fc in layout["faces"]
                    if fc.get("panel") == panel["id"]]
        if kind == "bubble":
            fails += _check_bubble(layout, item, panel, inner, blockers,
                                   locks, where, text)
        elif kind == "caption":
            fails += _check_caption(layout, item, panel, blockers, where)
        elif kind == "sfx":
            fails += _check_sfx(item, panel, inner, blockers, where)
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
        if len(bubbles) > MAX_BUBBLES_PER_PANEL:
            fails.append(Fail("TOO-MANY-BUBBLES", pid, "%d bubbles in one "
                              "panel (cap %d)" % (len(bubbles),
                                                  MAX_BUBBLES_PER_PANEL),
                              "move lines to the next panel; a crowded "
                              "panel reads as a wall of text"))
        for i in range(len(bubbles)):
            for j in range(i + 1, len(bubbles)):
                a, c = bubbles[i], bubbles[j]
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
        if gap > GAP_NEEDS_REASON and not by_intent and not str(
                b.get("gap_reason") or "").strip():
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
                          "split into two bubbles or two panels"))
    sentences = len(SENTENCE_END.findall(text + " "))
    if sentences > MAX_SENTENCES_PER_BUBBLE:
        fails.append(Fail("TOO-MANY-SENTENCES", where, "%d sentences in one "
                          "bubble (cap %d)" % (sentences,
                                               MAX_SENTENCES_PER_BUBBLE),
                          "split the line"))
    if "cx" not in item or "rx" not in item:
        fails.append(Fail("UNPLACED", where, "bubble %r has no position"
                          % text, "run scripts/letter.py place"))
        return fails
    cx, cy, a, b = item["cx"], item["cy"], item["rx"], item["ry"]
    if not ellipse_inside_rect(cx, cy, a, b, inner):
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
    for kc in layout["keep"]:
        if kc.get("panel") == panel["id"] and \
                ellipse_hits_rect(cx, cy, a, b, kc["rect"]):
            fails.append(Fail("BUBBLE-COVERS-KEY-ART", where, "%r covers "
                              "%s" % (text, kc.get("what", "key art")),
                              "move it; key art reads first"))
    f = font(item.get("font_role") or REGISTERS[reg][1], item.get("size") or
             _size(layout, "dialogue"), item.get("lang", "en"),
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
    if " ".join(item.get("lines") or [text]).lower().split() != \
            text.lower().split():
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
        if gap > MAX_SPEAKER_GAP:
            fails.append(Fail("FAR-FROM-SPEAKER", where, "%r is %dpx from "
                              "%s (cap %d)" % (text, gap, face.get("who"),
                                               MAX_SPEAKER_GAP),
                              "put the bubble next to the speaker"))
    tail = item.get("tail")
    if kind == "none":
        return fails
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
        if near > 1.3 or far > TAIL_MAX + TAIL_BASE:
            fails.append(Fail("DETACHED-TAIL", where, "tail shape of %r "
                              "floats away from the bubble" % text,
                              "one connected tail from the bubble rim"))
    # an off-panel voice's tail tip may reach the border itself
    box = inflate(panel["rect"], -2) if off else inflate(inner, 2)
    for p in [tip] + list(tail.get("poly") or []):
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
        if length > TAIL_MAX + 1:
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


def _check_sfx(item, panel, inner, blockers, where):
    fails = []
    if not all(isinstance(item.get(k), (int, float)) for k in ("x", "y")):
        return [Fail("UNPLACED", where, "SFX has no position",
                     "place it beside its source")]
    w = item.get("tw", item.get("size", 64) * 0.6 * len(item["text"]))
    h = item.get("th", item.get("size", 64))
    r = (item["x"], item["y"], item["x"] + w, item["y"] + h)
    # an SFX keeps half the balloon margin off the border (B3 audit: an
    # SFX flush with the border read as running off the panel)
    half = PANEL_MARGIN / 2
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
    return fails


# ---------------- drawing ----------------

INK = (20, 24, 31)
WHITE = (255, 255, 255)


def lettering_layer(layout, size):
    """The lettering alone, as an RGBA layer at the art size (drawn at
    2x and downsampled). Used by draw() and by art_check.py diff, whose
    mask is this layer's own alpha, so every balloon shape (angular,
    tinted box, burst) is masked exactly."""
    Image, ImageDraw, _, _ = pil()
    scale = 2
    W, H = size
    layer = Image.new("RGBA", (W * scale, H * scale), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    s = scale
    for item in sorted(layout["items"], key=lambda i: i.get("order", 99)):
        kind = item.get("kind", "bubble")
        if kind == "bubble" and "cx" in item:
            _draw_bubble(d, item, layout, s)
        elif kind == "caption" and "x" in item:
            _draw_caption(d, item, s)
        elif kind == "sfx" and "x" in item:
            f = font("sfx", item.get("size", 64) * s, item.get("lang", "en"),
                     item.get("kit"))
            d.text((item["x"] * s, item["y"] * s), item["text"], font=f,
                   fill=tuple(item.get("color", (230, 80, 60))) + (255,),
                   stroke_width=3 * s, stroke_fill=WHITE + (255,))
    return layer.resize((W, H), Image.LANCZOS)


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
        dd = ImageDraw.Draw(out)
        for fc in layout["faces"]:
            dd.rectangle(fc["rect"], outline=(0, 160, 255), width=1)
    return out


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


def _draw_bubble(d, item, layout, s):
    reg = item.get("register", "speech")
    shape, role, _, _ = REGISTERS.get(reg, REGISTERS["speech"])
    cx, cy, a, b = item["cx"] * s, item["cy"] * s, item["rx"] * s, item["ry"] * s
    fill, ink = WHITE, INK
    if shape == "black-oval":
        fill, ink = (20, 18, 16), (245, 240, 230)
    edge = INK
    if _valid_fill(item.get("fill")) and shape != "black-oval":
        fill = tuple(int(v) for v in item["fill"])   # speaker/bystander tint
    if shape == "tinted-box":
        # system window: dark panel, light frame, light letters (the
        # measured game-system windows are dark boxes with a light rim)
        fill, ink, edge = (24, 30, 46), (236, 242, 255), (188, 206, 238)
    lw = OUTLINE_W * s
    tail = item.get("tail")
    if tail and tail["kind"] == "triangle":
        d.polygon([(x * s, y * s) for x, y in _curved_tail(tail["poly"])],
                  fill=fill, outline=edge, width=lw)
    if shape in ("oval", "black-oval", "dashed-oval"):
        d.ellipse([cx - a, cy - b, cx + a, cy + b], fill=fill, outline=INK,
                  width=lw)
        if shape == "dashed-oval":
            d.ellipse([cx - a, cy - b, cx + a, cy + b], fill=fill,
                      outline=fill, width=lw)
            for k in range(0, 72, 2):
                t0, t1 = 2 * math.pi * k / 72, 2 * math.pi * (k + 1) / 72
                d.line([(cx + a * math.cos(t0), cy + b * math.sin(t0)),
                        (cx + a * math.cos(t1), cy + b * math.sin(t1))],
                       fill=INK, width=lw)
    elif shape == "burst":
        pts = []
        n = 22
        for k in range(n * 2):
            t = math.pi * k / n
            r = 1.0 if k % 2 == 0 else 0.84
            pts.append((cx + a * r * math.cos(t), cy + b * r * math.sin(t)))
        d.polygon(pts, fill=fill, outline=INK, width=lw)
    elif shape == "spike-rim":
        d.ellipse([cx - a * 0.9, cy - b * 0.86, cx + a * 0.9, cy + b * 0.86],
                  fill=fill, outline=INK, width=lw)
        n = 28
        for k in range(n):
            t0 = 2 * math.pi * k / n
            t1 = 2 * math.pi * (k + 0.5) / n
            t2 = 2 * math.pi * (k + 1) / n
            d.polygon([(cx + a * 0.9 * math.cos(t0), cy + b * 0.86 * math.sin(t0)),
                       (cx + a * math.cos(t1), cy + b * math.sin(t1)),
                       (cx + a * 0.9 * math.cos(t2), cy + b * 0.86 * math.sin(t2))],
                      fill=fill, outline=INK)
        d.ellipse([cx - a * 0.88, cy - b * 0.84, cx + a * 0.88, cy + b * 0.84],
                  fill=fill)
    elif shape == "cloud":
        for k in range(12):
            t = 2 * math.pi * k / 12
            bx, by = cx + a * 0.86 * math.cos(t), cy + b * 0.82 * math.sin(t)
            rr = min(a, b) * 0.36
            d.ellipse([bx - rr, by - rr, bx + rr, by + rr], fill=fill,
                      outline=INK, width=lw)
        d.ellipse([cx - a * 0.9, cy - b * 0.86, cx + a * 0.9, cy + b * 0.86],
                  fill=fill)
    elif shape in ("tinted-box", "angular"):
        if shape == "tinted-box":
            d.rounded_rectangle([cx - a, cy - b, cx + a, cy + b],
                                radius=int(min(a, b) * 0.18), fill=fill,
                                outline=edge, width=lw)
        else:
            d.polygon([(cx - a + 14 * s, cy - b), (cx + a, cy - b + 8 * s),
                       (cx + a - 14 * s, cy + b), (cx - a, cy + b - 8 * s)],
                      fill=fill, outline=INK, width=lw)
    if tail and tail["kind"] == "triangle":
        # erase the outline where the tail joins the bubble
        p = tail["poly"]
        mid = ((p[0][0] + p[1][0]) / 2, (p[0][1] + p[1][1]) / 2)
        inset = [(mid[0] + (q[0] - mid[0]) * 0.8 - (p[2][0] - mid[0]) * 0.08,
                  mid[1] + (q[1] - mid[1]) * 0.8 - (p[2][1] - mid[1]) * 0.08)
                 for q in p[:2]]
        tipin = (mid[0] + (p[2][0] - mid[0]) * 0.35,
                 mid[1] + (p[2][1] - mid[1]) * 0.35)
        d.polygon([(x * s, y * s) for x, y in inset + [tipin]], fill=fill)
    if tail and tail["kind"] == "dots":
        for x, y, r in tail["dots"]:
            d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s],
                      fill=fill, outline=INK, width=lw)
    f = font(item.get("font_role") or role, item["size"] * s,
             item.get("lang", "en"), item.get("kit"))
    lh = line_height(f) * 1.12
    top = cy - lh * len(item["lines"]) / 2
    for k, line in enumerate(item["lines"]):
        d.text((cx, top + k * lh + lh / 2), line, font=f, fill=ink,
               anchor="mm")


def _draw_caption(d, item, s):
    f = font("caption", item["size"] * s, item.get("lang", "en"),
             item.get("kit"))
    x, y, w, h = [v * s for v in (item["x"], item["y"], item["w"], item["h"])]
    if caption_style(item) == "box-inside":
        d.rectangle([x, y, x + w, y + h], fill=(255, 248, 230),
                    outline=INK, width=2 * s)
    lh = line_height(f) * 1.12
    top = y + h / 2 - lh * len(item["lines"]) / 2
    for k, line in enumerate(item["lines"]):
        d.text((x + w / 2, top + k * lh + lh / 2), line, font=f, fill=INK,
               anchor="mm")
