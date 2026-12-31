# Backgrounds and world

## A small mapped world

A small, mapped, reused world beats random new backgrounds. Fixed map,
fixed neighbours, fixed routes; characters travel the same way every
episode. The whole place/background library is gathered or created
at story start (next section), not invented scene by scene during
production. New places after that are added deliberately, one at a
time, with map, views, and sheet before any panel uses them.

The world bible (templates/story-bible.md) holds: the world in one
line; the locked geography map; a per-place palette, light, and feeling
table; travel logic (walk, drive, or journey; no teleporting between
social or geographic worlds without a travel beat); reuse rules; the
plate list with status; and a quality checklist.

The owner's world law beats older bibles, research, and agent
proposals. Proposals stay labelled "proposed, awaiting pick" until
chosen. When a lock changes, record the winner and mark the loser
superseded; never mix both in one episode.

## STOP gate: place/background library first, whole story

Places get the same gate as characters, wider. At story start,
before episode production, panel planning, or any generation:

1. **Inventory the whole story.** Walk the full planned story/arc
   outline scene by scene and list EVERY background and room it
   uses: homes and each named room in them, streets, workplaces,
   routes, landmarks, interiors that appear once. If it is on
   screen anywhere in the planned story, it is in the inventory.
2. **Gather or create the reference images** for every inventoried
   place, in the shared `places/` library:
   - **Top-view map** (plan view): rooms/zones, walls, doors,
     windows, furniture and fixed props, entrances/exits, routes
     through and between places, landmarks, screen-direction/
     compass lock, and where each locked camera angle sits.
   - **Different angles:** wide establishing view, reverse angle,
     entry point-of-view, the two-shot/over-shoulder backgrounds
     dialogue scenes need, and any corner the story returns to.
   - **Close-ups:** landmark details, fixed props, door/window/
     counter corners, surfaces a hand or object touches.
   - **Interior and exterior** where both are shown, matched so
     the door/window positions agree across the wall.
   - **Day/night variants** for every time of day the story uses
     there, plus weather/season/situation variants (rain, festival,
     empty vs crowded) as named plates, not mood words.
3. **Sheet + situation notes + registry.** A detailed place sheet
   per place and a prose situation note per recurring situation
   (templates/situation-reference.md; the plan field is `situation`
   text, there is no situation registry). The
   registry lists `planned_places` (every background/room for the
   entire story), tracks each place's `library` reference images
   (`top_view_map`, `close_ups`, `angle_views`, `interior`,
   `exterior`, `day_variant`, `night_variant`; interior/exterior
   may be declared not-applicable with a reason only when the story
   never shows that side), and sets `library_complete: true` only
   when every planned place is registered and complete. Plans
   mirror this as `planned_places` + `place_library_complete`.
   Registry complete is the gate: episode production starts only
   after it passes.

Keep the library once in the shared series workspace, reused every
episode, never copied per episode (copies drift):

    series-workspace/
      places/registry.json          registry_version + planned_places
                                    + library_complete + one row each
      places/sheets/<place_id>.md   detailed sheet, versioned
      places/library/<place_id>-library.md
                                    library{} anchors: #top-view-map,
                                    #close-ups, #angle-views,
                                    #interior, #exterior,
                                    #day-variant, #night-variant
      episode-01/metadata.json      pins place registry + versions
                                    (../places/registry.json in a
                                    library: shared, never copied)

`place_id` is a stable slug (for example `ferry-dock`). Each
registry row also carries `fixed_elements[]`, default
`state{time, weather, damage, props, crowd, layout}`,
`situations[]`, `detail_elements[]`, and `planned_variants[]` —
the same row shape as `places[]` in templates/segment-plan.json,
which is the canonical schema (scripts/validate.py is the
checker).
`situation` is plain text per panel/shot (what is happening
there), not an id.
A new place, room, angle, or variant mid-story stops production:
add it to the inventory and world map, create its top-view map,
views, close-ups, and variants, write sheet + registry row +
version bump, state its route/landmark relation to known places,
then panels. A weak entry (missing angle, variant, or detail) is
extended first, identity of the place unchanged. No library entry,
no panel, no exceptions. A place is never invented inside a panel.

