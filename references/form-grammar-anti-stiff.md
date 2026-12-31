# Form grammar A-H and anti-stiff law (governing)

This file governs panel geometry, spacing, bubbles and SFX. If another
reference disagrees, this file wins. Preset name: `a-h-scroll`.
Canvas 800 wide, pure white page, one column, phone zoom, segment
800x3200 unless intake locks another height in writing. One beat per
phone screen; never two dialogue panels readable in one screen.

## Why episodes go stiff (the failure this prevents)
Four equal full-width boxes stacked with thin uniform gutters, same
two-shot framing, same bubble, no detail insert, no white pause, no
sound-first moment. It reads as slides, not a webtoon. Any plan that
looks like that FAILS before generation, however pretty the art is.
Bad example (real failure shape): rooftop night scene, 4 panels all
800 wide, all medium two-shots of the same pair, oval bubbles only,
no SFX, no gap over 60px, envelope never shown in detail, reveal in
same framing as setup. Fix: sky strip -> detail insert of envelope ->
thought in white -> tilted reaction -> tall borderless peak.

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
| H | overheard | none | bubbles only | no panel box | jagged bubbles in white before speakers |

Form law is this declared mix: bordered A-E, borderless F/G, no-panel
H. "Bordered or borderless, pick one" is superseded by this preset.
A different series may lock a different preset at intake, in writing,
with its own geometry table. Never improvise geometry per segment.

## Spacing: white is story time (single scale)
quick 120-200px, normal 300-550, pause/suspense 550-700,
scene-change/reveal 600-1000. Lone bubble or SFX sits in the gap and
is read before the next panel. Gaps must vary; three equal gaps in a
row is a defect. Segment height budget: panels + gaps + white-bubble
space must fit the locked segment height; if it does not fit, split
the segment, never shrink gaps below their band.

## Bubbles and SFX (shape = emotion, placement = timing)
- oval: normal speech; straddles panel edge or sits in empty art.
- spiky: angry or internal thought; alone in white.
- jagged: shout, off-screen, overheard; alone in white, stacked for
  argument. Tail may be `none-overheard` only before speakers appear.
- black-fuzzy: dark/despair thought, white text; alone in white.
- dotted: quiet thought; in white or empty art.
Bubble 450-680 wide, font 34-38 at 800 canvas, max 4 lines, about 12
words; split long locked lines across bubbles with white between,
words unchanged. Max 3 bubbles per panel, staggered vertically.
Every other bubble has a tail aimed at its speaker, stopping short of
the face, never crossing another bubble. SFX: hand-lettered bold
italic inside art near the action (edge crop allowed), or alone in
white before its panel (sound first, source next). One SFX per action
panel. SFX words come from the script only. Caption boxes only for
place/time/law, never to explain feelings the art must show.

## Anti-stiff variation matrix (measurable, validator-enforced)
Per episode plan (`panels_detail` in episode-plan.json):
1. At least 5 of the 8 panel types used; F or G at least once in a
   drama episode; D at least twice; H or white-bubble moment at
   least once.
2. Never 3 consecutive panels with same type, same shot size, or
   width+height+gap all within 10% of each other.
3. Never same framing (shot + subject count + camera side) 3x in a
   row. Conversation alternates: two-shot, single close, detail,
   reaction, over-shoulder, wide-rare.
4. Gap intents vary: at least one pause/scene gap per segment.
5. Bubble types: at least 3 types per episode when dialogue exists.
6. Camera matrix per panel: shot (ecu/close/medium/wide/detail),
   angle (eye/high/low/profile/back), subject count, screen
   direction. Wide establishes are rare and short; faces large.
7. Rhythm: panel heights and gaps follow intensity, never a metronome.
   Deliberate repetition is allowed only when the plan labels it
   `repeat_intent` (comparison, comedy, stillness) with a reason.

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

## Adaptation rule
Requirement not in A-H? Adapt from principles: width/tilt=intensity,
white=pause, bubble shape=emotion, sound before source, detail before
reveal, emotion before action. Record the adaptation in the plan.
Never break character, background, spacing or QC locks to adapt.
