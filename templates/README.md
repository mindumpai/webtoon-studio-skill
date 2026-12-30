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
| intake.md | intake.md | input as given, locks, rights, open choices |
| story-bible.md | world/story-bible.md | world law, map, places, travel, reuse |
| character-sheet.md | characters/sheets/ | one sheet per character |
| character-registry.json | characters/registry.json | single source for the cast |
| background-plate.md | backgrounds/ | one plate record per place |
| episode-plan.json | episode-plan.json | division: segments, panels, beats |
| director-breakdown.md | script/director-breakdown.md | shot per panel, eyelines, rhythm |
| dialogue-script.md | script/dialogue-script.md | exact text per panel |
| continuity-ledger.md | script/continuity-ledger.md | locks, state chains, checklist |
| reader-criteria.md | script/reader-criteria.md | questions a first reader must answer |
| blind-audit.md | webtoon/blind-audit.md | blind retell, scores, must-fixes |
| metadata.json | metadata.json | what the reader and library consume |
| video-clip-plan.md | video/clip-plan.md | clips, seconds, audio-first plan |
| library.json | library.json (library root) | webtoons -> episodes in order |
| library.html | index.html (library root) | library page: webtoon -> episodes -> reader |

Replace every EXAMPLE and TODO. Delete guidance lines as you fill a
file in. A fresh scaffold fails validation on purpose, with no PASS
lines over placeholders: TODOs remain, the continuity checklist is
unticked, and no real segments are linked yet.
