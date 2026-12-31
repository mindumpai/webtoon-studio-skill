# Design structure, lettering, and writing quality

Upgrade gate learned from Night Ledger Ep1 audit (2026-12-31): a story
can pass reader understanding and still fail as a webtoon if rendering
drifts painterly, group staging shrinks faces, or lettering changes
style between batches. This file is the fixing checklist. It never
overrides the owner's latest pick or a series' locked form/style law;
it makes those locks enforceable.

## 1. Theme/base fixing, before any panel

Write the base in the story bible as five lines, then test one sample
segment against them before batching:

1. **Rendering base.** Default clean-flat serial: thin crisp dark
   outlines, closed solid shapes, flat base colour, one cel shadow,
   small sharp highlight. Forbidden unless locked otherwise:
   watercolour pooling, painterly gradients, airbrush, glossy wet
   reflections, sketchy double contours, vignette, texture crawling.
   A posterize/filter pass is not a style fix; repaint in the lock.
2. **Palette base.** World palette named with hex values; saturation
   belongs to cast, one strong colour per person. Background colour
   must never swallow a cast colour. Similar hues (e.g. three greens)
   separate by value and place, stated per location.
3. **Character visibility base.** Named character at least 1/3 of
   panel height in medium/wide panels; face, hair shape, locked
   garment and motif prop readable at 390px phone width. Group panels
   stage closer: fewer full bodies, overlapping arcs, foreground
   shoulders, faces on two depth rows maximum. A wide establishing
   panel is allowed only when colour block + silhouette read instantly
   and a closer panel follows immediately.
4. **Background base.** Three layers (foreground framing shape,
   midground place + people, background broad low-contrast masses),
   depth by overlap and value, never blur or wash fade. Negative
   space at least 40% (45%+ wide), max 3 focal elements, one detailed
   zone where hands touch. Buildings built: roof, wall, door, window
   as readable shapes; entry/exit always pointable.
5. **Form base.** One form law per episode: bordered offset panels on
   white, borderless fade, or declared mix. Panel types vary (strip,
   inset, full-width, detail, tilted, tall peak, fade, overheard);
   never a uniform grid. White gaps follow the single governing scale in form-grammar-anti-stiff.md (quick 120-200, normal 300-550, pause 550-700, scene 600-1000).
  Captions: same family, smaller, letterspaced, in a thin-bordered
  box. SFX: hand-lettered bold italic, larger, integrated in art.
  Title/end cards: same family, weight change only.
- **Caption boxes** only for time, place, clock/count, or world law.
  Top-left of panel or alone in white before the panel. A transition
  caption ("Earlier. Day 60.") must not be misreadable as current
  time: wording carries direction, placement carries the break, and a
  black/white card or wide gap marks it.
- **Dialogue bubbles.** Oval normal speech; spiky-rim angry/internal;
  jagged shout/overheard; black fuzzy despair with white text; dotted
  tail quiet thought. Bubble 450-680px wide, max 4 lines, about 12
  words; split longer locked lines across bubbles with white between,
  preserving exact words. Max 3 bubbles per panel, staggered
  vertically in reading order.
- **Tails are mandatory** for every spoken/thought bubble unless the
  speaker is the only figure and proximity is unambiguous. Tail aims
  at the speaker's head/shoulder, stops short of the face, never
  stabs a forehead, never crosses another bubble. Speaker must never
  be guessed from content.
- **SFX** one per action panel, hand-lettered bold italic near the
  action, cropped by panel edge allowed, or alone in white before the
  source panel (sound first, source next). SFX words come from the
  script only; no invented sound words, no caption-pill SFX.
- **Exact-text proof.** Before delivery, extract every lettered string
  panel by panel and diff against the script: dialogue, captions,
  SFX, labels, clock/count. Zero added, dropped, paraphrased or
  misspelled strings. No readable logos, pseudo-text signs, phone
  words or book spines; pictograms and shapes only.
- **Safe space.** Bubble text, outline and tail fully inside the
  segment with clear margin; nothing clipped by panel or segment
  edge except deliberate SFX crop. Lettering never covers a face,
  hands doing the action, or the motif prop.

## 3. Writing quality (dialogue and captions)

- **Hook lines** in panels 1-3 state a concrete image plus an open
  question, not theme summary. Cliffhanger last 3-5 panels: specific
  unanswered question, no resolution, answered first segment next
  episode.
- **Caption economy.** Captions carry only what art cannot: time,
  place, count, law. If a caption repeats the image, cut it. A bit
  more story detail, not too much text.
- **Dialogue naturalness.** Each character has a voice card (pace,
  vocabulary, sentence length, what they never say). Lines are
  speakable aloud in one breath; subtext over statement; people
  interrupt, deflect and answer the wrong question under pressure.
  No AI smell: no symmetrical aphorisms every panel, no exposition
  speeches, no repeated signature phrase as filler.
- **Causality.** Beats connect but/therefore, never and-then. Want and
  price early, midpoint reversal, costly choice before payoff.
  In-between beats shown: arrive, enter, meet, decide, leave.
- **Silence is written.** Named silent panels carry no filler dialogue;
  reaction close-up after a hard line before anyone answers.

## 4. Skill compliance gate (before delivery)

Neutral auditor (never a generator) scores, per segment and episode:

| Check | Pass condition |
|---|---|
| Rendering | Clean flat lock held; no painterly/watercolour/gloss drift |
| Visibility | Size floor, faces readable 390px, closer group staging |
| Form | Varied panels, white-gap rhythm, one form law, borders held |
| Lettering | One system, tails correct, captions/SFX per section 2 |
| Exact text | Panel-by-panel diff vs script = zero differences |
| Writing | Hook, causality, caption economy, voice cards honoured |
| Identity | Sheets attached every generation, no drift, props counted |
| Reader | Blind first-to-last retell, who/where/want/cause clear |

Any segment fail = episode fail. Fixes edit-only first (crop, overlay
lettering, local repaint of the broken panel); regenerate only the
broken hero panel, archive originals, reaudit from segment 1. The
audit file records governing order, conflicts and which lock won,
fixes applied, and residual gaps needing an owner decision. Self-audit
is not approval; owner approves before library/publish.
