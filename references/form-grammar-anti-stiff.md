# Form grammar A-H and anti-stiff law (geometry owner)

Single-owner file: this file owns panel geometry, spacing (gutter =
story time), panel variation, and composition floors only. Lettering
shapes, fonts, tails, and captions are owned by
design-structure-lettering-writing.md section 2; genre density by
adaptive-genre-profiles.md; conflicts follow the ONE governing order
in SKILL.md. Preset name: `a-h-scroll`. Canvas 800 wide, one column,
phone-first, segment 800x3200 unless the series LOCK sheet locks
another height in writing. One beat per phone screen; never two
dialogue panels readable in one screen.

## Why episodes go stiff (the failure this prevents)

Four equal full-width boxes stacked with thin uniform gutters, same
two-shot framing, same bubble, no detail insert, no pause, no
sound-first moment. It reads as slides, not a webtoon, and as a
normal AI image tagged "webtoon" instead of a scroll sequence. Any
plan that looks like that FAILS before generation, however pretty
the art is. Bad example (real failure shape): rooftop night scene,
4 panels all 800 wide, all medium two-shots of the same pair, oval
bubbles only, no SFX, no gap over 60px, envelope never shown in
detail, reveal in same framing as setup. Fix: sky strip -> detail
insert of envelope -> narration-alone beat -> tilted reaction ->
tall borderless peak, with dialogue locked first and bubble space
reserved inside each panel.

## Panel types (geometry is law, not suggestion)

| Code | Type | Width | Height | Border/offset | Job |
|---|---|---|---|---|---|
| A | sky/place strip | 400-560 | 90-180 | thin black, offset L/R | place/time; two widening = zoom-in |
| B | inset scene | 560-700 | 350-700 | thin black, offset | establish people/place far |
| C | full-width action/dialogue | 800 | 600-950 | thin black square | main beat, faces large |
| D | detail insert | 380-560 | 300-600 | thin black, offset, edge-crop | hand/feet/object/door before reveal |
| E | tilted | 560-800 | 500-850 | thin black, tilt 2-6 deg | anger/shock/rush close face |
| F | tall peak | 800 | 1150-1500 | borderless, emotion colour field | reveal in lower 40% only |
| G | fade/memory | 560-800 | 500-950 | black fade band or fade-to-white | memory/scene/time change |
| H | narration-alone | none | caption only | no panel box | one caption (a box in the white beat, or bare text if the series locks bare-gutter), read before the next panel |

Form law is this declared mix: bordered A-E, borderless F/G,
narration-alone H. A different series may lock a different preset
(for example borderless-cinematic) in its LOCK sheet at intake, in
writing, with its own geometry table. Never improvise geometry per
segment, and never blend two form locks in one episode. Speech
ovals sit inside the panel art adjacent to the speaker (nano-default lettering; gutter bubble = FAIL,
design reference section 2); the gutter holds bare captions
and sound-first SFX only,
all read strict top-to-bottom.

## Spacing: gutter is story time (numbers at 800 delivery width)

Every panel carries `gap_after_px` + `gap_intent`; the intent names
the time the gutter claims, the pixels must sit in its band.
Research bands (sourced/inferred labels and URLs in
research-reader-creator-evidence.md, accessed 2026-12-31):

| Intent | Px at 800 | Time claimed |
|---|---|---|
| continuous | 30-50 | same instant, continuous action |
| cut | 67-119 | quick cut, same scene |
| beat (alias quick) | 120-206 | held look, short beat |
| breath | 207-326 | breath, dialogue pause |
| normal (house alias) | 300-550 | normal scene flow |
| contemplation | 327-599 | contemplation, suspense build |
| pause (house alias) | 550-700 | pause/suspense |
| scene | 600-1000 | location or time change |
| reveal | 600-1100 | reveal, fall, cliffhanger drop |

Scale linearly with canvas width. Gaps must vary: three equal gaps
in a row, fewer than 3 distinct gap values, or fewer than 3
distinct panel heights in an episode of 6+ panels is a uniform
grid/gutter FAIL. Segment height budget: panels + gaps must fit
the locked segment height; if it does not fit, split the segment,
never shrink gaps below their band or shrink type to fit.

## Composition floors (validator-enforced)

- Anti-"tagged AI image" test, every panel: `story_beat`,
  `composition`, `continuity_link`, `bubble_space`, and
  `camera_purpose` are required fields. Missing any one is a FAIL:
  the panel has not proved it is a story panel in a sequence.
