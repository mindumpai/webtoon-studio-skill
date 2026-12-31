# Video clip plan: TODO episode

Video only after the owner approves the webtoon. Real animated clips,
real motion synced to dialogue, never a panned animatic. Audio first:
lock lines, record the full voice track, measure, then set clip
lengths to audio plus or minus 0.3s. About 2.2 words per second.
One action per clip.

## Gate-0 reconciliation

- Governing plan: this file. Director breakdown, shot list, and clip
  plan agree, no conflicts.
- Totals: runtime TODOs, clips TODO, shots TODO, hero clips TODO.
- Reference libraries fixed and approved: character reference packs
  (many angles per main character) and the whole-story place library
  (places/library/<place_id>-library.md anchors: top-view map,
  close-ups, angle views, interior/exterior, day/night variants),
  props, locked voice samples, scenario stills. Libraries are selection pools: each
  clip attaches only its minimal sufficient set (below), never
  dump-all.
- Voice pack sample rate and speed verified before timing.
- Master lengths: TODO (for example 60s / 120s / custom, hook and
  ending kept, middle trimmed). Vertical 9:16 master.

## Clips

| id | duration_s | action (one only) | Talking / exact line | place_id | situation | camera | characters | background_elements (element + relevance each) | Background read (where + what, phone width) | place_state | reference_selection (ref / kind / subject / view / why, cap) | transition (on place change) | Sound |
|---|---|---|---|---|---|---|---|---|---|
| V01 | TODO | TODO | TODO | TODO | TODO | TODO | TODO | TODO | TODO | TODO | TODO | TODO | TODO |

Repeat per clip. Column names are the plan fields in
templates/segment-plan.json (`video_shots`): `id`, `duration_s`,
`action`, `camera` (video shots say `camera`; panels say `angle`),
`characters`, `place_id`, `situation`, `background_elements`
(each `{element, relevance}`), `place_state`,
`place_reference_attached`, `character_references_attached`, and
`reference_selection` (each `{ref, kind, subject, view, why}`).
Background read is the phone-width check, not a JSON field. Same
background discipline as panels: elements trace to the place
registry row's `fixed_elements`, the place sheet, or ledgered
story props; nothing irrelevant (no random props, signs, people,
objects); place_state changes only with a `story_beat` /
`change_reason`; a place change carries `transition`
(`{from, to, route, landmarks, establishing_beat}`).
Captions come from the locked script, not
auto-transcription. Tool-generated audio is muted; recorded audio is
final. Minor roles narrated rather than voiced where variants are
scarce.

## Gate

- [ ] Stills approved before generation (place + situation read from
      the background, nothing irrelevant)
- [ ] Every clip names place_id, situation, camera, characters,
      background_elements with relevance reasons, place_state
- [ ] Every clip's reference selection is minimal (in-frame
      characters at needed angle/expression, shown place view,
      relevant props), why each image, cap held, no dump-all
- [ ] Scene changes follow map/routes with establishing shots; no
      teleport confusion
- [ ] One generation per planned clip; fixes in edit first
- [ ] Motion synced to dialogue; no slideshow
- [ ] Owner approves final cut before any upload

## Motion design per clip (handoff fields)

| id | motion verb (impact/directional/reveal/organic/mechanical) | ease (out enter / in exit / in-out move) | build-breathe-resolve timing | transition meaning | audio layers |
|---|---|---|---|---|---|
| V01 | TODO | TODO | TODO | TODO | dialogue / music / ambient / effects |

No motion verb means the shot is not designed. Exit speed and
direction match the next clip's entry. Stillness after motion is
a choice, recorded, not a default.
