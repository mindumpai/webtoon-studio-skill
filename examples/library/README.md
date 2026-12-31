# Example library

One webtoon ("The Last Ferry Bell") with two episodes, showing the
library layout: `library.json` lists webtoons and their episodes in
order, `index.html` is the library page linking each episode reader
(with its cover), and each episode is a normal episode folder.

    python3 scripts/validate.py examples/library

Characters and places are shared once at webtoon level
(`the-last-ferry-bell/characters/`, `the-last-ferry-bell/places/`),
never copied per episode: each episode's metadata pins them with
`character_registry: ../characters/registry.json` and
`place_registry: ../places/registry.json` plus registry/sheet
version pins. In a real library, create it and add episodes with
the scaffold script:

    python3 scripts/scaffold_series.py ~/my-library --library --title "My Library"
    python3 scripts/scaffold_series.py ~/my-library --add-episode 1 --webtoon "My Series"
    python3 scripts/scaffold_series.py ~/my-library --add-episode 2 --webtoon "My Series"
