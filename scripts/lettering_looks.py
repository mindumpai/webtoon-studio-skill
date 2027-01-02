#!/usr/bin/env python3
"""Balloon and caption LOOKS, drawn clean (v1.6.0).

Why this file exists. The owner's review of the lettered episodes: the
balloons looked pixelated and unclear, the tail joint showed a notch,
the outlines were uneven, every balloon was the same flat white, and
the lettering did not look like a modern webtoon. The cause was the
drawing method, not the layout: Pillow's outline drawing at 2x, a tail
pasted over the oval with the seam painted out, and overlapping cloud
and burst outlines.

How it draws now. Each balloon, joined group, caption and sound is
drawn ALONE on a small tile at 4x its final size (SS = 4):

  1. one filled MASK of the whole shape: body + tail (+ thought dots,
     + necks of a joined group), so the outline can never have a seam;
  2. the OUTLINE is that mask grown by the line width (a blur-based
     dilation, uniform all round, rounded at the tail tip);
  3. optional SHADOW (soft, offset) and GLOW (soft, all round) come
     from the same mask, blurred;
  4. the FILL is solid, a vertical GRADIENT, or see-through;
  5. the words are set at 4x with FreeType, so every glyph edge is
     smooth;
  6. the tile is scaled down with Lanczos in premultiplied alpha and
     laid on a transparent layer; the art underneath never changes.

That is supersampled anti-aliasing: 16 coverage samples per final
pixel, which is what a vector renderer approximates. It needs only
Pillow, so any agent can run it.

LOOKS (a series sets `balloon_look`, a line may set `look`; captions
use `caption_look`). Every look keeps text contrast at 7:1 or better
(LOOK-CONTRAST); the engine refuses a look it does not know
(LOOK-UNKNOWN). See references/lettering-looks.md and plate 29.
"""
import math

SS = 4                    # supersampling factor (16 samples per pixel)

# look: fill, optional gradient end, edge colour, edge width (800 px
# master; 0 = no outline), text colour, shadow (rgba, blur, dx, dy),
# glow (rgb, radius), see-through alpha (255 = solid), double outline
LOOKS = {
    # the default: white, clean dark outline
    "classic": dict(fill=(255, 255, 255), edge=(20, 24, 31), lw=3.2,
                    ink=(20, 24, 31)),
    # modern Korean-webtoon speech: white, no hard line, a soft shadow
    # lifts it off the art
    "soft": dict(fill=(255, 255, 255), edge=(176, 184, 196), lw=1.2,
                 ink=(24, 28, 36), shadow=((16, 20, 30, 70), 7, 0, 4)),
    "borderless": dict(fill=(255, 255, 255), edge=None, lw=0,
                       ink=(24, 28, 36), shadow=((16, 20, 30, 95), 9, 0, 5)),
    # a pastel tint per speaker: set "fill" on the line or per speaker
    # in speaker_fills; the outline is a darker shade of the same hue
    "tint": dict(fill=(236, 244, 255), edge="auto-dark", lw=2.6,
                 ink=(24, 28, 40)),
    # romance / warm moments: a soft vertical gradient
    "gradient": dict(fill=(255, 255, 255), fill2=(255, 228, 238),
                     edge=(214, 120, 150), lw=2.2, ink=(58, 26, 40),
                     shadow=((120, 40, 70, 50), 6, 0, 3)),
    # magic, ghosts, memories: dark fill with a coloured glow
    "glow": dict(fill=(22, 26, 48), fill2=(40, 46, 86), edge=(150, 200, 255),
                 lw=1.8, ink=(236, 244, 255), glow=((110, 180, 255), 14)),
    # phones, AI, screens, radio: a dark glass box with a neon rim
    "neon": dict(fill=(12, 18, 32), fill2=(18, 30, 52), edge=(70, 230, 255),
                 lw=2.0, ink=(214, 252, 255), glow=((40, 210, 255), 12),
                 alpha=236),
    # villain, dread: black with warm white letters
    "dark": dict(fill=(18, 16, 16), edge=(18, 16, 16), lw=2.0,
                 ink=(246, 240, 228), shadow=((0, 0, 0, 90), 8, 0, 4)),
    # inner voice over art: see-through white, no hard line
    "veil": dict(fill=(255, 255, 255), edge=(255, 255, 255), lw=1.0,
                 ink=(24, 28, 36), alpha=222,
                 shadow=((16, 20, 30, 45), 8, 0, 3)),
    # a loud shout: thick line and a second outer ring
    "impact": dict(fill=(255, 255, 255), edge=(20, 24, 31), lw=4.2,
                   ink=(20, 24, 31), double=(255, 214, 64)),
    # ---- v1.6.0 second set: more scenes ----
    # series looks
    # heavy black line, the way Lore Olympus letters (7-8 px at 800)
    "ink": dict(fill=(255, 255, 255), edge=(12, 12, 14), lw=5.2,
                ink=(12, 12, 14)),
    # pale grey, no line: Tower of God and Eleceed background talk
    "grey": dict(fill=(236, 237, 240), edge=None, lw=0, ink=(22, 24, 30)),
    # cream paper, brown line, a hard offset shadow: retro, cosy, comedy
    "retro": dict(fill=(255, 248, 228), edge=(92, 60, 36), lw=3.0,
                  ink=(58, 36, 20), shadow=((92, 60, 36, 255), 0, 5, 6)),
    # white, thick line, hard black offset shadow: pop comedy, action
    "pop": dict(fill=(255, 255, 255), edge=(14, 14, 18), lw=4.0,
                ink=(14, 14, 18), shadow=((14, 14, 18, 255), 0, 6, 7)),
    # single-line looks
    "warm": dict(fill=(255, 250, 236), fill2=(255, 222, 184),
                 edge=(196, 120, 52), lw=2.2, ink=(70, 34, 10),
                 shadow=((140, 70, 20, 50), 6, 0, 3)),
    "cool": dict(fill=(246, 250, 255), fill2=(206, 222, 244),
                 edge=(84, 112, 160), lw=2.2, ink=(20, 32, 58)),
    # a flashback: sepia paper, soft brown line
    "sepia": dict(fill=(246, 234, 212), fill2=(226, 206, 170),
                  edge=(120, 88, 52), lw=2.0, ink=(58, 38, 18)),
    # a spirit or a dream voice: pale see-through blue, soft glow
    "ghost": dict(fill=(236, 244, 255), edge=(170, 196, 236), lw=1.2,
                  ink=(26, 34, 60), alpha=206, glow=((170, 205, 255), 12)),
    # anger, power, fire magic
    "fire": dict(fill=(60, 14, 6), fill2=(120, 30, 8), edge=(255, 150, 40),
                 lw=2.2, ink=(255, 240, 214), glow=((255, 110, 20), 14)),
    # cold calm, ice magic
    "ice": dict(fill=(240, 250, 255), fill2=(206, 238, 252),
                edge=(96, 176, 220), lw=2.0, ink=(12, 44, 70),
                glow=((170, 230, 255), 10)),
    # poison, a curse, a sick feeling
    "toxic": dict(fill=(20, 30, 18), fill2=(30, 52, 24), edge=(150, 240, 90),
                  lw=2.0, ink=(226, 255, 206), glow=((120, 230, 60), 12)),
    # a royal, divine or grand voice: cream and gold
    "royal": dict(fill=(255, 252, 240), fill2=(250, 236, 196),
                  edge=(176, 136, 40), lw=3.0, ink=(56, 38, 6),
                  double=(232, 196, 96)),
}
LOOK_DEFAULT = "classic"
# registers whose meaning is carried by the look; a series look does not
# override these unless the line names a look
REGISTER_LOOK = {"system": "neon", "despair": "dark", "flashback": "sepia"}

