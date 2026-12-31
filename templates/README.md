# Templates

Fill-in files for every production document. The fastest start is the
scaffold script, which copies these into an episode folder in the
layout `scripts/validate.py` expects:

    python3 scripts/scaffold_series.py path/to/episode-01 --title "My Series"

For a library of webtoons and episodes (episodes 2, 3, 4, ...):

    python3 scripts/scaffold_series.py path/to/my-library --library --title "My Library"
    python3 scripts/scaffold_series.py path/to/my-library --add-episode 1 --webtoon "My Series"
    python3 scripts/scaffold_series.py path/to/my-library --add-episode 2 --webtoon "My Series"

| Template | Lands at | Holds |
|---|---|---|
| intake.md | intake.md | input as given, rights, open choices |
| story-bible.md | world/story-bible.md | story lock, world law, map, places, travel, reuse |
| beat-sheet.md | world/beat-sheet.md | beats with but/therefore cause links, shuffle test |
| thread-ledger.md | world/thread-ledger.md | setup-payoff pairs, subplot B + max 2 |
| retell-audit.md | world/retell-audit.md | blind retell 10/15/20, confusion list, relay tests |
| production-state.json | production-state.json | checkpoint stage + completed segments; resume checks first |
| character-sheet.md | characters/sheets/<slug>.md | one detailed sheet per character |
| character-registry.json | characters/registry.json | single source for the cast: main + reference_pack{} anchors into characters/references/<slug>/reference-pack.md |
| place-sheet.md | places/sheets/<place_id>.md | one detailed sheet per place |
| place-registry.json | places/registry.json | single source for places: planned_places, library_complete, fixed_elements, state, library{} anchors into places/library/<place_id>-library.md |
| situation-reference.md | with the place sheet in places/ | prose note per recurring moment; plan field is `situation` text, no situation registry |
| background-plate.md | backgrounds/ | one plate record per place/angle/variant |
| episode-plan.json | episode-plan.json | division: segments, panels, beats |
| segment-plan.json | segment-plan.json | canonical schema: story lock, locks, lettering, panels_detail (5-aspect panel_spec, place fields, numbered reference_selection), video_shots, stage gates |
| world-rules.md | world/world-rules.md | world rules, cost, limits |
| source-ledger.md | script/source-ledger.md | claim-by-claim source status |
| resource-ledger.md | world/resource-ledger.md | legal resource log |
| series-lock.md | world/series-lock.md | ONE LOCK sheet: form, style, nano-default lettering preset + LOCK colours/fonts, caption budget, ceiling |
| asset-manifest.json | asset-manifest.json | per-episode asset/licence log for the publish gate |
| director-breakdown.md | script/director-breakdown.md | shot per panel, eyelines, rhythm |
| dialogue-script.md | script/dialogue-script.md | exact text per panel |
| task-packet.md | script/task-packet.md | one handoff packet: owner, different reviewer, inputs, steps, tools, acceptance, evidence, failure path, status transition |
| continuity-ledger.md | script/continuity-ledger.md | locks, state chains, checklist |
| reader-criteria.md | script/reader-criteria.md | questions a first reader must answer |
| blind-audit.md | webtoon/blind-audit.md | blind retell, criteria scores, H1-H6 lettering checks, generator/auditor ids, findings with severity + proposed fix, max 2 rounds |
| metadata.json | metadata.json | what the reader and library consume; pins character/place registry versions (shared ../ pointers in a library) |
| video-clip-plan.md | video/clip-plan.md | clips, seconds, audio-first plan |
| library.json | library.json (library root) | webtoons -> episodes in order |
| library.html | index.html (library root) | library page: webtoon -> episodes -> reader |

The scaffold copies the episode templates and also generates the
shared-workspace starters itself: places/registry.json,
places/sheets/EXAMPLE-place.md, places/library/EXAMPLE-place-library.md,
and characters/references/EXAMPLE-character/reference-pack.md.
place-sheet.md, place-registry.json, and situation-reference.md are
the fill-in originals for those generated files and for later
places. One schema everywhere: templates/segment-plan.json is the
canonical panel/shot shape and scripts/validate.py is the checker;
registries use the same characters[] / places[] row shapes.

Replace every EXAMPLE and TODO. Delete guidance lines as you fill a
file in. A fresh scaffold fails validation on purpose, with no PASS
lines over placeholders: TODOs remain, the continuity checklist is
unticked, and no real segments are linked yet.
