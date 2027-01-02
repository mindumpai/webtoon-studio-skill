#!/usr/bin/env python3
"""Pixel gates for text-free art and lettered output (v1.5.0).

The owner's remnant sheets (The Sixth-Floor Window, ep01) show the
failure loop this tool stops: bubbles were baked into the art or
lettered into the gutter, then "fixed" by painting and cloning over
them, which left ghost ovals, cloned shelves, stray ticks, and
erased props. Three checks, all measured, none trusted:

  python3 scripts/art_check.py gutter  art.png layout.json
      everything outside the panel rectangles must be clean gutter
      colour (captions and listed gutter items excepted). Catches
      old bubble tops, thought clouds, tail nubs and stray marks
      left in the white gaps.
  python3 scripts/art_check.py baked   art.png [layout.json]
      inside each panel, flags large near-white blobs that look like
      a blank, baked or erased speech bubble (ellipse-like fill
      ratio; the dark-rim share is reported, not required, because
      an erased bubble leaves a rimless white oval). A text-free art file must have none; list a real white
      object in layout "white_objects" with its reason to allow it.
  python3 scripts/art_check.py diff    textfree.png lettered.png \
      placed.json
      the lettered file may differ from the text-free master ONLY
      inside the lettering shapes (bubbles, tails, captions, SFX).
      Any other changed pixel means the art was repainted, cloned
      or patched after approval: FAIL. Fix the master and re-letter.

Exit 0 = PASS, 1 = FAIL/STOP. Needs Pillow. No paid APIs.
Honest limit: these checks cannot read text inside the art (no OCR
is bundled); "no generated text in art" stays a visual audit step
(references/audit-first-read.md, step A2).
"""
import json
import math
import sys
sys.dont_write_bytecode = True   # keep the skill folder clean
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lettering_core as core  # noqa: E402

GUTTER_TOL = 18          # max channel distance from the gutter colour
GUTTER_MAX_DIRTY = 0.0008  # share of gutter pixels allowed off-colour
DIFF_TOL = 28            # per-pixel channel change that counts
DIFF_MAX = 0.0005        # share of outside-lettering pixels allowed
BLOB_MIN_SHARE = 0.018   # blob area / panel area to be suspicious


def _open(path):
    Image = core.pil()[0]
    if not Path(path).is_file():
        raise SystemExit("STOP: %s does not exist." % path)
    return Image.open(path).convert("RGB")