CAPTION_LOOKS = {
    # a cream card with a thin line and rounded corners
    "paper": dict(fill=(255, 249, 234), edge=(60, 52, 40), lw=1.6,
                  ink=(34, 30, 24), radius=10,
                  shadow=((40, 30, 10, 45), 6, 0, 3)),
    # dark see-through card, white words: modern narration
    "dark": dict(fill=(16, 18, 24), edge=None, lw=0, ink=(244, 244, 246),
                 radius=12, alpha=214),
    # white card, no line, soft shadow
    "clean": dict(fill=(255, 255, 255), edge=None, lw=0, ink=(28, 30, 36),
                  radius=12, shadow=((16, 20, 30, 70), 7, 0, 3)),
    # words only, with a light halo so they read on any art
    "float": dict(fill=None, edge=None, lw=0, ink=(22, 24, 30), radius=0,
                  halo=(255, 255, 255), halo_w=0.16),
    # v1.6.0 second set
    # deep blue see-through card: night, space, sad quiet
    "night": dict(fill=(16, 26, 56), edge=(120, 150, 220), lw=1.2,
                  ink=(236, 242, 255), radius=12, alpha=220),
    # sepia card for a flashback or a diary
    "sepia": dict(fill=(244, 230, 204), edge=(120, 88, 52), lw=1.4,
                  ink=(56, 36, 16), radius=6,
                  shadow=((80, 50, 20, 45), 5, 0, 3)),
    # black bar, white words: cinematic, a time stamp, a location
    "bar": dict(fill=(10, 10, 12), edge=None, lw=0, ink=(250, 250, 250),
                radius=0),
    # words with a dark halo, for light art
    "float-dark": dict(fill=None, edge=None, lw=0, ink=(250, 250, 252),
                       radius=0, halo=(16, 18, 24), halo_w=0.16),
}
CAPTION_LOOK_DEFAULT = "paper"

