# Lettering looks: clean drawing and balloon styles (v1.6.0)

This page owns how balloons, captions and sounds LOOK: how they are
drawn, the named looks, and when to use each. Where a balloon goes,
its size, its tail and its words belong to lettering-law.md. The
picture of every look is plate 29 (`images/29-balloon-looks.png`).

## Why the drawing changed

The owner reviewed the lettered episodes and named the main flaw:
balloons looked pixelated and unclear, the letters did not look
natural, and every balloon was the same flat white, unlike modern
webtoons. Looking at 4x zooms of v1.5.1 output (read in repo, seen in
image):

- The tail was a separate triangle pasted over the oval, and the
  outline under its base was painted out. Two stubs of outline stuck
  out at the joint, a visible notch.
- Outlines came from Pillow's `outline=` at 2x, which draws uneven
  widths on curves and hard steps on polygons.
- Thought clouds and bursts drew one outline per bump or spike, so
  the outlines crossed inside the shape. Cloud bumps also reached up
  to 20% past the ellipse the engine had checked, so a thought could
  spill past its panel or the canvas edge (seen in the reference
  episode, P09).
- There was no way to give a balloon anything but a flat fill.

## How it is drawn now (scripts/lettering_looks.py)

Each balloon, joined group, caption and sound is drawn alone on a small
tile at 4 times its final size, then scaled down:

1. **One mask per shape.** Body, tail, thought dots and (for a joined
   group) the necks go into one filled mask. The two inside corners
   where the tail meets the body are rounded, like a pen stroke.
2. **Outline from the mask.** The outline is the mask grown by the
   line width, so it is the same thickness all round, has no seam,
   and closes by construction.
3. **Shadow and glow** come from the same mask, blurred.
4. **Fill**: solid, a vertical gradient, or see-through.
5. **Words** are set at 4x with FreeType, so every letter edge is
   smooth.
6. **Scale down** with Lanczos in premultiplied alpha, onto a
   transparent layer over the untouched art.

That is supersampled anti-aliasing: 16 samples per final pixel. At
phone width the edges read like vector art. It needs only Pillow, so
any agent can run it. Tested: tests/test_v160_looks.py checks that the
edge step is at most 3 pixels, that curves are smoothed, that the
outline is closed round body and tail, that each balloon is one piece,
and that every shape stays inside the space the engine checked.

**HD art.** If the image model gives art at exactly 2x or 3x the layout
canvas (1600 or 2400 px wide for an 800 canvas), `letter.py render`
letters it at that size. `--master-out master.png` also writes the
800 px master for platforms that want it. Never upscale 800 px art to
fake HD; letter at the size the art really has.

Tools considered (inference, not measured): a vector renderer (Skia,
Cairo or resvg through an SVG layer) gives exact curves, but each needs
a native library that many agent machines lack. Pillow at 4x gives a
result a reader cannot tell apart at phone size, with no new install.
Professional letterers work in vector tools such as Clip Studio or
Illustrator; an agent has none of those, so this engine does the same
job in code.

## The looks

A series sets one look for ordinary speech in its lettering layout:
`"balloon_look": "soft"`. One line may set its own: `"look": "glow"`.
`system` lines are always `neon`, `despair` lines always `dark` and
`flashback` lines always `sepia`, whatever the series look, because
the look carries their meaning.
`controls.py` picks a series look per genre; the owner may change it.

