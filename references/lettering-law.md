# Lettering law (v1.5.1): what the engine enforces and why

`scripts/letter.py` places and checks every balloon, caption and SFX.
A layout that fails is refused at render. Plates 05-08, 21, 22, 25 and
26-28 show the rules; plate 22 maps each of the owner's old failures to the
code that now stops it.

## The rules, the code that fails them, and the source

| Rule | Fail code | Source |
|---|---|---|
| Every balloon fully inside its own panel, off the border (14px margin) | BUBBLE-OUTSIDE-PANEL | owner's plate 22 and remnant sheets; notes 1.12, 1.14 |
| Next to its speaker, nearer them than anyone else | FAR-FROM-SPEAKER, CLOSER-TO-WRONG-FACE | notes 1.10, 1.13 |
| Never over a face or a key prop | BUBBLE-COVERS-FACE, BUBBLE-COVERS-KEY-ART | notes 1.7, 1.12 |
| Tail from the balloon toward the mouth, about half the gap, 28-60px, tip 12px+ short of the face; balloon edge within 160px of the speaker | NO-TAIL, DETACHED-TAIL, TAIL-TOO-SHORT, TAIL-TOO-LONG, TAIL-STABS-FACE | notes 1.9, 1.11 |
| The tail names the right speaker: its line meets the speaker's face first | TAIL-WRONG-SPEAKER | note 1.10 |
| Tails never cross each other or a balloon | TAILS-CROSS, TAIL-CROSSES-BUBBLE | notes 1.12, 1.13 |
| Read top to bottom, then left to right | READING-ORDER | notes 1.7, 1.13 |
| At most 3 balloons per panel, 2 sentences and 15 words per balloon (aim for 3-8; real median 3-6) | TOO-MANY-BUBBLES, TOO-MANY-SENTENCES, TOO-MANY-WORDS | note 1.2 |
| Text at least 34px at 800 (Bangla 36px, SFX 40/44px) | TEXT-TOO-SMALL | notes 1.1, 1.20-1.22 (see below) |
| Text fits its balloon with padding; no overflow | TEXT-OVERFLOW | note 1.23 |
| No balloon overlaps another | BUBBLE-OVERLAP | note 1.12 |
| Register shapes mean one thing; despair needs a series lock | REGISTER, REGISTER-LOCK | plate 05 |
| Words lettered = words in the script | TEXT-DIFF (engine), LETTERING-TEXT-DIFF, SPEAKER-DIFF (validator) | owner evidence: P08/P11 swaps |
| Narration hugs its own panel (0-70px) and matches that panel's beat | CAPTION-UNANCHORED, CAPTION-ON-OTHER-PANEL, CAPTION-BEAT | remnant sheets |
| Narration never printed on a prop or page | TEXT-ON-PROP, CAPTION-ON-ART | plate 22 fail 7 |
| A spoken line is a balloon, never a caption | DIALOGUE-AS-CAPTION (validator) | bug B10 |
| SFX inside its panel beside (or on) its source, never over a face or a body; big display letters, white fill, thick dark outline, leaning -10 degrees by default (cap 35) | SFX-OUTSIDE-PANEL, SFX-COVERS-FACE, SFX-COVERS-BODY, SFX-ANGLE | notes 1.16, 1.17; GitHub issue #14 |
| Type: one kit per series; the default is Kalam Bold in capitals at 44px (cap 33px); captions in another face; every font bundled with its licence and right for its script | TYPE-KIT-UNKNOWN, TYPE-KIT-MIXED (validator), FONT-UNKNOWN, FONT-ROLE-UNKNOWN, FONT-LICENCE-MISSING, FONT-FILE-MISSING, FONT-SCRIPT-MISMATCH | issue #14 owner A/B/C pick; references/real-webtoon-typography.md |
| Two lines of one speaker in a row join (`join_prev: true`): lobes touch, one tail, ONE closed outline drawn from the union shape | JOIN-TAILS, JOIN-TOO-FAR, JOIN-BROKEN, JOIN-NO-ROOM, JOIN-OUTLINE-OPEN | issue #14 (a sample shipped with disconnected lobes and an open outline) |
| Gutter balloon only under the series lock `gutter_balloons: true` and `place: "gutter-above"`: wholly in the gap above its panel, 10px+ off the border, tail at most 110px crossing 18px+ into the panel, tip within 82px of the head | GUTTER-NOT-LOCKED, GUTTER-NO-ROOM, GUTTER-BALLOON-OUT, GUTTER-TAIL-SHORT, GUTTER-TAIL-LONG, GUTTER-FAR-FROM-SPEAKER, GUTTER-JOIN, PLACE-UNKNOWN | issue #14 owner reference screenshots |
| Proofs are opened and reviewed after the last render before anything is delivered | PROOF-NOT-VIEWED, PROOF-REVIEW-STALE, PROOF-REVIEW-FAIL (`letter.py verify`, validator render_proof) | issue #14 part 5 |
| SFX names its `source` (a face `who` or keep_clear `what` in the same panel) and sits within 80px of it | SFX-NO-SOURCE, SFX-SOURCE-NOT-SHOWN, SFX-FAR-FROM-SOURCE | first-read audits A, C, D, E3 |
| No caption, SFX or balloon sits on another text | TEXT-OVERLAP | audit E4 |
| Default caption is a box in a corner of its own panel (`box-inside`); bare gutter text only when the series locks `bare-gutter` | CAPTION-OUTSIDE-PANEL, validator caption_mode | audits A, C, D, E: 4 of 5 readers took gutter text as floating |
| A later balloon never starts higher than an earlier one; a level pair reads left first | READING-ORDER | audits E2, E5 |
| The first speaker in a panel stands on the left (`speaker_order_ok: true` to override) | FIRST-SPEAKER-RIGHT | Blambot; audit E5 |
| A balloon sits above or beside its speaker's head, not on the body (`below_ok: true` for a deliberate low shot) | BUBBLE-BELOW-FACE | audit E4 |