TEXT_CONTRAST_MIN = 7.0   # WCAG AAA body text; phone screens in sunlight


def _core():
    import lettering_core
    return lettering_core


def _pil():
    from PIL import Image, ImageDraw, ImageFilter
    return Image, ImageDraw, ImageFilter


def rel_lum(c):
    def ch(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = c[:3]
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b):
    la, lb = rel_lum(a), rel_lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def _dark_of(c):
    return tuple(max(0, int(v * 0.42)) for v in c[:3])


def look_name(item, layout):
    reg = item.get("register", "speech")
    if item.get("look"):
        return item["look"]
    if reg in REGISTER_LOOK:
        return REGISTER_LOOK[reg]
    return layout.get("balloon_look") or LOOK_DEFAULT


def resolve(item, layout):
    """The look dict for one balloon, with speaker tints applied."""
    name = look_name(item, layout)
    lk = dict(LOOKS.get(name, LOOKS[LOOK_DEFAULT]))
    core = _core()
    tint = item.get("fill")
    if not core._valid_fill(tint):
        tint = (layout.get("speaker_fills") or {}).get(item.get("speaker"))
    if core._valid_fill(tint) and name in ("classic", "tint", "soft",
                                           "borderless", "veil"):
        lk["fill"] = tuple(int(v) for v in tint)
    if lk.get("edge") == "auto-dark":
        lk["edge"] = _dark_of(lk["fill"])
    return name, lk


def caption_look(item, layout):
    name = item.get("look") or layout.get("caption_look") or \
        CAPTION_LOOK_DEFAULT
    return name, dict(CAPTION_LOOKS.get(name,
                                        CAPTION_LOOKS[CAPTION_LOOK_DEFAULT]))


def look_problems(layout):
    """LOOK-UNKNOWN and LOOK-CONTRAST fails (run by check())."""
    core = _core()
    out = []
    for key, table in (("balloon_look", LOOKS), ("caption_look",
                                                  CAPTION_LOOKS)):
        v = layout.get(key)
        if v and v not in table:
            out.append(core.Fail(
                "LOOK-UNKNOWN", "layout %s" % key, "%r is not a look" % v,
                "use one of: %s (references/lettering-looks.md)"
                % ", ".join(sorted(table))))
    bs = layout.get("balloon_shape")
    if bs and bs not in core.SHAPE_CHOICES:
        out.append(core.Fail(
            "SHAPE-UNKNOWN", "layout balloon_shape", "%r is not a shape" % bs,
            "use one of: %s" % ", ".join(core.SHAPE_CHOICES)))
    for i, it in enumerate(layout["items"]):
        sh = it.get("shape")
        if not sh or it.get("kind", "bubble") != "bubble":
            continue
        where = "bubble %s" % it.get("id", i)
        if sh not in core.SHAPE_CHOICES:
            out.append(core.Fail(
                "SHAPE-UNKNOWN", where, "shape %r" % sh,
                "use one of: %s" % ", ".join(core.SHAPE_CHOICES)))
        elif it.get("register", "speech") not in core.SHAPE_OVERRIDABLE:
            out.append(core.Fail(
                "SHAPE-LOCKED", where, "a %s line keeps its own shape; "
                "shape %r is ignored" % (it.get("register"), sh),
                "drop shape, or make the line plain speech (%s)"
                % ", ".join(core.SHAPE_OVERRIDABLE)))
    # file order, the same order chain_texts() rejoins pieces in, so a
    # piece moved on to the next panel is judged the way it is read
    prev = None
    for i, it in enumerate(layout["items"]):
        if it.get("cont") and (prev is None or
                               prev.get("kind", "bubble") !=
                               it.get("kind", "bubble") or
                               prev.get("speaker") != it.get("speaker")):
            out.append(core.Fail(
                "CHAIN-BROKEN", "%s %s" % (it.get("kind", "bubble"),
                                           it.get("id", i)),
                "a cont piece must follow a piece of the same line (same "
                "kind and speaker, this panel or the one before)", "run letter.py chain on the "
                "whole line instead of splitting it by hand"))
        prev = it
    for sp, c in (layout.get("speaker_fills") or {}).items():
        if not core._valid_fill(c):
            out.append(core.Fail("LOOK-UNKNOWN", "speaker_fills %s" % sp,
                                 "%r is not an [r,g,b] colour" % (c,),
                                 "give three whole numbers 0-255"))
    for i, it in enumerate(layout["items"]):
        kind = it.get("kind", "bubble")
        where = "%s %s" % (kind, it.get("id", i))
        if kind == "bubble":
            if it.get("look") and it["look"] not in LOOKS:
                out.append(core.Fail(
                    "LOOK-UNKNOWN", where, "look %r" % it["look"],
                    "use one of: %s" % ", ".join(sorted(LOOKS))))
                continue
            name, lk = resolve(it, layout)
            bg = lk["fill"]
            if lk.get("fill2"):
                # the worse end of the gradient decides
                bg = min((lk["fill"], lk["fill2"]),
                         key=lambda f: contrast(f, lk["ink"]))
            c = contrast(bg, lk["ink"])
            if c < TEXT_CONTRAST_MIN:
                out.append(core.Fail(
                    "LOOK-CONTRAST", where, "text on the %s balloon is "
                    "%.1f:1 (need %.0f:1)" % (name, c, TEXT_CONTRAST_MIN),
                    "use a lighter tint (pastel) or the dark look"))
        elif kind == "caption":
            if it.get("look") and it["look"] not in CAPTION_LOOKS:
                out.append(core.Fail(
                    "LOOK-UNKNOWN", where, "caption look %r" % it["look"],
                    "use one of: %s" % ", ".join(sorted(CAPTION_LOOKS))))
    return out