| Look | What it looks like | Use it for | Evidence |
|---|---|---|---|
| `classic` (default) | white, clean dark line | any genre; comedy, action, slice of life | white ovals with 2-4 px outline in 7 of 9 studied titles (seen) |
| `soft` | white, faint grey line, soft shadow | romance, drama, fantasy, sci-fi | pale fills and thin lines in Sweet Home, Tower of God (seen); the shadow is our choice (inferred) |
| `borderless` | white, no line, lifted by a shadow | horror, thriller, dark gutters | grey-filled balloons with no outline on the black gutter, Tower of God (seen) |
| `tint` | pale speaker colour, line in a darker shade of it | many speakers; a lead's signature colour | a fill colour per speaker in unOrdinary (seen) |
| `gradient` | white to blush, rose line | a warm or romantic line | our addition (inferred) |
| `glow` | deep blue, light line, blue glow | magic, memory, a ghost | our addition (inferred) |
| `neon` | dark glass box, cyan rim and glow | phones, AI, radios, game windows | dark system windows with a light rim in Omniscient Reader (seen); the glow is ours |
| `dark` | black, warm white letters | dread, a villain, despair | the dark balloon register (v1.3) |
| `veil` | see-through white, no hard line | inner voice over the art | light filled thoughts with no outline in Down To Earth (seen) |
| `impact` | thick line and a yellow outer ring | a shout that must land | heavier outlines for loud lines, Lore Olympus 7-8 px (seen); the ring is ours |
| `ink` (series) | white, heavy black line | bold, graphic series | Lore Olympus letters with a 7-8 px outline (seen) |
| `grey` (series) | pale grey, no line | dark-page series; background talk | grey fills with no outline on black gutters, Tower of God; witnesses in Eleceed (seen) |
| `retro` (series) | cream, brown line, hard offset shadow | cosy, retro or period comedy | our addition (inferred) |
| `pop` (series) | white, thick line, hard black offset shadow | loud comedy, action comedy | our addition (inferred) |
| `warm` | cream to peach gradient, amber line | a kind or happy line, morning | our addition (inferred) |
| `cool` | white to pale blue gradient | a sad, tired or distant line | our addition (inferred) |
| `sepia` | aged paper gradient, brown line | a flashback or a memory (always on `flashback` lines) | flashback balloons differ in Sweet Home (seen); the sepia is ours |
| `ghost` | see-through pale blue, soft glow | a spirit, a dream, a voice in the head | our addition (inferred) |
| `fire` | dark red, orange rim and glow | anger, power, fire magic | our addition (inferred) |
| `ice` | white to ice blue, cyan rim, cold glow | cold calm, ice magic | our addition (inferred) |
| `toxic` | dark green, acid rim and glow | poison, a curse, a sick feeling | our addition (inferred) |
| `royal` | cream to gold, gold double line | a king, a god, a grand voice | our addition (inferred) |

Plate 29 shows the first ten looks, plate 30 the second twelve and the
new shapes, plate 31 the containers and chains.

## Shapes (registers)

The shape comes from the line's `register` and says HOW it is said;
the look says the mood. Any look can go on any shape.

| Register | Shape | Use it for |
|---|---|---|
| `speech` | oval | ordinary talk |
| `whisper` | dashed oval | a whisper |
| `shout` | burst | a shout |
| `thought` | cloud, dots to the thinker | a thought |
| `fuzzy-thought` (v1.6.0) | oval edged with fine radiating lines, dots | a restless or anxious thought (seen in True Beauty) |
| `tremble` (v1.6.0) | wavy, shaking edge | fear, cold, sobbing, a weak voice |
| `flashback` (v1.6.0) | wavy edge, always the `sepia` look | a line from the past (Sweet Home letters flashbacks with a rougher edge, seen) |
| `electric` (v1.6.0) | small even teeth all round | a phone, radio, TV or intercom voice |
| `device` | angular box | a machine or screen that talks |
| `system` | dark window, no tail, always `neon` | a game or system message |
| `despair` | black oval (series lock) | despair |
| `urgent-thought` | spiky rim, dots (series lock) | a panicked thought |
| `vote` | oval, no tail | a crowd or a vote |

Every shape stays inside the ellipse the engine measured and checked
(test), so a new shape can never cover a face the checks cleared.

Rules:

- **One series look.** Pick one of `classic`, `soft`, `borderless`,
  `tint`, `gradient`, `ink`, `grey`, `retro`, `pop` for ordinary
  speech (controls.py fails a series look outside these). Use the
  single-line looks (`glow`, `neon`, `dark`, `veil`, `impact`, `warm`,
  `cool`, `sepia`, `ghost`, `fire`, `ice`, `toxic`, `royal`) only on
  the lines where the story changes mode, so the change means
  something.
- **Speaker colours.** `speaker_fills` in the layout gives each speaker
  a pale fill: `{"mina": [255, 236, 224]}`. It applies to `classic`,
  `soft`, `borderless`, `tint` and `veil`. A fill must stay pale
  (luminance 0.72 or more, BUBBLE-FILL-DARK).
- **Contrast.** Every look keeps its words at 7:1 contrast or better
  against its fill, the worse end of a gradient included
  (LOOK-CONTRAST). An unknown look name fails (LOOK-UNKNOWN).
