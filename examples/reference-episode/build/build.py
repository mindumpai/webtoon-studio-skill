#!/usr/bin/env python3
"""Rebuild the reference episode with the v1.5.1 pipeline (comic-caps kit).

Writes, for every segment NN:
  lettering/NN.layout.json   panels, faces, keep-clear, exact lines
  lettering/NN.placed.json   letter.py place output (measured)
  art/NN.textfree.png        flat blocking art (stand-in for model art)
  webtoon/NN.png             letter.py render output
and proofs/phone|tablet|desktop.png covering cover + all segments.

The art is code-drawn blocking, NOT model art: it proves layout,
lettering and readability gates, never art quality (README says so).
Run from the repo root:  python3 examples/reference-episode/build/build.py
"""
import json
import subprocess
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent.parent
REPO = EP.parent.parent
LETTER = str(REPO / "scripts" / "letter.py")

DUSK = [250, 206, 160]
DOCK = [164, 128, 96]
RIVER = [112, 150, 178]
MINA = {"body_color": [24, 92, 96], "skin": [246, 206, 170],
        "hair": [40, 30, 28]}
JONAH = {"body_color": [170, 66, 48], "skin": [214, 160, 120],
         "hair": [70, 50, 36]}


def face(panel, who, box, **kw):
    style = MINA if who == "Mina" else JONAH
    return dict({"panel": panel, "who": who, "box": box}, **style, **kw)