# ---------------------------------------------------------------- masks
def _grow(mask, px):
    """Dilate a mask by about px pixels, smoothly (blur + ramp)."""
    Image, _, ImageFilter = _pil()
    if px <= 0:
        return mask
    sigma = px / 1.6
    b = mask.filter(ImageFilter.GaussianBlur(sigma))
    # the blurred value at distance px outside a straight edge is
    # 255 * (1 - Phi(1.6)) = about 14. Cut there almost hard (about one
    # 4x pixel): the 4x -> 1x scale-down does the anti-aliasing, so the
    # final edge is smooth AND sharp, not a soft halo.
    lo, hi = 12, 17
    return b.point(lambda v: 0 if v <= lo else (255 if v >= hi else
                                                int((v - lo) * 255 /
                                                    (hi - lo))))


def _shrink(mask, px):
    from PIL import ImageChops
    return ImageChops.invert(_grow(ImageChops.invert(mask), px))


def _fillet_tail(mask, it, s, ox, oy):
    """Round the two inside corners where a tail meets its balloon, the
    way a letterer's pen does: a morphological closing applied only
    around the tail's base. Without it the joint shows a small notch."""
    Image, ImageDraw, _ = _pil()
    from PIL import ImageChops
    t = it.get("tail") or {}
    if t.get("kind") != "triangle" or not t.get("poly"):
        return mask
    (b0, b1, tip) = [tuple(p) for p in t["poly"][:3]]
    mx, my = (b0[0] + b1[0]) / 2, (b0[1] + b1[1]) / 2
    r = max(abs(b0[0] - b1[0]), abs(b0[1] - b1[1])) * 0.9 + 10
    zone = Image.new("L", mask.size, 0)
    ImageDraw.Draw(zone).ellipse([(mx - r) * s - ox, (my - r) * s - oy,
                                  (mx + r) * s - ox, (my + r) * s - oy],
                                 fill=255)
    rad = 7 * s
    closed = _shrink(_grow(mask, rad), rad)
    return ImageChops.lighter(mask, ImageChops.multiply(closed, zone))


