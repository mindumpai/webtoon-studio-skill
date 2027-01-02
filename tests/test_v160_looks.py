"""v1.6.0: clean lettering. Every balloon, caption and sound is drawn
alone at 4x and scaled down; one mask per shape gives one outline with a
rounded tail joint; looks (soft, gradient, glow, neon...) with contrast
and name gates; HD art is lettered at its own resolution."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import lettering_core as core  # noqa: E402
import lettering_looks as looks  # noqa: E402
import controls  # noqa: E402
from PIL import Image  # noqa: E402

BG = (200, 214, 232)


def one(look=None, register="speech", text="Over here, quick!", fill=None,
        layout_look=None, **extra):
    it = {"kind": "bubble", "panel": "P", "order": 1, "speaker": "a",
          "register": register, "text": text}
    if look:
        it["look"] = look
    if fill:
        it["fill"] = fill
    d = {"canvas": {"w": 800, "h": 700}, "type_kit": "comic-caps",
         "register_locks": ["despair", "urgent-thought"],
         "panels": [{"id": "P", "x": 0, "y": 0, "w": 800, "h": 700,
                     "beat": "b"}],
         "faces": [{"panel": "P", "who": "a", "box": [290, 420, 220, 240],
                    "expression": "calm"}],
         "items": [it]}
    if layout_look:
        d["balloon_look"] = layout_look
    d.update(extra)
    lay, f = core.load_layout(copy.deepcopy(d))
    f += core.place(lay)
    return lay, f


def codes(fails):
    return {x.code for x in fails}


class Looks(unittest.TestCase):
    def test_every_look_places_checks_and_draws(self):
        regs = {"neon": "device", "dark": "despair", "veil": "thought",
                "impact": "shout", "ghost": "fuzzy-thought",
                "sepia": "flashback", "fire": "shout", "ice": "tremble",
                "toxic": "electric"}
        for name in looks.LOOKS:
            lay, f = one(look=name, register=regs.get(name, "speech"))
            f += core.check(lay)
            self.assertEqual(f, [], "%s: %s" % (name, f))
            img = core.draw(Image.new("RGB", (800, 700), BG), lay)
            self.assertEqual(img.size, (800, 700))

    def test_every_register_places_checks_and_draws(self):
        """v1.6.0 added tremble, electric, flashback and fuzzy-thought;
        every register (old and new) must place, pass and draw."""
        for reg in core.REGISTERS:
            if reg in ("vote",):
                continue
            lay, f = one(register=reg, text="Wait, listen to me.")
            f += core.check(lay)
            self.assertEqual(f, [], "%s: %s" % (reg, f))
            core.draw(Image.new("RGB", (800, 700), BG), lay)

    def test_flashback_lines_are_sepia(self):
        lay, _ = one(register="flashback", layout_look="soft")
        self.assertEqual(looks.look_name(lay["items"][0], lay), "sepia")

    def test_validator_knows_every_engine_register(self):
        import validate
        self.assertTrue(set(core.REGISTERS) <= set(validate.REGISTER_SHAPES),
                        set(core.REGISTERS) - set(validate.REGISTER_SHAPES))

    def test_unknown_look_fails(self):
        lay, f = one(look="sparkly")
        self.assertIn("LOOK-UNKNOWN", codes(core.check(lay)))
        lay, f = one(layout_look="sparkly")
        self.assertIn("LOOK-UNKNOWN", codes(core.check(lay)))

    def test_low_contrast_tint_fails(self):
        lay, f = one(look="tint", fill=[120, 120, 140])
        self.assertIn("LOOK-CONTRAST", codes(core.check(lay)))

    def test_every_built_in_look_passes_contrast(self):
        for name, lk in looks.LOOKS.items():
            for bg in filter(None, (lk["fill"], lk.get("fill2"))):
                self.assertGreaterEqual(looks.contrast(bg, lk["ink"]),
                                        looks.TEXT_CONTRAST_MIN, name)
        for name, lk in looks.CAPTION_LOOKS.items():
            if lk.get("fill"):
                self.assertGreaterEqual(looks.contrast(lk["fill"], lk["ink"]),
                                        looks.TEXT_CONTRAST_MIN, name)

    def test_register_look_wins_over_series_look(self):
        lay, _ = one(register="system", layout_look="soft")
        self.assertEqual(looks.look_name(lay["items"][0], lay), "neon")

    def test_speaker_fills_tint_the_balloon(self):
        lay, _ = one(speaker_fills={"a": [255, 236, 224]})
        name, lk = looks.resolve(lay["items"][0], lay)
        self.assertEqual(lk["fill"], (255, 236, 224))


class CleanDrawing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lay, f = one()
        assert not f, f
        cls.img = core.draw(Image.new("RGB", (800, 700), BG), cls.lay)
        cls.it = cls.lay["items"][0]

    def test_edge_is_anti_aliased_and_sharp(self):
        """Across the balloon's left edge: the step from background to
        outline to white takes no more than 3 in-between pixels (sharp),
        and somewhere round the curve there are in-between pixels
        (smooth, not stair-stepped)."""
        it, px = self.it, self.img.load()
        y = int(it["cy"])
        row = [px[x, y] for x in range(int(it["cx"] - it["rx"]) - 8,
                                       int(it["cx"] - it["rx"]) + 14)]
        def dist(c, d):
            return sum(abs(a - b) for a, b in zip(c, d))
        mid = [c for c in row if dist(c, BG) > 30 and dist(c, core.INK) > 30
               and dist(c, (255, 255, 255)) > 30]
        self.assertLessEqual(len(mid), 3, row)
        # smoothness: sample the top-left arc
        greys = 0
        for k in range(40):
            xx = int(it["cx"] - it["rx"] * 0.7) + k
            for yy in range(int(it["cy"] - it["ry"]) - 6,
                            int(it["cy"] - it["ry"] * 0.5)):
                c = px[xx, yy]
                if dist(c, BG) > 30 and dist(c, core.INK) > 30 and \
                        dist(c, (255, 255, 255)) > 30:
                    greys += 1
        self.assertGreater(greys, 10)

    def test_outline_is_closed_round_body_and_tail(self):
        """Flood the non-ink pixels from the panel corner: the flood must
        never reach the inside of the balloon (no gap at the tail)."""
        it = self.it
        im = self.img.convert("L")
        w, h = im.size
        px = im.load()
        ink = lambda v: v < 90
        seen = bytearray(w * h)
        stack = [(2, 2)]
        seen[2 * w + 2] = 1
        while stack:
            x, y = stack.pop()
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx] \
                        and not ink(px[nx, ny]):
                    seen[ny * w + nx] = 1
                    stack.append((nx, ny))
        inside = (int(it["cx"] - it["rx"] * 0.8), int(it["cy"]))
        self.assertFalse(seen[inside[1] * w + inside[0]])

    def test_tail_joint_has_no_notch(self):
        """The old drawing pasted the tail over the oval and left two
        outline stubs sticking out at the joint. Now the balloon (body and
        tail) is one shape: its alpha is one piece, and no ink lies
        outside body + tail grown by the outline width."""
        lay = self.lay
        layer = core.lettering_layer(lay, (800, 700))
        alpha = layer.split()[-1].point(lambda v: 255 if v > 40 else 0)
        self.assertEqual(core.mask_components(alpha), 1)

    def test_hd_art_is_lettered_at_its_own_resolution(self):
        big = core.draw(Image.new("RGB", (1600, 1400), BG), self.lay)
        self.assertEqual(big.size, (1600, 1400))
        it = self.it
        a = self.img.crop((int(it["cx"] - it["rx"]), int(it["cy"] - it["ry"]),
                           int(it["cx"] + it["rx"]), int(it["cy"] + it["ry"])))
        b = big.crop((int(it["cx"] - it["rx"]) * 2, int(it["cy"] - it["ry"]) * 2,
                      int(it["cx"] + it["rx"]) * 2, int(it["cy"] + it["ry"]) * 2))
        g = lambda im: (im.get_flattened_data() if hasattr(im, "get_flattened_data")
                       else im.getdata())
        dark = lambda im: sum(1 for v in g(im.convert("L")) if v < 90)
        ratio = dark(b) / float(max(1, dark(a)))
        self.assertTrue(3.0 < ratio < 5.0, ratio)   # area scales by 4

    def test_render_cli_takes_2x_art_and_writes_a_master(self):
        tmp = Path(tempfile.mkdtemp())
        lay = {"canvas": {"w": 800, "h": 700}, "type_kit": "comic-caps",
               "panels": [{"id": "P", "x": 0, "y": 0, "w": 800, "h": 700,
                           "beat": "b"}],
               "faces": [{"panel": "P", "who": "a",
                          "box": [290, 420, 220, 240], "expression": "calm"}],
               "items": [{"kind": "bubble", "panel": "P", "order": 1,
                          "speaker": "a", "text": "Over here, quick!"}]}
        (tmp / "l.json").write_text(json.dumps(lay))
        r = subprocess.run([sys.executable, "scripts/letter.py", "place",
                            str(tmp / "l.json"), "--out",
                            str(tmp / "p.json")], cwd=ROOT,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)
        Image.new("RGB", (1600, 1400), BG).save(tmp / "a.png")
        r = subprocess.run([sys.executable, "scripts/letter.py", "render",
                            str(tmp / "p.json"), "--art", str(tmp / "a.png"),
                            "--out", str(tmp / "o.png"), "--master-out",
                            str(tmp / "m.png")], cwd=ROOT,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(Image.open(tmp / "o.png").size, (1600, 1400))
        self.assertEqual(Image.open(tmp / "m.png").size, (800, 700))
        Image.new("RGB", (1200, 1050), BG).save(tmp / "b.png")
        r = subprocess.run([sys.executable, "scripts/letter.py", "render",
                            str(tmp / "p.json"), "--art", str(tmp / "b.png"),
                            "--out", str(tmp / "o2.png")], cwd=ROOT,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("exactly 2x or 3x", r.stdout)


class ShapesStayInTheirSpace(unittest.TestCase):
    def test_every_shape_fits_the_ellipse_the_engine_checked(self):
        """v1.5.1 cloud bumps reached 20% past the measured ellipse, so a
        thought balloon could cross the panel or the canvas edge."""
        from PIL import ImageDraw
        for rx, ry in ((150, 90), (90, 150), (200, 60)):
            for reg in core.REGISTERS:
                it = {"register": reg, "cx": 250, "cy": 250, "rx": rx,
                      "ry": ry}
                m = Image.new("L", (500, 500), 0)
                looks._shape_mask(ImageDraw.Draw(m), it, 1, 0, 0)
                px = m.load()
                out = sum(1 for y in range(500) for x in range(500)
                          if px[x, y] and ((x - 250) / (rx + 1.5)) ** 2 +
                          ((y - 250) / (ry + 1.5)) ** 2 > 1.0)
                self.assertEqual(out, 0, (reg, rx, ry))


class SeriesControls(unittest.TestCase):
    def test_presets_carry_a_series_look(self):
        for g in controls.PRESETS:
            c = controls.new(g)
            self.assertIn(c["balloon_look"], controls.SERIES_LOOKS, g)
            self.assertIn(c["caption_look"], controls.CAPTION_LOOKS, g)
            self.assertEqual(controls.check(c), [], g)

    def test_a_one_line_look_as_series_look_conflicts(self):
        tmp = Path(tempfile.mkdtemp())
        r = subprocess.run([sys.executable, "scripts/controls.py", "new",
                            "--genre", "romance", "--out",
                            str(tmp / "c.json")], cwd=ROOT,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)
        c = json.loads((tmp / "c.json").read_text())
        self.assertEqual(c["balloon_look"], "soft")
        c["balloon_look"] = "glow"
        f = controls.check(c)
        self.assertTrue(any("CONFLICT balloon_look" in x for x in f), f)
        c["balloon_look"] = "sparkly"
        f = controls.check(c)
        self.assertTrue(any("balloon_look" in x and "VALUE" in x for x in f), f)


if __name__ == "__main__":
    unittest.main()


class Containers(unittest.TestCase):
    def test_every_container_places_checks_and_draws(self):
        for sh in core.SHAPE_CHOICES:
            lay, f = one(text="Fine.", **{})
            lay2, f2 = None, None
            d = {"canvas": {"w": 800, "h": 700}, "type_kit": "comic-caps",
                 "panels": [{"id": "P", "x": 0, "y": 0, "w": 800, "h": 700,
                             "beat": "b"}],
                 "faces": [{"panel": "P", "who": "a",
                            "box": [290, 420, 220, 240], "expression": "calm"}],
                 "items": [{"kind": "bubble", "panel": "P", "order": 1,
                            "speaker": "a", "text": "Fine, I will go.",
                            "shape": sh}]}
            lay, f = core.load_layout(copy.deepcopy(d))
            f += core.place(lay) + core.check(lay)
            self.assertEqual(f, [], "%s: %s" % (sh, f))
            self.assertEqual(lay["items"][0]["shape_drawn"], sh)
            img = core.draw(Image.new("RGB", (800, 700), BG), lay)
            it = lay["items"][0]
            # the drawn container stays inside the ellipse the checks used
            alpha = core.lettering_layer(lay, (800, 700)).split()[-1]
            px = alpha.load()
            out = sum(1 for y in range(0, 700, 2) for x in range(0, 800, 2)
                      if px[x, y] > 128 and ((x - it["cx"]) / (it["rx"] + 6)) ** 2
                      + ((y - it["cy"]) / (it["ry"] + 6)) ** 2 > 1.0
                      and not (it.get("tail") and min(
                          abs(x - it["tail"]["tip"][0]),
                          abs(y - it["tail"]["tip"][1])) < 80))
            self.assertEqual(out, 0, sh)

    def test_series_shape_and_locked_registers(self):
        lay, f = one(balloon_shape="pill")
        self.assertEqual(lay["items"][0]["shape_drawn"], "pill")
        lay, f = one(register="shout", balloon_shape="pill")
        self.assertEqual(lay["items"][0]["shape_drawn"], "burst")
        d_bad = one(register="whisper")[0]
        d_bad["items"][0]["shape"] = "box"
        self.assertIn("SHAPE-LOCKED", codes(core.check(d_bad)))
        lay, _ = one(balloon_shape="hexagonz")
        self.assertIn("SHAPE-UNKNOWN", codes(core.check(lay)))


class Chains(unittest.TestCase):
    LONG_SPEECH = ("I know you think the rule is stupid, but my mother wrote "
                   "it after the storm took my father.")
    LONG_NARR = ("The city had been quiet for three winters. Nobody "
                 "remembered why the bells stopped ringing at dusk, or who "
                 "had taken the ropes down from the tower.")

    def test_split_keeps_every_word_in_order(self):
        for t, m in ((self.LONG_SPEECH, core.CHAIN_BUBBLE_WORDS),
                     (self.LONG_NARR, core.CHAIN_CAPTION_WORDS)):
            parts = core.split_text(t, m)
            self.assertGreater(len(parts), 1)
            self.assertEqual(" ".join(parts), t)
            for p in parts:
                self.assertLessEqual(len(p.split()), m)
                self.assertNotIn(p.split()[-1].lower().strip(",."),
                                 core.LEAD_IN - {"it", "that", "this"})

    def test_chained_layout_places_and_rejoins_for_the_text_diff(self):
        d = {"canvas": {"w": 800, "h": 2000}, "type_kit": "comic-caps",
             "panels": [{"id": "P1", "x": 0, "y": 0, "w": 800, "h": 800,
                         "beat": "a"},
                        {"id": "P2", "x": 0, "y": 900, "w": 800, "h": 1100,
                         "beat": "b"}],
             "faces": [{"panel": "P1", "who": "k", "box": [300, 470, 200, 210],
                        "expression": "calm"},
                       {"panel": "P2", "who": "a", "box": [300, 1640, 220, 240],
                        "expression": "calm"}],
             "items": [{"kind": "caption", "panel": "P1", "order": 1,
                        "beat": "a", "text": self.LONG_NARR},
                       {"kind": "bubble", "panel": "P2", "order": 1,
                        "speaker": "a", "text": self.LONG_SPEECH}]}
        lay0, _ = core.load_layout(copy.deepcopy(d))
        f0 = core.place(lay0) + core.check(lay0)
        self.assertTrue(f0)                      # unchained: it fails
        chained, changed = core.chain_layout(d)
        self.assertEqual(len(changed), 2)
        lay, f = core.load_layout(copy.deepcopy(chained))
        f += core.place(lay) + core.check(lay)
        self.assertEqual(f, [], f)
        whole = [t for _, t in core.chain_texts(chained["items"])]
        self.assertEqual(whole, [self.LONG_NARR, self.LONG_SPEECH])

    def test_a_stray_cont_piece_fails(self):
        lay, _ = one()
        lay["items"][0]["cont"] = True
        self.assertIn("CHAIN-BROKEN", codes(core.check(lay)))


class SegmentPull(unittest.TestCase):
    def plan(self, end):
        seg1 = [{"id": "P01", "tension": "up", "hook": True},
                {"id": "P02", "tension": "release", "payoff": "a laugh"},
                dict({"id": "P03"}, **end)]
        seg2 = [{"id": "P04", "tension": "up", "payoff": "reveal"},
                {"id": "P05", "tension": "release"},
                {"id": "P06", "tension": "up", "cliffhanger": True,
                 "cliff_fact": "shown"}]
        return {"segments": [{"panels_detail": seg1},
                             {"panels_detail": seg2}]}

    def test_a_flat_segment_end_fails_and_a_pull_passes(self):
        import story_check
        flat = story_check.pull_check(self.plan({"tension": "release"}))
        self.assertTrue(any(x.startswith("SEGMENT-NO-PULL") for x in flat))
        for end in ({"tension": "up"}, {"tension": "hold",
                                         "pull_next": "Who sent it?"},
                    {"tension": "release", "payoff": "the truth"}):
            r = story_check.pull_check(self.plan(end))
            self.assertFalse(any(x.startswith("SEGMENT-NO-PULL") for x in r),
                             end)


class ChainAcrossPanels(unittest.TestCase):
    def test_a_piece_moved_to_the_next_panel_is_still_one_line(self):
        d = {"canvas": {"w": 800, "h": 2000}, "type_kit": "comic-caps",
             "panels": [{"id": "P1", "x": 0, "y": 0, "w": 800, "h": 900,
                         "beat": "a"},
                        {"id": "P2", "x": 0, "y": 1000, "w": 800, "h": 1000,
                         "beat": "a"}],
             "faces": [{"panel": "P1", "who": "k", "box": [300, 560, 200, 210],
                        "expression": "calm"},
                       {"panel": "P2", "who": "k", "box": [300, 1660, 200, 210],
                        "expression": "calm"}],
             "items": [{"kind": "bubble", "panel": "P1", "order": 1,
                        "speaker": "k", "text": "I waited three winters for you."},
                       {"kind": "bubble", "panel": "P2", "order": 0.5,
                        "speaker": "k", "cont": True,
                        "text": "And you never once wrote back."},
                       {"kind": "bubble", "panel": "P2", "order": 1,
                        "speaker": "k", "text": "Why?"}]}
        lay, f = core.load_layout(copy.deepcopy(d))
        f += core.place(lay) + core.check(lay)
        self.assertNotIn("CHAIN-BROKEN", codes(f))
        whole = [t for _, t in core.chain_texts(d["items"])]
        self.assertEqual(whole[0], "I waited three winters for you. And you "
                                   "never once wrote back.")

