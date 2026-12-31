# Image reference plates (open / attach these)

Twenty-two plates an agent can actually open or attach, one per decision
point. They teach **structure**, never a style to copy into a series.
Plates 17-20 are the owner's Nano Tech segments as **direct visual
reference**: Nano is a visual/structure example only (form,
bubbles/capsules, panel rhythm, rendering, lettering), **not** a
storyline/story-building model.
The written references still own the rules; a plate never overrides
the LOCK sheet or the STOP gates in `../../SKILL.md`.

**Minimal selection rule (plate 16):** attach only the 1-3 plates for
the step you are on, plus one locked character sheet per in-frame
character and selected place/prop/layout extras. Never dump all 22
into a generation prompt; extra references dilute identity and drift
style. Plates are for planning, prompting structure, and audit -
the series' own sheets and LOCK sheet are the identity/style source.

**Origin / licence for every plate:** code-rendered for this skill
with Python PIL primitives + DejaVu Sans (Bitstream Vera licence,
DejaVu changes public domain) by `make_plates.py` in this folder,
except plates 11, 12, 17-20, 22 which embed downscaled thumbnails of
the owner's own work (labelled on the plate; 17-20 are Nano Tech
segments, visual/structure only). No external art, no
published-webtoon panels, no sheet-library art is bundled. Regenerate
with `python3 make_plates.py` (plates 11/12/17-20 read the owner's
segment paths named in the script, overridable by the
`GOOD_SEGMENT` / `BAD_SEGMENT` / `NANO_01` / `NANO_07` / `NANO_14` /
`NANO_25` env vars). Each Nano plate is under 600KB.

---

## 01 - Story: five stages

![Five boxes in a rising arc: hook, want and price, midpoint reversal, climax choice, aftermath, with a note that one episode is one question and one meaningful change.](01-story-five-stage.png)

- **Caption:** Hook (panels 1-3) -> want/price -> midpoint reversal
  -> climax choice -> aftermath + profile ending.
- **Copy:** the stage order and the one-question/one-change test.
- **Do not copy:** the example wording into a real story.
- **Attach when:** story/episode-job planning (step 2), or an audit
  finds no reversal or no aftermath.
- **Origin:** code-rendered.

## 02 - Beats: because / therefore

