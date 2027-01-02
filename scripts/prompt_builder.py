#!/usr/bin/env python3
"""Write the image-model prompt and layout guide for every panel.

Layout first, art second, letters last (plate 24). The lettering engine
places every balloon on the planned layout BEFORE any art exists; those
balloon zones become "keep empty" zones in the art prompt and hatched
areas on the guide image. So the image model leaves room inside the
panel, and the letters later land exactly where the art kept space.

Usage:
  python3 scripts/prompt_builder.py prompts.json --out-dir prompts/

prompts.json (template: templates/prompt-plan.json):
  {"style_lock": "verbatim style block from series-lock.md",
   "characters": {"ava": {"identity": "verbatim identity block",
                          "sheet": "characters/ava-v2.png",
                          "views": {"back": "characters/ava-back.png"}}},
   "places": {"dock": {"block": "verbatim place block",
                       "view": "places/dock-dusk.png"}},
   "layout": "lettering/01.layout.json",
   "segment": "01",
   "panels": {"P1": {"place": "dock", "shot": "medium two-shot, eye level",
                     "action": "Jonah runs up the dock holding a bag",
                     "in_frame": [],      # characters seen with no face box
                     "views": {"ava": "back"},  # or "refs": {"ava": path}
                     "extra_refs": []}}}  # (only hands, a back): still need
                                          # their identity block

Writes per panel: NN-<panel>.prompt.txt (paste into the image model),
NN-<panel>.guide.png (attach as the layout guide) and a refs list. Also
writes NN.sample-first.txt: generate ONE panel, check it, then batch.

FAILS (exit 1) when: a character in frame has no identity block or sheet;
a panel has no place block or view; the action is more than one action
(two sentences, ';', 'and then', 'while'); references exceed in-frame
characters + 3 or 6; the lettering layout does not place (no room for a
balloon = fix the staging before art, never shrink the text); or any
prompt text asks the model for words, letters or balloons.
Standard library + Pillow.
"""
import json
import re
import sys
sys.dont_write_bytecode = True   # keep the skill folder clean
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lettering_core as core  # noqa: E402
import letter as letter_cli  # noqa: E402

NO_TEXT = ("No words, letters, numbers, signs, logos, speech balloons, "
           "captions, sound effects or watermarks anywhere in the image.")
MULTI_ACTION = re.compile(r";|\band then\b|\bwhile\b|\bas (he|she|they|it|its|the)\b|\.\s+\S|,\s*then\b", re.I)
ASKS_TEXT = re.compile(r"\b(speech bubble|balloon|caption|says? [\"']|"
                       r"text reading|written|lettering|sfx)\b", re.I)


