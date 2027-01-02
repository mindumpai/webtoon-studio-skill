# Lettering law (v1.5.0): what the engine enforces and why

`scripts/letter.py` places and checks every balloon, caption and SFX.
A layout that fails is refused at render. Plates 05-08, 21, 22 and 25
show the rules; plate 22 maps each of the owner's old failures to the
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
| SFX inside its panel beside its source, never over a face | SFX-OUTSIDE-PANEL, SFX-COVERS-FACE | notes 1.16, 1.17 |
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

**Why no border-breaking balloons**: professional letterers do let
balloons break borders on purpose (notes 1.15, 1.16). The owner's
evidence shows that in generated webtoons it turns into stranded
gutter balloons nobody can attribute, so this skill bans it. A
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