![Two columns: a green do column chaining beats with therefore and but, and a red don't column chaining unrelated beats with and then.](02-beat-cause-effect.png)

- **Caption:** Every beat is caused by the last and forces the next.
- **Copy:** the aloud test - "because of that..." / "but..." must fit
  every join.
- **Do not copy:** the letter example plot.
- **Attach when:** beat list / segment map drafting, or fixing filler.
- **Origin:** code-rendered.

## 03 - Panel types A-H

![Grid of eight mini panels labelled A sky strip, B inset, C full-width, D detail, E tilted, F tall borderless peak, G fade, H narration-alone caption, each with its size band.](03-panel-types-a-h.png)

- **Caption:** The `a-h-scroll` geometry table as pictures (numbers
  owned by `../form-grammar-anti-stiff.md`).
- **Copy:** type variety: 5+ types, F/G once, D twice, H or
  sound-first SFX once; never 3 same in a row.
- **Do not copy:** the mini slime or flat colours as a series style.
- **Attach when:** segment-plan / form planning (step 4) and form audit.
- **Origin:** code-rendered.

## 04 - Gutter = story time

![Rows pairing panel pairs with widening coloured gaps labelled continuous 30-50px up to scene/reveal 600-1100px, plus a varied-height rhythm strip.](04-gutter-rhythm.png)

- **Caption:** Gap size claims elapsed time; rhythm follows intensity,
  never a metronome.
- **Copy:** intent-matched gaps, 3+ distinct gap values and panel
  heights per episode.
- **Do not copy:** equal gaps "for tidiness" - that is the FAIL shown.
- **Attach when:** spacing a segment plan; auditing uniform gutters.
- **Origin:** code-rendered.

## 05 - Bubble system (nano-default registers)

![Seven register rows at true-ish size: short and long speech ovals, spike-rim urgent thought, scalloped quiet thought with dotted link circles, jagged shout, black despair oval with light text, grey system oval, and an equal vote pair, with geometry notes and a LOCK colour-swap strip.](05-bubble-system.png)

- **Caption:** Shape = register; geometry fixed (aspect 1.25-2.3,
  width follows text clamped 220-680 at 800, padding side 40+ /
  vertical 28+, font 34-38, max 4 centred lines); colours/font
  adapt to the series LOCK.
- **Copy:** register meanings and geometry (design reference
  section 2 owns the numbers).
- **Do not copy:** example lines; do not invent a new shape per
  panel; no rounded-rect speech pills.
- **Attach when:** lettering lock, sample segment, lettering audit.
- **Origin:** code-rendered, generic examples (no Nano dialogue).

## 06 - Tails do / don't

![Left: straddle-top and in-panel speech ovals with stubby triangle tails stopping short of each speaker. Right: an oval whose long tail points into empty sky and a tail stabbing into a face.](06-tail-do-dont.png)

- **Caption:** Stubby triangle, length 28-60, base 18-36, tip
  stops 12-45px short of the head; dotted link 18/12/8 for quiet
  thought; no tail for urgent thought/vote. H1: name the speaker.
- **Copy:** speaker-side bottom-quadrant base, higher bubble first.
- **Do not copy:** tail to nothing/wrong speaker, crossing faces/
  tails/bubbles, touching the face, over-long tails.
- **Attach when:** dialogue layout / `bubble_space` reservation and
  lettering audit.
- **Origin:** code-rendered, generic examples.

## 07 - Captions bare in gutter + SFX at source

![Bare serif caption in the white gutter above a panel with peak SLAM SFX at the door, small and medium SFX examples, light splash SFX on dark art, opening display caption, verdict caption below a panel, an ADAPTED-badged capsule, and sound-first gutter SFX with an arrow to its source panel.](07-caption-sfx.png)

- **Caption:** Caption = bare gutter text by default (serif 36-42,
  1-2 lines, clearance 56+, law/place/time only); capsule only as
  the badged adapted fallback on a dark/full-bleed LOCK page. SFX
  hand-lettered beside its visible source in size bands, no box.
- **Copy:** bare caption placement, SFX bands/case, sound-first beat.
- **Do not copy:** caption-as-explanation for tiny faces (crop
  closer); capsule on a light page; SFX floating without a source.
- **Attach when:** script lock, sound-first beats, caption audit.
- **Origin:** code-rendered, generic examples.

## 08 - Lettering proof at phone width

![The same generic segment at 800 and 390 widths: bare gutter caption, straddle speech oval with stubby tail, tap tap SFX at the feet, and a spike-rim gutter thought, with H1-H5 pass criteria listed below.](08-lettering-proof-phone-width.png)

- **Caption:** Every text element once, both widths; H1-H5 pass
  criteria on the plate; no text below 34px at 800; contrast at
  least 4.5:1.
- **Copy:** the phone-width check itself: every word readable with
  no zoom, speaker and register named without guessing.
- **Do not copy:** this proof as a font lock or a sample-gate pass -
  it is neither; a series locks its own named fonts + licences.
- **Attach when:** sample-segment lettering check (step 7) and the
  phone audit.
- **Origin:** code-rendered generic segment. Not episode art.

## 09 - Character sheet example

![A sheet layout for a simple teal slime: front, three-quarter, side, back views, three expressions, palette swatches, scale against a human silhouette, identity locks and forbidden drift.](09-character-sheet-example.png)

- **Caption:** Sheet layout: views, expressions, palette, scale,
  identity locks, forbidden drift, version pin.
- **Copy:** the sections and completeness; minor characters take the
  same sections with less prose, never no sheet.
- **Do not copy:** this character into any series; sheets are drawn
  per cast from the story, whole cast before panels.
- **Attach when:** building/checking sheets (step 3); attach the
  series' own locked sheet, not this example, to generations.
- **Origin:** code-rendered, own simple drawn example.

## 10 - Place sheet / map example

![A small map with pool, market, home, and gate places joined by a route across a river bridge, beside a place-plate card for the pool with entry, light, and locked props.](10-place-sheet-map-example.png)

- **Caption:** Small mapped world, reused places, empty-of-people
  plates, locked entry/light/props, shown travel.
- **Copy:** map + plate-card structure; screen-direction lock.
- **Do not copy:** this geography into another series.
- **Attach when:** backgrounds/world step; attach only the plate for
  the place in the panel.
- **Origin:** code-rendered, own drawn example.

## 11 - Good segment (own work)

![Thumbnail of the owner's Nano segment: a full-width pool panel, an offset detail panel, and a reaction panel with stretch SFX, beside green notes on varied panels, detail, SFX, face size, and cause chain.](11-good-segment-own-work.png)

- **Caption:** Owner's Nano segment ep01/07, downscaled
  (visual/structure only, not storyline): varied panels, detail
  before decision, SFX at source, large faces.
- **Copy:** that structure - panel variety, detail insert, SFX
  placement, face size.
- **Do not copy:** these characters, palette, dialogue, story, or
  any lettering flaw into another series; art stays with its series.
- **Attach when:** sample-segment target shape, form/lettering audit
  calibration (what "varied" looks like).
- **Origin:** owner's own work, thumbnail only, labelled on plate.

## 12 - Bad segment, annotated (own work)

![Thumbnail of the owner's Night Ledger segment beside red failure notes: gutter pill bubbles, stabbing crossing tails, five tiny dialogue faces, uniform full-width panels, and the fix.](12-bad-segment-annotated-own-work.png)

- **Caption:** Owner's Night Ledger ep01/10, downscaled, kept as a
  failure example: gutter pills, stabbing tails, tiny group faces,
  uniform boxes.
- **Copy:** nothing visual; copy the audit checklist (any yes = FAIL).
- **Do not copy:** the layout, shapes, or staging - that is the point.
- **Attach when:** blind audit calibration, lettering/form fix loops.
- **Origin:** owner's own work, thumbnail only, labelled on plate.

## 13 - Anti-"tagged AI image" test

![Left: a planned panel listing story_beat, composition, continuity_link, bubble_space, camera_purpose. Right: a pretty sunset image with no beat, link, or bubble space.](13-anti-tagged-ai-image.png)

- **Caption:** A pretty image with no beat is not a panel; a panel
  proves the five plan fields or validation FAILs.
- **Copy:** the five-field test for every panel before generation.
- **Do not copy:** generating first and inventing fields afterwards.
- **Attach when:** segment-plan writing and anti-stiff audit.
- **Origin:** code-rendered.

## 14 - Group staging do / don't

![Left: eight tiny figures in one panel with one dialogue bubble. Right: a wide establishing panel with no dialogue, then a two-person close panel carrying the line.](14-group-staging-do-dont.png)

- **Caption:** At most 3 named characters in close/medium/detail;
  group wide is establishing only, no dialogue; crowd = silhouettes.
- **Copy:** establish wide, then cut to 2-3 big faces for dialogue.
- **Do not copy:** dialogue from tiny faces, or captions explaining them.
- **Attach when:** group scenes, sample segment (group staging is a
  required sample element), staging audit.
- **Origin:** code-rendered.

## 15 - Rendering style plates

![The same simple slime rendered three ways: flat solid fill, soft-cel two-tone shading, and painterly brush texture, each labelled.](15-rendering-style-plates.png)

- **Caption:** Flat (default) / soft-cel / painterly: lock ONE
  rendering per series in the LOCK sheet before the sample.
- **Copy:** the lock discipline - rendering, palette, material, line
  weight, forbidden drift written down.
- **Do not copy:** mixing renderings inside an episode, or patching
  old panels into a new look.
- **Attach when:** style lock at intake, sample-segment drift check.
- **Origin:** code-rendered.

## 16 - Reference selection: attach the minimum

![Left: four attach cards - in-frame character sheet, place plate, previous segment, LOCK sheet. Right: crossed-out list of out-of-frame sheets, every place plate, whole-episode dumps, unlabelled images.](16-reference-selection-minimal.png)

- **Caption:** One locked sheet per in-frame character + selected
  extras (place/prop/layout/previous segment) + LOCK sheet.
- **Copy:** minimal, role-named attachments for every generation.
- **Do not copy:** dump-all attachment; unlabelled images.
- **Attach when:** every generation prompt assembly; intake reference
  role confirmation.
- **Origin:** code-rendered.

## 17 - Nano visual: opening caption + panel rhythm

![Thumbnail of the owner's Nano Tech opening segment beside notes: bare display caption in the white gutter, offset sky and town strips with large gutters, small tap tap SFX at a character's feet, and a straddle-top speech oval.](17-nano-opening-caption-rhythm.png)

- **Caption:** Nano ep01/01, downscaled. **Visual/structure only,
  not storyline/story model.**
- **Copy:** bare gutter display caption, offset strips, gutter
  rhythm, SFX at feet, straddle speech form.
- **Do not copy:** characters, palette, dialogue, story; tail aim
  still passes H1 on your own panel.
- **Attach when:** generation stage for an opening/establishing
  segment, caption placement, panel-rhythm planning.
- **Origin:** owner's own work (Nano Tech), thumbnail only.

## 18 - Nano visual: speech + urgent thought registers

![Thumbnail of the owner's Nano Tech segment beside notes: in-panel speech oval with stubby tail, straddle-top oval over a detail panel, stretch SFX at a droplet, and a spike-rim urgent-thought oval alone in the gutter.](18-nano-speech-thought-registers.png)

- **Caption:** Nano ep01/07, downscaled. **Visual/structure only,
  not storyline/story model.**
- **Copy:** register shapes, stubby tails stopping short, gutter
  thought beat, SFX at source.
- **Do not copy:** characters, palette, dialogue, story.
- **Attach when:** generation stage for dialogue/thought segments,
  register choice, lettering audit calibration.
- **Origin:** owner's own work (Nano Tech), thumbnail only.

## 19 - Nano visual: bare caption, sound-first, quiet thought

![Thumbnail of the owner's Nano Tech segment beside notes: two-line bare serif caption left-aligned in the gutter, sound-first gutter SFX before its source panel, and a scalloped quiet-thought cloud with a dotted link circle.](19-nano-caption-soundfirst-quietthought.png)

- **Caption:** Nano ep01/14, downscaled. **Visual/structure only,
  not storyline/story model.**
- **Copy:** bare caption placement/alignment, sound-first beat,
  scalloped cloud + dotted link.
- **Do not copy:** characters, palette, dialogue, story; caption
  font/size must not drift in your series.
- **Attach when:** generation stage for caption/sound-first/quiet
  thought segments.
- **Origin:** owner's own work (Nano Tech), thumbnail only.

## 20 - Nano visual: system voice, shout, dark panels

![Thumbnail of the owner's Nano Tech dark segment beside notes: bare serif caption in the white gutter, silver-grey system oval in the panel top, jagged shout bubble, and light splash SFX with outline on dark art beside its source.](20-nano-system-shout-dark.png)

- **Caption:** Nano ep01/25, downscaled. **Visual/structure only,
  not storyline/story model.**
- **Copy:** system fill separation, jagged shout, light-on-dark
  SFX, bare caption over dark panels.
- **Do not copy:** characters, palette, dialogue, story; small
  system text is a flaw, keep 34px floor.
- **Attach when:** generation stage for system/shout/dark segments.
- **Origin:** owner's own work (Nano Tech), thumbnail only.

## 21 - Bangla lettering proof

![Bangla speech oval with wide padding and short tail over a keeper figure, Bangla SFX on art, bare Bangla caption below, conjunct proof line, and size/padding notes.](21-bangla-lettering.png)

- **Caption:** Bangla dialogue 36-42px at 800, line-height
  1.45-1.6, padding side 56 / vertical 36, native Bangla.
- **Copy:** bubble width/padding, caption/SFX script, conjunct
  proof words. See references/bangla-lettering.md.
- **Do not copy:** example wording into a real story.
- **Attach when:** Bangla series lettering lock or audit.
- **Origin:** code-rendered, Noto Sans Bengali SIL OFL 1.1
  (font not bundled).

## 22 - Gutter bubble fails (owner screenshots, do not copy)

![Four annotated failures: oval stranded in white gutter with giant triangle tail and speaker cropped away; black-fill oval with white text and antenna tail; spiky starburst in the gutter; oval far from speaker with long thin tails into white gutter.](22-gutter-bubble-fails.png)

- **Caption:** HARD GATE. Every bubble inside the panel art
  area, adjacent to its speaker, stubby tail 28-60px stopping
  short of the head. Gutter/straddle bubble = FAIL whatever
  the register; only a bare narration caption may use the
  gutter. Black-fill and spiky bubbles FAIL without an
  explicit series `register_locks` entry and a true
  despair/shout/urgent-thought line.
- **Copy:** nothing. This is the audit reject list; phone audit
  measures `in_panel_pct` (>=95) and `speaker_distance_px`
  (<=160 at 800) per bubble.
- **Do not copy:** any of the four layouts, tails, fills.
- **Attach when:** lettering audit / sample gate, beside plate 05/06.
- **Origin:** owner's own screenshots of own work, annotated.
