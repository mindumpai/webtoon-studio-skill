# Story first (single owner: story structure and clarity)

Story locks before form. No character sheet, place sheet, panel, or
generation starts until the story lock below passes. Form, genre
profile, and lettering serve the story; they never rescue a story a
reader cannot retell. This module comes from story/drama research.
Nano Tech in Sqquishy Town is a visual/structure example only
(form, bubbles/capsules, panel rhythm, rendering, lettering;
plates 17-20); its plot is **not** a storyline or story-building
model and is never cited here as one. The validator enforces this
stage on files: `intake.md` + `world/story-bible.md` must exist
with real content, and `episode_job` question/change/ending/
causality carry meaningful-text floors. Evidence: `references/evidence-ledger.md`
(Rules 1-16) and the story research summarised there. Paraphrase
only; no source text is copied.

## 1. Premise in one plain sentence

Write: *[specific person] wants [visible goal], but [flaw or world
rule] forces [price], so they must learn [need] or lose [stake].*
If the sentence needs "and also" twice, split the story or cut a
thread. Name the theme (what the story argues, in plain words) and
the feeling the reader should leave with. Know the ending image
before the middle; the final image answers or mirrors the first.

## 2. Lead card: want / need / flaw / price

- **Want** — external, concrete, visible to other characters. It
  drives the plot.
- **Need** — internal, often unseen by the lead. It drives change.
- **Flaw** — the behaviour, rooted in a wound and a false belief,
  that blocks the need and makes the want harder. Remove-flaw test:
  if the story still works without it, it is a quirk, not a flaw.
  A strength pushed too far counts (loyalty into blind defence).
- **Price** — what each major choice costs, named in the outline
  before drafting: lose A if they choose this, lose B if that.
  No price means activity, not drama.
- Supporting cast and antagonist each get their own want, so they
  push back instead of only reacting. Declare arc type (positive,
  flat, negative); a flat-arc lead changes others and is not
  "fixed" into a change arc.

## 3. Five stages at three scales

Season, arc, and episode each run the same five stages:

1. **Normal** — the lead's ordinary life shows the want and flaw.
2. **Break** — an event breaks normal; the want becomes urgent.
3. **Try and pay** — tries fail or succeed at rising price; the
   flaw causes at least one failure.
4. **Choice** — crisis: best-bad choice or two goods that cannot
   both be kept. The lead chooses; coincidence never chooses.
5. **New normal** — consequence lands, price is visible, one
   specific open question carries forward.

Quiet or slice episodes may use the contrast engine instead
(introduce, develop, turn to a contrasting element, reconcile):
interest from juxtaposition, ending as recognition. Declare the
engine at intake (conflict, contrast, or hybrid). A contrast
episode still needs a value shift; "mood only, nothing changes"
fails. Structure is declared, never silently converted.

## 4. Cause chain: but / therefore, never and-then

Join beats with **but** (obstacle or reversal) or **therefore**
(consequence of a choice). "And then" is a list: shuffleable,
flat, banned as a beat connector. Only-therefore is frictionless;
only-but makes the lead a passive victim. Outline each beat as:
*because [prior choice], [lead tries X], but [complication],
therefore [narrower options, price paid].*

**Shuffle test:** swap two middle beats or episodes. If the story
still works, causality is weak; rewrite until order matters.
Coincidence may get a character into trouble, never out of it.
Every scene turns a value (trust, safety, hope, status): same
charge at start and end means cut or merge the scene. After any
disaster or reveal, a reaction beat (reaction, dilemma, decision)
is mandatory, even in quiet genres; skipping reaction is the
common machine-written failure.

## 5. Setup-payoff ledger

Plant early, pay off when it changes the outcome. Payoff without
setup is a cheat; setup without payoff is a broken promise. Hide
the plant with a second job inside conflict or comedy. For long
serials use three touches: introduce, reuse casually, fire. Every
load-bearing reveal needs clues on-page before it; withholding
evidence is cheating, withholding the answer to a fair question
is craft.

Ledger every thread (`templates/thread-ledger.md`, plan field
`story.threads[]`): id, kind (setup, payoff, subplot), planted
episode, payoff episode, status. Audit both ways before story
lock: no orphan setups, no unplanted payoffs. A hook is a loan;
the next episode's first third repays it with consequence,
reveal, or choice, then opens a new specific question.

## 6. Subplot ledger: B + 2 cap

One B story (usually the relationship that carries the theme and
teaches what the finale needs) plus at most two C-runners per arc,
unless the premise is an ensemble and that is declared. Each
subplot has its own goal, conflict, and resolution; it must
complicate the main plot, reveal the need, or plant a payoff.
Cut test: remove it; if the climax is unchanged, cut or wire it
in. Subplots intersect the main plot at midpoint or climax and
resolve before or inside the climax.

## 7. Episode sentence

