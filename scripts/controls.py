#!/usr/bin/env python3
"""Series controls: genre presets + custom settings, with plain conflict fails.

Usage:
  python3 scripts/controls.py presets                      # list genre presets
  python3 scripts/controls.py new --genre horror --out controls.json
  python3 scripts/controls.py check controls.json

One file (templates/controls.json shape) holds every knob a series needs:
genre, audience, tone, style, rendering, palette, form, pacing, density,
dialogue, narration, lettering, length, language, rating, ending, camera,
background, character_design, content. A preset fills sensible values for a
genre; the owner overrides any of them. `check` refuses unknown values and
settings that fight each other, and says which two and why, in plain words.

Genre numbers (silent-panel share, words per panel, ending types) are read
from scripts/validate.py GENRE_PROFILES so the two never disagree.
Standard library only.
"""
import json
import sys
sys.dont_write_bytecode = True   # keep the skill folder clean
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate import GENRE_PROFILES, STYLE_LOCKS  # noqa: E402

CHOICES = {
    "audience": {"kids", "teen", "young-adult", "adult", "all-ages"},
    "tone": {"warm", "light", "tense", "dark", "bittersweet", "absurd",
             "wholesome", "eerie", "epic"},
    "style": set(STYLE_LOCKS),
    "rendering": {"flat", "soft-cel", "cel", "painterly", "lineart-tone",
                  "cinematic"},
    "form": {"a-h-scroll", "borderless-cinematic"},
    "pacing": {"fast", "medium", "slow-burn"},
    "density": {"light", "medium", "dense"},
    "dialogue": {"sparse", "natural", "talky"},
    "narration": {"none", "sparse", "voice"},
    "lettering": {"nano-default", "custom"},
    "length": {"short", "indie", "standard", "full-story", "long-drama"},
    "language": {"en", "bn"},
    "rating": {"all-ages", "teen", "mature"},
    "ending": {"danger", "revelation", "dilemma", "interrupted", "twist",
               "emotional", "soft"},
    "camera": {"close-led", "balanced", "wide-led"},
    "background": {"detailed", "simplified", "mood-only"},
    "character_design": {"realistic", "stylised", "chibi", "creature"},
}
FREE_TEXT = ("palette", "content")
# v1.5.1 type kits (scripts/lettering_core.py TYPE_KITS), chosen from the
# nine measured real episodes (references/real-webtoon-typography.md):
# action, fantasy and thriller titles letter in capitals; romance, drama
# and slice-of-life titles mostly in mixed case.
try:                                   # one source of truth for kits/fonts
    import lettering_core as _lc
    TYPE_KITS = tuple(_lc.TYPE_KITS)
    FONT_IDS = tuple(_lc.FONT_LIBRARY)
    FONT_ROLES = tuple(_lc.FONT_ROLES)
except (ImportError, SystemExit):      # pragma: no cover - engine missing
    TYPE_KITS = ("comic-caps", "bold-caps", "comic-mixed", "hand",
                 "classic", "bn-comic")
    FONT_IDS, FONT_ROLES = (), ()
try:                                   # v1.6.0 balloon and caption looks
    import lettering_looks as _ll
    BALLOON_LOOKS = tuple(sorted(_ll.LOOKS))
    CAPTION_LOOKS = tuple(sorted(_ll.CAPTION_LOOKS))
except ImportError:                    # pragma: no cover
    BALLOON_LOOKS, CAPTION_LOOKS = (), ()
# a series default per genre (references/lettering-looks.md); the owner
# may choose any look. glow, neon, dark, veil and impact are for single
# lines where the story changes mode, never a whole series.
SERIES_LOOKS = ("classic", "soft", "borderless", "tint", "gradient",
                "ink", "grey", "retro", "pop")
LOOK_FOR_GENRE = {"romance": "soft", "drama": "soft", "slice": "classic",
                  "comedy": "classic", "mystery": "soft",
                  "action": "classic", "fantasy": "soft",
                  "sci-fi": "soft", "thriller": "borderless",
                  "horror": "borderless", "anime": "classic",
                  "animation": "classic"}