def _layout(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise SystemExit("STOP: cannot read %s (%s)." % (path, exc))
    layout, fails = core.load_layout(data)
    if fails:
        raise SystemExit("\n".join(str(f) for f in fails))
    return data, layout


def _mask_lettering(data, layout, size):
    """L-mode mask (255 = lettering): the alpha of the engine's own
    lettering layer, grown 6px. v1.4.x-early used ellipses, which missed
    the corners of angular and tinted-box balloons (fresh-agent finding)."""
    Image, ImageDraw, _, _ = core.pil()
    from PIL import ImageFilter
    try:
        import letter as letter_cli
        lay, fails = letter_cli._restore(data)
        alpha = core.lettering_layer(lay, size).split()[-1]
        m = alpha.point(lambda v: 255 if v > 0 else 0)
    except Exception as exc:   # unreadable layout: fall back to boxes
        # v1.5.1 review fix: the fallback really draws the boxes, and
        # says why the engine layer failed instead of hiding it
        print("NOTE: lettering layer could not be drawn (%s: %s); "
              "masking item boxes instead" % (type(exc).__name__, exc))
        m = Image.new("L", size, 0)
        fb = ImageDraw.Draw(m)
        for it in data.get("items") or []:
            if all(isinstance(it.get(k), (int, float))
                   for k in ("x", "y", "w", "h")):
                fb.rectangle([it["x"], it["y"], it["x"] + it["w"],
                              it["y"] + it["h"]], fill=255)
            elif all(isinstance(it.get(k), (int, float))
                     for k in ("cx", "cy", "rx", "ry")):
                fb.ellipse([it["cx"] - it["rx"], it["cy"] - it["ry"],
                            it["cx"] + it["rx"], it["cy"] + it["ry"]],
                           fill=255)
    d = ImageDraw.Draw(m)
    for it in data.get("items") or []:     # tails/dots, belt and braces
        t = it.get("tail") or {}
        if t.get("poly"):
            d.polygon([tuple(p) for p in t["poly"]], fill=255)
        for x, y, r in t.get("dots") or []:
            d.ellipse([x - r - 4, y - r - 4, x + r + 4, y + r + 4], fill=255)
    return m.filter(ImageFilter.MaxFilter(13))


def cmd_gutter(args):
    if len(args) != 2:
        print("usage: art_check.py gutter art.png layout.json")
        return 2
    im = _open(args[0])
    data, layout = _layout(args[1])
    Image, ImageDraw, _, _ = core.pil()
    gutter = tuple(data.get("gutter_color") or (255, 255, 255))
    allow = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(allow)
    for p in layout["panels"].values():
        d.rectangle(inflate_int(p["rect"], 3), fill=255)
    lettering = _mask_lettering(data, layout, im.size)
    allow.paste(255, (0, 0), lettering)
    px = im.load()
    al = allow.load()
    dirty, total, first = 0, 0, None
    for y in range(0, im.height, 2):
        for x in range(0, im.width, 2):
            if al[x, y]:
                continue
            total += 1
            c = px[x, y]
            if max(abs(c[i] - gutter[i]) for i in range(3)) > GUTTER_TOL:
                dirty += 1
                if first is None:
                    first = (x, y)
    share = dirty / max(1, total)
    if share > GUTTER_MAX_DIRTY:
        print("FAIL GUTTER-NOT-CLEAN: %.2f%% of gutter pixels are not "
              "gutter colour (first at %s). Old bubble tops, thought "
              "clouds, tail nubs or stray marks are in the white gap. "
              "Fix: regenerate or repaint the MASTER gutter flat, never "
              "letter over it." % (share * 100, first))
        return 1
    print("PASS: gutters clean (%.3f%% off-colour)" % (share * 100))
    return 0


def inflate_int(r, d):
    return [int(r[0]) - d, int(r[1]) - d, int(r[2]) + d, int(r[3]) + d]


def cmd_baked(args):
    if len(args) not in (1, 2):
        print("usage: art_check.py baked art.png [layout.json]")
        return 2
    im = _open(args[0])
    if len(args) == 1:
        # one generated panel (the sample-first check): the whole image
        # is the panel
        data = {}
        layout = {"panels": {"panel": {"id": "panel", "rect":
                                       (0, 0, im.width, im.height)}}}
    else:
        data, layout = _layout(args[1])
    allowed = data.get("white_objects") or []
    fails = []
    for p in layout["panels"].values():
        r = [int(v) for v in p["rect"]]
        crop = im.crop(r)
        blobs = _white_blobs(crop)
        area = max(1, crop.width * crop.height)
        for (bx0, by0, bx1, by1, n, rim) in blobs:
            share = n / area
            box_area = max(1, (bx1 - bx0) * (by1 - by0))
            fill = n / box_area
            ellipse_like = 0.66 <= fill <= 0.86
            if share >= BLOB_MIN_SHARE and ellipse_like:
                gx, gy = bx0 + r[0], by0 + r[1]
                ok = any(a.get("panel") == p["id"] and a.get("reason")
                         and core.rects_hit(core.rect(a.get("box", [0, 0, 0, 0])),
                                            (gx, gy, bx1 + r[0], by1 + r[1]))
                         for a in allowed)
                if not ok:
                    fails.append("FAIL BAKED-BUBBLE [%s]: white oval blob "
                                 "%dx%d at (%d,%d), %.1f%% of the panel, "
                                 "dark rim %.0f%% - looks like a bubble drawn "
                                 "into the art or an erased one. Fix: "
                                 "regenerate the panel with the text-free "
                                 "prompt block (references/image-prompting"
                                 ".md); if it is a real white object, list "
                                 "it in white_objects with a reason."
                                 % (p["id"], bx1 - bx0, by1 - by0, gx, gy,
                                    share * 100, rim * 100))
    for f in fails:
        print(f)
    if fails:
        print("RESULT: FAIL (%d suspected baked bubbles)" % len(fails))
        return 1
    print("PASS: no bubble-shaped white blobs inside panels")
    return 0


def _white_blobs(crop):
    """Connected near-white regions on a 1/4 grid: (x0,y0,x1,y1,
    count_fullres, rim_dark_share)."""
    step = 4
    w, h = crop.width // step, crop.height // step
    small = crop.resize((max(1, w), max(1, h)))
    px = small.load()
    white = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            c = px[x, y]
            if min(c) >= 236 and max(c) - min(c) <= 14:
                white[y][x] = True
    seen = [[False] * w for _ in range(h)]
    out = []
    for y in range(h):
        for x in range(w):
            if not white[y][x] or seen[y][x]:
                continue
            stack, cells = [(x, y)], []
            seen[y][x] = True
            touches_edge = False
            while stack:
                cx, cy = stack.pop()
                cells.append((cx, cy))
                if cx in (0, w - 1) or cy in (0, h - 1):
                    touches_edge = True
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1),
                               (cx, cy - 1)):
                    if 0 <= nx < w and 0 <= ny < h and white[ny][nx] \
                            and not seen[ny][nx]:
                        seen[ny][nx] = True
                        stack.append((nx, ny))
            if touches_edge or len(cells) < 20:
                continue
            xs = [c[0] for c in cells]
            ys = [c[1] for c in cells]
            x0, x1, y0, y1 = min(xs), max(xs) + 1, min(ys), max(ys) + 1
            border, dark = 0, 0
            cellset = set(cells)
            for cx, cy in cells:
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1),
                               (cx, cy - 1)):
                    if (nx, ny) not in cellset and 0 <= nx < w \
                            and 0 <= ny < h:
                        border += 1
                        c = px[nx, ny]
                        if sum(c) / 3 < 110:
                            dark += 1
            out.append((x0 * step, y0 * step, x1 * step, y1 * step,
                        len(cells) * step * step, dark / max(1, border)))
    return out


