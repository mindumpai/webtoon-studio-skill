# Scroll reader and library

## One reader per library

One central scroll page per library, not a separate artifact per
episode. Episodes are listed by whole-webtoon name. Each episode opens
as ordered segments in one continuous scroll, cover first, then
segments in reading order from the metadata and episode plan.

An episode folder carries its own reader at `reader/index.html`
linking the cover first, then every segment in episode-plan order.
`scripts/validate.py` checks that every link resolves to a real file
and that the linked order is exactly cover, then segments in reading
order; a reversed or cover-less reader fails.

## Library layout

A library folder holds webtoons, each holding episode folders. The
library page links webtoon -> episodes in ascending order -> each
episode reader (with its cover). It does not duplicate segment lists.

    my-library/
      library.json                 webtoons -> episodes (number, title, path, cover)
      index.html                   library page, generated from library.json
      my-series/episode-01/        episode folder, reader/index.html inside
      my-series/episode-02/
      other-series/episode-01/

Templates: `templates/library.json` and `templates/library.html`.
Create and grow a library with the scaffold script; adding an episode
creates its folder from the episode templates, inserts it in order in
`library.json`, and regenerates the library page links:

    python3 scripts/scaffold_series.py ~/my-library --library --title "My Library"
    python3 scripts/scaffold_series.py ~/my-library --add-episode 1 --webtoon "My Series"
    python3 scripts/scaffold_series.py ~/my-library --add-episode 2 --webtoon "My Series"
    python3 scripts/scaffold_series.py ~/my-library --refresh   # after a cover path changes
    python3 scripts/validate.py ~/my-library

`validate.py` on a library checks: webtoons and episodes listed once
each in order, every episode folder passes the episode checks,
metadata episode numbers match the library, and the library page
links resolve to each episode reader and cover in exactly that order.
See `examples/library/` for a passing two-episode library.

## Production review page

Keep review separate from reading. The production review page shows the
joined sequence first at phone width, with a planned-frame overlay
toggle, and panel actions, dialogue, and speakers checked against the
plan. Review notes are production-only (they may contain local paths
and story details) and never ship as the reader page.

## Verification gate

Screenshot the reader at phone (about 390px), tablet (about 768px),
and desktop (about 1280px and up). No overlap, clipping, horizontal
scroll, or broken images. Text readable. Layout stacks instead of
squeezing. Every control clicked and proven to work. Code inspection
alone is not verification; if a screenshot shows a problem, fix and
re-render before calling it ready.

Check the joined scroll, not only single segments: adjoining edges
match in background tone and spacing, gutters read as planned story
time, bubbles stay inside panels with tails and reading order
correct at phone width (design section 4 checklist), and no two
dialogue panels land readable in one phone screen.

## Serial queue discipline

One episode passes neutral audit before scaling to a queue or swarm.
For serial publishing after that, keep finished episodes ahead of
the publish cadence (a working rule: 3 ahead for daily). Judge
performance by the median over 10-20 episodes, not by one hit.
Nothing publishes before the owner's approval, however deep the
queue is.
