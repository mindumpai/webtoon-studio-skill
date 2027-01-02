"""Owner-screenshot hard gates: gutter/clipped/overlap/black/spiky/
detached-tail/text-on-prop/narration-mismatch must FAIL by name;
good Nano-style plan PASSes."""
import copy, json, shutil, sys, tempfile, unittest
from pathlib import Path
REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from validate import validate_series
import lettering_render
GOOD = REPO/"examples"/"dry-test-fresh-profile"/"segment-plan-good.json"

def panels(plan):
    return [p for s in plan["segments"] for p in s["panels_detail"]]
def first_bubble(plan):
    for p in panels(plan):
        if p.get("bubbles"): return p, p["bubbles"][0]
def first_caption(plan):
    for p in panels(plan):
        if isinstance(p.get("caption"), dict): return p, p["caption"]

class HardGates(unittest.TestCase):
    def fails(self, mutate):
        plan = json.loads(GOOD.read_text()); mutate(plan)
        tmp = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, tmp)
        (tmp/"webtoon").mkdir(); (tmp/"webtoon"/"01.webp").write_bytes(b"artifact"*20)
        path = tmp/"plan.json"; path.write_text(json.dumps(plan))
        return "\n".join(validate_series(path).failures)
    def check(self, mutate, word):
        self.assertIn(word, self.fails(mutate))
    def test_good_passes(self):
        self.assertEqual("", self.fails(lambda p: None))
    def test_gutter_bubble(self):
        self.check(lambda p: first_bubble(p)[1].update(placement="gutter-above"), "GUTTER BUBBLE FAIL")
    def test_straddle_clipped(self):
        self.check(lambda p: first_bubble(p)[1].update(placement="straddle-top", in_panel_pct=60), "CLIPPED/GUTTER")
    def test_far_speaker_long_tail(self):
        self.check(lambda p: first_bubble(p)[1].update(speaker_distance_px=400, tail_length_px=180), "speaker_distance_px")
    def test_black_fill_no_lock(self):
        def m(p):
            b = first_bubble(p)[1]; b.update(register="despair", type="black-fuzzy", fill="black")
            p["lettering"]["register_locks"] = []
        self.check(m, "no series LOCK")
    def test_spiky_no_lock(self):
        def m(p):
            # v1.5.0: shout needs no lock (engine + SKILL.md agree); the
            # spiky register that still needs one is urgent thought
            b = first_bubble(p)[1]; b.update(register="urgent-thought", type="spike-rim")
            p["lettering"]["register_locks"] = []
        self.check(m, "no series LOCK")
    def test_detached_tail(self):
        self.check(lambda p: first_bubble(p)[1].update(tail_connected=False), "DETACHED TAIL FAIL")
    def test_overlap(self):
        def m(p):
            for panel in panels(p):
                if len(panel.get("bubbles") or []) > 1:
                    panel["bubbles"][1]["x"] = panel["bubbles"][0]["x"]
                    panel["bubbles"][1]["y"] = panel["bubbles"][0]["y"]; return
            panel, b = first_bubble(p); panel["bubbles"].append(copy.deepcopy(b))
        self.check(m, "BUBBLE OVERLAP FAIL")
    def test_text_on_prop_caption(self):
        self.check(lambda p: first_caption(p)[1].update(text_on_prop=True), "TEXT-ON-PROP FAIL")
    def test_narration_mismatch(self):
        self.check(lambda p: first_caption(p)[1].update(caption_beat_id="P999"), "NARRATION MISMATCH FAIL")
    def test_narration_audit_missing(self):
        self.check(lambda p: first_caption(p)[1].pop("caption_audit"), "NARRATION AUDIT FAIL")
    def test_caption_repetition(self):
        def m(p):
            src_panel, src = first_caption(p)
            for panel in panels(p):
                if panel is not src_panel and panel.get("type") != "H":
                    c = copy.deepcopy(src); c["caption_beat_id"] = panel["id"]
                    c["panel_beat_id"] = panel["id"]; panel["caption"] = c; break
        self.check(m, "CAPTION REPETITION FAIL")

class RenderGates(unittest.TestCase):
    def plan(self, item, **kw):
        d = {"canvas": {"w": 800, "h": 1000},
             "panel": {"x": 0, "y": 100, "w": 800, "h": 700},
             "font": {"family": "Patrick Hand", "size": 36},
             "items": [item]}; d.update(kw)
        tmp = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, tmp)
        f = tmp/"plan.json"; f.write_text(json.dumps(d)); return str(f)
    def base(self, **kw):
        b = {"kind": "bubble", "shape": "oval", "text": "Stay here.",
             "x": 200, "y": 160, "w": 360, "h": 130, "reading_order": 1,
             "tail": {"to_x": 380, "to_y": 360, "tip_gap_px": 24}}
        b.update(kw); return b
    def test_good_render_passes(self):
        data, err = lettering_render.load_plan(self.plan(self.base()))
        self.assertIsNone(err); self.assertIsNotNone(data)
    def test_gutter_render_fails(self):
        _, err = lettering_render.load_plan(self.plan(self.base(y=0)))
        self.assertIn("CLIPPED/GUTTER", err)
    def test_black_render_fails(self):
        _, err = lettering_render.load_plan(self.plan(self.base(shape="black-fuzzy")))
        self.assertIn("register_locks", err)
    def test_overlap_render_fails(self):
        d = {"canvas": {"w": 800, "h": 1000}, "panel": {"x": 0, "y": 0, "w": 800, "h": 900},
             "font": {"size": 36}, "items": [self.base(), self.base(text="No.")]}
        tmp = Path(tempfile.mkdtemp()); f = tmp/"p.json"; f.write_text(json.dumps(d))
        _, err = lettering_render.load_plan(str(f)); self.assertIn("OVERLAP", err)
    def test_bundled_fonts_exist_with_licences(self):
        for fam in ("patrickhand", "comicneue", "bangers", "kalam",
                    "hindsiliguri", "notosansbengali", "balooda2", "sourceserif4"):
            d = REPO/"assets"/"fonts"/fam
            self.assertTrue((d/"OFL.txt").is_file(), fam)
            self.assertTrue(any(d.glob("*.ttf")), fam)
            self.assertIn("SIL Open Font License", (d/"OFL.txt").read_text()[:2000])

if __name__ == "__main__":
    unittest.main()
