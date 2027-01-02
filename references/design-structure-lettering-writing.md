# Design structure, lettering, and writing quality (lettering owner)

Single-owner file: this file owns rendering lock, lettering law
(section 2), and writing quality only. Panel geometry/spacing is
owned by form-grammar-anti-stiff.md; genre density by
adaptive-genre-profiles.md; conflicts follow the ONE governing
order in SKILL.md. The series LOCK sheet
(templates/series-lock.md) records the picks; this file defines
what the picks must contain. A story can pass reader understanding
and still fail as a webtoon if rendering drifts, group staging
shrinks faces, or lettering changes style between batches.

## 1. Rendering lock, before any panel

One style lock per series, written in the LOCK sheet and mirrored
in the plan (`style_lock`, `rendering_lock`), then tested on one
sample segment before batching:

1. **Rendering base.** Default clean-flat serial: thin crisp dark
   outlines, closed solid shapes, flat base colour, one cel shadow,
   small sharp highlight. Painterly, cinematic, chibi, or another
   rendering is allowed only when locked in the LOCK sheet before
   the sample. Forbidden is drift away from the lock: for a flat
   lock that means watercolour pooling, painterly gradients,
   airbrush, glossy wet reflections, sketchy double contours,
   vignette, texture crawling. A posterize/filter pass is not a
   style fix.
2. **Lock change = regenerate, not patch.** Changing the rendering
   or lettering lock means a new LOCK version, regenerate affected
   panels in the new lock, and a fresh sample PASS. Patch/overlay
   restyling of old panels into a new look is banned. Defined minor
   fixes only: crop, lettering or SFX replacement, colour balance,
   small-prop inpaint, bubble-tail fix. Anything larger regenerates
   the broken panel in the lock.
3. **Palette base.** World palette named with hex values; saturation
   belongs to cast, one strong colour per person. Background colour
   must never swallow a cast colour. Similar hues separate by value
   and place, stated per location.
4. **Character visibility base.** Face and character floors are
   owned by form-grammar (speaking face: aim 120px, engine floor 90px; emotional 200px at
   800, inferred gate; at most 3 named in close/medium; group wide
   establishing only). Stage closer instead of shrinking: fewer
   full bodies, overlapping arcs, foreground shoulders, faces on
   two depth rows maximum.
5. **Background base.** Three layers (foreground framing shape,
   midground place + people, background broad low-contrast masses),
   depth by overlap and value. Negative space holds the reserved
   `bubble_space` zones; max 3 focal elements, one detailed zone
   where hands touch. Buildings built: roof, wall, door, window as
   readable shapes; entry/exit always pointable. Backgrounds carry
   the same rendering lock as characters.

## 2. Lettering law: the nano-default preset (DEFAULT for all webtoons)

