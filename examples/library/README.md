# Example library

One webtoon ("The Last Ferry Bell") with two episodes, showing the
library layout: `library.json` lists webtoons and their episodes in
order, `index.html` is the library page linking each episode reader
(with its cover), and each episode is a normal episode folder.

    python3 scripts/validate.py examples/library

Episode folders here are copies of `examples/mini-example/` with
episode 2 metadata, so the structure validates end to end. In a real
library, create it and add episodes with the scaffold script:

    python3 scripts/scaffold_series.py ~/my-library --library --title "My Library"
    python3 scripts/scaffold_series.py ~/my-library --add-episode 1 --webtoon "My Series"
    python3 scripts/scaffold_series.py ~/my-library --add-episode 2 --webtoon "My Series"