Before panels, one sentence per episode, stored in the plan as
`story.episode_sentence` {who, wants, blocked_by, changes,
open_question}: *In this episode, [who] tries [want-step] but
[blocked by], therefore [choice and price, so this changes],
leaving [specific open question].* "They talk and learn things"
is not an episode. Hook plus anchor by panel 3: reader can say
who we follow, roughly where, what they want now, with one live
question open. Rotate ending types; never end mid-scene and call
the cut a cliffhanger.

## 8. Subtext hides feeling, never basics

Subtext is the meant-but-unsaid, with a reason to hide (fear,
pride, power, love, guilt) and body or action contradicting the
line. It may hide feeling and motive nuance. It must never hide
who wants what, what just changed, or what choice is pending;
those stay legible in action and image. Show big moments, tell
connective tissue, never both for the same fact. Exposition is
ammunition: a fact enters when someone in-scene does not know it
or can weaponise, conceal, or extract it. Caption only what art
cannot carry (time, place, law, interior turn), inside the
caption budget owned by the lettering reference.

## 9. Human touch is specifics, not adjectives

Ban outline adjectives like "relatable" or "heartfelt"; replace
with behaviour. Checklist: one lived detail only this place, job,
or family would have; one inconvenient habit that costs time or
money; one relationship shorthand (unfinished sentence, who makes
tea how); one wrong-but-understandable decision from the false
belief; one small kindness or cruelty with character payoff and
no plot payoff; a body in space (tired, hungry, late, embarrassed)
affecting a choice. Voice: three markers plus one avoidance topic
per main character; lines must be identifiable with names covered.

## 10. Machine-story failures and prevention

Known failure modes: same names, jobs, and settings by default;
conflict flattened into agreement; suspense weak, endings rushed,
threads hanging; narration explaining what the scene showed;
stock phrases and vague detail. Prevention gates:

1. A human locks premise, ending, want/need/flaw/price, and
   episode sentences before any expansion.
2. Discard the first obvious ideas; generate options and pick the
   one specific to this world.
3. Default-name, setting, and job audit; rename unless justified.
4. Mechanical audits: connector audit, value-shift audit, setup
   ledger audit. Taste is not a check.
5. Conflict floor: each episode crisis is best-bad or
   irreconcilable goods; no rescue by coincidence, speech, or
   sudden kindness without price.
6. Specificity pass: every abstract emotion or theme word becomes
   behaviour, object, or price.
7. The reviewer is never the generator; a model does not grade
   its own homework.

## 11. Length flexes, the skeleton does not

Episode count may change; premise, ending image, want/need/flaw,
and the setup ledger must still close. Expand by adding try-fail
beats at rising price, B-story echoes, and setup touches, never
unrelated events. Compress by merging characters and scenes,
telling connective tissue, and cutting mood panels, never by
removing the crisis choice, the price, or a payoff. Never cram:
if beats do not fit the length class, split the episode or change
the class with a structured waiver. Shrinking lettering, gutters,
or causes to fit is banned.

## 12. Clarity gates: retell, mute, text-only, combined relay

Story lock requires recorded evidence, checked by
`scripts/story_check.py` and the validator (`story.retell`):

- **Blind retell, three ages.** Independent auditors (never the
  author) retell season, arc, and episode in their own words at
  age-10, age-15, and age-20 reading levels: who wanted what,
  what blocked them, what choice and price, what changed, what
  question is open. Tracking clarity is constant across ages;
  inference depth rises. A 10-year-old retell needs one clear
  want and signposted scene jumps; a 20-year-old may add irony
  and contradiction, but if they need a wiki to follow the plot,
  clarity failed at every age. Simulated auditors (the author
  imagining readers) never pass a gate: `story_check.py` and
  `validate.py` print each one as PENDING, and `validate.py` fails
  SIMULATED-AUDIT once the episode reaches audited. A draft plan may
  hold them as placeholders (the example plans do). An auditor is a
  person or a separate agent session given only the proof, named as
  such; scores are recorded per age.
- **Confusion list.** Every confusion an auditor reports is
  listed with its fix. Any unresolved confusion is a FAIL, not a
  note. Fix the signpost, not the reader.
- **Mute test.** Images only, text covered: who, where, action,
  emotion turn, and hook must read. Fail means panels lack
  anchors and text was carrying the plot.
- **Text-only test.** Dialogue and captions only: want, conflict,
  choice, and question must read without exposition dumps.
- **Combined relay.** Together, text and image split jobs and
  never duplicate: image shows action, place, emotion, price;
  text adds want, time, interior belief, or question. Each panel
  carries one readable action or idea; the gutter jump is
  labelled in the storyboard with what the reader must infer.

Templates: `templates/story-bible.md`, `templates/beat-sheet.md`,
`templates/thread-ledger.md`, `templates/retell-audit.md`.
