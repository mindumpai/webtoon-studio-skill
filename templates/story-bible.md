# Story bible: TODO series title

The owner's world law in this file beats older bibles, research, and
proposals. Proposals stay labelled "proposed, awaiting pick" until the
owner chooses. Record conflict winners here; mark losers superseded.

## World in one line

TODO

## Locks (copied from intake, held every episode)

- Form law:
- Style law:
- Episode length class:
- Ending type:
- Language pipeline:

## Geography map

TODO: fixed map, neighbours, routes. Characters travel the same way
every episode. At story start, inventory EVERY background/room the
whole planned story uses (planned_places) and complete the shared
places/ library for each (top-view map, interior/exterior angles,
close-ups, day/night variants; registry library_complete) before
episode production. New places later are added one at a time: map +
views + sheet + registry row first, panels after (STOP gate, same
as character sheets).

## Places

| place_id | Place | Palette | Light variants | Feeling | Who lives/works there | Sheet | Library | Situations (prose) |
|---|---|---|---|---|---|---|---|---|
| TODO-slug | TODO | | | | | places/sheets/TODO-slug.md | places/library/TODO-slug-library.md | TODO recurring moments |

Place sheets hold top-view map/layout, routes, entrances, landmarks,
fixed props, lighting/time variants, and locked camera angles; the
registry row holds `fixed_elements`, default `state`, and the
`library{}` anchors into places/library/<place_id>-library.md.
Situation notes hold who belongs, activity, and mood per recurring
moment (plan field: `situation` text). This bible summarises;
sheets, maps, and registries govern.
Libraries are selection pools: each generation attaches only the
minimal sufficient set for that frame, never the whole library.

## Travel logic

TODO: walk / drive / journey per route, with route landmarks and
travel time. Scene change = leave, route, arrive/enter plus an
establishing panel. No teleporting between social or geographic
worlds without a travel beat; the reader can always say how a
character got there.

## World rules and limits

TODO: the laws that make costs visible (what is conserved, what a
power or transformation costs, what restores it). Limits that differ
per character belong on their sheets too.

## Reuse rules

TODO: which plates, props, and places are reused; what may be new per
episode and what needs owner approval first. Shared places/ and
characters/ are reused every episode, never copied per episode.
Nothing irrelevant in any background: every visible element is in
the place registry row's `fixed_elements` / on the place sheet, or
a ledgered story prop, with a relevance reason in the plan's
`background_elements`. Place state changes
only through an on-screen story beat or captioned time skip.

## Forbidden

TODO: content bans, readable logos or pseudo-text, drift to audit
(for example glossy or painterly slide away from a flat lock).

## Quality checklist

- [ ] Map, neighbours, and routes unchanged or change recorded above
- [ ] Whole-story place inventory complete (planned_places covered,
      registry library_complete) before episode production
- [ ] Every place in this episode has a locked place sheet, registry
      row (fixed_elements, state, library anchors), top-view map,
      close-ups/angle views/day-night variants, situation notes
- [ ] Light stated as a visual cause, one feeling per scene
- [ ] Scale relations (character, door, object) consistent
