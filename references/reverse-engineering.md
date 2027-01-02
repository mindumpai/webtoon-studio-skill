# Reverse-engineer a reference (image / episode / video)

Goal: learn the structure and method of a webtoon that works, so an
agent adapts decisions instead of guessing. Never its art, characters,
words or an exact layout clone.

## 1. Rights gate first (the script refuses to run without it)

`--rights` is required:

| Basis | What may be stored |
|---|---|
| own | measurements, notes, a contact sheet |
| licensed / public-domain | same, and `--licence` names the licence or source |
| study-only (anyone else's published work) | numbers and your own notes only: no images, no thumbnails, quotes of 6 words or fewer |

The script never downloads. For a web link, save the file yourself
only where the site's terms allow it; otherwise take notes by reading
in a browser and mark every note `seen`.

## 2. Measure (machine, reproducible)

```
python3 scripts/re_extract.py extract SOURCE --rights study-only --out refs/ref-name/
```

SOURCE may be one image, a folder of segment images (read in name
order) or a video (frames every 2 s via ffmpeg). It measures, per
image: size, sampled palette, the gutter colour, panel bands between
gutters, panel heights, gaps, panels per 1000 px, distinct heights and
gaps, and thin text bands sitting in the gutter (captions).

Since v1.5.1 it also finds speech balloons: near-white, mostly filled
shapes inside a panel that do not touch its sides and hold dark text
rows. For each it reports, in 800px-master units, x, y, width, height,
aspect, fill, the number of text lines and the glyph height (the ink
height of one line: capitals plus any comma or apostrophe that sticks
out, about 1.0-1.3x the cap height), plus a per-image median
(`balloon_summary`). The skill's own 44 px Kalam Bold capitals (33 px
cap) read 33-42 px here, so compare like with like. On the skill's own
demo episode it found 14 of 14 balloons and counted every one's lines
right; on the reference episode it found 7 of 8, missing the tinted
thought balloon (tests/test_v151_refs.py).

Honest limits: it finds no faces, speakers or story beats, and it
misses balloons that are dark, tinted, cut by the panel edge, or sit in
a white gutter; a white shirt, sky or sign can pass as a balloon. It
was tested on this skill's own art, not on published pages. Check the
numbers by eye against the page before you adapt them.

## 3. Look and fill the manual fields (agent, labelled)

Open `refs/ref-name/extraction.json` and fill every `manual` field,
labelling each point `seen` or `inferred`: design theme, rendering /
palette / line, character positions and face size, camera shots,
transitions, reactions, how each situation is explained (shown /
caption / dialogue / SFX), narration system, balloon grammar (shape,
placement, tail, in-panel or not), font roles and sizes at 390 px,
story beats with their cause links, hook and cliffhanger. Fill
`adapt` (structure to take, for example "gap grows before every
reveal") and `do_not_copy` (characters, dialogue, art, logo, exact
layouts, and any flaw from plate 22).

## 4. Check, then use

```
python3 scripts/re_extract.py check refs/ref-name/extraction.json
```

FAILs: manual field empty, `adapt` or `do_not_copy` empty, a stored
quote over 6 words, or any image stored beside a study-only bundle.
The series LOCK sheet cites the bundle path for every rule it takes.
Template for hand notes: `templates/re-extraction.md`.