- At most 3 named characters in close/medium/detail shots. Group
  wide shots are establishing only, with no dialogue, unless a
  structured group-wide waiver is recorded. Background crowd is
  silhouettes with no dialogue attribution from tiny faces.
- Face floor (inferred house gate, labelled inferred in research):
  speaking face: aim for 120px+ at 800 in dialogue panels (the
  engine fails under 90px, SPEAKER-FACE-TOO-SMALL), at least
  200px for an emotional turn/reaction (`face_px_at_800`,
  `emotional_turn`). Establishing wide may go smaller only with no
  dialogue and a closer panel following. Crop closer; never add a
  caption to explain a tiny face.
- Contrast/visibility floor at phone 390px: lettering contrast at
  least 4.5:1 (lettering lock), faces/hands clear of bubbles, SFX,
  slice lines, and side edges; expression and who-speaks must read
  at 390px and still read shrunk to 195px.

## Anti-stiff variation matrix (measurable, validator-enforced)

Per episode plan (`panels_detail` in the segment plan):

1. At least 5 of the 8 panel types used; F or G at least once;
   D at least twice; H narration-alone or sound-first SFX at
   least once.
2. Never 3 consecutive panels with same type, same shot size, or
   width+height+gap all within 10% of each other. Uniform panels
   and uniform gutters FAIL; they are stops, not warnings.
3. Never same framing (shot + subject count + camera side) 3x in a
   row. Conversation alternates: two-shot, single close, detail,
   reaction, over-shoulder, wide-rare.
4. Gap intents vary with story time; at least one pause/scene/
   reveal-scale gap in at least half the segments.
5. Bubble shapes: at least 3 locked shapes per episode when
   dialogue exists (2 for slice/comedy/horror/animation profiles);
   shape meaning itself is owned by the lettering law.
6. Camera matrix per panel: shot (ecu/close/medium/wide/detail/
   none), angle (eye/high/low/profile/back), subject count equal
   to named characters, screen direction. Wide establishes are
   rare and short; faces large.
7. Rhythm: panel heights and gaps follow intensity, never a
   metronome. Deliberate repetition is allowed only when the plan
   labels it `repeat_intent` (comparison, comedy, stillness) with a
   reason, at most twice per episode.

## Story expression sequences (no jumps)
Place strip -> inset -> thought in white -> action+SFX -> reaction
close -> detail insert -> dialogue in white -> speaker reveal -> face
peak. Entering: exterior -> door detail+SFX -> interior -> speaker.
Overheard: bubbles in white -> listener detail (feet halt) ->
listener face -> speakers. Emotion before action, detail before
reveal, sound before source. Show arrive/enter/meet/decide/leave;
nobody teleports. Scene change = establishing panel (landmark
readable) after a route beat, sized to the map distance. A bit more
detail so nothing is guessed, not text dumps: caption only
place/time/law. These sequences are checked by name in the craft
checks (design-structure-lettering-writing.md section 5): scroll
pacing, rhythm/gutters, hook/cliffhanger, bubbles, establishing
shots, place relatability, continuity.

Place strip -> inset -> narration-alone beat -> action+SFX ->
reaction close -> detail insert -> dialogue in panel -> speaker
reveal -> face peak. Entering: exterior -> door detail+SFX ->
interior -> speaker. Off-camera voice: H caption -> listener
detail (feet halt) -> listener face -> speakers. Emotion before
action, detail before reveal, sound before source. Show
arrive/enter/meet/decide/leave; nobody teleports.

## Adaptation rule

Requirement not in A-H? Adapt from principles: width/tilt =
intensity, gutter = pause/time, detail before reveal, emotion
before action. Record the adaptation in the plan and LOCK sheet.
Never break character, background, spacing, lettering, or QC locks
to adapt.

## Transition meanings and breathing rhythm

Pick two or three transition meanings per series and stick to
them: transition is meaning (for example hard cut = wake-up,
fade = time or memory, matched shape = continuity). The hard cut
is the most invisible. Gutter, fade, and borderless families are
declared in the LOCK sheet. Vary panel height and framing
deliberately: same shot size or panel height three in a row is a
monotony flag. Form may adapt to a new requirement through the
same principles (width and tilt carry intensity, white carries
pause, bubble shape carries emotion, sound before source, detail
before reveal); adaptation never breaks character, place, or QC
rules.
