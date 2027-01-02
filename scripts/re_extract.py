#!/usr/bin/env python3
"""Reverse-engineer a reference webtoon: measure it, then adapt, with a rights gate.

  python3 scripts/re_extract.py extract SOURCE --rights BASIS --out bundle/
  python3 scripts/re_extract.py check bundle/extraction.json

SOURCE is one image, a folder of episode segment images (read in name
order), or a video file (frames every 2 s via ffmpeg, if installed).
A web link is refused: save the file yourself where the site's terms
allow it; this script never downloads or scrapes.

BASIS (required, the rights gate):
  own            your own work: measurements + a contact sheet are stored
  licensed       you hold a licence: same as own; name it in --licence
  public-domain  same as own; name the source in --licence
  study-only     someone else's published work: ONLY numbers and your own
                 notes are stored. No images, no thumbnails, no transcribed
                 dialogue. Structure and method only, never the art, the
                 characters, the words or an exact layout clone.

What is MEASURED (by the script, reproducible): size, sampled palette,
panel bands found between uniform gutters (any gutter colour, not only
white), panel heights, gap sizes, panels per 1000 px, and how many
distinct heights and gaps the rhythm uses. What is NOT measured (honest
limit): faces, speakers, balloon positions, story beats. Those are MANUAL
fields an agent fills by looking, labelled seen/inferred; `check` refuses
TODOs, a missing do_not_copy list, copied dialogue, and any stored image
under study-only.
Standard library + Pillow (+ ffmpeg for video).
"""
import json
import shutil
import subprocess
import sys
sys.dont_write_bytecode = True   # keep the skill folder clean
import tempfile
from collections import Counter
from pathlib import Path

RIGHTS = ("own", "licensed", "public-domain", "study-only")
IMG_EXT = {".png", ".jpg", ".jpeg", ".webp"}
VID_EXT = {".mp4", ".mov", ".webm", ".mkv"}
MANUAL = ("design_theme", "rendering_palette_line", "character_positions",
          "camera_shots", "transitions", "reactions", "situation_means",
          "narration_system", "bubble_grammar", "font_roles_sizes",
          "story_beats_cause_links", "hook_and_cliffhanger")
MAX_QUOTE_WORDS = 6


def _pil():
    try:
        from PIL import Image
        return Image
    except ImportError:
        raise SystemExit("STOP: Pillow is needed (pip install Pillow).")


