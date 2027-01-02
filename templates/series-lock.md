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
  is the bundled library (references/font-library.md, plate 27);
  the default kit comic-caps is Kalam Bold in capitals with a
  Patrick Hand fallback, both SIL OFL 1.1 (the owner's pick); record
  the actual source here: TODO. Caption font (a different clean face,
  default Noto Sans, one face, no drift): TODO named caption font +
  fallback + both licences + checked date. type_kit: TODO (one per
  series); fonts lock (optional, one role swapped): TODO. SFX is big,
  white with a dark outline, leaning, at its source (plate 28). Single-weight
  note: if a locked font has one weight only, it has no
  bold/italic face for shout and SFX; lock a second face
  (bold/italic companion) or a stated synthetic bold/oblique
  treatment tested on the sample, here: TODO. Never let the tool
  silently fake it.
- Lettering route: SVG/HTML overlay script route (default) /
  Krita / Inkscape, TODO pick one; overlay source kept in the
  episode folder (design reference section 2 owns the law).
- Lettering engine (v1.5.0): `scripts/letter.py` places and
  measures every balloon, tail and caption; the numbers below are
  what it enforces (references/lettering-law.md owns them). Do not
  type pixel positions by hand; keep `lettering/NN.layout.json`.
- Sizes at 800px delivery width, no text below 34px (Bangla 36):
  dialogue 34-38, shout 42+, caption 34-42, SFX 40+ (Bangla 44+).
- Balloons: fully inside their own panel (14px margin), next to
  the speaker and nearer them than anyone else, never over a face
  or key prop; at most 3 per panel, 2 sentences and 15 words
  each. Gutter or edge-crossing balloons FAIL (plate 22).
  register_locks TODO [] or [despair/urgent-thought] only if
  truly used.
- Registers, shape = register: speech oval; whisper dashed oval;
  shout burst; thought cloud with dots to the thinker; urgent
  thought spike-rim with dots (lock required); system tinted box,
  no tail (LOCK fill: TODO hex); device angular, tail to the
  device; despair black oval, light text (lock required).
- Tail: from the balloon toward the mouth, 28-60px, tip at least
  12px short of the face, its line meeting the speaker's face
  first; never crossing faces, tails or balloons. An off-panel
  voice's tail touches the panel border on the named side.
- Caption mode: box-inside (default: a light box in a corner of its
  own panel) / bare-gutter (bare text 0-70px above or below its
  panel) / capsule (dark or full-bleed pages). TODO pick one. One
  caption per panel, 1-2 lines,
  says what THIS beat needs; never between panels, never on a
  prop. Alignment TODO center / panel-edge-left (never mixed).
  A declared narration-only strip may hold a caption or a
  sound-first SFX.
- Colours (LOCK picks, #rrggbb): page TODO, bubble fill TODO,
  bubble border TODO, text TODO, caption ink TODO, system fill
  TODO, despair fill TODO, despair text TODO, SFX ink TODO.
  Contrast at least 4.5:1 for every text-on-fill pair;
  readable at phone 390px with no zoom.
- Budget: at most 3 bubbles per panel; target at most 14 words
  per bubble, engine ceiling 15 words and 2 sentences. SFX at most 4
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
