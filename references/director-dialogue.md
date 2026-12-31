# Director breakdown, dialogue, and communication

Communication in a webtoon runs on two channels, and both are written
down, never improvised. Character communication: the exact words
characters say to each other, who they are aimed at, and how the bubble
and tail carry that (this file). Team communication: the task packets,
locks, criteria, and audit verdicts people and agents hand each other
so nobody re-guesses a decision (references/continuity-audit.md). A
failure on either channel reads the same to a reader: confusion.

## Director breakdown

Directed like film, drawn as scroll: one panel is one shot.

Per segment: a cause line. Per panel, a table row: shot and angle,
implied movement (push-in is a tighter crop next panel, pan is a
background shift, static is a hold), blocking, eyeline, sound,
transition in and out. Eyelines must land on the named person or
object. Exact dialogue lives in the script; the director file never
changes words.

Every panel row also carries the place fields, no exceptions:

- `place_id` and `situation` (what is happening there) from
  shared `places/` (STOP gate: sheets exist before panels,
  references/backgrounds-world.md).
- `angle` (panels; video shots say `camera`) and `shot`, from the
  place sheet's locked set, plus `characters` in frame.
- `background_elements`, each `{element, relevance}` (where
  we are, what is happening, time, mood, payoff). An element with no
  reason is irrelevant and is cut from the panel, not kept as
  decoration. No random
  props, signs, people, or objects.
- Background read: the phone-width check (not a JSON field) of
  what the viewer learns from the background alone.
  Scene-opening panels establish place + situation; close panels keep
  a landmark or registered anchor detail, or are marked deliberate
  blank/white form panels.
- `place_state` in -> out: time, weather, damage, props, crowd,
  layout. Any change names its `story_beat` / `change_reason`.
- Reference selection: the minimal attached set for this panel
  (one matching reference per in-frame character, the shown place
  view, story-critical prop if in frame), why each image is needed,
  what to ignore in it, cap check (references/generation-qc.md).
  Never the whole pack or place library.

Global direction block:

- The 180-degree rule and screen sides per pairing.
- Entrance habits per character.
- Stillness and movement signatures.
- Shot rhythm: wide establish, medium talk, detail insert, reaction
  close. Never 3 same-size shots in a row. Vary shot size and
  direction in conversation.
- Light-as-emotion map, one dominant feeling per scene, taken from
  the place sheet's lighting/time variants, not invented per panel.
- Place and situation map: which places and situations this episode
  uses, in order, with travel beats between them (leave, route
  landmark, arrive/enter; establishing panel on first entry, scene
  change, and return after long absence). No teleporting: movement
  follows the top-view maps and routes in shared `places/`, screen
  direction and neighbours fixed, travel time plausible.
- Named silence beats: wide white gap, no sound effect.
- Hero frames and a limited transition vocabulary, declared up front.

A causality audit section checks the but/therefore chain scene by
scene. Director gate before generation, fail means fix first: chain
unbroken, eyelines land, geography locks honoured, reveal timing clear
(what stays hidden until which scroll), first visible clue after each
pause identified, every panel's place/situation/angle/background
elements named with relevance reasons and a readable background,
establishing/route panels planned for every scene change, and every
panel's reference selection minimal, why-recorded, and inside cap.

Layout guides: for important geometry (shared rows, diagonals, insets,
overlaps, timed reveals), prepare a blank guide image and attach it
with the prompt. Simple pages may be text-only. Without a guide, state
bounding boxes and relationships in the prompt. Planning marks, labels,
and guide numbers never appear in final art. Compare 2 layout
arrangements briefly in storyboard and draw only the chosen one. Pair
quick actions on a shared row, put detail inside the parent scene, use
a tall panel for descent or fall, motivate diagonals by movement, and
repeat framing only for deliberate comparison, comedy, or stillness.

## Dialogue script

The script states, per panel: place_id, situation, angle, shot,
background_elements with relevance reasons, place_state;
characters in frame with their reference_selection (minimal set,
why each);
camera (angle, shot, movement); blocking and eyeline; action; exact
dialogue, caption, and sound effect text; bubble type; white gap after;
sound; transition; continuity in and out.

Generators copy exact text verbatim and never paraphrase. Preserve
words, quotation marks, and meaning when splitting a sentence for
pacing. Only scripted text appears: no extra words, signs, logos,
titles, or page numbers.

Speakers are written as `**Name:** line` so tools can check them
against the registry. `scripts/validate.py` fails when a speaker is not
registered.

## Bubbles, captions, sound

Bubble shape is emotion:

- Oval: normal speech, straddling the panel edge or in empty
  background.
- Spiky-rim oval: angry or internal thought, alone in white.
- Jagged: shout, off-screen, or overheard, alone in white; stacked for
  an argument.
- Black fuzzy with white text: dark or despair thought.
- Dotted tail: quiet thought.
- Caption box only for time, place, or world law.

Sizes at an 800px canvas: bubble about 450-680px wide, font about
34-38, at most 4 lines, about 12 words per bubble. Split long lines
with white between them. At most 3 bubbles per panel. Stagger bubbles
vertically. Every bubble's text, outline, and tail sits fully inside
safe space, and the tail aims unambiguously at the speaker. Absent,
tiny, or wrong tails are the most systemic audit defect: the speaker
must never be guessed from content.

A line may appear before the speaker's face; a prop before the
reaction. Reading order within rows follows the locked direction.

Sound effects: hand-lettered bold italic inside the art near the
action (cropped by the edge is allowed), or alone in white before the
panel, so sound comes first and source next. One sound effect per
action panel. Silence is also a choice: named silence beats carry no
sound effect.

Text density: a bit more story detail (caption, dialogue, inner
thought, sound), not too much text. Minimal exact text. Fix text in an
edit overlay where possible instead of regenerating art.

Language: a native pipeline per language, never translation. Script
and lettering rules per language are locked at intake.
