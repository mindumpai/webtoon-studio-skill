# Image reference plates (open / attach these)

Thirty-one plates (01-31), one per decision point. They teach
**structure**, never a style to copy into a series. Plates 11, 12 and
17-20 are the owner's own work as visual/structure only reference,
never a storyline model. The written
references own the rules; a plate never overrides the LOCK sheet or
the STOP gates in `../../SKILL.md`.

**What changed in v1.5.0 (read this first).** Plates 05, 06, 07, 08,
14, 21, 22, 24 and 25 are now lettered by the skill's own engine
(`scripts/letter.py`, which calls `scripts/lettering_core.py`), and
`make_plates.py` refuses to save a DO example that fails its own
checker. v1.4.1 plates taught the failures the owner kept getting:
speech ovals straddling the panel edge, "urgent thought alone in the
gutter, no tail", bubbles with no panel around them, SFX over a face.
Those are now shown only as marked DON'T / DO NOT COPY examples with
the checker code that rejects them.

**Minimal selection rule (plate 16):** attach only the 1-3 plates for
the step you are on, plus one locked character sheet per in-frame
character and the place sheet for the panel. Never dump all plates
into an image prompt; extra references dilute identity and drift the
style. Plates are for planning and audit. The series' own sheets are
the identity and style source.

**Origin / licence for every plate:** code-rendered for this skill by
`make_plates.py` in this folder with Pillow and the bundled SIL OFL 1.1
fonts in `../../assets/fonts` (Comic Neue, Source Serif 4, Bangers,
Hind Siliguri, Noto Sans Bengali, Baloo Da 2). Plates 11, 12 and 17-20
embed downscaled thumbnails of the owner's own work, cut once into
`thumbs/` so regenerating never re-crops an annotated plate. Plate 22
embeds the owner's own annotated screenshots. No published webtoon
art and no third-party art is bundled. Regenerate everything with
`python3 make_plates.py`, or `--only 05,06 --out /tmp/plates` to
preview.

---

## 01 - Story: five stages

![Five boxes in a rising arc: hook, want and price, midpoint reversal, climax choice, aftermath, with a note that one episode is one question and one meaningful change.](01-story-five-stage.png)

- **Caption:** Hook (panels 1-3) -> want/price -> midpoint reversal
  -> climax choice -> aftermath + ending.
- **Copy:** the stage order and the one-question / one-change test.
- **Do not copy:** the example wording into a real story.
- **Attach when:** story and episode planning (fast path step 2).
- **Origin:** code-rendered.

## 02 - Beats: because / therefore