def _shape_mask(md, it, s, ox, oy, fill=255):
    """Draw one balloon's body (+ tail, + dots) into mask draw md."""
    core = _core()
    reg = it.get("register", "speech")
    shape = it.get("shape_drawn") or \
        core.REGISTERS.get(reg, core.REGISTERS["speech"])[0]
    cx, cy = it["cx"] * s - ox, it["cy"] * s - oy
    a, b = it["rx"] * s, it["ry"] * s
    if shape in ("oval", "black-oval", "dashed-oval"):
        md.ellipse([cx - a, cy - b, cx + a, cy + b], fill=fill)
    elif shape == "burst":
        n = 22
        pts = []
        for k in range(n * 2):
            t = math.pi * k / n
            r = 1.0 if k % 2 == 0 else 0.82
            pts.append((cx + a * r * math.cos(t), cy + b * r * math.sin(t)))
        md.polygon(pts, fill=fill)
    elif shape == "spike-rim":
        md.ellipse([cx - a * 0.9, cy - b * 0.86, cx + a * 0.9,
                    cy + b * 0.86], fill=fill)
        n = 28
        for k in range(n):
            t0 = 2 * math.pi * k / n
            t1 = 2 * math.pi * (k + 0.5) / n
            t2 = 2 * math.pi * (k + 1) / n
            md.polygon([(cx + a * 0.88 * math.cos(t0), cy + b * 0.84 * math.sin(t0)),
                        (cx + a * math.cos(t1), cy + b * math.sin(t1)),
                        (cx + a * 0.88 * math.cos(t2), cy + b * 0.84 * math.sin(t2))],
                       fill=fill)
    elif shape == "cloud":
        # bumps centred on an inner ellipse so the outermost bump just
        # touches the measured ellipse: the cloud never grows past the
        # space the engine checked (v1.5.1 bumps overshot by up to 20%)
        from PIL import Image, ImageChops, ImageDraw
        rr = min(a, b) * 0.32
        ia, ib = a - rr * 1.1, b - rr * 1.1
        base = md._image
        tmp = Image.new("L", base.size, 0)
        td = ImageDraw.Draw(tmp)
        td.ellipse([cx - ia, cy - ib, cx + ia, cy + ib], fill=fill)
        n = max(10, int(2 * math.pi * math.sqrt((ia * ia + ib * ib) / 2)
                        / (rr * 1.45)))
        for k in range(n):
            t = 2 * math.pi * (k + 0.5) / n
            bx, by = cx + ia * math.cos(t), cy + ib * math.sin(t)
            td.ellipse([bx - rr, by - rr, bx + rr, by + rr], fill=fill)
        clip = Image.new("L", base.size, 0)
        ImageDraw.Draw(clip).ellipse([cx - a, cy - b, cx + a, cy + b],
                                     fill=255)
        base.paste(ImageChops.lighter(base, ImageChops.multiply(tmp, clip)))
    elif shape == "wobble":
        # a shaking edge: the radius ripples inward only, so the shape
        # stays inside the ellipse the engine checked
        n = 180
        pts = []
        for k in range(n):
            t = 2 * math.pi * k / n
            r = 1.0 - 0.035 * (1 + math.sin(t * 13)) - 0.012 * (
                1 + math.sin(t * 29 + 1.3))
            pts.append((cx + a * r * math.cos(t), cy + b * r * math.sin(t)))
        md.polygon(pts, fill=fill)
    elif shape == "zigzag":
        # a voice through a speaker: small even teeth all round
        n = 44
        pts = []
        for k in range(n * 2):
            t = math.pi * k / n
            r = 1.0 if k % 2 == 0 else 0.93
            pts.append((cx + a * r * math.cos(t), cy + b * r * math.sin(t)))
        md.polygon(pts, fill=fill)
    elif shape == "fuzzy":
        # the body; the fine radiating lines are drawn after the fill
        md.ellipse([cx - a * 0.8, cy - b * 0.78, cx + a * 0.8,
                    cy + b * 0.78], fill=fill)
    elif shape in ("box", "rect", "pill", "cut", "cushion"):
        ba, bb = a / core.BOX_CIRCUM, b / core.BOX_CIRCUM
        box = [cx - ba, cy - bb, cx + ba, cy + bb]
        if shape == "box":
            md.rounded_rectangle(box, radius=int(min(ba, bb) * 0.32),
                                 fill=fill)
        elif shape == "rect":
            md.rounded_rectangle(box, radius=int(3 * s), fill=fill)
        elif shape == "pill":
            md.rounded_rectangle(box, radius=int(min(ba, bb)), fill=fill)
        elif shape == "cut":
            c_ = min(ba, bb) * 0.34
            md.polygon([(cx - ba + c_, cy - bb), (cx + ba - c_, cy - bb),
                        (cx + ba, cy - bb + c_), (cx + ba, cy + bb - c_),
                        (cx + ba - c_, cy + bb), (cx - ba + c_, cy + bb),
                        (cx - ba, cy + bb - c_), (cx - ba, cy - bb + c_)],
                       fill=fill)
        else:
            # cushion: a superellipse, a box with softly curved sides
            n, pts = 4.0, []
            for k in range(240):
                t = 2 * math.pi * k / 240
                ct, st = math.cos(t), math.sin(t)
                pts.append((cx + ba * math.copysign(abs(ct) ** (2 / n), ct),
                            cy + bb * math.copysign(abs(st) ** (2 / n), st)))
            md.polygon(pts, fill=fill)
    elif shape in ("tinted-box", "angular"):
        ba, bb = a / core.BOX_CIRCUM, b / core.BOX_CIRCUM
        if shape == "tinted-box":
            md.rounded_rectangle([cx - ba, cy - bb, cx + ba, cy + bb],
                                 radius=int(min(ba, bb) * 0.22), fill=fill)
        else:
            md.polygon([(cx - ba + 14 * s, cy - bb), (cx + ba, cy - bb + 8 * s),
                        (cx + ba - 14 * s, cy + bb), (cx - ba, cy + bb - 8 * s)],
                       fill=fill)
    t = it.get("tail")
    if t and t.get("kind") == "triangle" and t.get("poly"):
        poly = t["poly"]
        if shape in core.BOX_SHAPES:
            poly = core._tail_to_box(poly, it)
        md.polygon([(x * s - ox, y * s - oy)
                    for x, y in core._curved_tail(poly)], fill=fill)
    if t and t.get("kind") == "dots":
        for x, y, r in t.get("dots") or []:
            md.ellipse([(x - r) * s - ox, (y - r) * s - oy,
                        (x + r) * s - ox, (y + r) * s - oy], fill=fill)


