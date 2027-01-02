#!/usr/bin/env python3
"""Every allowed value of the plan, layout and controls fields, read
from the code that checks them, written as references/field-values.md.

Usage:
  python3 scripts/field_values.py            # print the reference
  python3 scripts/field_values.py --write    # rewrite the file
  python3 scripts/field_values.py --check    # FAIL if the file is stale

v1.5.1 (gap 10): some values were documented only inside validator
errors. This page is generated from the live constants, and a test
fails if it drifts from the code.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import controls  # noqa: E402
import lettering_core as core  # noqa: E402
import validate as v  # noqa: E402

OUT = HERE.parent / "references" / "field-values.md"


def _vals(xs):
    return ", ".join("`%s`" % x for x in (sorted(xs) if isinstance(
        xs, (set, frozenset)) else xs))


def build():
    rows = []
    add = rows.append
    add("# Field values (generated: do not edit by hand)\n")
    add("Every allowed value below is read from the code that checks it "
        "(`scripts/field_values.py` writes this page; a test fails when "
        "the page and the code disagree). Use these exact spellings.\n")
    add("## Lettering layout (`lettering/NN.layout.json`, "
        "`scripts/letter.py`)\n")
    add("| Field | Allowed values | Notes |")
    add("|---|---|---|")
    add("| item `kind` | `bubble`, `caption`, `sfx` | one line of the script "
        "per item |")
    add("| item `register` | %s | aliases: %s; locked only by the series: "
        "%s |" % (_vals(core.REGISTERS), _vals(
            "%s=%s" % kv for kv in sorted(core.REGISTER_ALIASES.items())),
            _vals(v.LOCKED_REGISTERS)))
    add("| item `place` | `inside` (default), `gutter-above` | "
        "`gutter-above` needs layout `gutter_balloons: true` |")
    add("| item `join_prev` | `true` | second of two lines of one speaker "
        "in one panel |")
    add("| bubble `shape` / layout `balloon_shape` | %s | plain talk only "
        "(%s); other registers keep their shape (SHAPE-LOCKED) |"
        % (_vals(core.SHAPE_CHOICES), _vals(core.SHAPE_OVERRIDABLE)))
    add("| item `cont` | `true` | a later piece of one chained line "
        "(`letter.py chain`); the script keeps the whole line |")
    add("| item `caption_style` | %s | alias `capsule` = `box-inside` |"
        % _vals(core.CAPTION_STYLES))
    add("| item `font` / layout `fonts` values | %s | "
        "references/font-library.md |" % _vals(core.FONT_LIBRARY))
    add("| layout `fonts` keys (roles) | %s | |" % _vals(core.FONT_ROLES))
    add("| layout `type_kit` | %s | one per series |"
        % _vals(core.TYPE_KITS))
    add("| SFX `angle` | -%d to %d degrees | default %d |"
        % (core.SFX_ANGLE_MAX, core.SFX_ANGLE_MAX, core.SFX_ANGLE_DEFAULT))
    add("| SFX `source` | a face `who` or keep_clear `what` in the same "
        "panel | required |")
    add("| panel `gap_intent` | %s | bands in px at 800 |"
        % _vals("%s (%d-%d)" % (k, a, b)
                for k, (a, b) in sorted(core.GAP_INTENT_BANDS.items())))
    add("| panel `tilt_deg` | -%d to %d | type E lean; letters keep inside "
        "the leaning frame |" % (core.MAX_TILT, core.MAX_TILT))
    add("| fill tint `fill` | `[r, g, b]`, luminance 0.72+ | pale only |")
    import lettering_looks as looks
    add("| layout `balloon_look` / bubble `look` | %s | system lines are "
        "always `neon`, despair lines `dark`; references/lettering-looks.md "
        "|" % _vals(sorted(looks.LOOKS)))
    add("| layout `caption_look` / caption `look` | %s | default `%s` |"
        % (_vals(sorted(looks.CAPTION_LOOKS)), looks.CAPTION_LOOK_DEFAULT))
    add("| layout `speaker_fills` | `{speaker: [r, g, b]}` | pale tint per "
        "speaker, used by the classic, soft, borderless, tint and veil "
        "looks |")
    add("")
    add("## Segment plan (`segment-plan.json`, `scripts/validate.py`)\n")
    add("| Field | Allowed values |")
    add("|---|---|")
    add("| panel type (geometry bands w x h at 800) | %s |" % _vals(
        "%s (%d-%d x %d-%d)" % ((k,) + tuple(b))
        for k, b in sorted(v.PANEL_GEOMETRY.items())))
    add("| `gap` kinds | %s |" % _vals(
        "%s (%d-%d)" % (k, a, b) for k, (a, b) in sorted(v.GAP_BANDS.items())))
    add("| caption mode (series lock) | %s |" % _vals(v.CAPTION_MODES))
    add("| caption placement by mode | %s |" % "; ".join(
        "%s: %s" % (k, _vals(p)) for k, p in v.CAPTION_PLACEMENTS.items()))
    add("| caption `kind` | %s |" % _vals(v.CAPTION_KINDS))
    add("| bubble `type` (shape) | %s |" % _vals(v.BUBBLE_TYPES))
    add("| bubble placement (in panel) | %s |" % _vals(v.BUBBLE_PLACEMENTS))
    add("| gutter placements (refused unless locked) | %s |"
        % _vals(v.GUTTER_PLACEMENTS))
    add("| `bubble_space.zone` | %s |" % _vals(v.BUBBLE_SPACE_ZONES))
    add("| SFX size band | %s |" % _vals(
        "%s (%d-%d)" % (k, a, b)
        for k, (a, b) in sorted(v.SFX_SIZE_BANDS.items())))
    add("| `lettering_mode` | %s |" % _vals(v.LETTERING_MODES))
    add("| production stage | %s |" % _vals(v.PRODUCTION_STAGES))
    add("| character view in a reference selection | %s |"
        % _vals(v.CHARACTER_VIEWS))
    add("| ending type | %s |" % _vals(v.ENDING_TYPES))
    add("| style lock | %s |" % _vals(v.STYLE_LOCKS))
    add("| medium | %s |" % _vals(v.MEDIUMS))
    add("| form preset | %s |" % _vals(v.FORM_PRESETS))
    add("| setting profile | %s |" % _vals(v.SETTING_PROFILES))
    add("| place state fields | %s |" % _vals(v.PLACE_STATE_FIELDS))
    add("")
    add("## Episode metadata (`metadata.json`)\n")
    add("| Field | Allowed values |")
    add("|---|---|")
    add("| `status` (one step at a time) | %s |"
        % " -> ".join("`%s`" % s for s in v.EPISODE_STATUSES))
    add("| `revision_log` entry | object `{date, from_status, to_status, "
        "by, note}`; each step moves one status forward (or stays); a new "
        "draft may start with an empty list `[]` |")
    add("| `audit_status` | starts with `not audited`, `pass` or `fail` |")
    add("| `publish_status` | starts with `unpublished`, `published` or "
        "`scheduled` |")
    add("| `render_proof` | `{phone, tablet, desktop, review}` image paths "
        "(390 / 768 / 1280 px wide) and `proof-review.json` beside them |")
    add("| `skill_version` | %s |" % _vals(v.SUPPORTED_SKILL_VERSIONS))
    add("")
    add("## Series controls (`controls.json`, `scripts/controls.py`)\n")
    add("| Control | Allowed values |")
    add("|---|---|")
    for k, allowed in sorted(controls.CHOICES.items()):
        add("| `%s` | %s |" % (k, _vals(allowed)))
    add("| `type_kit` | %s |" % _vals(controls.TYPE_KITS))
    add("| `fonts` | `{role: font id}` (roles and ids above) |")
    add("| `gutter_balloons` | `true`, `false` |")
    add("| `balloon_look` | %s (series looks; the others are for single "
        "lines) |" % _vals(controls.SERIES_LOOKS))
    add("| `caption_look` | %s |" % _vals(controls.CAPTION_LOOKS))
    for k in controls.FREE_TEXT:
        add("| `%s` | a short description in words |" % k)
    return "\n".join(rows) + "\n"


def main(argv):
    text = build()
    if "--write" in argv:
        OUT.write_text(text, encoding="utf-8")
        print("wrote %s" % OUT)
        return 0
    if "--check" in argv:
        if not OUT.is_file() or OUT.read_text(encoding="utf-8") != text:
            print("FAIL FIELD-VALUES-STALE: references/field-values.md does "
                  "not match the code; run scripts/field_values.py --write")
            return 1
        print("PASS: references/field-values.md matches the code")
        return 0
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
