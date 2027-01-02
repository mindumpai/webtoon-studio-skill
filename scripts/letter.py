#!/usr/bin/env python3
"""Letter a webtoon segment the safe way: place, check, render, prove.

  python3 scripts/letter.py place  layout.json --out placed.json
      auto-fits every bubble from real font metrics and places it
      inside its panel next to its speaker, then runs every check.
  python3 scripts/letter.py chain  layout.json --out layout.json
      splits a line too long for one balloon (or a narration over 18
      words) word for word into a chain: joined balloons, or caption
      boxes stacked in one panel. The script keeps the whole line.
  python3 scripts/letter.py check  placed.json
      measures a placed layout (yours or the tool's) and FAILs by
      name: gutter/straddle/clipped bubbles, faces covered, tails
      that stab or point at the wrong person, tiny text, overflow,
      overlap, reading order, unanchored or wrong-beat narration.
  python3 scripts/letter.py render placed.json --art textfree.png \
      --out lettered.png
      refuses to draw a layout that fails; art must be text-free.
  python3 scripts/letter.py blocking layout.json --out blocking.png
      draws a flat blocking guide (panels, face boxes, keep-clear
      zones, reserved bubble zones) to attach to the image model as
      the layout guide, or to use as stand-in art for a dry run.
  python3 scripts/letter.py proofs seg1.png [seg2.png ...] \
      --out-dir proofs/
  python3 scripts/letter.py verify proofs/        (after you OPENED
      every proof image and wrote proofs/proof-review.json)
      stitches the WHOLE episode and writes phone (390), tablet
      (768) and desktop (1280) proof images.
  python3 scripts/letter.py first-read placed.json
      prints, per panel, what a reader meets in order and who the
      tail names as speaker: the auditor's first-read sheet.

Exit 0 = PASS, 1 = FAIL/STOP. Plain words, never a traceback.
Needs Pillow. No paid APIs.
"""
import json
import sys
sys.dont_write_bytecode = True   # never leave __pycache__ in the skill folder
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lettering_core as core  # noqa: E402


