#!/usr/bin/env python3
"""Reverse-engineer a reference image: palette, gutter bands,
contact sheet, OCR if available. Stdlib + Pillow if present.
Usage: re_extract.py image.png --out extraction.json [--sheet sheet.png]"""
import json, sys
from collections import Counter
from pathlib import Path
def extract(path):
    try:
        from PIL import Image
    except ImportError:
        return None, "STOP: Pillow needed for image extraction."
    im = Image.open(path).convert("RGB")
    small = im.resize((80, max(1, int(im.height*80/im.width))))
    palette = ["#%02x%02x%02x" % c for c, _ in
               Counter(small.getdata()).most_common(8)]
    # White-gutter row bands: rows >98% near-white, runs >=20px.
    px = im.resize((200, im.height)).load()
    bands, start = [], None
    for y in range(im.height):
        white = sum(1 for x in range(200)
                    if all(v > 245 for v in px[x, y])) / 200
        if white > 0.98 and start is None: start = y
        if white <= 0.98 and start is not None:
            if y - start >= 20: bands.append([start, y])
            start = None
    if start is not None and im.height - start >= 20:
        bands.append([start, im.height])
    return {"source": str(path), "width": im.width, "height": im.height,
            "palette_sampled_hex": palette,
            "white_gutter_bands_y": bands,
            "panel_split_candidates": len(bands) + 1,
            "ocr": "MANUAL: tesseract not run; transcribe text by eye, never guess",
            "manual_fields": ["design_theme", "character_positions",
              "transitions", "reactions", "situation_means",
              "narration_system", "bubble_font", "panel_rhythm",
              "story_beats", "adapt", "do_not_copy", "rights_basis"]}, None
def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    out = None
    if "--out" in argv:
        i = argv.index("--out"); out = argv[i+1]; del argv[i:i+2]
    if len(argv) != 1:
        print("usage: re_extract.py image --out extraction.json"); return 2
    data, err = extract(argv[0])
    if err: print(err); return 1
    text = json.dumps(data, indent=1)
    if out: Path(out).write_text(text + "\n")
    print(text); return 0
if __name__ == "__main__":
    sys.exit(main())