![Two columns: a green do column chaining beats with therefore and but, and a red don't column chaining unrelated beats with and then.](02-beat-cause-effect.png)

- **Caption:** Every beat is caused by the last and forces the next.
- **Copy:** the aloud test: "because of that..." or "but..." must fit
  every join.
- **Do not copy:** the letter example plot.
- **Attach when:** beat list drafting, or fixing filler.
- **Origin:** code-rendered.

## 03 - Panel types A-H

![Grid of eight mini panels labelled A sky strip, B inset, C full-width, D detail, E tilted, F tall borderless peak, G fade, H narration-alone caption, each with its size band.](03-panel-types-a-h.png)

- **Caption:** The `a-h-scroll` geometry table as pictures (numbers
  owned by `../form-grammar-anti-stiff.md`).
- **Copy:** type variety; never 3 of the same type in a row.
- **Do not copy:** the mini slime or flat colours as a series style.
- **Attach when:** segment-plan and form planning and the form audit.
- **Origin:** code-rendered.

## 04 - Gutter = story time

![Rows pairing panel pairs with widening coloured gaps labelled continuous 30-50px up to scene/reveal 600-1100px, plus a varied-height rhythm strip.](04-gutter-rhythm.png)

- **Caption:** Gap size claims elapsed time; rhythm follows intensity,
  never a metronome.
- **Copy:** intent-matched gaps, 3+ distinct gap values and panel
  heights per episode.
- **Do not copy:** equal gaps "for tidiness".
- **Attach when:** spacing a segment plan; auditing uniform gutters.
- **Origin:** code-rendered.

## 05 - Bubble registers, inside real panels

![Six small panels, each with one character and one engine-placed balloon: speech oval, dashed whisper, burst shout, thought cloud with dots, tinted system box with no tail, angular device balloon; every balloon sits inside its panel next to its speaker.](05-bubble-system.png)

- **Caption:** Shape = register. Six registers (speech, whisper,
  shout, thought, system, device) plus the locked-only despair oval.
  Every one sits inside its panel next to the speaker.
- **Copy:** the register meanings; let `scripts/letter.py place` size
  and position them.
- **Do not copy:** a new shape per panel; any balloon in the gutter.
  Thought is a cloud with dots inside the panel, never a lone spike
  oval in the white gap (v1.4.1 taught that; it is now
  BUBBLE-OUTSIDE-PANEL).
- **Attach when:** lettering lock, sample segment, lettering audit.
- **Origin:** code-rendered with the engine, generic lines.

## 06 - Tails: short, aimed, stopped short

![Left DO panel: two speakers, each balloon inside the panel above its own speaker with a short tail stopping before the face. Right DON'T panel: a balloon straddling the panel top edge with a long spear tail, a second balloon on the wrong person's head, with the checker's fail codes listed below.](06-tail-do-dont.png)

- **Caption:** Tail leaves the balloon toward the mouth, runs about
  half the gap, never touches the face. The tail ray must meet the
  speaker's face first (TAIL-WRONG-SPEAKER).
- **Copy:** the DO panel: it passes `letter.py check`.
- **Do not copy:** the DON'T panel. Each code under it is what the
  checker prints for that scene.
- **Attach when:** dialogue layout, bubble-space reservation, audit.
- **Origin:** code-rendered with the engine.

## 07 - Narration and SFX

![Three panels: a bare serif caption hugging the top of its own panel, a boxed caption inside a panel corner clear of the face, and a knock knock SFX beside a door; notes list the checker codes for narration and SFX.](07-caption-sfx.png)

- **Caption:** Narration hugs the panel it narrates (0-70px) and says
  what THIS beat needs: time, place, or a voice the picture cannot
  show. SFX sits beside its visible source.
- **Copy:** bare-above or box-inside captions; SFX by source.
- **Do not copy:** narration on a prop (TEXT-ON-PROP), dialogue as a
  caption (DIALOGUE-AS-CAPTION), captions floating between panels.
- **Attach when:** script lock, caption and SFX planning, audit.
- **Origin:** code-rendered with the engine.

## 08 - Phone-width proof: 800 master vs real 390px

![The same two engine-lettered panels at 800 (shown 520 wide) and pixel-true 390px, with first-read questions and their answers listed below.](08-lettering-proof-phone-width.png)

- **Caption:** Judge lettering only at 390px, no zoom. 34px at 800 is
  16.6px at 390, the floor.
- **Copy:** the first-read questions (who spoke, where, what changed).
- **Do not copy:** these fonts as a series lock.
- **Attach when:** sample-segment check and the phone audit.
- **Origin:** code-rendered with the engine.

## 09 - Character sheet example

![A sheet layout for a simple teal slime: front, three-quarter, side, back views, three expressions, palette swatches, scale against a human silhouette, identity locks and forbidden drift.](09-character-sheet-example.png)

- **Caption:** Every cast member gets a locked sheet before panels.
- **Copy:** the sections: views, expressions, palette, scale, identity
  locks, forbidden drift, version pin.
- **Do not copy:** the slime design.
- **Attach when:** character sheet creation (fast path step 3).
- **Origin:** code-rendered.

## 10 - Place sheet / map example

![A small map with pool, market, home and gate joined by a river and bridge, an episode route drawn in red, and a place plate card for the pool listing entry, light and locked props.](10-place-sheet-map-example.png)

- **Caption:** Small mapped world, reused places, no teleporting.
- **Copy:** the map + plate card sections.
- **Do not copy:** the example world.
- **Attach when:** place sheet creation and continuity audit.
- **Origin:** code-rendered.

## 11 - Own work: keep the rhythm, fix the lettering

![Thumbnail of the owner's Nano segment beside notes: keep the panel rhythm, the detail insert and SFX at source; a balloon above its panel and a thought that is not inside any panel are the faults to fix.](11-good-segment-own-work.png)

- **Caption:** v1.4.1 called this "good". The structure is good; the
  lettering fails BUBBLE-OUTSIDE-PANEL twice.
- **Copy:** panel rhythm, detail before decision, SFX at source.
- **Do not copy:** the lettering.
- **Attach when:** form planning; audit calibration.
- **Origin:** owner's own work (thumbnail), annotated.

## 12 - Bad segment, annotated (own work)

![Thumbnail of the owner's Night Ledger segment with red notes: rounded pill balloons floating in the gutter, long tails stabbing heads, five tiny faces in one dialogue panel, uniform panels.](12-bad-segment-annotated-own-work.png)

- **Caption:** A failure example with the checker codes that now
  reject each fault.
- **Copy:** nothing; use it as the audit checklist.
- **Attach when:** lettering and staging audit.
- **Origin:** owner's own work (thumbnail), annotated.

## 13 - Anti-"tagged AI image" test

![Left: a planned panel card with story beat, composition, continuity link, bubble space and camera purpose. Right: a pretty sunset with no beat, no link and no bubble space.](13-anti-tagged-ai-image.png)

- **Caption:** A pretty image with no beat is not a panel.
- **Copy:** the five plan fields for every panel.
- **Attach when:** segment planning; before any image generation.
- **Origin:** code-rendered.

## 14 - Group staging: 2-3 big, not 8 tiny

![Left DON'T: eight tiny figures and one balloon. Right DO: a wide establishing row with no dialogue, then two big faces with one engine-placed balloon above its speaker.](14-group-staging-do-dont.png)

- **Caption:** At most 3 named characters in a dialogue panel; a group
  wide is establishing only.
- **Copy:** establish, then cut to 2-3 big faces.
- **Attach when:** staging a group scene; sample segment.
- **Origin:** code-rendered; DO balloon placed by the engine.

## 15 - Rendering styles: lock one per series

![The same simple character in flat, soft-cel and painterly rendering, with a note that drift between them inside an episode is banned.](15-rendering-style-plates.png)

- **Caption:** Lock ONE rendering style in the LOCK sheet.
- **Copy:** the choice itself; name it in `series-lock.md`.
- **Attach when:** series lock (fast path step 3).
- **Origin:** code-rendered.

## 16 - Reference selection: attach the minimum

![Left: four references to attach for one panel, the in-frame character sheet, the place plate, the previous segment and the LOCK sheet. Right: what to leave out.](16-reference-selection-minimal.png)

- **Caption:** One locked sheet per in-frame character plus selected
  extras; never dump everything.
- **Copy:** name the role of every attached image.
- **Attach when:** writing an image prompt (`scripts/prompt_builder.py`).
- **Origin:** code-rendered.

## 17 - Nano visual: opening caption + rhythm

![Thumbnail of the owner's Nano Tech opening segment beside notes: display caption hugging the first panel, offset strips, small tap tap SFX at the feet, and a speech oval crossing the panel top edge marked do not copy.](17-nano-opening-caption-rhythm.png)

- **Caption:** Visual and structure reference only, never story.
- **Copy:** display caption, offset strips, SFX at feet.
- **Do not copy:** the edge-crossing oval (BUBBLE-OUTSIDE-PANEL);
  characters, palette, dialogue.
- **Attach when:** opening / establishing segment planning.
- **Origin:** owner's own work (Nano Tech), thumbnail only.

## 18 - Nano visual: speech + thought

![The same Nano segment thumbnail as plate 11 beside register notes: in-panel speech oval, SFX at source, and an edge-crossing oval and a thought that is not inside any panel, both marked do not copy.](18-nano-speech-thought-registers.png)

- **Caption:** v1.4.1 shipped the same source thumbnail as plate 11;
  this plate reads it for registers only.
- **Copy:** in-panel speech, SFX at source.
- **Do not copy:** the edge oval and the floating thought.
- **Attach when:** register choice; audit calibration.
- **Origin:** owner's own work (Nano Tech), thumbnail only.

## 19 - Nano visual: caption, sound-first, thought

![Thumbnail of the owner's Nano Tech segment beside notes: two-line serif caption hugging its panel, a sound heard before its source, and a thought cloud outside its panel marked do not copy.](19-nano-caption-soundfirst-quietthought.png)

- **Caption:** Visual and structure reference only, never story.
- **Copy:** caption placement; sound-first only when the next panel
  shows the source at once.
- **Do not copy:** the thought outside its panel.
- **Attach when:** caption, sound-first and thought segments.
- **Origin:** owner's own work (Nano Tech), thumbnail only.

## 20 - Nano visual: system voice, shout, dark panels

![Thumbnail of the owner's Nano Tech dark segment beside notes: tinted system fill, outlined light SFX on dark art, same lettering geometry on dark pages.](20-nano-system-shout-dark.png)

- **Caption:** Visual and structure reference only, never story.
- **Copy:** system fill separation, light-on-dark SFX.
- **Do not copy:** any placement without running `letter.py check`.
- **Attach when:** system, shout and dark segments.
- **Origin:** owner's own work (Nano Tech), thumbnail only.

## 21 - Bangla lettering

![An engine-lettered Bangla panel: a bare Bangla time caption above the panel, a Bangla speech oval above the speaker with a short tail, a rain SFX beside a rainy window, and a conjunct proof line below.](21-bangla-lettering.png)

- **Caption:** Bangla text 36px+ at 800 (SFX 44px+), bundled Hind
  Siliguri / Noto Sans Bengali / Baloo Da 2, shaped with raqm.
- **Copy:** the conjunct proof line as a font check.
- **Do not copy:** the example wording.
- **Attach when:** Bangla series lettering lock or audit. See
  `../bangla-lettering.md`.
- **Origin:** code-rendered with the engine; fonts SIL OFL 1.1
  (bundled in `assets/fonts`).

## 22 - Lettering fails (owner screenshots, do not copy)

![Eight annotated failures from the owner's earlier webtoons: gutter bubble with giant tail, black oval with antenna tail, spiky burst in the gutter, bubble far from speaker, clipped overlapping bubbles, spear tail stabbing a cheek, narration printed on a book page, detached floating tail; then the gate code for each and an engine-lettered PASS version.](22-gutter-bubble-fails.png)

- **Caption:** HARD GATE. Each fail is mapped to the checker code that
  now rejects it; the footer shows the same situation lettered by
  `scripts/letter.py`.
- **Copy:** nothing above the PASS footer.
- **Attach when:** lettering audit and sample gate, beside 05 and 06.
- **Origin:** owner's own screenshots of own work, annotated; footer
  code-rendered.

## 23 - Story pull: hook, want, stakes, payoff, earned cliffhanger

![A tension curve rising in waves with labels hook, want, stakes, payoff, crisis and cliffhanger, and six rules below it including when cliffhangers harm trust.](23-story-pull-rhythm.png)

- **Caption:** Tension rises and releases in waves; every wave is
  caused by the last. Never confuse the reader to make suspense.
- **Copy:** the wave shape and the six rules (`../story-pull.md`).
- **Attach when:** story options, episode planning, story audit.
- **Origin:** code-rendered.

## 24 - Image prompt anatomy (text-free art)

![A blocking panel with hatched empty zones above two characters, beside the eight labelled parts of an image prompt: style lock, characters, place, shot, layout, empty zones, no text, check.](24-image-prompt-anatomy.png)

- **Caption:** Layout first, art second, letters last. The image model
  never draws text or balloons.
- **Copy:** the prompt order; `scripts/prompt_builder.py` writes it.
- **Attach when:** writing any image prompt; sample-first check.
- **Origin:** code-rendered with the engine's blocking guide.

## 25 - First-read audit at phone width

![Two engine-lettered panels at 390px beside the first-read questions and answers: who spoke, who answered, where and when, what changed, whose thought, why it matters, and an age-10 retell.](25-first-read-audit.png)

- **Caption:** A neutral auditor scrolls the 390px proof once and
  answers; any miss, squint or re-read is a FAIL for that segment.
- **Copy:** the question list (`templates/first-read-audit.md`).
- **Attach when:** every segment audit.
- **Origin:** code-rendered with the engine.

## 26 - Professional lettering

![Two engine-lettered panels in the default kit, Kalam Bold capitals in roomy ovals with a joined two-lobe balloon and a dark system window, beside the same scene in the old thin mixed-case look.](26-professional-lettering.png)

- **Caption:** Hand-lettered capitals at 44 px (16 px on a phone),
  phrase breaks, ovals 1.3-2.1 times as wide as tall, one joined shape
  with one closed outline for two lines of one speaker.
- **Copy:** the numbers and `join_prev` (references/lettering-law.md).
- **Attach when:** lettering any segment; choosing the series kit.
- **Origin:** code-rendered with the engine; numbers from nine measured
  real episodes (references/real-webtoon-typography.md).

## 27 - Font library sample sheet

![Every bundled font, grouped by role, each with its id, licence and roles, rendering the same line at engine size, with Bangla faces rendering a Bangla line.](27-font-library.png)

- **Caption:** Pick a face by role from evidence, not by name. Every
  face is free for commercial use and ships with its licence file.
- **Copy:** the font ids into a kit, a series `fonts` lock or an item
  `font` (references/font-library.md).
- **Attach when:** choosing or changing a series voice.
- **Origin:** code-rendered from the bundled fonts.

## 28 - Gutter balloons and sound effects

![Left, a balloon in the white gap above a panel with a short tail to the speaker, and big leaning white outlined SFX beside a puddle and a cup; right, a spear tail from the gap and an SFX over a body, which the engine fails.](28-gutter-balloons-sfx.png)

- **Caption:** A gutter balloon sits wholly in the gap above its panel
  with a tail of at most 110 px. A sound sits at its source, never on a
  face or body.
- **Copy:** `place: "gutter-above"`, the series lock
  `gutter_balloons: true`, and SFX `source` and `angle`.
- **Attach when:** a series locks gutter balloons; any segment with SFX.
- **Origin:** code-rendered with the engine; the right side is the DO
  layout moved by hand and fails the gates it teaches.

## 29 - Balloon and caption looks

![Ten painted panels, each with one balloon look: classic, soft, borderless, tint, gradient, glow, neon phone box, dark, a see-through thought cloud and a yellow-ringed shout burst; a 4x zoom of a smooth rounded tail joint; four caption cards: paper, dark, clean and float.](29-balloon-looks.png)

- **Caption:** Every balloon is drawn at 4x and scaled down, as one
  shape with one outline and a rounded tail joint. A series picks one
  look for ordinary speech; glow, neon, dark, veil and impact are for
  single lines where the story changes mode.
- **Copy:** layout `balloon_look` (series), line `look`, `speaker_fills`,
  `caption_look`; the look names and what each is for.
- **Attach when:** series lock (choosing the look) and lettering (step 7).
- **Origin:** code-rendered with the engine on painted stand-in panels;
  every balloon passes the engine's gates.

## 30 - More looks and shapes

![Twelve painted panels: heavy-ink, grey, retro and pop series balloons; warm and cool gradient balloons; a sepia flashback balloon with a wavy edge; a ghostly fuzzy thought; a fiery shout burst; an icy trembling balloon; a toxic green electric balloon; a gold royal balloon; caption cards night, sepia, bar and float-dark.](30-balloon-looks-more.png)

- **Caption:** Four more series looks, eight single-line looks and four
  new shapes (tremble, electric, flashback, fuzzy-thought), each drawn
  by the engine and passing its gates.
- **Copy:** the look and register names and what each is for.
- **Attach when:** choosing a series look, or lettering a line that
  changes mode (step 7).
- **Origin:** code-rendered with the engine on painted stand-in panels.

## 31 - Containers and chains

![Left, six painted panels with plain talk in an oval, a rounded box, a sharp box, a capsule, a cushion and a cut-corner box; right, a long narration split into three stacked caption boxes and a long speech split into two joined balloons above the speaker.](31-containers-and-chains.png)

- **Caption:** Plain talk may sit in any container that suits the scene.
  A long line is split word for word into a chain, never cut.
- **Copy:** `shape`, `balloon_shape`, `letter.py chain`, `cont`.
- **Attach when:** choosing a series container; lettering a long line or
  narration (step 7).
- **Origin:** code-rendered with the engine; both halves pass its gates.