CAPTION_LOOK_FOR_GENRE = {"horror": "dark", "thriller": "dark",
                          "action": "dark", "sci-fi": "dark",
                          "mystery": "dark"}
KIT_FOR_GENRE = {g: "comic-caps" for g in (
    "romance", "drama", "slice", "comedy", "mystery", "action", "fantasy",
    "sci-fi", "thriller", "horror", "anime")}
KIT_FOR_GENRE["animation"] = "hand"
# comic-caps (Kalam Bold capitals, GitHub issue #14: the owner's A/B/C
# pick) is the default for every genre; bold-caps, comic-mixed, hand and
# classic stay available when a series brief asks for another voice.
LENGTH_PANELS = {"short": (8, 20), "indie": (20, 40), "standard": (40, 60),
                 "full-story": (48, 64), "long-drama": (60, 76)}
DENSITY_WORDS = {"light": 4, "medium": 7, "dense": 10}

PRESETS = {
    "romance": dict(tone="bittersweet", rendering="soft-cel", pacing="slow-burn",
                    density="light", dialogue="natural", narration="sparse",
                    ending="interrupted", camera="close-led",
                    background="simplified", character_design="stylised",
                    palette="warm pastels, one accent colour per lead"),
    "action": dict(tone="tense", rendering="cel", pacing="fast", density="light",
                   dialogue="sparse", narration="none", ending="danger",
                   camera="balanced", background="detailed",
                   character_design="stylised",
                   palette="high contrast, hot accents for impacts"),
    "comedy": dict(tone="absurd", rendering="flat", pacing="fast",
                   density="medium", dialogue="natural", narration="sparse",
                   ending="soft", camera="balanced", background="simplified",
                   character_design="chibi", palette="bright, flat fills"),
    "horror": dict(tone="eerie", rendering="lineart-tone", pacing="slow-burn",
                   density="light", dialogue="sparse", narration="sparse",
                   ending="revelation", camera="close-led", background="mood-only",
                   character_design="realistic",
                   palette="desaturated, one sick accent"),
    "drama": dict(tone="bittersweet", rendering="soft-cel", pacing="medium",
                  density="medium", dialogue="natural", narration="voice",
                  ending="dilemma", camera="close-led", background="detailed",
                  character_design="realistic", palette="natural light, muted"),
    "slice": dict(tone="wholesome", rendering="flat", pacing="slow-burn",
                  density="light", dialogue="natural", narration="sparse",
                  ending="soft", camera="balanced", background="detailed",
                  character_design="stylised", palette="soft daylight"),
    "fantasy": dict(tone="epic", rendering="painterly", pacing="medium",
                    density="medium", dialogue="natural", narration="voice",
                    ending="revelation", camera="wide-led",
                    background="detailed", character_design="stylised",
                    palette="rich, glowing magic accents"),
    "sci-fi": dict(tone="tense", rendering="cel", pacing="medium",
                   density="medium", dialogue="natural", narration="sparse",
                   ending="twist", camera="balanced", background="detailed",
                   character_design="stylised",
                   palette="cool blues, warning amber"),
    "anime": dict(tone="light", rendering="cel", pacing="fast", density="medium",
                  dialogue="natural", narration="sparse", ending="revelation",
                  camera="close-led", background="simplified",
                  character_design="stylised", palette="clean saturated cel"),
    "animation": dict(tone="warm", rendering="flat", pacing="fast",
                      density="light", dialogue="sparse", narration="none",
                      ending="soft", camera="balanced", background="simplified",
                      character_design="creature", palette="bright, rounded"),
    "thriller": dict(tone="tense", rendering="cinematic", pacing="fast",
                     density="light", dialogue="sparse", narration="sparse",
                     ending="danger", camera="close-led", background="detailed",
                     character_design="realistic",
                     palette="night blues, one red accent"),
    "mystery": dict(tone="eerie", rendering="soft-cel", pacing="medium",
                    density="medium", dialogue="natural", narration="voice",
                    ending="revelation", camera="balanced",
                    background="detailed", character_design="realistic",
                    palette="muted, lamplight pools"),
}
STYLE_FOR = {"flat": "flat", "soft-cel": "cel", "cel": "cel",
             "painterly": "painterly", "lineart-tone": "manhwa",
             "cinematic": "cinematic"}