SEGMENTS = {
    "01": {
        "canvas": {"w": 800, "h": 1880},
        "panels": [
            {"id": "P01", "x": 80, "y": 60, "w": 640, "h": 360,
             "beat": "P01", "bg": DUSK, "ground": 0.62,
             "ground_color": RIVER, "establishing": True},
            {"id": "P02", "x": 170, "y": 540, "w": 460, "h": 420,
             "beat": "P02", "bg": DUSK, "gap_intent": "beat"},
            {"id": "P03", "x": 0, "y": 1040, "w": 800, "h": 800,
             "beat": "P03", "bg": DUSK, "ground": 0.74,
             "ground_color": DOCK},
        ],
        "faces": [face("P01", "Mina", [200, 250, 44, 50],
                       expression="neutral"),
                  face("P03", "Mina", [380, 1420, 170, 190],
                       expression="neutral")],
        "keep_clear": [
            {"panel": "P01", "box": [150, 226, 18, 180], "what": "bell post",
             "color": [60, 50, 40]},
            {"panel": "P01", "box": [130, 214, 60, 50], "what": "bell",
             "color": [214, 170, 60]},
            {"panel": "P02", "box": [350, 540, 100, 80], "what": "bell",
             "color": [214, 170, 60]},
            {"panel": "P02", "box": [390, 620, 20, 300], "what": "bell rope",
             "color": [190, 160, 110]},
            {"panel": "P02", "box": [340, 800, 120, 90], "what": "Mina's hand",
             "color": [246, 206, 170], "sleeve": [24, 92, 96]},
            {"panel": "P03", "box": [110, 1100, 40, 680], "what": "bell post",
             "color": [60, 50, 40]},
            {"panel": "P03", "box": [85, 1070, 90, 70], "what": "bell",
             "color": [214, 170, 60]},
        ],
        "items": [
            {"kind": "caption", "panel": "P01", "order": 1, "beat": "P01",
             "text": "Last ferry of the season. Almost sundown."},
            {"kind": "bubble", "panel": "P03", "order": 1,
             "speaker": "Mina", "register": "speech",
             "text": "The last bell rings at sundown."},
        ],
    },
    "02": {
        "canvas": {"w": 800, "h": 1800},
        "panels": [
            {"id": "P04", "x": 120, "y": 30, "w": 560, "h": 180,
             "beat": "P04", "bg": DUSK, "ground": 0.7,
             "ground_color": DOCK},
            {"id": "P05", "x": 0, "y": 250, "w": 800, "h": 850,
             "beat": "P05", "bg": DUSK, "ground": 0.8,
             "ground_color": DOCK},
            {"id": "P06", "x": 120, "y": 1260, "w": 560, "h": 380,
             "beat": "P06", "bg": DUSK},
        ],
        "faces": [face("P04", "Jonah", [612, 100, 50, 56],
                       expression="fear", motion="left"),
                  face("P05", "Jonah", [110, 560, 150, 170],
                       expression="fear"),
                  face("P05", "Mina", [560, 820, 190, 210],
                       expression="neutral")],
        "keep_clear": [
            {"panel": "P06", "box": [560, 1260, 36, 380], "what": "bell rope",
             "color": [190, 160, 110]},
            {"panel": "P06", "box": [510, 1420, 140, 110],
             "what": "Mina's hand", "color": [246, 206, 170],
             "sleeve": [24, 92, 96]},
        ],
        "items": [
            {"kind": "caption", "panel": "P04", "order": 1, "beat": "P04",
             "text": "Running feet on the dock boards."},
            {"kind": "bubble", "panel": "P05", "order": 1,
             "speaker": "Jonah", "register": "speech",
             "text": "Wait, Mina! One more crossing, please!"},
            {"kind": "bubble", "panel": "P05", "order": 2,
             "speaker": "Mina", "register": "speech",
             "text": "The rule is the rule, Jonah."},
            {"kind": "caption", "panel": "P06", "order": 1, "beat": "P06",
             "text": "Sundown. She has not rung it yet."},
            {"kind": "sfx", "panel": "P06", "order": 2, "x": 352,
             "y": 1500, "size": 56, "text": "creak",
             "source": "bell rope"},
        ],
    },
    "03": {
        "canvas": {"w": 800, "h": 2930},
        "panels": [
            {"id": "P07", "x": 90, "y": 60, "w": 620, "h": 660,
             "beat": "P07", "bg": DUSK, "ground": 0.8,
             "ground_color": DOCK},
            {"id": "P08", "x": 0, "y": 920, "w": 800, "h": 860,
             "beat": "P08", "bg": DUSK, "ground": 0.78,
             "ground_color": DOCK},
            {"id": "P09", "x": 0, "y": 1940, "w": 800, "h": 950,
             "beat": "P09", "bg": DUSK, "ground": 0.8,
             "ground_color": DOCK},
        ],
        "faces": [face("P07", "Mina", [476, 426, 128, 144],
                       expression="fear"),
                  face("P07", "Jonah", [146, 416, 128, 144],
                       expression="fear"),
                  face("P08", "Mina", [480, 1360, 190, 210],
                       expression="neutral"),
                  face("P08", "Jonah", [130, 1340, 190, 210],
                       expression="shock"),
                  face("P09", "Jonah", [40, 2260, 130, 150],
                       expression="shock"),
                  face("P09", "Mina", [560, 2680, 170, 190],
                       expression="grief")],
        "keep_clear": [
            {"panel": "P07", "box": [300, 600, 110, 90],
             "what": "medicine bottles", "color": [120, 170, 120]},
        ],
        "items": [
            {"kind": "bubble", "panel": "P07", "order": 1,
             "speaker": "Jonah", "register": "speech",
             "text": "Medicine. For the far bank."},
            {"kind": "bubble", "panel": "P08", "order": 1,
             "speaker": "Mina", "register": "speech",
             "text": "Then the medicine crosses tonight."},
            {"kind": "bubble", "panel": "P09", "order": 1,
             "speaker": "Jonah", "register": "speech",
             "text": "You'd break the harbour rule?"},
            {"kind": "bubble", "panel": "P09", "order": 2,
             "speaker": "Mina", "register": "thought",
             "text": "Not for pride. Not like last winter."},
        ],
    },
    "04": {
        "canvas": {"w": 800, "h": 2610},
        "panels": [
            {"id": "P10", "x": 0, "y": 60, "w": 800, "h": 1150,
             "beat": "P10", "bg": [70, 70, 110], "ground": 0.55,
             "ground_color": [40, 60, 90]},
            {"id": "P11", "x": 0, "y": 1570, "w": 800, "h": 900,
             "beat": "P11",
             "gap_intent": "contemplation", "bg": [90, 80, 110], "ground": 0.78,
             "ground_color": DOCK},
        ],
        "faces": [face("P10", "Mina", [460, 520, 110, 124],
                       expression="neutral", floor_y=760),
                  face("P10", "Jonah", [230, 530, 110, 124],
                       expression="fear", floor_y=760),
                  face("P11", "Mina", [380, 2210, 180, 200],
                       expression="joy")],
        "keep_clear": [
            {"panel": "P10", "box": [100, 700, 600, 180], "what": "ferry",
             "color": [90, 60, 40]},
            {"panel": "P11", "box": [110, 1630, 40, 800], "what": "bell post",
             "color": [60, 50, 40]},
            {"panel": "P11", "box": [85, 1600, 90, 70], "what": "bell",
             "color": [214, 170, 60]},
            {"panel": "P11", "box": [124, 1670, 12, 220], "what": "bell rope",
             "color": [190, 160, 110]},
        ],
        "items": [
            {"kind": "caption", "panel": "P11", "order": 1, "beat": "P11",
             "text": "Back alone, an hour late."},
            {"kind": "sfx", "panel": "P11", "order": 2, "x": 180,
             "y": 1680, "size": 72, "text": "DONG", "source": "bell"},
            {"kind": "bubble", "panel": "P11", "order": 3,
             "speaker": "Mina", "register": "speech",
             "text": "I rang it late. The harbour master will hear it from me."},
        ],
    },
}

def run(*args):
    out = subprocess.run([sys.executable, LETTER] + list(args),
                         capture_output=True, text=True)
    print(out.stdout.strip())
    if out.returncode:
        raise SystemExit("STOP: %s failed" % args[0])


def main():
    for d in ("lettering", "art", "webtoon", "proofs"):
        (EP / d).mkdir(exist_ok=True)
    segs = []
    for nn, seg in SEGMENTS.items():
        layout = dict(seg, lang="en")
        lp = EP / "lettering" / ("%s.layout.json" % nn)
        lp.write_text(json.dumps(layout, indent=1) + "\n")
        placed = EP / "lettering" / ("%s.placed.json" % nn)
        art = EP / "art" / ("%s.textfree.png" % nn)
        out = EP / "webtoon" / ("%s.png" % nn)
        run("place", str(lp), "--out", str(placed))
        run("blocking", str(lp), "--out", str(art))
        run("render", str(placed), "--art", str(art), "--out", str(out))
        segs.append(str(out))
    run("proofs", str(EP / "webtoon" / "cover.png"), *segs,
        "--out-dir", str(EP / "proofs"))


if __name__ == "__main__":
    main()