- **Glow and shadow are decoration, not space.** They spill about
  10 px past the balloon. The engine's face and panel checks use the
  balloon itself, so stage faces with a little air round dark looks.

## Containers (any shape that suits the scene)

Speech does not have to be an oval (owner, 2027-01-02). Plain talk
(`speech`, `vote`, `device`) may sit in any container. Set `shape` on
a line, or `balloon_shape` for the whole series:

| Shape | What it looks like | Good for |
|---|---|---|
| `oval` (default) | the classic balloon | any talk |
| `box` | a rounded box | modern, calm talk; text messages |
| `rect` | a sharp-cornered box | cold, formal or official voices |
| `pill` | a capsule | short, light lines; chat bubbles |
| `cushion` | a box with softly curved sides | friendly, cute series |
| `cut` | a box with cut corners | sci-fi, tech, game voices |

Registers whose shape carries the meaning (whisper, shout, thought,
fuzzy-thought, tremble, flashback, electric, system, despair,
urgent-thought) keep their own shape; a `shape` on them fails
(SHAPE-LOCKED). An unknown shape fails (SHAPE-UNKNOWN). Honest limit:
box shapes are checked by the ellipse round the box, so they need
about 40% more room than an oval holding the same words; in a narrow
panel use short lines or the oval. Plate 31 shows each container.

## Long lines are chained, never cut

The story decides the words; the lettering fits the words, never the
other way round. A line too long for one balloon (over 15 words or 2
sentences) or a narration over 18 words is split WORD FOR WORD:

    python3 scripts/letter.py chain lettering/NN.layout.json --out lettering/NN.layout.json

It splits at sentence ends, then at commas, then at balanced points
that never end on "the", "a", "to" and the like. Speech becomes joined
balloons from one speaker (the first two pieces are one shape; a third
piece is its own balloon). Narration becomes caption boxes stacked top
to bottom in the panel. Every later piece has `"cont": true`. If a
panel has no room for the whole chain, move the later pieces to the
next panel (change their `panel`, keep them right after the piece
before them in the file, and give them an `order` lower than that
panel's own lines so they read first there); the story gets another
panel, never fewer words. The script keeps each line whole: the text checks
rejoin the pieces (`chain_texts`), and a piece that does not follow
its line fails (CHAIN-BROKEN). Plate 31 shows a 3-box narration and a
joined 2-piece speech.

## Caption looks

A series sets `"caption_look"`; one caption may set `"look"`.

| Look | What it looks like | Use it for |
|---|---|---|
| `paper` (default) | cream card, thin line, rounded corners, soft shadow | time, place, a storyteller's voice |
| `dark` | dark see-through card, white words | narration in horror, thriller, action, sci-fi, mystery |
| `clean` | white card, no line, soft shadow | modern, light narration |
| `float` | words only, with a white halo | a short beat on open art; bare caption styles use it |
| `night` | deep blue see-through card, light line | night, space, quiet sadness |
| `sepia` | aged paper card | a flashback or a diary |
| `bar` | black bar, white words | cinematic time stamps and places |
| `float-dark` | light words with a dark halo | a short beat on light art |

## Checks and where they live

| Check | Fails when | Script |
|---|---|---|
| LOOK-UNKNOWN | a look or caption look name is not in the tables above | `lettering_core.check` |
| LOOK-CONTRAST | text on a balloon's fill is below 7:1 | `lettering_core.check` |
| BUBBLE-FILL-DARK | a speaker tint is darker than luminance 0.72 | `lettering_core.check` |
| `controls.py check` VALUE / CONFLICT | a series look is unknown, or a single-line look is set for a whole series | `controls.py` |
| render STOP | art is not the canvas size or exactly 2x or 3x it | `letter.py render` |

## Honest limits

- The looks were judged by eye on code-drawn stand-in art (plate 29,
  the demo and reference episodes). They have not been tried on art
  from a real image model, or read by a person.
- Every look marked "our addition" in the table is ours. No studied
  title was measured using it; each follows common modern webtoon
  practice as far as we can tell, and is marked inferred.
- Hand-drawn wobble, brush texture and the fuzzy radiating thought
  edge seen in True Beauty are not drawn. Every line is smooth.