## Place sheet contents

Template: templates/place-sheet.md. Each sheet records:

- **Map and layout.** Position on the world map, neighbours, routes
  in and out; top-view map (rooms, walls, doors, windows,
  furniture, fixed structures, camera positions) anchored as
  `library.top_view_map` in
  `places/library/<place_id>-library.md` and named on the sheet. Interior panels must
  match this map: door, window, and furniture sides never swap.
- **Entrances and exits.** Which side, who uses them, sightline on
  entry, screen-direction locks (door side, table side, journey
  direction, who enters from which frame edge).
- **Landmarks.** The 2-4 features that make this place recognisable
  at phone width from any locked angle; at least one must be visible
  in every establishing shot of the place.
- **Fixed props and scale anchors.** What always sits where; door,
  stall, table, and object heights against the character size anchor.
- **Lighting and time variants.** Light direction and dominant
  feeling per time of day and weather (morning, noon, sunset, night,
  rain, festival...), each variant a named plate, not a mood word.
- **Camera angles.** The locked angle set (for example `wide-entry`,
  `counter-two-shot`, `window-close`), each with what it shows, what
  it hides, its empty plate, and its position marked on the
  top-view map. The set covers the angles the whole story needs
  there (establishing, reverse, entry, dialogue backgrounds,
  close corners), gathered at story start. Panels pick an angle
  from this set; a new angle is added deliberately, with its
  plate and map position, before use.
- **Reference image inventory.** Every map, plate, close-up, and
  variant image for this place, by kind and path, mirroring the
  registry row, so a missing view is visible before planning.
- **Palette** with exact values, and who lives, works, or belongs
  here.

## Situation notes

Template: templates/situation-reference.md. A situation is a place at
a kind of moment: market morning, empty night street, exam hall
before the bell. One prose note per recurring situation records: who
belongs there (which characters, what crowd, how many, doing what),
the activity, the mood as visual causes, time/weather/crowd state,
which background elements are present and active, and which are
forbidden in this situation. The same place in two situations must
read differently without changing its geography. The note is
guidance only: each panel/shot summarises it into the canonical
`situation` text field plus `place_state.crowd`.

## Fixed elements (registry `fixed_elements[]`)

Every place sheet details its fixed elements, one row each:
element, fixed or movable, position, story function (why it
exists), when it appears (always / named situations / named story
beats), and state if it can change; the registry row's
`fixed_elements` lists the element names. This is the only source
of background content: a visible background element that is not a
fixed element or a continuity-ledger story prop does not belong
in the frame, and the plan records each shown element as
`background_elements: [{element, relevance}]`.

## Every panel: place, situation, readable background, relevance

Every panel, image, and video shot names, in the director breakdown
and the generation prompt:

- `place_id`, `situation` (what is happening there), and `angle`
  (panels) / `camera` (video shots) from the place sheet.
- **`background_elements`**, each `{element, relevance}`: what it
  tells the viewer (where we are, what is happening, time, mood, a
  coming payoff). No reason, no element.
- **`place_state`** (`time, weather, damage, props, crowd, layout`),
  copied from the registry row's `state` and changed only with a
  `story_beat` / `change_reason`.
- **Background read:** the phone-width check (not a JSON field)
  that the background alone tells the viewer where we are and what
  is happening. At phone width the viewer must be able to
  tell where the characters are and what is happening there. The
  first panel of a scene establishes place + situation in full;
  closer panels keep at least one landmark or registered anchor
  detail visible, unless the panel is a deliberate blank/white form
  panel and the breakdown says so.

Nothing irrelevant, ever: no random props, signs, people, or objects
filling space. Crowd is a situation element, not decoration: count,
kind, and behaviour come from the situation note /
`place_state.crowd`, and crowd
faces never compete with the cast. Signs are pictograms; no readable
logos or pseudo-text. Empty background is better than invented
background.

## Place continuity: changes need a story beat

A place's state (time, weather, damage, moved or missing props,
crowd, decoration, open/closed) is ledgered per segment in the
continuity ledger and carried across episodes. It changes only
through an on-screen story beat (the reader sees it happen or sees
its immediate result with cause) or a captioned time skip
(`story_beat` / `change_reason` in the plan). No silent
redecorating, repairing, moving, or
repopulating between panels or episodes. Damage and moved props
persist until a beat fixes or moves them back.

