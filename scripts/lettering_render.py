#!/usr/bin/env python3
"""Render lettering as a post layer over text-free art.

Usage:
  python3 scripts/lettering_render.py lettering-plan.json \
      --out overlay.svg [--proof]
  python3 scripts/lettering_render.py lettering-plan.json \
      --panel panel.png --out lettered.png [--proof]

Plan shape:
  {"canvas": {"w": 800, "h": 1200},
   "panel": {"x": 0, "y": 0, "w": 800, "h": 1200},
   "register_locks": ["shout"],
   "font": {"family": "Patrick Hand", "size": 36},
   "items": [{"kind": "bubble|caption|sfx",
              "shape": "oval|spike-rim|scalloped-cloud|jagged|black-fuzzy|system-oval|vote-oval|dashed|wavy|angular|bare|capsule",
              "text": "Exact line.", "x": 80, "y": 60,
              "w": 360, "h": 120, "reading_order": 1,
              "tail": {"to_x": 300, "to_y": 320}}]}

SVG output is standard library only. PNG composite needs Pillow;
without it the tool stops in plain words and writes nothing.
--proof scales to 390px phone width and outlines each item with
its reading order, so placement, tails, and order can be judged
at the size readers see. No paid APIs.
"""
import html
import json
import math
import sys
import textwrap
from pathlib import Path

# nano-default preset register shapes; caption default is bare
# gutter text (no box), capsule is the adapted dark-page fallback.
SHAPES = {"oval", "spike-rim", "scalloped-cloud", "jagged",
          "black-fuzzy", "system-oval", "vote-oval", "dashed",
          "wavy", "angular", "bare", "capsule"}
FILLS = {"black-fuzzy": ("#14100e", "#f7f2e7"),
         "system-oval": ("#d8dde3", "#14100e")}
KINDS = {"bubble", "caption", "sfx"}