def _hairlines(td, it, s, ox, oy, col):
    """Fine radiating lines round a restless thought (True Beauty's
    fuzzy thought edge), from the body out to the checked ellipse."""
    cx, cy = it["cx"] * s - ox, it["cy"] * s - oy
    a, b = it["rx"] * s, it["ry"] * s
    n = 120
    w = max(1, int(1.2 * s))
    for k in range(n):
        t = 2 * math.pi * k / n
        r0 = 0.82
        r1 = 0.97 if k % 3 else 1.0
        td.line([(cx + a * r0 * math.cos(t), cy + b * r0 * math.sin(t)),
                 (cx + a * r1 * math.cos(t), cy + b * r1 * math.sin(t))],
                fill=tuple(col[:3]) + (255,), width=w)


def _bounds(items, s, pad):
    pts = []
    for it in items:
        pts += [((it["cx"] - it["rx"]) * s, (it["cy"] - it["ry"]) * s),
                ((it["cx"] + it["rx"]) * s, (it["cy"] + it["ry"]) * s)]
        t = it.get("tail") or {}
        for x, y in t.get("poly") or []:
            pts.append((x * s, y * s))
        for x, y, r in t.get("dots") or []:
            pts += [((x - r) * s, (y - r) * s), ((x + r) * s, (y + r) * s)]
    ox = int(math.floor(min(p[0] for p in pts) - pad))
    oy = int(math.floor(min(p[1] for p in pts) - pad))
    w = int(math.ceil(max(p[0] for p in pts) + pad)) - ox
    h = int(math.ceil(max(p[1] for p in pts) + pad)) - oy
    return ox, oy, max(1, w), max(1, h)


def _dash(mask_size, centre, s, n=60):
    """Alternating pie slices round the centre: the whisper's dashes."""
    Image, ImageDraw, _ = _pil()
    m = Image.new("L", mask_size, 0)
    d = ImageDraw.Draw(m)
    w, h = mask_size
    R = (w + h) * 2
    cx, cy = centre
    for k in range(0, n, 2):
        d.pieslice([cx - R, cy - R, cx + R, cy + R], 360.0 * k / n,
                   360.0 * (k + 1) / n, fill=255)
    return m


def _fill_image(size, lk, oy_top, height):
    Image, ImageDraw, _ = _pil()
    if not lk.get("fill2"):
        return Image.new("RGB", size, tuple(lk["fill"]))
    # vertical gradient across the balloon's own height
    g = Image.new("RGB", (1, size[1]))
    f1, f2 = lk["fill"], lk["fill2"]
    for y in range(size[1]):
        t = min(1.0, max(0.0, (y - oy_top) / float(max(1, height))))
        g.putpixel((0, y), tuple(int(f1[c] + (f2[c] - f1[c]) * t)
                                 for c in range(3)))
    return g.resize(size)