Owner direction (2026-12-31): boxes, capsules, and writings take
the idea from Nano Tech in Sqquishy Town, properly, for **all**
webtoons. Nano is a **visual/structure example only** (form,
bubbles/capsules, panel rhythm, rendering, lettering). It is
**not** a storyline or story-building model; the story module
comes from story/drama research (`references/story-first.md`
owns story, and must not cite the Nano plot as a story model).
Direct visual reference: plates 17-20 in `references/images/`
(owner's own Nano segments, annotated) plus plates 05-08.

**Geometry below is fixed.** Only the marked LOCK items adapt per
series: page/gutter colour, bubble fill/border/text colour,
dialogue face, caption face, system-voice fill, despair fill,
SFX ink/tint. A series LOCK that changes geometry (bubble shape
family, padding, tail form, caption position) is a new preset,
not a variant, and needs its own plate + owner approval. The
plan records it as `lettering.preset: "nano-default"`; the
validator enforces the field-based checks (width, aspect,
padding, tail, register, caption mode, contrast).

Dialogue locks BEFORE layout. Exact dialogue, captions, and SFX
are locked in the script first; the segment plan reserves
`bubble_space` per panel (zone, width, height, clear of faces)
before art exists. One lettering system per series, locked in
the LOCK sheet (`lettering.system_id`); changing it is a lock
change (section 1, rule 2), never a per-batch choice.

**Mode.** Default: text-free art + post lettering layer. Generate
panels with no dialogue, caption, SFX, or sign text; letter from
the locked script with the locked font. Integrated in-art
lettering is allowed only if the sample segment proves exact
text, character for character, under a neutral auditor.
Gibberish or baked pseudo-text in art is a defect: remove or
regenerate that panel; never letter over it.

**Font.** Dialogue face and caption face are each named in the
LOCK sheet with a fallback and checked licences for BOTH faces
of each (`lettering.font`, `lettering.caption_font`), before
batch. Caption face default is a serif (the mature Nano form,
distinct from dialogue at a glance); one caption face, one
caption size, no drift inside an episode. Comic lettering font,
not a system sans; check the licence for the actual use. A
single-weight font has no bold/italic face for shout and SFX:
lock a second face (a bold/italic companion) or a stated
synthetic treatment (synthetic bold/oblique in the lettering
tool, tested on the sample) in the LOCK sheet; never let the
tool silently fake it per batch.

**Lettering route (fresh profile, no prior setup).** Default
route: an SVG/HTML overlay script route. Generate text-free
art, then a small script (Python stdlib or equivalent) draws the
locked bubbles, tails, captions, and SFX as an SVG/HTML overlay
from the segment plan's exact text and reserved `bubble_space`,
composited over the art at 800px delivery width; the overlay
source stays in the episode folder so lettering is reproducible
and diffable. Manual route, same law: Krita or Inkscape (free;
Inkscape is the natural SVG-overlay editor, Krita the raster
touch-up) with the locked font installed. Font source: Google
Fonts (https://fonts.google.com) OFL families are the default
source, for example Patrick Hand (dialogue) with Comic Neue
(fallback), both SIL OFL 1.1; download from Google Fonts, read
the family's own licence file, record the exact allowlisted
spelling and checked date in the LOCK sheet and plan. Any other
source (Blambot indie licence, Clip Studio Assets terms,
original) is locked the same way before batch; a system font
found on the machine is a proof stand-in only, never the locked
series font unless its licence is checked and recorded like
any other.

**Canvas and sizes at 800px** (scale linearly; at 390px phone
width everything scales x0.4875, so 34px text is about 16.6px on
phone, the readability floor). **No text of any kind below 34px
nominal at 800**, captions and SFX included. Never shrink type
to fit words: widen the bubble, split the line, or move half
the line to the next panel reaction. Lettering contrast at
least 4.5:1, computed from the LOCK colours in the plan.

| Text | Size at 800 | Notes |
|---|---|---|
| Dialogue | 34-38px | sentence case, LOCK face |
| Whisper | 34-38px | dashed outline, lighter feel, never smaller |
| Shout | 46-60px | jagged, bold, larger than dialogue |
| Caption | 36-42px | bare gutter text, LOCK serif default; opening/title caption may go 52-64px once per episode |
| SFX small | 34-52px letter height | lowercase, soft |
| SFX medium | 56-90px | beside source |
| SFX peak | 100-170px | ALL-CAPS, may break panel edge |

**Bubble geometry (fixed).** Speech is a smooth **horizontal
oval**, wider than tall, aspect **1.25:1 to 2.3:1**; near-round
only for 3+ short stacked lines. Never a rounded rectangle,
never a circle for ordinary speech. Fill and border colour are
LOCK picks; no shadow, no gradient (system voice excepted as a
flat tinted fill). **Width follows text** (longest line plus
side padding), clamped **220-680px** at 800. Height is lines x
line-height (1.25-1.35) plus vertical padding; no fixed height.
**Padding: side at least 40px (target 45-65), top/bottom at
least 28px (target 30-45)**, text block centred both axes; the
oval's corners are empty air. If padding cannot be met, widen
the bubble or split the line, never shrink the font.
Centre-aligned, breaks at phrase boundaries, at most 4 lines,
about 34 characters per line at 36px. Long speech splits into
sequential bubbles with white between, same speaker; tail on
first only or each, pick one per series LOCK and keep it.

**Registers: shape = register.** One shape per register, whole
series, no exceptions. A genre may drop registers it never
uses; it may not reuse one shape for two registers. Plan fields:
`register` + `type` must match this table.

| Register | Shape (`type`) | Tail / place |
|---|---|---|
| speech | smooth oval (`oval`) | stubby triangle to speaker |
| urgent thought | spike-rim oval (`spike-rim`), italic | no tail, in-panel beside thinker, LOCK required |
| quiet thought | scalloped cloud (`scalloped-cloud`) | dotted chain 18/12/8px to thinker, in-panel |
| shout | jagged starburst (`jagged`), bold | triangle to speaker, in-panel, LOCK required; true shout only |
| despair | black fuzzy bubble (`black-fuzzy`), light text | to head, in-panel, LOCK required |
| system / non-human voice | flat tinted oval (`system-oval`, LOCK fill) | short triangle or none; distinct from speech at thumbnail size |
| choice / vote | plain oval (`vote-oval`), ALL-CAPS bold | no tail, equal pair side by side in-panel, last element |
| whisper | dashed oval (`dashed`) | triangle to speaker |
| weak / trembling | wavy oval (`wavy`) | triangle to speaker |
| device | angular (`angular`) | to the named device |

Legacy names fail with a migration hint: `spiky` (use `jagged`
shout or `spike-rim` urgent thought), `cloud` (use
`scalloped-cloud`), `dotted`, `rectangle`/`pill`/
`rounded-rect` (banned). Do not copy Nano's own flaws: tails to
nothing or the wrong speaker, caption font/size drift,
thought-shape drift, small text in small/system bubbles, small
SFX, one long small vote-caption line. The preset exists to
fix those, not to reproduce them.

**Placement HARD GATE (owner screenshots 2026-12-31, plate 22):**
every bubble -- speech, thought, shout, despair, system, vote,
whisper, weak, device -- sits **inside the panel art area**,
adjacent to its speaker, over reserved empty background in the
panel (top-third first). A bubble stranded in the white gutter
between panels, straddling the panel edge, or far from its
speaker **FAILS**, whatever the register. The only gutter text
allowed is a bare narration caption (no bubble, no tail).
Backgrounds keep reserved bubble space inside the panel for
this. A bubble never covers a face, eyes, hands on the action,
key props, or another bubble; at least 24px clear of the page
edge; bubble + tail fully inside the panel. Plan `placement`:
`in-panel-top`, `in-panel-left`, `in-panel-right`, or
`in-panel-bottom`, plus measured audit fields `in_panel_pct`
(>=95 at phone width) and `speaker_distance_px` (0-160 at 800,
bubble edge to speaker head/mouth). Black-fill (despair) and
spiky (jagged shout / spike-rim urgent thought) bubbles FAIL
unless the series LOCK lists that register in
`lettering.register_locks` and the line truly is that register;
an ordinary line in a black oval or starburst is a failure,
not a style. The validator also scans
`composition` and `story_beat` prose for banned placements
(pill, floating in white, rectangle caption, rounded rect) and
fails them by name; naming the ban to obey it passes.

**Tail geometry (fixed).** One straight-sided **triangle** per
speech/shout bubble, base **18-36px** merged into the rim on
the speaker-side bottom quadrant, length **28-60px**, tip
stopping **12-45px short** of the speaker's head/mouth
silhouette: it indicates, it does not touch. No curve, no
double tail, never crossing another bubble, face, or tail;
tail never crosses the panel border; bubble and tail stay
inside the panel art. The tip must land on the correct speaker
unambiguously at 390px: if two characters sit within one
bubble-width of the tip line, move the bubble or shorten the
tail, never lengthen across the panel. **The script/plan names
the tail target per bubble** (`tail_target`, `tail_to`,
`tail_kind`, `tail_length_px`, `tail_base_px`,
`tail_tip_gap_px`); generation does not get this right
unaided. Speaker must never be guessed from content.

**Caption / narration: bare gutter text is the default.**
Nano has **no narration capsule/box**: caption is bare text
sitting in the white gutter, no box, no capsule, no border, no
fill. The white gutter is the box. Above its panel (place /
time / law set-up) or below it (verdict / choice set-up), one
LOCK face, 36-42px, sentence case, **1-2 lines, split never
shrink**, clearance at least **56px** from the nearest panel
edge; the caption is its own beat. Alignment is centred or
panel-edge-left, picked in the LOCK, never mixed in one
episode. Content: **law / place / time only**; never emotion
or plot the picture shows, never dialogue in caption dress.
At most 1 caption per panel, at most 12 words. Clock captions
only on a real time change (`kind: clock` +
`time_change: true`). Caption + silence ratio is capped:
dialogue panels are at least 50% of the episode unless a
structured caption-ratio waiver is recorded (sparse horror is
the honest waiver case).
**Capsule fallback (Adapted, not Nano):** only when the series
LOCK page has no light gutter (dark page / full-bleed panels),
badged as adapted wherever it is taught. Rounded rectangle,
corner radius half the height for one line, 28px for two;
fill is the LOCK page-contrast colour at full opacity; padding
side at least 36, vertical at least 20; width text + padding,
max 680; in gutter-equivalent space or panel top corner over
empty background, never over faces. Once a series uses
capsules, all its captions are capsules; never mix bare +
capsule. Plan fields: `caption.mode` must equal the LOCK
`lettering.caption_mode` (`bare-gutter` default or `capsule`
with `page_gutter: dark|full-bleed`), `shape: bare|capsule`,
`placement: gutter-above|gutter-below`, `clearance_px`,
`lines`, `alignment`.

**Reading order (fixed).** Strict top-to-bottom: bare caption in
gutter above, in-panel bubbles (higher first,
left before right when paired), SFX at its source, next panel. Vote pairs read left then right. One dialogue beat
per phone screen. `reading_order` runs 1..n across caption +
bubbles in each panel; two bubbles at the same height is a
trap, offset them vertically. Gutter gaps: quick 120-200,
normal 300-550, pause 550-700 (form-grammar owns the full
band table); a lone SFX in the gap is a numbered beat read before the
panel below it; a lone bubble in the gap is a FAIL.

**Word budget.** At most 3 bubbles per panel. Target at most
14 words per bubble; over 20 is flagged and fails without a
structured dialogue waiver; hard ceiling 35 words per bubble.
Long-line fix order: cut, split linked bubbles, move half to
next panel.

**SFX (fixed).** Hand-lettered feel, italic lean, irregular
baseline, directly on art/gutter, **no bubble, no box**.
Lowercase is small/soft, ALL-CAPS is large/violent, ellipsis
is continuing, repetition is repeated ("tap tap"). Size by
volume band (table above); minimum readable at 390px. Placed
**beside its visible source**, angled along the motion, never
over faces or bubbles; LOCK ink on light art, light fill with
dark outline on dark art, optional action tint from the LOCK
palette. **One SFX per sound source, max 2 per panel**, each
with its own visible source named in the plan (`source`,
`size_band`, `size_px`, `placement: in-panel-at-source` or
`gutter-before` with `source_next_panel: true` for a sound-first
SFX: it goes in its own declared narration-only strip (a panel
with `narration_only: true` in the lettering layout), and the very
next panel shows the source). No SFX
without a source; silence is a deliberate beat, not a missing
SFX. SFX text is at most 4 words (`sfx.text` cap,
validator-enforced): SFX is a sound, not narration in
disguise, and the caption budget cannot be bypassed by moving
narration into `sfx.text`. SFX words count in the genre
profile words-per-panel total and come from the script only,
consistent spelling per sound type. Letter SFX in the post
layer like dialogue, then warp/rotate to integrate; never
generate SFX text in art under the default mode.

**Colour adaptation rule.** LOCK supplies page, bubble
fill/border/text, caption ink, system fill, despair fill, SFX
ink/outline (`lettering.colours`, #rrggbb). Fixed regardless
of LOCK: text-on-fill contrast at least 4.5:1 (validator
computes it), register shapes distinguishable in greyscale at
390px, system/despair fills distinct from speech fill at
thumbnail size, no text over busy art without a bubble or
capsule ground.

**Exact-text proof.** Before delivery, extract every lettered
string panel by panel and diff against the locked script:
dialogue, captions, SFX, labels, clock/count. Zero added,
dropped, paraphrased, or misspelled strings
(`exact_text_diff: zero` in the gate artifacts; the validator
also diffs plan bubble/caption/SFX texts against script
exact-text lines in an episode folder). No readable logos,
pseudo-text signs, phone words, or book spines; pictograms
and shapes only.

**One-paragraph preset (prompt block).** Lettering: 800
canvas, LOCK page-colour gutter. Speech = smooth oval 220-680
wide (width follows text), aspect 1.25-2.3, padding at least
40 side / 28 top-bottom, 34-38px LOCK face, at most 4 centred
lines, inside the panel art over reserved empty background,
adjacent to the speaker (gutter/straddle bubble = FAIL);
one straight triangle tail 28-60 long pointing at the speaker
and stopping short of the head, target named in script.
Shape = register: spike-rim oval italic in-panel = urgent
thought, scalloped cloud + dotted link = quiet thought,
jagged = shout, dark fuzzy = despair, flat tinted oval =
system voice, caps oval pair = choice. Caption = bare
LOCK-serif text in gutter, no box, 36-42px, 1-2 lines,
law/place/time only (capsule only if the LOCK page is dark).
SFX hand-lettered on art beside its source, lowercase small /
CAPS peak, one per source. Read top-to-bottom, caption before
panel, all text readable at
390px without zoom. Nano visual reference plates 17-20 show
the structure; copy the structure, never the characters,
palette, dialogue, or story.

## 3. Writing quality (dialogue and captions)

- **Hook lines** in panels 1-3 state a concrete image plus an open
  question, not theme summary. Ending in last 3-5 panels per the
  genre profile; cliffhanger is a specific unanswered question with
  no resolution, answered first segment next episode.
- **Caption economy.** Section 2 budget is the rule; this section
  adds the test: if a caption repeats the image or explains a
  feeling the art must show, cut it.
- **Dialogue naturalness.** Each character has a voice card (pace,
  vocabulary, sentence length, what they never say). Lines are
  speakable aloud in one breath; subtext over statement; people
  interrupt, deflect, and answer the wrong question under pressure.
  No symmetrical aphorisms every panel, no exposition speeches, no
  repeated signature phrase as filler.
- **Causality.** Beats connect but/therefore, never and-then. Want
  and price early, midpoint reversal, costly choice before payoff.
  In-between beats shown: arrive, enter, meet, decide, leave.
- **Silence is written.** Named silent panels (no bubbles, no
  caption, no SFX) carry no filler dialogue; reaction close-up
  after a hard line before anyone answers. Silent ratio is a genre
  profile setting; a caption panel is never counted as silence.

## 4. Compliance gate and phone-width audit checklist

Neutral auditor (never a generator) scores the sample segment
before batch, then the episode before scaling, at phone width
390px, one scroll, no zoom, no scroll-back on first pass:

| Check | Pass condition |
|---|---|
| Rendering | The named locked base held (not a clean-flat default); no drift away from the LOCK |
| Visibility | Size floor, faces readable 390px, closer group staging |
| Form | Varied panels, white-gap rhythm, one form law, borders held |
| Lettering | One system, tails correct, captions/SFX per section 2 |
| Exact text | Panel-by-panel diff vs script = zero differences |
| Writing | Hook, causality, caption economy, voice cards honoured |
| Identity | Minimal selected references per generation (why each, cap held), no drift, props counted |
| Reader | Blind first-to-last retell, who/where/want/cause clear |

Any segment fail = episode fail. Fixes edit-only first (crop, overlay
lettering, local repaint of the broken panel); regenerate only the
broken hero panel, archive originals, reaudit from segment 1. The
audit file records governing order, conflicts and which lock won,
fixes applied, and residual gaps needing an owner decision. Self-audit
is not approval; owner approves before library/publish.

## 5. Real-webtoon craft checks (explicit, every episode)

General vertical-scroll craft, distilled from the researched
sources in references/research-reader-creator-evidence.md and
credited there and in CREDITS.md. Structure and method only: no
copied art, dialogue, characters, story, or signature motifs from
any published webtoon. The neutral auditor checks each item by
name and records pass/fail per segment; "reads fine overall" is
not a check.

- [ ] **Vertical-scroll pacing.** One beat per phone screen; never
      two dialogue panels readable in one screen; reveals land
      after a scroll, not visible early; segment/file slices fall
      in white gutters; thumb-scroll test at 390px with no
      scroll-back still reads in order.
- [ ] **Panel rhythm and gutters.** Panel heights and white gaps
      follow intensity (quick/normal/pause/scene bands in
      form-grammar-anti-stiff.md), never a metronome or uniform
      grid; a pause gap precedes each reveal; scene changes get a
      scene gap; deliberate repetition is labelled `repeat_intent`.
- [ ] **Hook and cliffhanger.** Panels 1-3 carry a concrete image
      plus open question (character/problem, never lore first),
      want and price early; ending is the profile's type (specific
      unresolved question, dilemma, revelation, or soft close),
      paid honestly in next episode panels 1-3, never an arbitrary
      mid-scene cut.
- [ ] **Readable dialogue and bubbles.** At 390px: one thought per
      bubble, word/line caps held, reading order unambiguous,
      every tail aimed at its speaker, bubble shape matches
      emotion, text never covers faces, action hands, or motif
      props, exact-text diff vs script is zero.
- [ ] **Establishing shots.** First entry, scene change, return
      after long absence, and time skip each open with an
      establishing panel: landmark readable, where + when + what
      is happening clear with text covered. Close panels keep a
      landmark/anchor or are marked deliberate blank/white.
- [ ] **Place relatability.** Movement follows the top-view maps
      and routes: leave, route landmark, arrive/enter; doors,
      windows, furniture sides match the map; screen direction
      and neighbours stay fixed; distance/travel time plausible;
      no teleport confusion. Blind reader can say how characters
      got from place to place.
- [ ] **Continuity.** Cast identity, wardrobe, props (count and
      state chain), place state (time, weather, damage, crowd),
      light, and geography carry panel to panel and episode to
      episode; every change has an on-screen beat or captioned
      skip, ledgered. Reference selections were minimal, why-
      recorded, and inside the cap (generation-qc.md).
- [ ] H1 Tail target: each tail's speaker named without guessing;
      any "probably X" is a FAIL; tails stop short, cross nothing
- [ ] H2 Register read: shape alone tells speech / urgent thought /
      quiet thought / shout / despair / system / vote before words
- [ ] H3 Reading order: bare caption, in-panel bubbles,
      SFX at source, gutter beat, next panel, top-to-bottom
- [ ] H4 No face/action covered by bubble, caption, or SFX; SFX
      source visible and adjacent; sound-first source is next panel
- [ ] H5 390px legibility: all text read at phone width without
      zoom, including small SFX and system bubbles
- [ ] H6 Caption content law/place/time only; deleting it loses
      only set-up, never plot/emotion the art should carry
- [ ] Reading order: height staircase matches script order, no
      same-height bubble trap
- [ ] Shapes/fonts/sizes match the nano-default preset + LOCK sheet;
      no rounded pills, no size shrink to fit words, contrast >=4.5:1
- [ ] Captions: bare gutter text (capsule only on a dark LOCK,
      badged adapted), at most 12 words, clock only on time change,
      dialogue panels at least 50% or waiver recorded
- [ ] Rendering: the one lock held, no drift, no patch/filter fix
- [ ] Faces: speaking/emotional floors read at 390px; group wide
      is establishing only
- [ ] Exact text: panel-by-panel diff vs script = zero differences
- [ ] Writing: hook, causality, caption economy, voice cards
- [ ] Identity: sheets attached every generation, no drift, props
      counted (generation-qc owns the AI-mistake table)

Any segment fail = episode fail. Fixes are defined minor fixes or
regenerate the broken panel in the lock; archive originals; reaudit
from segment 1. The audit records the LOCK version, conflicts and
which lock won under the governing order, fixes applied, and
residual gaps needing an owner decision. Self-audit is not
approval; owner approves before library/publish.
