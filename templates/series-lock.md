# Series LOCK sheet: TODO series title

Version: 1
Locked by: TODO owner pick, date TODO YYYY-MM-DD
Status: proposed / locked / superseded by version TODO

This one page is the series lock. Copy it verbatim into every
generation and lettering prompt. One lock per series. Changing any
line below is a new lock version plus a fresh sample-segment PASS,
never a patch mid-episode and never a per-batch edit. The segment
plan mirrors this sheet in `series_lock`, `lettering`, and
`rendering_lock`; if plan and sheet disagree, stop and fix the loser.

## Form lock

- Form preset: a-h-scroll (geometry in
  references/form-grammar-anti-stiff.md, the form owner)
- Canvas: 800px wide delivery, segment height TODO, one column,
  phone-first. Reading direction: left-to-right / right-to-left.
- Episode length class and ceiling: TODO (over 76 panels in one
  episode needs a structured approved length waiver)

## Style / rendering lock (one per series)

- Style lock: TODO flat / manhwa / anime / cel / chibi / minimal /
  painterly / cinematic (the default is clean-flat serial; another
  rendering is allowed only when locked here before the sample)
- Rendering law, verbatim: TODO outlines, colour, shadow, highlight,
  palette hex values, background detail level
- Forbidden drift: TODO what slide away from this lock is banned
- Lock change = regenerate-not-patch. Patch/overlay only for defined
  minor fixes: crop, lettering or SFX replacement, colour balance,
  small-prop inpaint, bubble-tail fix. Restyling old panels into a
  new look is banned.

## Lettering law (nano-default preset, DEFAULT for all webtoons)

Geometry is fixed by the preset (design reference section 2 owns
it); this sheet records only the LOCK adaptations: colours and
fonts. Nano Tech is the visual/structure example only (form,
bubbles/capsules, panel rhythm, rendering, lettering), never a
storyline/story model. Plates 05-08 + 17-20 in
references/images/ show the structure.

- Preset: nano-default. System id: lettering-v1
- Mode: text-free-post (default: generate text-free art, letter as a
  post layer from the locked script) / integrated-in-art (only if
  the sample segment proves exact text, character for character)
- Dialogue locked BEFORE layout; every panel reserves
  `bubble_space` clear of faces before art is generated. The
  script names the tail target per bubble.
- Dialogue font: TODO named font. Fallback: TODO. Licences: TODO
  allowlisted spellings for BOTH faces (font.licence +
  font.fallback_licence), checked TODO YYYY-MM-DD. Default source
  is a Google Fonts OFL family (for example Patrick Hand + Comic
  Neue fallback, both SIL OFL 1.1); record the actual source here:
  TODO. Caption font (serif default, one face, no drift): TODO
  named caption font + fallback + both licences + checked date.
  SFX is hand-lettered bold italic at its source. Single-weight
  note: if a locked font has one weight only, it has no
  bold/italic face for shout and SFX; lock a second face
  (bold/italic companion) or a stated synthetic bold/oblique
  treatment tested on the sample, here: TODO. Never let the tool
  silently fake it.
- Lettering route: SVG/HTML overlay script route (default) /
  Krita / Inkscape, TODO pick one; overlay source kept in the
  episode folder (design reference section 2 owns the law).
- Sizes at 800px delivery width, no text below 34px: dialogue
  34-38, whisper 34-38, shout 46-60, caption 36-42, SFX small
  34-52 / medium 56-90 / peak 100-170.
- Bubble geometry (fixed): smooth horizontal oval, aspect
  1.25-2.3, width follows text clamped 220-680, padding side
  at least 40 / vertical at least 28, at most 4 centred lines.
  Placement in-panel only, adjacent to speaker
  (gutter/straddle bubble = FAIL, plate 22);
  register_locks TODO [] or [shout/despair/urgent-thought]
  only if truly used; never over a face.
- Registers, shape = register, one shape per register: speech
  oval; urgent thought spike-rim oval italic in-panel, no tail, lock required;
  quiet thought scalloped cloud + dotted link 18/12/8; shout
  jagged bold; despair black fuzzy, light text; system flat
  tinted oval (LOCK fill: TODO hex); vote plain oval ALL-CAPS
  equal pair; whisper dashed; weak wavy; device angular.
  No rounded-rectangle speech pills.
- Tail (fixed): one straight stubby triangle, length 28-60,
  base 18-36, tip stopping 12-45px short of the head, never
  crossing faces/tails/bubbles. Every bubble carries
  `tail_target`; reading order is strict top-to-bottom.
- Caption: BARE text in the gutter by default, no box/capsule,
  law/place/time only, 1-2 lines, clearance at least 56px,
  alignment TODO center / panel-edge-left (never mixed).
  Capsule only as the badged ADAPTED fallback when this LOCK
  page is dark/full-bleed: page gutter TODO light / dark /
  full-bleed; caption mode TODO bare-gutter / capsule.
- Colours (LOCK picks, #rrggbb): page TODO, bubble fill TODO,
  bubble border TODO, text TODO, caption ink TODO, system fill
  TODO, despair fill TODO, despair text TODO, SFX ink TODO.
  Contrast at least 4.5:1 for every text-on-fill pair;
  readable at phone 390px with no zoom.
- Budget: at most 3 bubbles per panel; target at most 14 words
  per bubble, flag over 20, hard ceiling 35. SFX at most 4
  words, one per visible source, max 2 per panel (counted in
  words/panel). Caption at most 12 words, one per panel; clock
  captions only on a real time change. Dialogue panels at
  least 50% of the episode unless a structured caption-ratio
  waiver is recorded.

## Language and approval

- Language pipeline: TODO each language written natively, never
  word-for-word translation. Lettering rules per language: TODO.
- Approver: TODO who approves cast lock, sample, episode, publish.
- Rights status: TODO original / public domain / licensed /
  idea-only reference.