def load_plan(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None, "STOP: %s does not exist." % path
    except (ValueError, UnicodeDecodeError) as exc:
        return None, "STOP: %s is not readable JSON (%s)." % (path, exc)
    if not isinstance(data, dict) or not isinstance(
            data.get("items"), list) or not data["items"]:
        return None, ("STOP: plan needs an items list with at "
                      "least one bubble, caption, or SFX item.")
    for item in data["items"]:
        if not isinstance(item, dict):
            return None, "STOP: every item must be an object."
        if item.get("kind") not in KINDS:
            return None, ("STOP: item kind %r must be bubble, "
                          "caption, or sfx." % item.get("kind"))
        shape = item.get("shape") or (
            "bare" if item["kind"] == "caption" else "oval")
        if shape not in SHAPES:
            return None, ("STOP: shape %r is not in the locked "
                          "vocabulary %s; rounded-rect speech "
                          "pills are banned."
                          % (shape, sorted(SHAPES)))
        item["shape"] = shape
        if not str(item.get("text") or "").strip():
            return None, "STOP: every item needs exact text."
        for field in ("x", "y", "w", "h"):
            if not isinstance(item.get(field), (int, float)):
                return None, ("STOP: item %r needs numeric %s "
                              "(position and size at canvas width)."
                              % (item.get("text"), field))
    # v1.5.0: no default panel. Without its own panel rectangle a
    # bubble in the gutter between two panels looked "inside" the
    # whole canvas and passed (bypass B01).
    if not isinstance(data.get("panel"), dict) and not isinstance(
            data.get("panels"), list):
        return None, ("STOP: the plan needs the panel rectangle "
                      "(panel: {x, y, w, h}) or a panels list; lettering "
                      "is checked against its own panel, never the "
                      "whole canvas. Prefer scripts/letter.py place, "
                      "which measures faces and tails too.")
    if isinstance(data.get("panels"), list):
        named = {p.get("id"): p for p in data["panels"]
                 if isinstance(p, dict)}
        for item in data["items"]:
            if item.get("kind") == "caption":
                continue
            if item.get("panel") not in named:
                return None, ("STOP: item %r must name its panel id "
                              "from panels." % item.get("text"))
    canvas = data.get("canvas") or {}
    data["canvas"] = {"w": canvas.get("w", 800),
                      "h": canvas.get("h", 1200)}
    font = data.get("font") or {}
    data["font"] = {"family": font.get("family", "sans-serif"),
                    "size": font.get("size", 36),
                    "path": font.get("path")}
    # Pixel overflow check, not just text presence: wrapped lines
    # at the locked font size must fit inside the item box with
    # padding, or the lettering would spill over the bubble edge.
    size = data["font"]["size"]
    if not isinstance(size, (int, float)) or size < 34:
        return None, ("STOP: TEXT-TOO-SMALL: font size %r at 800 is "
                      "under the 34px floor (about 16.6px on a 390px "
                      "phone); raise it and split long lines instead of "
                      "shrinking." % (size,))
    for item in data["items"]:
        inner_w = item["w"] - 80
        if inner_w <= 0:
            return None, ("STOP: item %r is %gpx wide, too narrow "
                          "for text plus padding."
                          % (item["text"], item["w"]))
        lines = _wrap(str(item["text"]), inner_w, size)
        widest = max(len(l) for l in lines) * size * 0.52
        if widest > inner_w + size:
            return None, ("STOP: item %r overflows its %gpx box "
                          "at font size %g (longest line ~%dpx); "
                          "widen the bubble or shorten the line."
                          % (item["text"], item["w"], size, widest))
        need_h = len(lines) * size * 1.25 + 56
        if (item["shape"] != "bare" and item["kind"] != "sfx"
                and need_h > item["h"]):
            return None, ("STOP: item %r needs ~%dpx height for "
                          "%d lines at font size %g but box is "
                          "%gpx; taller bubble or fewer words."
                          % (item["text"], need_h, len(lines),
                             size, item["h"]))
    # HARD GATES (owner screenshots 2026-12-31): bubbles inside
    # the panel art (>=95% of bubble area), adjacent to speaker,
    # short stubby tail only, no black-fill / spiky bubble
    # without an explicit series lock. Bare narration caption
    # is the only gutter text allowed.
    panels_by_id = {p.get("id"): p for p in data.get("panels") or []
                    if isinstance(p, dict)}
    locks = set(data.get("register_locks") or [])
    # v1.5.0 made shout a normal register: only despair and
    # urgent-thought need a series lock (matches validate.py)
    shape_lock = {"black-fuzzy": "despair",
                  "spike-rim": "urgent-thought"}
    for item in data["items"]:
        if item["kind"] == "caption" and item["shape"] == "bare":
            continue
        panel = panels_by_id.get(item.get("panel")) or data.get("panel")
        if not isinstance(panel, dict):
            return None, ("STOP: item %r names no panel (panel: %r); every "
                          "bubble, boxed caption and SFX needs the id of "
                          "the panel it sits in" % (item["text"],
                                                    item.get("panel")))
        ix = max(0, min(item["x"] + item["w"],
                        panel["x"] + panel["w"])
               - max(item["x"], panel["x"]))
        iy = max(0, min(item["y"] + item["h"],
                        panel["y"] + panel["h"])
               - max(item["y"], panel["y"]))
        pct = 100.0 * ix * iy / max(1.0, item["w"] * item["h"])
        item["in_panel_pct"] = round(pct, 1)
        if pct < 100:
            return None, ("STOP: CLIPPED/GUTTER BUBBLE FAIL: "
                          "item %r is only %.0f%% inside the "
                          "panel art; whole bubble inside, "
                          "never clipped by the panel edge; "
                          "bubbles sit inside the panel adjacent "
                          "to the speaker, only a bare narration "
                          "caption may use the gutter."
                          % (item["text"], pct))
        need = shape_lock.get(item["shape"])
        if need and need not in locks:
            return None, ("STOP: item %r shape %r needs an "
                          "explicit series lock: add %r to "
                          "register_locks only if the line truly "
                          "is that register; black-fill and spiky "
                          "bubbles otherwise FAIL."
                          % (item["text"], item["shape"], need))
        fill = str(item.get("fill") or "").lower()
        if fill in ("black", "#000", "#000000") \
                and item["shape"] != "black-fuzzy":
            return None, ("STOP: BLACK-FILL FAIL: item %r black "
                          "filled dialogue bubble; black oval "
                          "with white text is despair only, "
                          "with a lock." % item["text"])
        if item.get("text_on_prop") and not item.get(
                "diegetic_sign_locked"):
            return None, ("STOP: TEXT-ON-PROP FAIL: item %r "
                          "printed on a prop/object; narration "
                          "in the caption system only, diegetic "
                          "sign text only when locked."
                          % item["text"])
        if item["kind"] == "bubble" and item["w"] * item["h"] \
                > 0.35 * panel["w"] * panel["h"]:
            return None, ("STOP: BUBBLE BLOB FAIL: item %r "
                          "covers over 35%% of the panel; huge "
                          "white blob covering art fails."
                          % item["text"])
        tail = item.get("tail") or {}
        if item["kind"] == "bubble" and "to_x" in tail:
            cx, cy = item["x"] + item["w"] / 2, item["y"] + item["h"]
            dist = math.hypot(tail["to_x"] - cx,
                              tail["to_y"] - cy)
            item["speaker_distance_px"] = round(dist)
            if dist > 160:
                return None, ("STOP: item %r speaker is %dpx "
                              "away; bubble must sit adjacent "
                              "to the speaker head/mouth "
                              "(<=160px at 800), never far away "
                              "with a giant triangle/antenna "
                              "tail." % (item["text"], dist))
            if "from_x" in tail and not (
                    item["x"] - 4 <= tail["from_x"]
                    <= item["x"] + item["w"] + 4
                    and item["y"] - 4 <= tail["from_y"]
                    <= item["y"] + item["h"] + 4):
                return None, ("STOP: DETACHED TAIL FAIL: item "
                              "%r tail base floats away from "
                              "the bubble; one connected "
                              "triangle bubble-to-mouth."
                              % item["text"])
            if dist - tail.get("tip_gap_px", 24) > 60:
                return None, ("STOP: item %r tail would be "
                              "%dpx; stubby tail max 60px "
                              "stopping short of the head."
                              % (item["text"],
                                 dist - tail.get("tip_gap_px", 24)))
    bubbles = [i for i in data["items"] if i["kind"] == "bubble"]
    for a in range(len(bubbles)):
        for c in range(a + 1, len(bubbles)):
            x, y = bubbles[a], bubbles[c]
            if (x["x"] < y["x"] + y["w"] and y["x"] < x["x"] + x["w"]
                    and x["y"] < y["y"] + y["h"]
                    and y["y"] < x["y"] + x["h"]):
                return None, ("STOP: BUBBLE OVERLAP FAIL: %r and "
                              "%r overlap; stagger inside the "
                              "panel, never stack ovals."
                              % (x["text"], y["text"]))
    return data, None


def _wrap(text, width, size):
    chars = max(6, int(width / (size * 0.52)))
    return textwrap.wrap(text, chars) or [text]


def _shape_svg(item):
    x, y, w, h = item["x"], item["y"], item["w"], item["h"]
    shape = item["shape"]
    dash = ' stroke-dasharray="8 6"' if shape == "dashed" else ""
    fill = FILLS.get(shape, ("white", "black"))[0]
    if shape == "bare":
        return ""
    if shape == "capsule":
        return ('<rect x="%g" y="%g" width="%g" height="%g" '
                'rx="%g" fill="white" stroke="black" '
                'stroke-width="3"/>' % (x, y, w, h, h / 2))
    if shape in ("oval", "dashed", "wavy", "system-oval",
                 "vote-oval", "black-fuzzy", "scalloped-cloud"):
        extra = ""
        if shape == "scalloped-cloud":
            bumps = []
            for i in range(14):
                angle = math.pi * i / 7
                bx = x + w / 2 + math.cos(angle) * w / 2
                by = y + h / 2 + math.sin(angle) * h / 2
                bumps.append('<circle cx="%g" cy="%g" r="16" '
                             'fill="white" stroke="black" '
                             'stroke-width="3"/>' % (bx, by))
            extra = "".join(bumps)
        return (extra + '<ellipse cx="%g" cy="%g" rx="%g" '
                'ry="%g" fill="%s" stroke="black" '
                'stroke-width="3"%s/>'
                % (x + w / 2, y + h / 2, w / 2, h / 2, fill, dash))
    if shape in ("jagged", "spike-rim"):
        points = []
        cx, cy = x + w / 2, y + h / 2
        for i in range(24):
            angle = math.pi * i / 12
            radius = 1.0 if i % 2 == 0 else (
                0.9 if shape == "spike-rim" else 0.78)
            points.append("%g,%g" % (cx + math.cos(angle) * w / 2
                                     * radius,
                                     cy + math.sin(angle) * h / 2
                                     * radius))
        return ('<polygon points="%s" fill="white" '
                'stroke="black" stroke-width="3"/>'
                % " ".join(points))
    if shape == "angular":
        points = "%g,%g %g,%g %g,%g %g,%g" % (
            x + 14, y, x + w, y + 10, x + w - 14, y + h, x, y + h - 10)
        return ('<polygon points="%s" fill="white" '
                'stroke="black" stroke-width="3"/>' % points)
    return ('<ellipse cx="%g" cy="%g" rx="%g" ry="%g" '
            'fill="white" stroke="black" stroke-width="3"/>'
            % (x + w / 2, y + h / 2, w / 2, h / 2))


def render_svg(plan, proof=False):
    canvas, font = plan["canvas"], plan["font"]
    scale = 390 / canvas["w"] if proof else 1
    width, height = canvas["w"] * scale, canvas["h"] * scale
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="%g" height="%g" viewBox="0 0 %g %g">'
             % (width, height, canvas["w"], canvas["h"])]
    if proof:
        parts.append('<rect width="100%" height="100%" '
                     'fill="#f4f4f4"/>')
    items = sorted(plan["items"],
                   key=lambda i: i.get("reading_order", 99))
    for item in items:
        tail = item.get("tail") or {}
        if item["kind"] == "bubble" and "to_x" in tail:
            cx = item["x"] + item["w"] / 2
            cy = item["y"] + item["h"]
            # Stubby tail stops short of the head (tip gap px).
            gap = tail.get("tip_gap_px", 24)
            dx, dy = tail["to_x"] - cx, tail["to_y"] - cy
            dist = max(1.0, math.hypot(dx, dy))
            frac = max(0.1, 1 - gap / dist)
            tx, ty = cx + dx * frac, cy + dy * frac
            parts.append(
                '<polygon points="%g,%g %g,%g %g,%g" fill="white" '
                'stroke="black" stroke-width="3"/>'
                % (cx - 16, cy - 8, cx + 16, cy - 8, tx, ty))
        if item["kind"] != "sfx":
            parts.append(_shape_svg(item))
        size = font["size"] * (1.6 if item["kind"] == "sfx" else 1)
        lines = _wrap(str(item["text"]), item["w"] - 80, size)
        start_y = item["y"] + item["h"] / 2 - \
            (len(lines) - 1) * size * 0.6 + size * 0.35
        weight = ' font-weight="bold"' if item["kind"] == "sfx" \
            else ""
        for offset, line in enumerate(lines):
            parts.append(
                '<text x="%g" y="%g" font-family="%s" '
                'font-size="%g" text-anchor="middle" fill="%s"%s>%s</text>'
                % (item["x"] + item["w"] / 2,
                   start_y + offset * size * 1.2,
                   html.escape(str(font["family"]), quote=True),
                   size, FILLS.get(item["shape"],
                                   ("white", "black"))[1],
                   weight, html.escape(line)))
        if proof:
            parts.append(
                '<rect x="%g" y="%g" width="%g" height="%g" '
                'fill="none" stroke="#c00" stroke-dasharray="6 4"/>'
                '<text x="%g" y="%g" font-size="20" fill="#c00">'
                '%s</text>'
                % (item["x"], item["y"], item["w"], item["h"],
                   item["x"] + 4, item["y"] + 22,
                   item.get("reading_order", "?")))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def render_png(plan, panel_path, out_path, proof=False):
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return ("STOP: PNG lettering needs Pillow, which is not "
                "installed here. Use --out overlay.svg (standard "
                "library) or install Pillow; nothing was written.")
    panel = Path(panel_path)
    if not panel.is_file():
        return "STOP: panel image %s does not exist." % panel
    image = Image.open(panel).convert("RGB")
    draw = ImageDraw.Draw(image)
    font_path = plan["font"].get("path")
    size = int(plan["font"]["size"])
    try:
        font = ImageFont.truetype(font_path, size) if font_path \
            else ImageFont.load_default(size=size)
    except (OSError, TypeError):
        return ("STOP: font %r could not be loaded; give a real "
                "font file path in font.path." % font_path)
    for item in sorted(plan["items"],
                       key=lambda i: i.get("reading_order", 99)):
        x, y, w, h = item["x"], item["y"], item["w"], item["h"]
        tail = item.get("tail") or {}
        if item["kind"] == "bubble" and "to_x" in tail:
            cx, cy = x + w / 2, y + h
            gap = tail.get("tip_gap_px", 24)
            dx, dy = tail["to_x"] - cx, tail["to_y"] - cy
            dist = max(1.0, math.hypot(dx, dy))
            frac = max(0.1, 1 - gap / dist)
            tx, ty = cx + dx * frac, cy + dy * frac
            draw.polygon([(cx - 16, cy - 8), (cx + 16, cy - 8),
                          (tx, ty)], fill="white", outline="black",
                         width=3)
        fill, ink = FILLS.get(item["shape"], ("white", "black"))
        if item["kind"] != "sfx" and item["shape"] != "bare":
            if item["shape"] == "capsule":
                draw.rounded_rectangle([x, y, x + w, y + h],
                                       radius=h / 2, fill=fill,
                                       outline="black", width=3)
            elif item["shape"] in ("jagged", "spike-rim"):
                pts = []
                for i in range(24):
                    angle = math.pi * i / 12
                    radius = 1.0 if i % 2 == 0 else 0.82
                    pts.append((x + w / 2 + math.cos(angle) * w / 2
                                * radius,
                                y + h / 2 + math.sin(angle) * h / 2
                                * radius))
                draw.polygon(pts, fill=fill, outline="black",
                             width=3)
            else:
                draw.ellipse([x, y, x + w, y + h], fill=fill,
                             outline="black", width=3)
        lines = _wrap(str(item["text"]), w - 80, size)
        text = "\n".join(lines)
        draw.multiline_text((x + w / 2, y + h / 2), text,
                            font=font, fill=ink, anchor="mm",
                            align="center", spacing=4)
        if proof:
            draw.rectangle([x, y, x + w, y + h], outline="red",
                           width=2)
            draw.text((x + 4, y + 4),
                      str(item.get("reading_order", "?")),
                      fill="red", font=font)
    if proof:
        ratio = 390 / image.width
        image = image.resize((390, max(1, int(image.height
                                              * ratio))))
    image.save(out_path)
    return None


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    proof = "--proof" in argv
    argv = [a for a in argv if a != "--proof"]
    out = panel = None
    for flag in ("--out", "--panel"):
        if flag in argv:
            index = argv.index(flag)
            if index + 1 >= len(argv):
                print("STOP: %s needs a path." % flag)
                return 2
            if flag == "--out":
                out = argv[index + 1]
            else:
                panel = argv[index + 1]
            del argv[index:index + 2]
    if len(argv) != 1 or not out:
        print("usage: python3 scripts/lettering_render.py "
              "plan.json --out overlay.svg [--panel panel.png] "
              "[--proof]")
        return 2
    plan, error = load_plan(argv[0])
    if error:
        print(error)
        return 1
    if out.endswith(".png"):
        if not panel:
            print("STOP: PNG output needs --panel text-free-panel"
                  ".png to letter over.")
            return 1
        error = render_png(plan, panel, out, proof)
        if error:
            print(error)
            return 1
    else:
        Path(out).write_text(render_svg(plan, proof),
                             encoding="utf-8")
    print("PASS: lettering written to %s%s"
          % (out, " (390px proof)" if proof else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