## Background plates and the reference library

Generate and store empty-of-people plates for stable places, one per
locked camera angle and lighting/time variant, so characters
composite or animate in front of a consistent set. Every library
reference is anchored from the registry row's `library{}` into
`places/library/<place_id>-library.md` (`#top-view-map`,
`#close-ups`, `#angle-views`, `#interior`, `#exterior`,
`#day-variant`, `#night-variant`); the image files live beside it
in shared `places/`. Scenario stills (characters in place, in a
named situation) prove the combination works before an episode
depends on it. Templates: templates/place-sheet.md (the place),
templates/background-plate.md (one plate),
templates/situation-reference.md (the moment, prose note).

The library is a selection pool, like character packs: a generation
attaches only the one view actually shown (plate or close-up for the
named angle and variant), plus a situation still only when activity
or crowd must match. Never attach the whole library, other angles,
or other times of day "for consistency"; that imports the wrong
room geometry and light. Selection step and cap:
references/generation-qc.md.

## Relatability: the reader can walk the map

A place feels real when the reader could sketch it and walk a
character through it. Rules:

- **Routes are shown, not skipped.** A scene change to a known
  place carries a travel beat sized to the distance: leave through
  the mapped exit, pass a route landmark, arrive and enter. Short
  hops may compress to exit + establishing shot; long journeys get
  route panels or a captioned time skip plus establishing shot.
- **Establishing shots anchor.** First entry to any place, every
  scene change, return after a long absence, and after a time skip:
  an establishing panel with at least one landmark readable before
  close panels. Closer panels keep a landmark or registered anchor
  unless marked deliberate blank/white.
- **Geography never contradicts the map.** Neighbours stay
  neighbours, journeys keep their screen direction, doors and
  windows stay on their mapped sides, interior layout matches the
  top-view map, exterior and interior views agree across walls.
- **Distance and time stay plausible.** Travel takes the time the
  map implies; a character cannot cross town between two panels
  without a beat or caption. Crowd, light, and weather change with
  place and time, ledgered, never by teleport.
- **Audit test:** a blind reader can say where each scene is, how
  the characters got there, and what is next door. "They are just
  somewhere else now" is a defect, fixed with route/establishing
  panels, not explained in a caption alone.

## Look lock, parameterised per series

Style law is chosen at intake. Two worked shapes:

- **Clean flat serial look.** Thin crisp outlines, heavier on eyelids
  and overlaps; vivid base colours; one cel shadow; small sharp
  highlights; no airbrush or volumetric render; simple background
  detail near characters; empty top third for text; phone zoom, so
  characters are large, faces readable, wide establishing shots rare
  and short.
- **Cinematic lane.** Real space depth, soft depth of field, one
  dominant colour feeling per scene, cast colours stay true. Same
  workflow, different look law. Keep lanes separate; never blend two
  look laws in one episode.

Known drift to audit every episode: generations sliding glossy or
semi-painterly away from a flat lock.

Light is emotion, stated as a visual cause: morning gold, rain blue,
store white-green, sunset, neon. One dominant feeling per scene. Taste
tests: squint and there is one clear feeling; remove colour and it
still reads; swap the character and the scene must break, else identity
is too weak.

## Bans and locks

- No readable brand logos or pseudo-text signs. Signs are pictograms
  or shapes. Phone screens show shapes and ticks only, never unscripted
  words.
- Consistent scale relations (character, door, stall, object) every
  episode.
- Geography and screen-direction locks live in the continuity ledger:
  door side, table side, journey direction (for example left to right),
  who enters from the frame edge, who stays centre. A deliberate
  reversal is noted as meaning, not error.
- Generation prompts attach the minimal sufficient set selected
  for that frame (references/generation-qc.md): the one place view
  actually shown, one matching reference per in-frame character, a
  story-critical prop only if in frame, each with role and
  why-needed stated, under the cap. The place identity block is
  prompt text; the whole library is never attached. Place without
  cast, or cast without place, both drift; everything attached
  drifts differently and is also a defect.