**Why 34px and not the 22-28px some creators use (note 1.22)**: at a
390px phone width 34px at 800 is 16.6px, the smallest size the
owner's own phone sheets read without squinting. Readability wins
over fitting more words; split the line instead. This is a house
choice, labelled as such.

**Why border-breaking balloons are off by default**: professional
letterers do let balloons break borders on purpose (notes 1.15, 1.16),
and all nine measured real episodes do it sometimes
(references/real-webtoon-typography.md). The owner's evidence shows
that in generated webtoons it turns into stranded gutter balloons
nobody can attribute, so the default bans it. The owner's later
reference screenshots (GitHub issue #14) show the good version: a
balloon in the white gap ABOVE the panel, a short tail down to a head
near the top border. That is allowed only as a series lock
(`gutter_balloons: true`) with `place: "gutter-above"` on the line,
and the engine measures it (plate 28). A balloon straddling the
border, or floating between panels with no tail, still fails. A
narration-only strip (`narration_only: true` panel) is the one place
text may sit outside the art: a caption or a sound-first SFX. Use it
rarely: two neutral readers read a narration-only strip as text
floating between panels. A thin strip with the source drawn small
(the runner, the ringing phone) reads better.

## Staging the lettering depends on

Lettering cannot rescue a panel the reader cannot read. These gates
run in `letter.py check` too, and each came from a neutral first-read
audit where the layout passed but a reader still failed
(`audit/v1.5.0/FIRST-READ-AUDITS.md`).

| Rule | Fail code | Audit |
|---|---|---|
| A speaking face is at least 90px wide at 800 (44px on a phone) | SPEAKER-FACE-TOO-SMALL | D, E: tiny speakers |
| Every speaking face states its `expression` (pack words: neutral, joy, anger, grief, shock, fear) | EXPRESSION-MISSING | E: smiling while refusing |
| The plan's expression for a character in a panel equals the layout's | EXPRESSION-PLAN-MISMATCH (validator) | reference episode planned shock, drew calm |
| In a panel over 300,000px2, the biggest face or prop covers 4% of it (`establishing: true` exempts a real place-setting shot) | SUBJECT-TOO-SMALL | E: 1.5 screens for one tiny event |
| A gap over 240px (117px on a phone) names its `gap_intent` (breath, contemplation, pause, scene, reveal, inside its band) or a `gap_reason` | GAP-NO-REASON | A, C, D, E |
| An off-panel line names its `voice`, and that character is shown in the NEXT panel (or the line names them: `voice_named_in_line: true`); its tail is 48-60px | OFFPANEL-NO-VOICE, OFFPANEL-UNSEEN | B, E, E6 |
| Two characters keep their left/right sides from panel to panel (`crosses_line: true` on a panel that shows the camera move) | SIDE-SWAP (validator) | E2 |
| Everyone who speaks is named in a line or caption by their second speaking panel (`name_on_page` for a name written in another script) | NAME-NOT-ON-PAGE (validator) | B, D, E2 |

## Speakers that are not people

A speaking radio, console, phone or robot is a `faces[]` entry with
`"kind": "device"` (or `"object"`). The engine aims the tail at it
like a face, the blocking guide draws it as an object with a speaker
grille, and `prompt_builder.py` describes it as "an object, no face",
so no image model is told to paint a face on a console. Give it a
short identity block like any character.

An off-panel voice uses `speaker: "offpanel:left"` (or right, top)
and `voice: "<character>"`: its tail runs to that panel border and
touches it, and the reader meets the voice in the next panel. Neutral
readers who had only seen the character in the panel before still
guessed "could be anyone", so that does not count.

## Pixel checks after rendering (`scripts/art_check.py`)

- `gutter`: the gutters of the lettered segment are clean (nothing
  stranded between panels).
- `baked`: the text-free art holds no white balloon-like blobs (an
  image model that drew balloons, or a painted-out old balloon).
- `diff`: the lettered image equals the text-free master outside the
  lettering masks (no hand repairs).

Honest limit: no OCR. Words are checked in the layout files against
the script, not read back from pixels.

## Type, sizes and shapes (v1.5.1)

- **Default kit `comic-caps`** (owner's A/B/C pick, issue #14): dialogue
  and shout Kalam Bold, whisper and thought Kalam, captions Noto Sans
  650, system windows Chakra Petch Bold, SFX Bangers, titles Luckiest
  Guy; all capitals. Sizes at 800: dialogue 44 (cap 33), shout 1.25x
  inside 46-60, caption 38, SFX 72; Bangla dialogue 38 in Atma. The
  other kits: `bold-caps` (Balsamiq Sans Bold), `comic-mixed` (Shantell
  Sans, mixed case), `hand` (Patrick Hand), `classic` (Comic Neue),
  `bn-comic` (Bangla). references/font-library.md lists every face by
  role; plate 27 shows each one.
- **Line pitch** 1.62 times the cap height for Latin text (real
  episodes: 1.4-1.9); Bangla keeps full ascent and descent.
- **Phrase wrap**: the engine tries every break, scores the balloon
  shape (ratio 1.35-2.4), penalises a lone last word, a line ending on
  a lead-in word (the, a, to, of, in, is...) and 4+ lines, and prefers
  breaks after punctuation. It narrows into more lines before it gives
  up on a spot (NO-ROOM), and never shrinks the text.
- **Oval**: the engine searches the smallest oval that holds the text
  block with padding 26 x 18 px (Bangla 30 x 20), width 1.3-2.1 times
  the height. A system or device box is measured by the oval that
  circumscribes it, so no corner can hide on a face or another balloon.
- **Joined balloons**: the second line is placed touching the first
  (the first is lifted to make room), the tail goes on the lobe nearest
  the mouth, and the renderer fills the union of lobes, neck and tail,
  then draws the outline as that union grown by 3px. One shape, one
  outline, by construction; `check` rasterises the union and fails it
  if it is not one piece.
- **Pale tints**: a balloon may carry `fill: [r,g,b]` for a speaker
  tint; it must stay pale (luminance 0.72+) so dark ink reads.

## Looks and clean drawing (v1.6.0)

How a balloon looks (its fill, line, shadow or glow) and how it is
drawn belong to references/lettering-looks.md, with plate 29. In
short: every balloon, caption and sound is drawn alone at 4x and
scaled down, as one mask with one outline and a rounded tail joint;
a series picks one look for ordinary speech (`balloon_look`:
classic, soft, borderless, tint, gradient, ink, grey, retro, pop);
glow, neon, dark, veil, impact, warm, cool, sepia, ghost, fire, ice,
toxic and royal are for single lines (`look`); `system` is always
neon, `despair` dark and `flashback` sepia; captions take
`caption_look` (paper, dark, clean, float, night, sepia, bar,
float-dark). v1.6.0 also adds the registers tremble, electric,
flashback and fuzzy-thought (table in lettering-looks.md). LOOK-UNKNOWN and LOOK-CONTRAST (text under 7:1) fail.
Art at exactly 2x or 3x the canvas is lettered at that size.

## Verify before deliver (issue #14, part 5)

The owner was once sent a sample nobody had opened: disconnected lobes,
an open outline, a huge tail. Machine gates catch geometry; only eyes
catch what the picture really looks like. So:

1. `letter.py proofs seg1.png ... --out-dir proofs/` writes
   phone/tablet/desktop proofs, their SHA-256 in `proofs.json`, and
   `proof-review.TEMPLATE.json`.
2. The builder OPENS phone.png, tablet.png and desktop.png and looks at
   every panel.
3. The builder copies the template to `proof-review.json` and writes,
   for each check (outline_closed, tails_short, text_fits, sfx_clear,
   reading_order, phone_first_read), PASS or FAIL and a note of six or
   more words naming what was seen. Notes may not repeat each other.
4. `letter.py verify proofs/` PASSes only when every check is PASS,
   every note is real, and every image still has the hash that was
   reviewed. Any re-render makes the review stale.
5. Only then may a render be sent, shown as a sample, or listed as
   `render_proof` (the validator runs the same check).

Honest limit: no script can prove a model looked at a picture. The gate
proves the review was written after the final render, for that exact
render, with a specific note per check; the neutral first-read audit
(plate 25) is the second pair of eyes.
