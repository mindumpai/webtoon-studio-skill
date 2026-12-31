# Long episodes and division

## Canvas

800px-wide master, one column, phone-first. Segment height is a lock
chosen at intake (800x3200 story segments are a common choice; platform
slices may be 800x1280). Stitched segments make one long scroll episode.
One beat per phone screen. At most about 2 panels readable per screen,
and never two dialogue panels readable in one screen.

## Length is a parameter

Episode length numbers drift between projects because they are choices,
not constants. Pick a class at intake, write it in the story bible, and
hold it:

- Indie episode: about 20-40 panels.
- Standard serial episode: about 40-60 panels.
- Full story in one episode: about 56 panels, which divides as
  14 segments of 4.
- Long drama episode: up to about 66-76 panels.
- A roughly 1-minute video episode scales the same form down to fewer
  segments.

## Division math

Panels are produced in segments: one generated image holds a few
panels. 3-4 panels per segment is the working range. Use 1-2 for a big
reveal, complex action, or long lines. 5 is the suggested maximum; 6 or
more gets split at a natural break. Count insets and borderless moments
as panels.

Segment count is the total panels divided by panels per segment,
rounded up. Panels then spread as evenly as possible across the
segments, so sizes differ by at most one and the last segment is never
a leftover stub. 57 panels at 4 per segment is 15 segments: twelve of 4
and three of 3. Episodes spread the same way one level up, so a story
never ends with a tiny final episode.

`scripts/divide_episodes.py` does this math and documents it. Give it
panels, or beats with panels per beat:

    python3 scripts/divide_episodes.py --panels 112 --per-episode 56
    python3 scripts/divide_episodes.py --beats 28 --panels-per-beat 2

## Segment map first

Before any panel detail, write the segment map: segment, panels, beat,
cause, consequence. Panel numbering is continuous across the episode
(P01 to P56, say) and is the shared reference for the script, director
breakdown, reader criteria, audit, and metadata. If two files disagree
about a panel, the numbering settles it.

Hook panels are 1-3. The cliffhanger or closing sits in the last 3-5
panels. File breaks fall after scenes or in transition gutters; if a
scene spans files, match background tone and spacing at the adjoining
edges. A file boundary alone does not delay a reveal. Leading white
space does.

Naming: zero-padded segment files in reading order (`01.webp`,
`02.webp`, ...), cover separate. Split files may carry digit groups
(`03-1`), but filenames alone do not sort the story; order lives in the
metadata and episode plan.

## Form grammar (geometry owner: form-grammar-anti-stiff.md)

Panel types, geometry, gutter bands, and anti-stiff variation are
owned by form-grammar-anti-stiff.md and locked per series in the
LOCK sheet. This file does not restate them. Division only decides
how many panels and segments; form decides what each panel is.