def build(plan, base):
    fails, outputs = [], []
    lay_path = base / plan.get("layout", "")
    try:
        data = json.loads(lay_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return ["LAYOUT: cannot read %s (%s)" % (lay_path, e)], []
    layout, lf = core.load_layout(data)
    fails += ["LAYOUT: %s" % x for x in lf]
    if lf:
        return fails, []
    pf = core.place(layout)
    fails += ["NO-BALLOON-ROOM: %s (re-stage the panel or split the line "
              "before making art)" % x for x in pf]
    style = str(plan.get("style_lock", "")).strip()
    if len(style.split()) < 8:
        fails.append("STYLE-LOCK: style_lock must be the verbatim block "
                     "from series-lock.md (8+ words)")
    chars, places = plan.get("characters", {}), plan.get("places", {})
    seg = plan.get("segment", "01")
    for pid, spec in (plan.get("panels") or {}).items():
        panel = layout["panels"].get(pid)
        if not panel:
            fails.append("PANEL [%s]: not in the layout" % pid)
            continue
        who = sorted({fc["who"] for fc in layout["faces"]
                      if fc["panel"] == pid} |
                     set(spec.get("in_frame") or []))
        refs = []
        blocks = []
        for w in who:
            c = chars.get(w) or {}
            if len(str(c.get("identity", "")).split()) < 8 or \
                    not c.get("sheet"):
                fails.append("IDENTITY [%s]: %s is in frame but has no "
                             "verbatim identity block (8+ words) and sheet"
                             % (pid, w))
                continue
            blocks.append("%s: %s" % (w, c["identity"]))
            # per-panel view (v1.5.1, iteration-2 finding): a panel may
            # pick a named view from the character's "views" (the back,
            # the side, a costume) or give an exact file in "refs"
            view = (spec.get("views") or {}).get(w)
            ref = (spec.get("refs") or {}).get(w)
            if view is not None:
                vpath = (c.get("views") or {}).get(view)
                if not vpath:
                    fails.append("VIEW-UNKNOWN [%s]: %s has no view %r "
                                 "(views: %s)" % (pid, w, view, ", ".join(
                                     sorted(c.get("views") or {})) or
                                     "none"))
                    continue
                refs.append((vpath, "identity reference for %s (%s view)"
                             % (w, view)))
            elif ref:
                refs.append((ref, "identity reference for %s (panel view)"
                             % w))
            else:
                refs.append((c["sheet"], "identity reference for %s" % w))
        pl = places.get(spec.get("place")) or {}
        if len(str(pl.get("block", "")).split()) < 6 or not pl.get("view"):
            fails.append("PLACE [%s]: place %r needs a verbatim block and "
                         "one view image" % (pid, spec.get("place")))
        else:
            refs.append((pl["view"], "place view: %s" % spec.get("place")))
        for r in spec.get("extra_refs") or []:
            refs.append((r, "extra"))
        cap = min(6, len(who) + 3)
        if len(refs) > cap:
            fails.append("TOO-MANY-REFS [%s]: %d references; cap is in-frame "
                         "characters + 3, max 6 (%d)" % (pid, len(refs), cap))
        action = str(spec.get("action", "")).strip()
        if not action:
            fails.append("ACTION [%s]: one clear action is required" % pid)
        elif MULTI_ACTION.search(action):
            fails.append("ONE-ACTION [%s]: %r holds more than one action; "
                         "split it into two panels" % (pid, action))
        for k in ("shot", "action"):
            if ASKS_TEXT.search(str(spec.get(k, ""))):
                fails.append("ASKS-FOR-TEXT [%s]: %s mentions text or "
                             "balloons; the art must be text-free" % (pid, k))
        x0, y0, x1, y1 = panel["rect"]
        pw, ph = x1 - x0, y1 - y0
        zones = []
        for it in layout["items"]:
            if it.get("panel") != pid or "cx" not in it and "x" not in it:
                continue
            if it.get("kind", "bubble") == "bubble":
                r = core.bubble_rect(it)
            elif it.get("kind") == "sfx":
                continue
            else:
                continue
            zones.append(r)
        zone_words = []
        for r in zones:
            cx = ((r[0] + r[2]) / 2 - x0) / pw
            cy = ((r[1] + r[3]) / 2 - y0) / ph
            h = "left" if cx < .38 else "right" if cx > .62 else "centre"
            v = "top" if cy < .38 else "bottom" if cy > .62 else "middle"
            zone_words.append("%s %s (about %d%% of the width)"
                              % (v, h, round(100 * (r[2] - r[0]) / pw)))
        face_words = []
        for fc in layout["faces"]:
            if fc["panel"] != pid:
                continue
            r = fc["rect"]
            cx = ((r[0] + r[2]) / 2 - x0) / pw
            side = "left" if cx < .4 else "right" if cx > .6 else "centre"
            if fc.get("kind") in ("device", "object"):
                face_words.append("the %s (an object, no face) %s"
                                  % (fc["who"], side))
            else:
                face_words.append("%s's face %s" % (fc["who"], side))
        props = [kc.get("what") for kc in layout["keep"]
                 if kc.get("panel") == pid and kc.get("what")]
        prompt = "\n".join([
            "[STYLE LOCK] " + style,
            "[CHARACTERS] " + (" | ".join(blocks) if blocks else
                               "no people in this panel"),
            "[PLACE] " + str(pl.get("block", "")),
            "[SHOT] %s. One action: %s." % (spec.get("shot", ""),
                                            action.rstrip(".")),
            "[LAYOUT] Follow the attached guide image exactly: %s; panel "
            "aspect %d:%d.%s" % (", ".join(face_words) or "no faces",
                                 pw, ph,
                                 (" Key props, clearly visible where the "
                                  "guide shows them: %s." % "; ".join(props))
                                 if props else ""),
            "[EMPTY ZONES] Keep these areas plain background with no "
            "objects and no faces: %s." % ("; ".join(zone_words) or "none"),
            "[NO TEXT] " + NO_TEXT,
            "[CHECK] Same faces, hair, outfits and heights as the attached "
            "sheets; five fingers per hand; eyelines meet; do not redesign "
            "any character.",
        ])
        stem = "%s-%s" % (seg, pid)
        outputs.append((stem, prompt, refs, zones, panel))
    return fails, (outputs, layout)


def main(argv):
    if len(argv) != 3 or argv[1] != "--out-dir":
        print(__doc__)
        return 2
    src = Path(argv[0])
    try:
        plan = json.loads(src.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print("STOP: cannot read %s (%s)" % (src, e))
        return 1
    fails, res = build(plan, src.parent)
    for f in fails:
        print("FAIL " + str(f))
    if fails:
        print("RESULT: FAIL (%d) - nothing written; fix the plan, not the "
              "prompt" % len(fails))
        return 1
    outputs, layout = res
    out = Path(argv[2])
    out.mkdir(parents=True, exist_ok=True)
    guide = letter_cli.blocking_image(layout)
    from PIL import ImageDraw
    d = ImageDraw.Draw(guide)
    from PIL import Image
    for stem, prompt, refs, zones, panel in outputs:
        for r in zones:          # hatched "keep empty" zone
            x0, y0, x1, y1 = [int(v) for v in r]
            w, h = max(1, x1 - x0), max(1, y1 - y0)
            hatch = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            hd = ImageDraw.Draw(hatch)
            for k in range(-h, w, 18):
                hd.line([(k, h), (k + h, 0)], fill=(60, 90, 170, 255), width=2)
            hd.rectangle([0, 0, w - 1, h - 1], outline=(60, 90, 170, 255),
                         width=3)
            guide.paste(hatch, (x0, y0), hatch)
    for stem, prompt, refs, zones, panel in outputs:
        x0, y0, x1, y1 = [int(v) for v in panel["rect"]]
        guide.crop((x0, y0, x1, y1)).save(out / (stem + ".guide.png"))
        (out / (stem + ".prompt.txt")).write_text(prompt + "\n")
        (out / (stem + ".refs.txt")).write_text(
            "".join("%d. %s - %s\n" % (i + 1, p, why)
                    for i, (p, why) in enumerate(
                        refs + [(stem + ".guide.png", "layout guide")])))
    seg = plan.get("segment", "01")
    (out / ("%s.sample-first.txt" % seg)).write_text(
        "Sample first, then batch:\n"
        "1. Generate ONE panel (the hardest: most faces) from its prompt "
        "and refs.\n"
        "2. python3 scripts/art_check.py baked <panel.png>  (no baked "
        "text or balloon shapes)\n"
        "3. Look at it beside the sheets: same faces, hands, outfits; "
        "empty zones still empty.\n"
        "4. Only then generate the rest. Reject and regenerate a failing "
        "panel; never paint over it.\n")
    print("PASS: %d panel prompts + guides in %s. Generate one sample "
          "panel first (%s.sample-first.txt)." % (len(outputs), out, seg))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
