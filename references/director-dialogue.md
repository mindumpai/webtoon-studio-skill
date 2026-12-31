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
- Light-as-emotion map, one dominant feeling per scene.
- Named silence beats: wide gutter, no bubbles, caption, or SFX.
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
dialogue, caption, and sound effect text; bubble shape; gutter after (px + intent);
sound; transition; continuity in and out.

Exact text is locked before layout and copied verbatim into
lettering, never paraphrased. Preserve words, quotation marks, and
meaning when splitting a sentence for pacing. Only scripted text
appears: no extra words, signs, logos, titles, or page numbers.
Art is generated text-free by default; lettering is a post layer.

Speakers are written as `**Name:** line` so tools can check them
against the registry. `scripts/validate.py` fails when a speaker is not
registered.

## Bubbles, captions, sound (lettering law owner: design section 2)

Bubble shapes, placement, tails, sizes, caption budget, and SFX
rules are owned by design-structure-lettering-writing.md section 2
and locked per series in the LOCK sheet. This file does not restate
them. The director's job here is only: dialogue locked before
layout, `bubble_space` reserved per panel clear of faces, speakers
staged so tails land on the right mouth, and reading order planned
top-to-bottom. Off-camera speech before the speaker appears is the
H narration-alone caption, not a gutter speech bubble.

Language: a native pipeline per language, never translation. Script
and lettering rules per language are locked at intake.

## 5-aspect panel spec (every panel, no silent omission)

Direct each beat first as reader experience (what happens, what
changes, what it feels like in concrete terms), then geometry.
Every panel states five aspects in `panel_spec`, each meaningful
or explicit `n/a: reason`:

1. **Subject** — who, with traits that disambiguate them.
2. **Subject motion** — actions in time order.
3. **Scene** — place, point of view, time.
4. **Spatial framing** — shot size, position, foreground/middle/
   background depth, camera height, and how framing changes.
5. **Camera** — angle, height, focus, movement. Dolly is not
   zoom, pan is not truck, bird's-eye is not aerial, static means
   zero movement and zero focus change.

Bubbles, captions, and SFX are overlays listed separately, never
described as foreground depth. Label each panel boundary
`transition_in`: revealing, disappearing, switching, or
complex-alternating, plus mechanism (scroll reveal, door,
reframing, cut), so focus never jumps without a bridge.

**Visual-cause rule:** mood adjectives (epic, moody, sad scene)
are banned in plans and prompts unless `visual_cause` names the
concrete choices that cause the feeling: shot size, light key
and fill, palette, panel height, gutter length, silence. The
validator lints this.

**Sequence plan before geometry:** for each sequence state first
visible clue, what changes, the hold panel, and the exit clue.
Complexity budget: one establish, one action, one reaction, one
resolution per sequence by default; scenes needing many unique
views or complex physical contact need explicit owner approval.
Progressive revelation: each visual layer arrives when the beat
references it (prop before reaction, line before speaker face,
partial clue before reveal). After a dense or key-insight
sequence, one palette cleanser: silent panel, wide gutter, or
small visual gag, so the reader consolidates before dialogue
resumes. One new concept, character, or place rule per sequence;
cut seductive-but-irrelevant detail.

Sequence templates (generalised, not series law): emotion before
action (thought, action + SFX, reaction close-up, detail insert,
dialogue, speaker reveal); overheard (bubbles before speakers);
entering (exterior, door detail, interior, speaker); sound
before source; detail before face. Where layout is open, sketch
two arrangements in the storyboard and draw only the chosen one.