def cmd_diff(args):
    if len(args) != 3:
        print("usage: art_check.py diff textfree.png lettered.png "
              "placed.json")
        return 2
    a, b = _open(args[0]), _open(args[1])
    if a.size != b.size:
        print("FAIL SIZE-CHANGED: master %s vs lettered %s. Fix: letter "
              "the master at its own size." % (a.size, b.size))
        return 1
    data, layout = _layout(args[2])
    mask = _mask_lettering(data, layout, a.size)
    pa, pb, pm = a.load(), b.load(), mask.load()
    changed, total, first = 0, 0, None
    for y in range(0, a.height, 2):
        for x in range(0, a.width, 2):
            if pm[x, y]:
                continue
            total += 1
            ca, cb = pa[x, y], pb[x, y]
            if max(abs(ca[i] - cb[i]) for i in range(3)) > DIFF_TOL:
                changed += 1
                if first is None:
                    first = (x, y)
    share = changed / max(1, total)
    if share > DIFF_MAX:
        print("FAIL ART-CHANGED-OUTSIDE-LETTERING: %.2f%% of pixels outside "
              "the lettering shapes differ from the text-free master "
              "(first at %s). Painting, cloning or patching after "
              "approval leaves ghosts. Fix: correct the master (or "
              "regenerate the panel), then re-letter with letter.py "
              "render." % (share * 100, first))
        return 1
    print("PASS: lettered file equals the text-free master outside the "
          "lettering (%.3f%% drift)" % (share * 100))
    return 0


COMMANDS = {"gutter": cmd_gutter, "baked": cmd_baked, "diff": cmd_diff}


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