def _compose(tile, mask, lk, s, centre=None, dashed=False, top=0, height=1):
    """Shadow, glow, outline(s) and fill of one shape onto tile (RGBA)."""
    Image, _, ImageFilter = _pil()
    lw = lk.get("lw", 0) * s
    if lk.get("glow"):
        col, rad = lk["glow"]
        gm = _grow(mask, lw).filter(ImageFilter.GaussianBlur(rad * s / 2.2))
        gm = gm.point(lambda v: min(255, int(v * 1.25)))
        tile.alpha_composite(_solid(tile.size, col, gm))
    if lk.get("shadow"):
        col, blur, dx, dy = lk["shadow"]
        sm = _grow(mask, lw).filter(ImageFilter.GaussianBlur(blur * s / 2.0))
        sm = sm.point(lambda v, a=col[3]: v * a // 255)
        sh = Image.new("RGBA", tile.size, (0, 0, 0, 0))
        sh.paste(_solid(tile.size, col[:3], sm), (int(dx * s), int(dy * s)))
        tile.alpha_composite(sh)
    if lk.get("double"):
        outer = _grow(mask, lw * 2.9)
        tile.alpha_composite(_solid(tile.size, lk["edge"], outer))
        ring = _grow(mask, lw * 2.1)
        tile.alpha_composite(_solid(tile.size, lk["double"], ring))
    if lw > 0 and lk.get("edge"):
        em = _grow(mask, lw)
        if dashed:
            from PIL import ImageChops
            ring = ImageChops.subtract(em, mask)
            ring = ImageChops.multiply(ring, _dash(tile.size, centre, s))
            em = ImageChops.lighter(ring, mask)
        tile.alpha_composite(_solid(tile.size, lk["edge"], em))
    fm = mask
    if lk.get("alpha", 255) < 255:
        fm = mask.point(lambda v, a=lk["alpha"]: v * a // 255)
        # a see-through fill must not show the outline under it
        clear = Image.new("RGBA", tile.size, (0, 0, 0, 0))
        tile.paste(clear, (0, 0), mask)
    fill = _fill_image(tile.size, lk, top, height).convert("RGBA")
    fill.putalpha(fm)
    tile.alpha_composite(fill)


def _solid(size, col, alpha):
    Image, _, _ = _pil()
    im = Image.new("RGBA", size, tuple(col[:3]) + (0,))
    im.putalpha(alpha)
    return im


def _words(td, it, s, ox, oy, ink, halo=None, halo_w=0.0):
    core = _core()
    reg = it.get("register", "speech")
    role = core.REGISTERS.get(reg, core.REGISTERS["speech"])[1]
    f = core.font(it.get("font_role") or role, it["size"] * s,
                  it.get("lang", "en"), it.get("kit"), it.get("font_id"))
    lh = core.line_height(f) * 1.12
    cx, cy = it["cx"] * s - ox, it["cy"] * s - oy
    top = cy - lh * len(it["lines"]) / 2
    kw = {}
    if halo:
        kw = dict(stroke_width=max(1, int(it["size"] * s * halo_w)),
                  stroke_fill=tuple(halo))
    for k, line in enumerate(it["lines"]):
        td.text((cx, top + k * lh + lh / 2), line, font=f, fill=tuple(ink),
                anchor="mm", **kw)


def _place(layer, tile, ox, oy, k):
    """Scale a 4x tile down (premultiplied) and lay it on the layer."""
    Image, _, _ = _pil()
    w = max(1, int(round(tile.width * k / SS)))
    h = max(1, int(round(tile.height * k / SS)))
    small = tile.convert("RGBa").resize((w, h), Image.LANCZOS).convert("RGBA")
    x, y = int(round(ox * k / SS)), int(round(oy * k / SS))
    layer.alpha_composite(small, (x, y)) if x >= 0 and y >= 0 else \
        _paste_clipped(layer, small, x, y)


def _paste_clipped(layer, small, x, y):
    cx0, cy0 = max(0, -x), max(0, -y)
    if cx0 >= small.width or cy0 >= small.height:
        return
    small = small.crop((cx0, cy0, small.width, small.height))
    layer.alpha_composite(small, (max(0, x), max(0, y)))


def _tile_for(items, s, lk):
    Image, ImageDraw, _ = _pil()
    extra = 0
    if lk.get("glow"):
        extra = max(extra, lk["glow"][1] * 2.2)
    if lk.get("shadow"):
        _, blur, dx, dy = lk["shadow"]
        extra = max(extra, blur * 2 + max(abs(dx), abs(dy)))
    pad = (lk.get("lw", 0) * 3.2 + extra + 6) * s
    # s already includes SS; snap the origin to a whole SS grid so the
    # downscaled tile lands on whole pixels
    ox, oy, w, h = _bounds(items, s, pad)
    ox -= ox % SS
    oy -= oy % SS
    w += (-w) % SS + SS
    h += (-h) % SS + SS
    return ox, oy, w, h


def draw_balloon(layer, it, layout, k):
    """One balloon (not in a joined group) onto layer; k = output
    pixels per 800-master pixel."""
    Image, ImageDraw, _ = _pil()
    core = _core()
    name, lk = resolve(it, layout)
    reg = it.get("register", "speech")
    shape = it.get("shape_drawn") or \
        core.REGISTERS.get(reg, core.REGISTERS["speech"])[0]
    s = SS * k
    ox, oy, w, h = _tile_for([it], s, lk)
    mask = Image.new("L", (w, h), 0)
    _shape_mask(ImageDraw.Draw(mask), it, s, ox, oy)
    mask = _fillet_tail(mask, it, s, ox, oy)
    tile = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    _compose(tile, mask, lk, s, centre=(it["cx"] * s - ox, it["cy"] * s - oy),
             dashed=(shape == "dashed-oval"),
             top=(it["cy"] - it["ry"]) * s - oy, height=2 * it["ry"] * s)
    if shape == "fuzzy":
        _hairlines(ImageDraw.Draw(tile), it, s, ox, oy,
                   lk.get("edge") or lk["ink"])
    _words(ImageDraw.Draw(tile), it, s, ox, oy, lk["ink"])
    _place(layer, tile, ox, oy, 1.0)


def draw_group(layer, group, layout, k):
    """A joined group: one mask (lobes, necks, one tail), one look."""
    Image, ImageDraw, _ = _pil()
    core = _core()
    name, lk = resolve(group[0], layout)
    s = SS * k
    ox, oy, w, h = _tile_for(group, s, lk)
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    for it in group:
        _shape_mask(md, it, s, ox, oy)
    for a_, b_ in zip(group, group[1:]):
        md.polygon([(x - ox, y - oy) for x, y in core._neck(a_, b_, s)],
                   fill=255)
    for it in group:
        mask = _fillet_tail(mask, it, s, ox, oy)
    tile = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    top = min((it["cy"] - it["ry"]) for it in group) * s - oy
    bot = max((it["cy"] + it["ry"]) for it in group) * s - oy
    _compose(tile, mask, lk, s, top=top, height=bot - top)
    td = ImageDraw.Draw(tile)
    for it in group:
        _words(td, it, s, ox, oy, lk["ink"])
    _place(layer, tile, ox, oy, 1.0)


def draw_caption(layer, it, layout, k):
    Image, ImageDraw, _ = _pil()
    core = _core()
    name, lk = caption_look(it, layout)
    if core.caption_style(it) != "box-inside" and name != "float":
        # bare captions (chosen on purpose) keep words only, with a halo
        lk = dict(CAPTION_LOOKS["float"])
    s = SS * k
    x, y, w0, h0 = [v * s for v in (it["x"], it["y"], it["w"], it["h"])]
    pad = (12 + (lk["shadow"][1] * 2 if lk.get("shadow") else 0)) * s
    ox = int(math.floor(x - pad))
    oy = int(math.floor(y - pad))
    ox -= ox % SS
    oy -= oy % SS
    w = int(w0 + 2 * pad) + 2 * SS
    h = int(h0 + 2 * pad) + 2 * SS
    w, h = int(w), int(h)
    w += (-w) % SS
    h += (-h) % SS
    tile = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if lk.get("fill"):
        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).rounded_rectangle(
            [x - ox, y - oy, x - ox + w0, y - oy + h0],
            radius=int(lk.get("radius", 0) * s), fill=255)
        _compose(tile, mask, lk, s, top=y - oy, height=h0)
    f = core.font("caption", it["size"] * s, it.get("lang", "en"),
                  it.get("kit"), it.get("font_id"))
    lh = core.line_height(f) * 1.12
    td = ImageDraw.Draw(tile)
    top = y - oy + h0 / 2 - lh * len(it["lines"]) / 2
    kw = {}
    if lk.get("halo"):
        kw = dict(stroke_width=max(1, int(it["size"] * s * lk["halo_w"])),
                  stroke_fill=tuple(lk["halo"]))
    for j, line in enumerate(it["lines"]):
        td.text((x - ox + w0 / 2, top + j * lh + lh / 2), line, font=f,
                fill=tuple(lk["ink"]), anchor="mm", **kw)
    _place(layer, tile, ox, oy, 1.0)


def draw_sfx(layer, it, k):
    """A sound: big display letters, white (or "color") fill, thick dark
    outline, leaning; set at 4x, rotated, scaled down."""
    Image, ImageDraw, _ = _pil()
    core = _core()
    size = it.get("size", 64)
    s = SS * k
    f = core.font("sfx", size * s, it.get("lang", "en"), it.get("kit"),
                  it.get("font_id"))
    w0 = int((it.get("tw0") or it.get("tw", size * 3)) * s + 8 * s)
    h0 = int((it.get("th0") or size * 1.3) * s + 8 * s)
    tile = Image.new("RGBA", (w0, h0), (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    fill = tuple(it["color"]) if core._valid_fill(it.get("color")) \
        else (255, 255, 255)
    td.text((w0 / 2, h0 / 2), it["text"], font=f, anchor="mm",
            fill=fill + (255,),
            stroke_width=max(2, int(core.SFX_STROKE * size * s)),
            stroke_fill=core.INK + (255,))
    tile = tile.rotate(core.sfx_angle(it), resample=Image.BICUBIC,
                       expand=True)
    cx = (it["x"] + it["tw"] / 2) * s
    cy = (it["y"] + it["th"] / 2) * s
    ox = int(cx - tile.width / 2)
    oy = int(cy - tile.height / 2)
    ox -= ox % SS
    oy -= oy % SS
    big = Image.new("RGBA", (tile.width + SS, tile.height + SS), (0, 0, 0, 0))
    big.paste(tile, (int(cx - tile.width / 2) - ox,
                     int(cy - tile.height / 2) - oy), tile)
    _place(layer, big, ox, oy, 1.0)


def lettering_layer(layout, size):
    """The lettering alone as an RGBA layer at `size` (the art size).
    The art may be larger than the 800 master (an HD export): every
    shape and letter is then drawn at that resolution, not scaled up."""
    Image, _, _ = _pil()
    core = _core()
    W, H = size
    cw = (layout.get("canvas") or {}).get("w", 800) or 800
    k = W / float(cw)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    groups = core._join_groups(layout["items"])
    grouped = {id(it) for g in groups for it in g}
    for g in groups:
        draw_group(layer, g, layout, k)
    for it in sorted(layout["items"], key=lambda i: i.get("order", 99)):
        kind = it.get("kind", "bubble")
        if kind == "bubble" and "cx" in it:
            if id(it) in grouped:
                continue
            draw_balloon(layer, it, layout, k)
        elif kind == "caption" and "x" in it:
            draw_caption(layer, it, layout, k)
        elif kind == "sfx" and "x" in it:
            draw_sfx(layer, it, k)
    return layer