def _load(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8")), None
    except FileNotFoundError:
        return None, "STOP: %s does not exist." % path
    except (ValueError, UnicodeDecodeError) as exc:
        return None, "STOP: %s is not readable JSON (%s)." % (path, exc)


def _report(fails, label):
    for f in fails:
        print(str(f))
    if fails:
        print("RESULT: FAIL (%d lettering failures in %s)" % (len(fails),
                                                            label))
        return 1
    print("RESULT: PASS (%s: every bubble inside its panel, next to its "
          "speaker, off faces, legible at 390px, in reading order)"
          % label)
    return 0


def _serialisable(layout_data, layout):
    out = dict(layout_data)
    items = []
    for it in layout["items"]:
        clean = {k: v for k, v in it.items() if k not in ("rect",)}
        if clean.get("tail"):
            t = dict(clean["tail"])
            for k in ("poly", "dots"):
                if k in t:
                    t[k] = [list(map(lambda v: round(v, 1), p)) for p in t[k]]
            for k in ("tip", "base", "target"):
                if k in t:
                    t[k] = [round(v, 1) for v in t[k]]
            clean["tail"] = t
        for k in ("cx", "cy", "rx", "ry", "x", "y", "w", "h", "tw", "th"):
            if isinstance(clean.get(k), float):
                clean[k] = round(clean[k], 1)
        items.append(clean)
    out["items"] = items
    out["placed_by"] = "scripts/letter.py place"
    return out


def cmd_place(args):
    if len(args) != 3 or args[1] != "--out":
        print("usage: letter.py place layout.json --out placed.json")
        return 2
    data, err = _load(args[0])
    if err:
        print(err)
        return 1
    layout, fails = core.load_layout(data)
    if fails:
        return _report(fails, args[0])
    fails = core.place(layout)
    fails += core.check(layout)
    Path(args[2]).write_text(json.dumps(_serialisable(data, layout),
                                        indent=1, ensure_ascii=False) + "\n",
                             encoding="utf-8")
    print("wrote %s" % args[2])
    return _report(fails, args[2])


def _restore(data):
    layout, fails = core.load_layout(data)
    for it in layout["items"]:
        if it.get("tail"):
            t = it["tail"]
            for k in ("tip", "base", "target"):
                if k in t:
                    t[k] = tuple(t[k])
            if "poly" in t:
                t["poly"] = [tuple(p) for p in t["poly"]]
            if "dots" in t:
                t["dots"] = [tuple(p) for p in t["dots"]]
        if it.get("kind", "bubble") in ("caption", "sfx") and "lines" not in it:
            core.measure(layout, it)
        if it.get("kind", "bubble") == "sfx" and "tw" not in it:
            core.measure(layout, it)
    return layout, fails


def cmd_check(args):
    if len(args) != 1:
        print("usage: letter.py check placed.json")
        return 2
    data, err = _load(args[0])
    if err:
        print(err)
        return 1
    layout, fails = _restore(data)
    if not fails:
        fails = core.check(layout)
    return _report(fails, args[0])


def cmd_render(args):
    try:
        src = args[0]
        art = args[args.index("--art") + 1]
        out = args[args.index("--out") + 1]
    except (IndexError, ValueError):
        print("usage: letter.py render placed.json --art textfree.png "
              "--out lettered.png [--proof] [--master-out master.png]")
        return 2
    data, err = _load(src)
    if err:
        print(err)
        return 1
    layout, fails = _restore(data)
    if not fails:
        fails = core.check(layout)
    if fails:
        _report(fails, src)
        print("STOP: nothing rendered; a failing layout is never drawn.")
        return 1
    Image = core.pil()[0]
    if not Path(art).is_file():
        print("STOP: art %s does not exist." % art)
        return 1
    image = Image.open(art)
    cw = layout["canvas"].get("w", 800)
    ch = layout["canvas"].get("h")
    # v1.6.0: art may be the layout size, or exactly 2x or 3x it (an HD
    # master from a high-resolution image model); lettering is then drawn
    # at that resolution, never scaled up
    m = image.width / float(cw)
    if m not in (1.0, 2.0, 3.0) or (ch and abs(image.height - ch * m) > 0.5):
        print("STOP: art is %dx%d but the layout canvas is %sx%s; give art "
              "at the layout size or exactly 2x or 3x it." % (
                  image.width, image.height, cw, ch))
        return 1
    lettered = core.draw(image, layout, proof="--proof" in args)
    lettered.save(out)
    print("PASS: lettered %s -> %s (%dx%d)" % (art, out, lettered.width,
                                               lettered.height))
    if m != 1.0 and "--master-out" in args:
        mo = args[args.index("--master-out") + 1]
        lettered.resize((int(cw), int(round(lettered.height / m))),
                        Image.LANCZOS).save(mo)
        print("PASS: %dpx master -> %s" % (cw, mo))
    return 0


PALETTE = [(244, 214, 170), (186, 208, 228), (214, 232, 204),
           (236, 206, 214), (222, 214, 240), (250, 232, 190)]


def blocking_image(layout):
    """Flat blocking art for a loaded layout (panels, figures with
    the planned face boxes, keep-clear props). Stand-in art only."""
    Image, ImageDraw, _, _ = core.pil()
    from PIL import ImageChops
    cw = layout["canvas"].get("w", 800)
    ch = layout["canvas"].get("h", 1280)
    im = Image.new("RGB", (cw, ch), (255, 255, 255))
    d = ImageDraw.Draw(im)
    # one place = one look: panels with no bg of their own share the
    # place colour (the first one given, else PALETTE[0]) and get a floor,
    # so the scene does not seem to jump between rooms (B2/B3 audits:
    # "every panel is a different flat colour with no setting")
    place_bg = next((tuple(q["bg"]) for q in layout["panels"].values()
                     if q.get("bg")), PALETTE[0])
    for k, p in enumerate(layout["panels"].values()):
        if p.get("narration_only"):
            continue
        bg = tuple(p.get("bg") or place_bg)
        d.rectangle(p["rect"], fill=bg, outline=core.INK, width=3)
        if "ground" not in p and not p.get("bg"):
            p = dict(p, ground=0.8)
        if p.get("ground"):
            g = p["rect"]
            gy = g[1] + (g[3] - g[1]) * p["ground"]
            d.rectangle([g[0] + 2, gy, g[2] - 2, g[3] - 2],
                        fill=tuple(p.get("ground_color") or (150, 130, 110)))
    for kc in layout["keep"]:
        _prop(d, dict(kc, color=_prop_colour(layout, kc)))
    for fc in layout["faces"]:
        panel = layout["panels"][fc["panel"]]
        # draw on a transparent layer: the figure's own alpha is its mask,
        # so no white halo shows around hair, buns or devices
        layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        fh = fc["rect"][3] - fc["rect"][1]
        floor = fc.get("floor_y") or min(panel["rect"][3] + 10,
                                         fc["rect"][3] + fh * 2.6)
        fc = dict(fc, _floor=floor)
        if fc.get("motion"):
            # speed lines behind a running figure (E5: "a tiny figure
            # standing still" did not read as running)
            side = -1 if fc["motion"] == "left" else 1
            fr = fc["rect"]
            pr = panel["rect"]
            for k in range(3):
                yy = fr[1] + (fr[3] - fr[1]) * (0.3 + 0.5 * k) + fh * 0.4 * k
                x0 = fr[0] - fh * 0.2 if side > 0 else fr[2] + fh * 0.2
                x1 = x0 - side * fh * 1.2
                # keep the lines inside the panel (E7: they crossed the border)
                x0, x1 = [min(max(v, pr[0] + 6), pr[2] - 6) for v in (x0, x1)]
                if pr[1] < yy < pr[3] and abs(x1 - x0) > 4:
                    d.line([x0, yy, x1, yy], fill=core.INK, width=3)
        if fc.get("kind") in ("device", "object"):
            fc = dict(fc, _colour=_prop_colour(layout, dict(fc, what=fc.get("who"))))
        _figure(ld, fc)
        clip = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(clip).rectangle(
            [panel["rect"][0] + 2, panel["rect"][1] + 2,
             panel["rect"][2] - 2, panel["rect"][3] - 2], fill=255)
        mask = ImageChops.multiply(layer.getchannel("A"), clip)
        im.paste(layer.convert("RGB"), (0, 0), mask)
    # type E: a tilted panel leans its frame; the corners outside the
    # leaning frame go back to gutter white (the letters already keep
    # inside the square that survives, lettering_core tilt_pad)
    for p in layout["panels"].values():
        t = p.get("tilt_deg") or 0
        if not t or abs(t) > core.MAX_TILT:
            continue
        r = p["rect"]
        ir = [int(v) for v in r]
        cx, cy = (r[0] + r[2]) / 2.0, (r[1] + r[3]) / 2.0
        k = core.tilt_scale(r[2] - r[0], r[3] - r[1], t)
        hw, hh = (r[2] - r[0]) / 2.0 * k, (r[3] - r[1]) / 2.0 * k
        import math as _m
        a = _m.radians(t)
        quad = []
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            x, y = sx * hw, sy * hh
            quad.append((cx + x * _m.cos(a) - y * _m.sin(a),
                         cy + x * _m.sin(a) + y * _m.cos(a)))
        keep = Image.new("L", im.size, 0)
        ImageDraw.Draw(keep).polygon(quad, fill=255)
        box = Image.new("L", im.size, 0)
        ImageDraw.Draw(box).rectangle([r[0] - 3, r[1] - 3, r[2] + 3, r[3] + 3],
                                      fill=255)
        outside = ImageChops.subtract(box, keep)
        im.paste((255, 255, 255), (0, 0), outside)
        ImageDraw.Draw(im).polygon(quad, outline=core.INK, width=3)
    return im


CAST_BODIES = [(70, 110, 200), (180, 70, 60), (40, 130, 110), (150, 90, 170),
               (200, 150, 50), (90, 90, 100)]
CAST_SKINS = [(255, 214, 170), (214, 160, 120), (170, 115, 80), (240, 190, 150)]
CAST_HAIR = [(40, 32, 30), (120, 70, 30), (190, 150, 70), (20, 20, 25),
             (150, 60, 40)]

# Pack vocabulary (templates/character-sheet.md: neutral, joy, anger,
# grief, shock, fear) mapped onto the stand-in face drawings.
EXPRESSION_ALIASES = {"neutral": "calm", "joy": "smile", "anger": "angry",
                      "grief": "sad", "fear": "worried", "surprise": "shock"}

PROP_SHAPES = ("bell", "hand", "bottle", "lamp", "boat", "ferry", "radio",
               "rope", "post", "box", "screen", "door", "window")


def prop_shape(kc):
    """The silhouette a stand-in prop is drawn with: kc['shape'], else the
    first PROP_SHAPES word found in kc['what'], else 'box'. A first-read
    audit could not tell plain rectangles apart (audits A, E), so a prop
    the story hangs on must read as that object even in blocking."""
    shape = str(kc.get("shape") or "").lower()
    if shape in PROP_SHAPES:
        return shape
    # the head noun is the last word: "bell post" is a post, "bell rope"
    # a rope, "medicine bottles" bottles
    for word in reversed(str(kc.get("what") or "").lower().split()):
        for shape in PROP_SHAPES:
            if word.rstrip("s") == shape or word == shape:
                return shape
    return "box"


def _prop_colour(layout, kc):
    """One object, one colour: every prop or device that draws as the
    same shape (the radio on the shelf and the radio that talks) takes
    the first colour given for that shape (B3 audit: "the radio changes
    look, a reader may think there are two radios")."""
    shape = prop_shape(kc)
    if shape == "box":
        return kc.get("color") or (200, 150, 60)
    for other in list(layout["faces"]) + list(layout["keep"]):
        name = other.get("what") or other.get("who")
        if prop_shape({"what": name, "shape": other.get("shape")}) == shape:
            col = other.get("color") or other.get("body_color")
            if col:
                return col
    if shape == "hand":
        return kc.get("color") or (240, 200, 160)
    return kc.get("color") or (120, 110, 100)


def _prop(d, kc):
    x0, y0, x1, y1 = kc["rect"]
    w, h = x1 - x0, y1 - y0
    col = tuple(kc.get("color") or (200, 150, 60))
    ink = core.INK
    shape = prop_shape(kc)
    if shape == "bell":
        d.chord([x0 + w * 0.15, y0, x1 - w * 0.15, y0 + h * 1.1], 180, 360,
                fill=col, outline=ink, width=3)
        d.polygon([(x0 + w * 0.15, y0 + h * 0.55), (x1 - w * 0.15,
                   y0 + h * 0.55), (x1, y1 - h * 0.15), (x0, y1 - h * 0.15)],
                  fill=col, outline=ink)
        d.rectangle([x0, y1 - h * 0.2, x1, y1 - h * 0.05], fill=col,
                    outline=ink, width=3)
        d.ellipse([x0 + w * 0.42, y1 - h * 0.1, x0 + w * 0.58, y1],
                  fill=ink)
    elif shape == "hand":
        if kc.get("sleeve"):
            # the owner's sleeve makes whose hand it is readable (E4)
            d.rectangle([x0 + w * 0.1, y1 - h * 0.05, x1 - w * 0.25,
                         y1 + h * 0.7], fill=tuple(kc["sleeve"]),
                        outline=ink, width=3)
        d.rounded_rectangle([x0, y0 + h * 0.3, x1 - w * 0.2, y1],
                            radius=int(h * 0.2), fill=col, outline=ink,
                            width=3)
        for k in range(4):
            fx = x0 + w * (0.05 + 0.18 * k)
            d.rounded_rectangle([fx, y0, fx + w * 0.15, y0 + h * 0.5],
                                radius=int(w * 0.07), fill=col, outline=ink,
                                width=2)
        d.rounded_rectangle([x1 - w * 0.3, y0 + h * 0.45, x1, y0 + h * 0.7],
                            radius=int(h * 0.1), fill=col, outline=ink,
                            width=2)
    elif shape == "bottle":
        n = 2 if w > h * 0.8 else 1
        bw = w / n
        for k in range(n):
            bx = x0 + k * bw
            d.rectangle([bx + bw * 0.35, y0, bx + bw * 0.65, y0 + h * 0.3],
                        fill=col, outline=ink, width=2)
            d.rounded_rectangle([bx + bw * 0.1, y0 + h * 0.28,
                                 bx + bw * 0.9, y1], radius=int(bw * 0.2),
                                fill=col, outline=ink, width=3)
            d.line([bx + bw * 0.3, y0 + h * 0.6, bx + bw * 0.7,
                    y0 + h * 0.6], fill=(255, 255, 255), width=4)
    elif shape == "lamp":
        d.rectangle([x0 + w * 0.2, y0 + h * 0.2, x1 - w * 0.2, y1],
                    fill=col, outline=ink, width=2)
        d.polygon([(x0, y0 + h * 0.25), (x1, y0 + h * 0.25),
                   (x0 + w / 2, y0)], fill=ink)
        d.ellipse([x0 - w * 0.4, y0 - h * 0.2, x1 + w * 0.4, y1 + h * 0.2],
                  outline=col, width=2)
    elif shape in ("boat", "ferry"):
        d.polygon([(x0, y0 + h * 0.35), (x1, y0 + h * 0.35),
                   (x1 - w * 0.12, y1), (x0 + w * 0.12, y1)], fill=col,
                  outline=ink)
        d.line([x0, y0 + h * 0.35, x1, y0 + h * 0.35], fill=ink, width=4)
        d.line([x0 + w * 0.5, y0 - h * 0.9, x0 + w * 0.5, y0 + h * 0.35],
               fill=ink, width=5)
    elif shape == "radio":
        d.rounded_rectangle([x0, y0 + h * 0.2, x1, y1], radius=int(h * 0.1),
                            fill=col, outline=ink, width=3)
        d.ellipse([x0 + w * 0.1, y0 + h * 0.35, x0 + w * 0.5, y1 - h * 0.1],
                  outline=ink, width=3)
        d.line([x1 - w * 0.2, y0 + h * 0.2, x1 - w * 0.05, y0], fill=ink,
               width=3)
    elif shape == "screen":
        d.rectangle(kc["rect"], fill=(30, 40, 50), outline=ink, width=4)
        d.rectangle([x0 + w * 0.08, y0 + h * 0.1, x1 - w * 0.08,
                     y1 - h * 0.1], fill=col)
    elif shape == "door":
        d.rectangle(kc["rect"], fill=col, outline=ink, width=3)
        d.ellipse([x1 - w * 0.2, y0 + h * 0.5, x1 - w * 0.1, y0 + h * 0.56],
                  fill=ink)
    elif shape == "window":
        d.rectangle(kc["rect"], fill=col, outline=ink, width=4)
        d.line([x0 + w / 2, y0, x0 + w / 2, y1], fill=ink, width=3)
        d.line([x0, y0 + h / 2, x1, y0 + h / 2], fill=ink, width=3)
    else:
        d.rectangle(kc["rect"], fill=col, outline=ink, width=3)


def cmd_blocking(args):
    if len(args) != 3 or args[1] != "--out":
        print("usage: letter.py blocking layout.json --out blocking.png")
        return 2
    data, err = _load(args[0])
    if err:
        print(err)
        return 1
    layout, fails = core.load_layout(data)
    if fails:
        return _report(fails, args[0])
    blocking_image(layout).save(args[2])
    print("PASS: blocking guide written to %s (stand-in art: proves "
          "layout and lettering, never art quality)" % args[2])
    return 0


def _figure(d, fc):
    x0, y0, x1, y1 = fc["rect"]
    w, h = x1 - x0, y1 - y0
    if fc.get("_mask") and fc.get("kind") not in ("device", "object"):
        d.polygon([(x0 - w * 0.25, fc["_floor"]), (x0 + w * 0.1, y1 + 2),
                   (x1 - w * 0.1, y1 + 2), (x1 + w * 0.25, fc["_floor"])],
                  fill=255, outline=255, width=3)
        # wide enough for long hair and a bun on top
        d.ellipse([x0 - w * 0.06, y0 - h * 0.24, x1 + w * 0.06, y1 + h * 0.22],
                  fill=255)
        return
    if fc.get("kind") in ("device", "object") and not fc.get("_mask") \
            and prop_shape({"what": fc.get("who")}) != "box":
        # a named device (radio, screen...) is drawn with the same
        # silhouette as the keep_clear prop of that name, so the radio
        # that talks and the radio on the shelf look alike (B2 audit)
        _prop(d, dict(fc, what=fc.get("who"),
                      color=fc.get("_colour") or fc.get("body_color")
                      or (120, 110, 100)))
        return
    if fc.get("kind") in ("device", "object"):
        # checked before the person mask: the mask used to cut a body
        # shape under every device, leaving a white trapezoid below a
        # console (iteration-2 fresh agent)
        # a speaking radio, console or phone: drawn as an object with a
        # speaker grille, never as a face (fresh-agent finding v1.5.0)
        if fc.get("_mask"):
            d.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], fill=255)
            return
        col = tuple(fc.get("body_color") or (120, 110, 100))
        d.rounded_rectangle([x0, y0, x1, y1], radius=int(min(w, h) * 0.12),
                            fill=col, outline=core.INK, width=3)
        gx0, gx1 = x0 + w * 0.12, x0 + w * 0.5
        for k in range(5):
            gy = y0 + h * (0.25 + k * 0.12)
            d.line([(gx0, gy), (gx1, gy)], fill=core.INK, width=3)
        d.ellipse([x1 - w * 0.38, y0 + h * 0.28, x1 - w * 0.12,
                   y0 + h * 0.28 + w * 0.26], fill=(230, 200, 120),
                  outline=core.INK, width=3)
        return
    # characters the layout gives no colours still look different from
    # each other: a stable pick per name (B2 audit: "every figure has the
    # same haircut and blue body"); age: old greys the hair
    k = sum(ord(ch) * (i + 1) for i, ch in enumerate(str(fc.get("who"))))
    body = tuple(fc.get("body_color") or CAST_BODIES[k % len(CAST_BODIES)])
    skin = tuple(fc.get("skin") or CAST_SKINS[(k // 7) % len(CAST_SKINS)])
    hair = tuple(fc.get("hair") or ((205, 205, 210) if fc.get("age") == "old"
                                    else CAST_HAIR[(k // 3) % len(CAST_HAIR)]))
    panel_bottom = fc.get("_floor", y1 + h * 3)
    d.polygon([(x0 - w * 0.25, panel_bottom), (x0 + w * 0.1, y1 + 2),
               (x1 - w * 0.1, y1 + 2), (x1 + w * 0.25, panel_bottom)],
              fill=body, outline=core.INK, width=3)
    style = fc.get("hair_style") or ("bun" if fc.get("age") == "old"
                                     else ("short", "long", "bun",
                                           "short")[(k // 5) % 4])
    if style == "long":
        d.rectangle([x0 - w * 0.04, y0 + h * 0.3, x0 + w * 0.12, y1 + h * 0.2],
                    fill=hair)
        d.rectangle([x1 - w * 0.12, y0 + h * 0.3, x1 + w * 0.04, y1 + h * 0.2],
                    fill=hair)
    if style == "bun":
        d.ellipse([x0 + w * 0.35, y0 - h * 0.22, x1 - w * 0.35, y0 + h * 0.08],
                  fill=hair, outline=core.INK, width=2)
    d.ellipse([x0, y0, x1, y1], fill=skin, outline=core.INK, width=3)
    d.chord([x0, y0, x1, y0 + h * 0.8], 180, 360, fill=hair)
    if fc.get("age") == "old":
        d.arc([x0 + w * 0.25, y0 + h * 0.62, x1 - w * 0.25, y0 + h * 0.75],
              200, 340, fill=core.INK, width=2)
    ex = w * 0.22
    ey = y0 + h * 0.52
    look = fc.get("look", 0)
    for sx in (x0 + w * 0.32, x1 - w * 0.32):
        d.ellipse([sx - ex * 0.28 + look, ey - ex * 0.28,
                   sx + ex * 0.28 + look, ey + ex * 0.28], fill=core.INK)
    mx, my = fc["mouth"]
    expr = EXPRESSION_ALIASES.get(fc.get("expression", "neutral"),
                                  fc.get("expression", "neutral"))
    if expr in ("shock", "shout"):
        d.ellipse([mx - w * 0.1, my - h * 0.06, mx + w * 0.1, my + h * 0.1],
                  fill=core.INK)
    elif expr == "sad":
        d.arc([mx - w * 0.15, my, mx + w * 0.15, my + h * 0.16], 200, 340,
              fill=core.INK, width=3)
    elif expr in ("smile", "happy", "laugh"):
        d.arc([mx - w * 0.15, my - h * 0.1, mx + w * 0.15, my + h * 0.06],
              20, 160, fill=core.INK, width=3)
    elif expr in ("angry", "stern"):
        # brows pulled down toward the nose
        d.line([mx - w * 0.13, my + h * 0.03, mx + w * 0.13, my - h * 0.01],
               fill=core.INK, width=4)
        for sx, sgn in ((x0 + w * 0.32, 1), (x1 - w * 0.32, -1)):
            d.line([sx - ex * 0.5, ey - ex * (0.9 if sgn > 0 else 0.5),
                    sx + ex * 0.5, ey - ex * (0.5 if sgn > 0 else 0.9)],
                   fill=core.INK, width=4)
    elif expr in ("worried", "afraid"):
        # brows raised at the middle, small tight mouth
        d.ellipse([mx - w * 0.06, my - h * 0.03, mx + w * 0.06, my + h * 0.05],
                  outline=core.INK, width=3)
        for sx, sgn in ((x0 + w * 0.32, 1), (x1 - w * 0.32, -1)):
            d.line([sx - ex * 0.5, ey - ex * (0.5 if sgn > 0 else 1.0),
                    sx + ex * 0.5, ey - ex * (1.0 if sgn > 0 else 0.5)],
                   fill=core.INK, width=4)
    else:
        # calm / neutral: a flat mouth, never a default smile (audit E)
        d.line([mx - w * 0.12, my, mx + w * 0.12, my], fill=core.INK,
               width=3)
    if fc.get("label"):
        d.text((x0, y1 + 6), fc["label"], fill=(255, 255, 255))


def cmd_proofs(args):
    if "--out-dir" not in args:
        print("usage: letter.py proofs seg1.png [seg2.png ...] --out-dir "
              "proofs/")
        return 2
    i = args.index("--out-dir")
    out_dir = Path(args[i + 1])
    segs = args[:i] + args[i + 2:]
    if not segs:
        print("STOP: give every segment of the episode, in order.")
        return 1
    Image = core.pil()[0]
    ims = []
    for s in segs:
        if not Path(s).is_file():
            print("STOP: segment %s does not exist." % s)
            return 1
        ims.append(Image.open(s).convert("RGB"))
    width = ims[0].width
    total = sum(int(im.height * width / im.width) for im in ims)
    strip = Image.new("RGB", (width, total), (255, 255, 255))
    y = 0
    for im in ims:
        im = im.resize((width, int(im.height * width / im.width)))
        strip.paste(im, (0, y))
        y += im.height
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, w, column in (("phone", 390, 390), ("tablet", 768, 768),
                            ("desktop", 1280, 800)):
        col = strip.resize((column, int(strip.height * column / width)),
                           Image.LANCZOS)
        page = Image.new("RGB", (w, col.height), (236, 236, 236))
        page.paste(col, ((w - column) // 2, 0))
        page.save(out_dir / ("%s.png" % name))
    import os
    rel = []
    for sg in segs:   # never write a builder's home path into the record
        try:
            rel.append(os.path.relpath(Path(sg).resolve(),
                                       out_dir.resolve().parent))
        except ValueError:
            rel.append(Path(sg).name)
    meta = {"segments": rel, "segment_count": len(segs),
            "master_width": width, "strip_height_at_master": total,
            "phone_height": int(total * 390 / width),
            "images_sha256": {v: core.file_sha256(out_dir / ("%s.png" % v))
                              for v in core.PROOF_VIEWS}}
    (out_dir / "proofs.json").write_text(json.dumps(meta, indent=1) + "\n")
    (out_dir / "proof-review.TEMPLATE.json").write_text(
        json.dumps(core.review_template(out_dir), indent=1) + "\n")
    print("PASS: phone/tablet/desktop proofs of all %d segments in %s"
          % (len(segs), out_dir))
    print("NEXT (required before you deliver or call it done): OPEN "
          "phone.png, tablet.png and desktop.png and look. Copy "
          "proof-review.TEMPLATE.json to proof-review.json, write what you "
          "saw for every check, then run: letter.py verify %s" % out_dir)
    return 0


def cmd_review_template(args):
    if not args:
        print("usage: letter.py review-template proofs/")
        return 2
    d = Path(args[0])
    out = d / "proof-review.TEMPLATE.json"
    out.write_text(json.dumps(core.review_template(d), indent=1) + "\n")
    print("wrote %s: open every proof image, then fill it in as "
          "proof-review.json" % out)
    return 0


def cmd_verify(args):
    """Verify-before-deliver gate: the proofs were opened and checked
    after the last render (GitHub issue #14)."""
    if not args:
        print("usage: letter.py verify proofs/ [--review proof-review.json]")
        return 2
    review = args[args.index("--review") + 1] if "--review" in args else None
    probs = core.proof_review_problems(args[0], review)
    for p in probs:
        code, _, msg = p.partition(": ")
        print("FAIL %s: %s" % (code, msg))
    if probs:
        print("RESULT: FAIL (the proofs are not verified; nothing may be "
              "delivered or claimed as proof)")
        return 1
    print("RESULT: PASS (every proof image was opened after the last render "
          "and every check is written down)")
    return 0


def cmd_first_read(args):
    if len(args) != 1:
        print("usage: letter.py first-read placed.json")
        return 2
    data, err = _load(args[0])
    if err:
        print(err)
        return 1
    layout, fails = _restore(data)
    for pid, panel in layout["panels"].items():
        print("%s  beat: %s" % (pid, panel.get("beat_text")
                                or panel.get("beat", "(none)")))
        items = sorted([i for i in layout["items"]
                        if i.get("panel") == pid],
                       key=lambda i: i.get("order", 99))
        if not items:
            print("   (silent panel)")
        for it in items:
            kind = it.get("kind", "bubble")
            who = it.get("speaker", "-") if kind == "bubble" else kind
            print("   %s. %-8s %-10s %s" % (it.get("order", "?"), kind,
                                           who, it.get("text")))
    print("This is the ANSWER KEY (what the plan intends). Do not show it "
          "to the auditor. The auditor scrolls the 390px proof once, "
          "writes who spoke, where, what changed for every panel, and only "
          "then is compared with this key. Any miss = FAIL "
          "(references/audit-first-read.md).")
    return 0


def cmd_chain(args):
    """Split over-long lines into chains, word for word (v1.6.0)."""
    try:
        src = args[0]
        out = args[args.index("--out") + 1]
    except (IndexError, ValueError):
        print("usage: letter.py chain layout.json --out layout.json")
        return 2
    data, err = _load(src)
    if err:
        print(err)
        return 1
    new, changed = core.chain_layout(data)
    Path(out).write_text(json.dumps(new, indent=1, ensure_ascii=False) + "\n",
                         encoding="utf-8")
    if not changed:
        print("PASS: no line needed a chain; %s written unchanged" % out)
        return 0
    for where, old, pieces in changed:
        print("CHAIN %s: %d pieces" % (where, len(pieces)))
        for pc in pieces:
            print("   | %s" % pc)
    print("PASS: %d line(s) chained into %s. The script keeps each line "
          "WHOLE; the pieces rejoin to it exactly. Next: letter.py place."
          % (len(changed), out))
    return 0


COMMANDS = {"place": cmd_place, "chain": cmd_chain, "check": cmd_check, "render": cmd_render,
            "blocking": cmd_blocking, "proofs": cmd_proofs,
            "review-template": cmd_review_template, "verify": cmd_verify,
            "first-read": cmd_first_read}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] not in COMMANDS:
        print(__doc__.strip())
        return 2
    try:
        return COMMANDS[argv[0]](argv[1:])
    except SystemExit as exc:
        print(exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())