def measure(path):
    Image = _pil()
    im = Image.open(path).convert("RGB")
    W, H = im.size
    small = im.resize((80, max(1, int(H * 80 / W))))
    data = small.get_flattened_data() if hasattr(
        small, "get_flattened_data") else small.getdata()
    palette = ["#%02x%02x%02x" % tuple(c) for c, _ in
               Counter(map(tuple, data)).most_common(8)]
    # gutter colour = most common colour down the two edge columns
    edge = [im.getpixel((x, y)) for y in range(0, H, 4) for x in (1, W - 2)]
    q = Counter((p[0] // 8, p[1] // 8, p[2] // 8) for p in edge)
    gc = tuple(v * 8 + 4 for v in q.most_common(1)[0][0])
    cols = list(range(0, W, max(1, W // 200)))
    px = im.load()
    rows_gutter = []
    for y in range(H):
        near = sum(1 for x in cols
                   if sum(abs(a - b) for a, b in zip(px[x, y], gc)) < 36)
        rows_gutter.append(near / len(cols) > 0.985)
    bands, start = [], None
    for y, g in enumerate(rows_gutter + [True]):
        if not g and start is None:
            start = y
        elif g and start is not None:
            bands.append([start, y])
            start = None
    merged = []                      # a gap under 8px is a line, not a gutter
    for b in bands:
        if merged and b[0] - merged[-1][1] < 8:
            merged[-1][1] = b[1]
        else:
            merged.append(list(b))
    panels = [b for b in merged if b[1] - b[0] >= 60]
    text_bands = [b for b in merged if b[1] - b[0] < 60]
    gaps = [b[0] - a[1] for a, b in zip(panels, panels[1:])]
    heights = [b - a for a, b in panels]
    balloons = find_balloons(im, panels)
    return {"file": Path(path).name, "width": W, "height": H,
            "balloons": balloons,
            "balloon_summary": balloon_summary(balloons, W),
            "gutter_colour": "#%02x%02x%02x" % gc,
            "palette_sampled_hex": palette,
            "panel_bands_y": panels, "panel_heights_px": heights,
            "gaps_px": gaps,
            "gutter_text_bands_y": text_bands,
            "panels_per_1000px": round(1000 * len(panels) / max(1, H), 2),
            "distinct_heights": len({h // 40 for h in heights}),
            "distinct_gaps": len({g // 40 for g in gaps})}


def find_balloons(im, panels):
    """v1.5.1: find speech balloons and read their type size, so a
    saved episode teaches balloon size, placement and lettering by
    numbers. A balloon here is a near-white blob inside a panel that
    does not touch the panel's sides and holds dark text rows. Honest
    limits: a balloon in a white gutter, a dark or tinted balloon, or
    a balloon cut by the panel edge is not found; a white shirt or sky
    can be mistaken for one (fill and text tests cut most of those).
    Returns one dict per balloon in 800px-master units."""
    W, H = im.size
    k = 800.0 / W                       # report at the 800 master
    step = max(1, W // 200)             # label on a ~200px wide grid
    gw, gh = W // step, H // step
    small = im.resize((gw, gh))
    sp = small.load()
    white = [[False] * gw for _ in range(gh)]
    for y in range(gh):
        row = white[y]
        for x in range(gw):
            r, g, b = sp[x, y]
            row[x] = min(r, g, b) > 232 and max(r, g, b) - min(r, g, b) < 18
    seen = [[False] * gw for _ in range(gh)]
    px = im.load()
    out = []
    for top, bot in panels:
        y0, y1 = top // step, min(gh, bot // step)
        for sy in range(y0, y1):
            for sx in range(gw):
                if not white[sy][sx] or seen[sy][sx]:
                    continue
                stack, pts = [(sx, sy)], []
                seen[sy][sx] = True
                while stack:
                    x, y = stack.pop()
                    pts.append((x, y))
                    for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1),
                                   (x, y - 1)):
                        if 0 <= nx < gw and y0 <= ny < y1 and \
                                white[ny][nx] and not seen[ny][nx]:
                            seen[ny][nx] = True
                            stack.append((nx, ny))
                xs = [p[0] for p in pts]
                ys = [p[1] for p in pts]
                bx0, bx1 = min(xs), max(xs) + 1
                by0, by1 = min(ys), max(ys) + 1
                bw, bh = bx1 - bx0, by1 - by0
                if bx0 <= 1 or bx1 >= gw - 1 or by0 <= y0 + 0 or \
                        by1 >= y1 - 0:
                    continue                # touches the panel: not a balloon
                area = len(pts)
                if bw * step * k < 60 or bh * step * k < 30 or \
                        bw > gw * 0.95:
                    continue
                fill = area / float(bw * bh)
                if fill < 0.45:
                    continue
                # text rows inside, at full resolution (words are the
                # text's holes in the white blob)
                X0, X1 = bx0 * step, bx1 * step
                Y0, Y1 = by0 * step, by1 * step
                # rows where the blob is at least 55% as wide as its box
                # are the balloon's body; a tail's narrow rows are not
                rw = {}
                for x, y in pts:
                    rw[y] = rw.get(y, 0) + 1
                body = [y for y, c in rw.items() if c >= 0.55 * bw]
                if not body:
                    continue
                bY0, bY1 = min(body) * step, (max(body) + 1) * step
                rows = []
                inset = max(3, (bY1 - bY0) // 9)   # skip the outline arcs
                for y in range(bY0 + inset, bY1 - inset):
                    dark = 0
                    for x in range(X0 + (X1 - X0) // 6,
                                   X1 - (X1 - X0) // 6, 2):
                        r, g, b = px[x, y]
                        if r + g + b < 300:
                            dark += 1
                    rows.append(dark)
                lines, run = [], 0
                for d in rows + [0]:
                    if d >= 2:
                        run += 1
                    elif run:
                        if 4 <= run <= (bY1 - bY0) * 0.45:
                            lines.append(run)
                        run = 0
                if not lines:
                    continue
                # commas, dots and descenders make short extra runs
                lines = sorted(r for r in lines if r >= 0.55 * max(lines))
                out.append({
                    "x": round(X0 * k), "y": round(Y0 * k),
                    "w": round((X1 - X0) * k), "h": round((Y1 - Y0) * k),
                    "aspect": round((X1 - X0) / float(Y1 - Y0), 2),
                    "fill": round(fill, 2),
                    "text_lines": len(lines),
                    "glyph_height_px": round(lines[len(lines) // 2] * k),
                    "panel_y": [round(top * k), round(bot * k)],
                    "centre_x_share": round(((X0 + X1) / 2.0) / W, 2)})
    return out


def balloon_summary(balloons, W):
    if not balloons:
        return {"count": 0}
    def med(v):
        v = sorted(v)
        return v[len(v) // 2]
    return {"count": len(balloons),
            "median_w_at_800": med([b["w"] for b in balloons]),
            "median_h_at_800": med([b["h"] for b in balloons]),
            "median_aspect": med([b["aspect"] for b in balloons]),
            "median_text_lines": med([b["text_lines"] for b in balloons]),
            "median_glyph_height_at_800": med([b["glyph_height_px"]
                                               for b in balloons]),
            "note": "glyph height is the ink height of one text line: "
                    "capitals plus any comma or apostrophe that sticks "
                    "out, so about 1.0-1.3x the cap height; the skill's "
                    "44px Kalam Bold has a 33px cap and reads 33-42 here"}


def video_frames(path, tmp):
    if not shutil.which("ffmpeg"):
        raise SystemExit("STOP: ffmpeg is not installed; export frames "
                         "yourself and pass the folder.")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-vf",
                    "fps=0.5", str(Path(tmp) / "f%04d.png")], check=True)
    return sorted(Path(tmp).glob("f*.png"))


def extract(source, rights, licence, out):
    if rights not in RIGHTS:
        raise SystemExit("STOP: --rights must be one of %s (the rights "
                         "gate comes first)." % ", ".join(RIGHTS))
    if str(source).startswith(("http://", "https://")):
        raise SystemExit("STOP: this script never downloads. Save the "
                         "image or video yourself where the site's terms "
                         "allow it, then pass the file.")
    if rights in ("licensed", "public-domain") and not licence:
        raise SystemExit("STOP: name the licence or public-domain source "
                         "with --licence.")
    src = Path(source)
    tmp = tempfile.mkdtemp()
    try:
        if src.is_dir():
            # a cover or thumbnail is not a page of the episode
            files = sorted(p for p in src.iterdir()
                           if p.suffix.lower() in IMG_EXT and not
                           p.stem.lower().startswith(("cover", "thumb")))
            kind = "episode-folder"
        elif src.suffix.lower() in VID_EXT:
            files, kind = video_frames(src, tmp), "video"
        elif src.suffix.lower() in IMG_EXT and src.is_file():
            files, kind = [src], "image"
        else:
            raise SystemExit("STOP: %s is not an image, a folder of images "
                             "or a video." % src)
        if not files:
            raise SystemExit("STOP: no images found in %s" % src)
        out = Path(out)
        out.mkdir(parents=True, exist_ok=True)
        measured = [measure(f) for f in files]
        allh = sorted(h for m in measured for h in m["panel_heights_px"])
        allg = sorted(g for m in measured for g in m["gaps_px"])
        doc = {"source": str(src), "source_kind": kind,
               "rights_basis": rights, "licence_or_source": licence or "",
               "stored_images": [], "measured": measured,
               "summary": {"images": len(measured), "panels": len(allh),
                           "median_panel_h": allh[len(allh) // 2] if allh else 0,
                           "median_gap": allg[len(allg) // 2] if allg else 0,
                           "distinct_heights": len({h // 40 for h in allh}),
                           "distinct_gaps": len({g // 40 for g in allg})},
               "manual": {k: "TODO (label each point seen or inferred)"
                          for k in MANUAL},
               "quotes": [],
               "adapt": ["TODO: structural thing to take, e.g. gap rhythm"],
               "do_not_copy": ["TODO: characters, dialogue, art, logo, "
                               "exact layout"]}
        if rights != "study-only":
            Image = _pil()
            thumbs = [Image.open(f).convert("RGB") for f in files[:12]]
            for t in thumbs:
                t.thumbnail((160, 480))
            sheet = Image.new("RGB", (170 * len(thumbs), 490), "white")
            for i, t in enumerate(thumbs):
                sheet.paste(t, (i * 170 + 5, 5))
            sheet.save(out / "contact-sheet.png")
            doc["stored_images"].append("contact-sheet.png")
        (out / "extraction.json").write_text(
            json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
        return doc
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def check(path):
    f = []
    try:
        doc = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return ["UNREADABLE: %s (%s)" % (path, e)]
    base = Path(path).parent
    if doc.get("rights_basis") not in RIGHTS:
        f.append("RIGHTS: rights_basis missing or unknown")
    if doc.get("rights_basis") == "study-only":
        imgs = [p.name for p in base.iterdir()
                if p.suffix.lower() in IMG_EXT | VID_EXT]
        if imgs or doc.get("stored_images"):
            f.append("RIGHTS-STUDY-ONLY: images stored beside a study-only "
                     "extraction (%s); keep numbers and notes only"
                     % ", ".join(imgs or doc["stored_images"]))
    for k in MANUAL:
        v = str((doc.get("manual") or {}).get(k, ""))
        if not v.strip() or "TODO" in v:
            f.append("MANUAL-EMPTY: %s is not filled" % k)
    for q in doc.get("quotes") or []:
        if len(str(q).split()) > MAX_QUOTE_WORDS:
            f.append("COPIED-TEXT: a stored quote has %d words (max %d); "
                     "describe what the line does instead"
                     % (len(str(q).split()), MAX_QUOTE_WORDS))
    for k in ("adapt", "do_not_copy"):
        vals = doc.get(k) or []
        if not vals or any("TODO" in str(v) for v in vals):
            f.append("LIST-EMPTY: %s needs real entries" % k)
    if not doc.get("measured"):
        f.append("NOT-MEASURED: run extract; numbers come from the file, "
                 "never from memory")
    return f


def main(argv):
    if not argv or argv[0] not in ("extract", "check"):
        print(__doc__)
        return 2
    if argv[0] == "check":
        if len(argv) != 2:
            print("usage: re_extract.py check bundle/extraction.json")
            return 2
        fails = check(argv[1])
        for x in fails:
            print("FAIL " + x)
        print("RESULT: %s (%d failures)" % ("FAIL" if fails else "PASS",
                                              len(fails)))
        return 1 if fails else 0
    args = list(argv[1:])

    def opt(name, default=None):
        if name in args:
            i = args.index(name)
            if i + 1 < len(args):
                v = args[i + 1]
                del args[i:i + 2]
                return v
        return default
    rights, licence, out = opt("--rights"), opt("--licence", ""), opt("--out")
    if len(args) != 1 or not out:
        print("usage: re_extract.py extract SOURCE --rights BASIS --out DIR")
        return 2
    doc = extract(args[0], rights, licence, out)
    s = doc["summary"]
    print("PASS: measured %d image(s), %d panels, median panel %dpx, median "
          "gap %dpx. Fill the manual fields, adapt and do_not_copy, then run "
          "check." % (s["images"], s["panels"], s["median_panel_h"],
                      s["median_gap"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