def new(genre):
    if genre not in PRESETS:
        raise SystemExit("STOP: unknown genre %r; presets: %s"
                         % (genre, ", ".join(sorted(PRESETS))))
    c = {"genre": genre, "audience": "young-adult", "style":
         STYLE_FOR[PRESETS[genre]["rendering"]], "form": "a-h-scroll",
         "lettering": "nano-default", "length": "indie", "language": "en",
         "rating": "teen", "content": "no gore, no sexual content"}
    c.update(PRESETS[genre])
    c["type_kit"] = KIT_FOR_GENRE.get(genre, "comic-mixed")
    c["balloon_look"] = LOOK_FOR_GENRE.get(genre, "classic")
    c["caption_look"] = CAPTION_LOOK_FOR_GENRE.get(genre, "paper")
    c["preset"] = genre
    c["overrides"] = {}
    return c


def check(c):
    f = []
    g = c.get("genre")
    if g not in GENRE_PROFILES:
        f.append("GENRE: %r is not a known genre (%s). For a mix, pick the "
                 "genre episode 1 delivers and add the rest as flavour in "
                 "'content'." % (g, ", ".join(sorted(GENRE_PROFILES))))
    for k, allowed in CHOICES.items():
        if k not in c:
            f.append("MISSING: %s is not set (allowed: %s)"
                     % (k, ", ".join(sorted(allowed))))
        elif c[k] not in allowed:
            f.append("VALUE: %s=%r is not allowed (allowed: %s)"
                     % (k, c[k], ", ".join(sorted(allowed))))
    for k in FREE_TEXT:
        if not str(c.get(k, "")).strip():
            f.append("MISSING: %s needs a short description" % k)
    kit = c.get("type_kit")
    if kit is not None and kit not in TYPE_KITS:
        f.append("VALUE: type_kit=%r is not allowed (allowed: %s)"
                 % (kit, ", ".join(TYPE_KITS)))
    elif kit == "bn-comic" and c.get("language") != "bn":
        f.append("CONFLICT type_kit=bn-comic + language=%s: the Bangla kit "
                 "letters Bangla; use comic-mixed or comic-caps"
                 % c.get("language"))
    elif kit and kit != "bn-comic" and c.get("language") == "bn":
        f.append("CONFLICT type_kit=%s + language=bn: Bangla story text "
                 "needs the Bangla kit bn-comic (plate 21)" % kit)
    bl = c.get("balloon_look")
    if bl is not None and BALLOON_LOOKS:
        if bl not in BALLOON_LOOKS:
            f.append("VALUE: balloon_look=%r is not a look (allowed: %s)"
                     % (bl, ", ".join(BALLOON_LOOKS)))
        elif bl not in SERIES_LOOKS:
            f.append("CONFLICT balloon_look=%s: %s is for single lines "
                     "where the story changes mode (set look on the line); "
                     "a series look is one of %s" % (bl, bl,
                                                     ", ".join(SERIES_LOOKS)))
    cl = c.get("caption_look")
    if cl is not None and CAPTION_LOOKS and cl not in CAPTION_LOOKS:
        f.append("VALUE: caption_look=%r is not a look (allowed: %s)"
                 % (cl, ", ".join(CAPTION_LOOKS)))
    fonts = c.get("fonts") or {}
    if not isinstance(fonts, dict):
        f.append("VALUE: fonts must be an object {role: font id}")
        fonts = {}
    for role, fid in fonts.items():
        if FONT_ROLES and role not in FONT_ROLES:
            f.append("VALUE: fonts role %r is not a font role (allowed: %s)"
                     % (role, ", ".join(FONT_ROLES)))
        if FONT_IDS and fid not in FONT_IDS:
            f.append("VALUE: fonts[%s]=%r is not a bundled font (see "
                     "references/font-library.md)" % (role, fid))
    if "gutter_balloons" in c and not isinstance(c["gutter_balloons"], bool):
        f.append("VALUE: gutter_balloons must be true or false")
    if f:
        return f
    prof = GENRE_PROFILES[g]
    # plain conflicts, each naming both settings
    if c["ending"] not in prof["endings"]:
        f.append("CONFLICT genre=%s + ending=%s: this genre's readers expect "
                 "%s; pick one of those or record an adaptation note"
                 % (g, c["ending"], ", ".join(sorted(prof["endings"]))))
    if c["audience"] == "kids" and c["rating"] == "mature":
        f.append("CONFLICT audience=kids + rating=mature: a kids' series "
                 "cannot carry a mature rating")
    if c["rating"] == "all-ages" and any(w in c["content"].lower() for w in
                                          ("gore", "graphic", "sexual")) \
            and not any(w in c["content"].lower() for w in ("no gore",
                                                             "no sexual",
                                                             "no graphic")):
        f.append("CONFLICT rating=all-ages + content=%r: remove graphic or "
                 "sexual content or raise the rating" % c["content"])
    if c["density"] == "dense" and c["dialogue"] == "talky":
        f.append("CONFLICT density=dense + dialogue=talky: at phone width "
                 "that overloads panels (readability wins); drop one to "
                 "medium/natural")
    words = DENSITY_WORDS[c["density"]]
    if words > prof["max_words_per_panel"]:
        f.append("CONFLICT density=%s (%d words/panel) + genre=%s (max %d): "
                 "lower the density" % (c["density"], words, g,
                                        prof["max_words_per_panel"]))
    if c["pacing"] == "slow-burn" and c["length"] == "short":
        f.append("CONFLICT pacing=slow-burn + length=short: a slow burn "
                 "needs room; use indie or longer, or fast/medium pacing")
    if c["rendering"] == "flat" and c["style"] in ("painterly", "cinematic"):
        f.append("CONFLICT rendering=flat + style=%s: pick one look; drift "
                 "between them is banned" % c["style"])
    if c["rendering"] == "painterly" and c["style"] in ("flat", "minimal"):
        f.append("CONFLICT rendering=painterly + style=%s: pick one look"
                 % c["style"])
    if c["narration"] == "none" and c["pacing"] == "slow-burn" \
            and c["dialogue"] == "sparse":
        f.append("CONFLICT narration=none + dialogue=sparse + "
                 "pacing=slow-burn: with no words and slow pacing the "
                 "reader cannot follow who wants what; allow sparse narration")
    if c["language"] == "bn" and c["lettering"] == "custom" and \
            not c.get("bn_fonts_ok"):
        f.append("CONFLICT language=bn + lettering=custom: custom Bangla "
                 "fonts must pass the conjunct proof (plate 21); set "
                 "bn_fonts_ok only after it passes, or use nano-default, "
                 "which bundles Atma / Hind Siliguri / Noto Sans Bengali "
                 "/ Baloo Da 2")
    if c["character_design"] == "chibi" and c["tone"] in ("dark", "eerie") \
            and g != "comedy":
        f.append("CONFLICT character_design=chibi + tone=%s: chibi reads as "
                 "comic relief; keep it to gag panels or change the tone"
                 % c["tone"])
    return f


def main(argv):
    if not argv or argv[0] not in ("presets", "new", "check"):
        print(__doc__)
        return 2
    if argv[0] == "presets":
        for g in sorted(PRESETS):
            p = PRESETS[g]
            print("%-10s tone=%s rendering=%s pacing=%s ending=%s"
                  % (g, p["tone"], p["rendering"], p["pacing"], p["ending"]))
        return 0
    if argv[0] == "new":
        genre = argv[argv.index("--genre") + 1] if "--genre" in argv else ""
        out = Path(argv[argv.index("--out") + 1]) if "--out" in argv \
            else Path("controls.json")
        if out.exists():
            print("STOP: %s exists; nothing was overwritten." % out)
            return 1
        out.write_text(json.dumps(new(genre), indent=2) + "\n")
        print("Wrote %s from the %s preset; change any value, then run "
              "check." % (out, genre))
        return 0
    try:
        c = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    except (OSError, ValueError, IndexError) as e:
        print("STOP: cannot read controls file (%s)" % e)
        return 1
    fails = check(c)
    for x in fails:
        print("FAIL " + x)
    print("RESULT: %s (%d failures)" % ("FAIL" if fails else "PASS",
                                          len(fails)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
