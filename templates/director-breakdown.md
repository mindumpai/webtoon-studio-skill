# Director breakdown: TODO episode

One panel, one shot. Exact dialogue lives in the script; this file
never changes words.

## Global direction

- 180-degree rule and screen sides per pairing:
- Entrance habits per character:
- Stillness and movement signatures:
- Shot rhythm: wide establish, medium talk, detail insert, reaction
  close. Never 3 same-size shots in a row.
- Light-as-emotion map (one dominant feeling per scene, from place
  sheet lighting/time variants):
- Place/situation map (place_id + situation in order; travel beats
  between them: leave, route landmark, arrive/enter, establishing
  panel; follows top-view maps/routes, no teleporting):
- Named silence beats (wide white gap, no sound effect):
- Light-as-emotion map (one dominant feeling per scene):
- Named silence beats (wide gutter, no bubbles/caption/SFX):
- Hero frames:
- Transition vocabulary (keep it limited):

## Segments

### Segment 01 (P01-P04)
Cause line: TODO (because of this, therefore...)

| Panel | place_id | situation | angle | shot | characters | background_elements (element + relevance each) | Background read (where + what, phone width) | place_state | reference_selection (ref / kind / subject / view / why, cap) | Implied movement | Blocking | Eyeline lands on | Sound | transition (on place change) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P01 | | | | | | | | | | push-in / pan / static | | | | |
| P02 | | | | | | | | | | | | | | |
| P03 | | | | | | | | | | | | | | |
| P04 | | | | | | | | | | | | | | |

Repeat per segment. Column names are the plan fields in
templates/segment-plan.json (`panels_detail`): `place_id`,
`situation` (what is happening there, plain text), `angle`, `shot`,
`characters`, `background_elements` (each `{element, relevance}`),
`place_state` (`time, weather, damage, props, crowd, layout`),
`reference_selection` (each `{ref, kind, subject, view, why}`, plus
`expression` for characters), and `transition`
(`{from, to, route, landmarks, establishing_beat}`) on a place
change. Background read is not a JSON field: it is the phone-width
check that `place_id` + `situation` + `background_elements` tell
the viewer where we are and what is happening, text covered.
Every background element traces to the place registry row's
`fixed_elements`, the place sheet, or a ledgered story prop; no
relevance reason means the element is cut. No random props, signs,
people, or objects. Scene-opening panel establishes place + situation
(landmark readable); close panels keep a landmark/anchor detail or
are marked deliberate blank/white. Place change carries a transition
record {from, to, route, landmarks, establishing_beat} following the
top-view map; no teleport confusion. Reference selection per panel
is the minimal sufficient set (in-frame characters at needed
angle/expression, shown place view, relevant props; why each; cap
min(6, in-frame + 3); never dump-all). Place state in -> out per
segment (time, weather, damage, moved props, crowd); any change
names its on-screen story beat or captioned time skip. Reveal
timing: what stays hidden until which scroll, and the first visible
clue after each pause.

## Causality audit

TODO: but/therefore chain checked scene by scene. No "and then" jumps.

## Director gate (fail means fix before generation)

- [ ] Chain unbroken, arrive/enter/meet/decide/leave shown
- [ ] Eyelines land on the named person or object
- [ ] Geography and screen-direction locks honoured
- [ ] Every panel names place_id, situation, angle, shot,
      characters, background_elements with relevance reasons,
      place_state, and passes the background-read check
- [ ] Every panel's reference selection minimal, why each, cap held;
      nobody/nowhere off-screen attached, no dump-all
- [ ] Scene changes have route + establishing panels; movement
      follows top-view maps, travel time plausible, no teleport
- [ ] Nothing irrelevant planned into any background; crowd only as
      the panel's situation / place_state crowd defines it
- [ ] Place-state changes each have a story beat or captioned skip
- [ ] Reveal timing planned; first visible clue after each pause named
- [ ] Dialogue locked before layout; bubble_space reserved per panel
- [ ] Layout guide attached for complex geometry, or boxes stated
- [ ] No planning marks or labels planned into final art
