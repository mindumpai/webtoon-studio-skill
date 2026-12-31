# Place and character reference consistency: good vs bad

Original synthetic reference example. No copied IP, art, or text.

Rule: every panel, image, and video shot names `place_id`,
`situation`, visible `background_elements` each with a `relevance`
reason (nothing irrelevant or random in the background), and
`place_state` (time, weather, damage, props, crowd, layout). The
place stays consistent unless a story beat changes it, recorded as
`story_beat`/`change_reason`. Locked place reference sheets live in
the shared `places/` workspace and a complete reference pack per
main character (front/side/back/three-quarter, close face, full
body, expressions, poses/actions, scale vs others, outfit variants,
signature details, do/don't drift) lives in the shared
`characters/` workspace; the registries track which references
exist. Selection is minimal sufficient and capped, never
dump-all: per generation, panel, or video shot, select only the
characters in frame at the needed angle/expression, the place
view shown, and relevant props, with why each; packs and the
place library are pools to select from, never attached whole.
The place/background library for the entire story (`planned_places`:
top-view map, close-ups, angle views, interior/exterior, day/night
variants in shared `places/`) is complete before episode production.
Movement between places follows map routes/landmarks with an
establishing beat, never a teleport.

Run from the repo root:

    python3 scripts/validate.py examples/place-consistency/segment-plan-good.json
    python3 scripts/validate.py examples/place-consistency/segment-plan-bad.json

The good plan passes, including panel P10 and video shot V02 where
the weather changes with a recorded story beat. The bad plan is the
same plan with one break of each kind, and must fail:

- `alley` removed from the place registry (panels P07/P08 have no
  place reference sheet).
- Panel P02 has no `situation`.
- Panel P03 background element marked `irrelevant`; panel P05
  background element has no relevance reason.
- Panel P10 weather changes with no `story_beat`/`change_reason`.
- Panel P06 character reference not attached; panel P07 place
  reference not attached.
- Video shot V01 has no `place_id` or place reference; V02 has no
  `situation` or character references.
- Main character Mina's reference pack is missing the back angle
  and the expression set.
- Market lane library is missing its top-view map and the night
  variant the night panels need; `alley` is planned but absent from
  the registry, so the place library is incomplete.
- Panel P03 attaches dump-all references; panel P05 attaches the
  spirit reference although the spirit is not in frame.
- Panel P07 changes place with no transition route/landmarks/
  establishing beat (teleport).
- Panel P08 bubble reading order is reversed.
