# Place sheet: TODO place name

place_id: TODO-stable-slug
Status: proposed / locked by owner on TODO / superseded by TODO
Version: 1
Registry version: 1
Workspace: places/sheets/ (shared, reused every episode)

STOP gate: this place is in the whole-story background library
(inventoried at story start in planned_places; top-view map, angles,
close-ups, day/night variants gathered/created; registry
library_complete) before any panel set here is planned or generated,
same as character sheets. New place/room/angle/variant mid-story =
map + views + sheet + registry row first, panels after. No library
entry, no panel.

## Identity block (verbatim prompt text, never paraphrased)

TODO: one paragraph that fully describes this place: kind of place,
layout, landmarks, materials, palette with exact values, light
character, feeling. Copy it exactly as prompt text into panels/
shots set here; it never justifies attaching the whole library.

## Map and layout

- World map position and neighbours:
- Routes in and out (walk / drive / journey, travel time):
- Top-view map (registry library.top_view_map anchor
  places/library/TODO-place-library.md#top-view-map): rooms,
  zones, walls, doors, windows, furniture, fixed structures, camera
  positions; interior panels must match it (sides never swap):
- Routes: neighbours, path/road/stairs to each, travel time, route
  landmarks, screen direction of each journey:
- Interior/exterior boundary (doors, windows, openings):

## Entrances and exits

- Each entrance: which side, who uses it, sightline on entry:
- Screen-direction locks (door side, table side, journey direction,
  who enters from which frame edge, who stays centre):

## Landmarks (recognisable at phone width)

TODO: 2-4 features that make this place unmistakable. At least one is
visible in every establishing shot; close panels keep one landmark or
registered anchor detail unless marked deliberate blank/white.

## Fixed props and scale anchors

- Fixed props and exactly where they sit:
- Scale anchors (door, stall, table, key objects vs character height):

## Who belongs here

- Lives / works / regularly present:
- Never appears here without a story reason:

## Lighting and time variants (each a named plate, not a mood word)

| Variant | Light direction | Dominant feeling (visual cause) | Plate |
|---|---|---|---|
| morning | | | places/library/TODO-place-library.md#day-variant |
| noon | | | |
| sunset | | | |
| night | | | |
| rain / other | | | |

## Camera angles (locked set; panels pick from this list)

| Angle id | Shows | Hides | Landmarks visible | Empty plate |
|---|---|---|---|---|
| wide-entry | | | | places/library/TODO-place-library.md#angle-views |
| TODO | | | | |

A new angle is added here deliberately, with its empty plate and
map position, before any panel uses it.

## Reference image inventory (registry `library{}` anchors)

All anchors point into the one library file for this place,
`places/library/TODO-place-library.md`; the images themselves live
beside it in shared `places/`.

- [ ] top_view_map: places/library/TODO-place-library.md#top-view-map
- [ ] close_ups (landmarks, fixed props, door/window corners):
      places/library/TODO-place-library.md#close-ups
- [ ] angle_views (at least 2, incl. reverse + dialogue
      backgrounds): places/library/TODO-place-library.md#angle-views
- [ ] interior / exterior (or {not_applicable: reason} only when
      the story never shows that side):
      places/library/TODO-place-library.md#interior / #exterior
- [ ] day_variant / night_variant for times the story uses:
      places/library/TODO-place-library.md#day-variant / #night-variant

## Fixed elements (registry `fixed_elements[]`; only source of background content)

| Element | Fixed/movable | Position | Story function (why it exists) | Appears when | State |
|---|---|---|---|---|---|
| TODO element | fixed | | | always / situation / beat | |

The registry row's `fixed_elements` lists these element names;
this table holds the detail. Every visible background element in
any panel, image, or video shot traces to a row here or a
ledgered story prop, and the plan records it as
`background_elements: [{element, relevance}]`. Anything else is
irrelevant and is removed: no random props, signs, people, or
objects.

## Default state (registry `state{}`)

TODO: time, weather, damage, props, crowd, layout as this place
normally is. Panels copy it into `place_state` and change a field
only with a `story_beat` / `change_reason`.

## Situations in this place

TODO: recurring kinds of moment here (who belongs, activity,
mood, allowed/forbidden background elements), as prose notes
(templates/situation-reference.md). The plan field is `situation`
(plain text: what is happening in this panel/shot); there is no
separate situation registry or id.

## Rules

- Signs are pictograms or shapes. No readable logos or pseudo-text.
- Screens show shapes and ticks only, never unscripted words.
- Place state (time, weather, damage, moved props, crowd) changes
  only through an on-screen story beat or captioned time skip,
  ledgered in the continuity ledger (`story_beat` /
  `change_reason` in the plan).
- Generation attaches only the selected minimal set: the one plate
  or close-up for the angle/variant actually shown (situation still
  only if activity/crowd must match), one matching reference per
  in-frame character, why each, cap held. Never the whole library.
- Scene changes follow the map: leave, route landmark, arrive/
  enter, establishing panel with a readable landmark. No teleport.

## Checks

- [ ] Top-view map, routes/neighbours, entrances, landmarks, scale
      anchors recorded; interior/exterior agree across walls
- [ ] Library inventory complete: angles, close-ups, day/night and
      other variants the whole story needs here
- [ ] Detail registry complete; every element has a story function
- [ ] Recurring situations noted; plan `situation` text + crowd
      will match them
- [ ] Squint test: one clear feeling; grayscale still reads; place
      recognisable at 390px with text covered
- [ ] Owner pick recorded above; registry row added

## Reuse and version history

- Used in episodes: TODO list; this pinned version governs, and
  per generation only the shown view is attached (selection step)
- v1: TODO date, owner pick, what locked
- Change rule: new version + registry_version bump + owner pick;
  keep superseded sheet, never rewrite history in place
