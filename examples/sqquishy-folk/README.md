# Structure example: Sqquishy Folk

Sqquishy Folk is a slime-town webtoon project. This folder shows how
that kind of series sits inside this skill's structure: locks, registry,
division, continuity, reader, metadata.

Segment images are REAL compressed thumbnails from Ep01 "One Drop"
(segments 01/08/18/28, embedded JPEG data). Full real excerpt:
examples/sqquishy-ep01-real/ (script, plan, thumbnails). Cast names
in registry docs here are structure labels; real cast is Kiro, Lumi,
Veno, Ondo, Nox.

What it demonstrates against the mini example: a different series
form lock (borderless fade custom preset instead of a-h-scroll,
locked on its LOCK sheet; lettering law unchanged), a longer episode shape
(16 panels in 4 segments here; a full drama episode in this lane runs
far longer, divided with scripts/divide_episodes.py), a cliffhanger
serial ending instead of a closed arc, and world rules where shape
changing has a visible cost that the continuity ledger must track.

Check it:

    python3 scripts/validate.py examples/sqquishy-folk
