# Characters, registry, consistency

## Brief before drawing

Role, age, job, home, flaw, desire, lane. Every visual choice needs a
character reason. Generic design is a default cute form plus a colour
swap plus one accessory. Prevent it structurally:

1. **Style grammar first.** Five shared world rules: silhouette family,
   surface or material, eye system, colour logic, movement signature.
   One repeated motif grown from the body. One forbidden default.
2. **Silhouette exploration.** 20-30 black silhouettes per main
   character, or 8-12 per direction. Detail only after a silhouette
   wins.
3. **Differentiation map.** Compare mains across silhouette, height and
   mass, surface, eye shape and placement, mouth, colour value (not
   only hue), body-grown motif or accessory, movement, voice. No two
   mains share more than 2 traits. Recolour-only is a fail.
4. **Options before lock.** 2-3 style directions as cast sheets, same
   cast, side by side. Only the owner's pick locks. Never silently
   replace a locked design.

Silhouette is king: recognisable filled black, at 390px phone width,
and as a 64px avatar crop. Shape language mixes per character while the
family stays consistent. Material is identity (substance, translucency,
finish, inclusions, light behaviour) and must survive grayscale. The
eye system is locked per world and varied per character; same-face is a
fail. Movement signature per character: locomotion, squash and stretch
limits, idle, emotion leak. Timing is weight: heavy means slow
anticipation and a long settle, light means quick springy overshoot.
One focus staged at a time.

Where the genre uses powers, give each character a profile: base form,
best form, weak form, hold duration, visible limit sign, what restores
them. Conservation laws (mass, moisture, charge) make limits visible.

## Reference sheet

One sheet per locked character, neutral background, consistent scale
with a size anchor:

- Turnaround: front, side, back, three-quarter.
- 6-12 expressions. Poses: idle, locomotion, extremes, signature
  action, alternate forms.
- Detail callouts: eye construction, surface, accessory attachment,
  palette with exact values.
- Construction notes: height against the anchor, mass ratios, a
  do-and-don't drift panel.
- One verbatim identity block for prompts. Copy it exactly into every
  generation; never paraphrase it per generation.

Keep a cast lineup at true relative scale, plus phone-shrink and
grayscale versions, beside the sheets.

## Registry: single source of truth

One row per character or recurring asset in
`characters/registry.json`: name, role, sheet path, identity block,
palette, voice, status, version. Every other file references the
registry. When cast data conflicts between files (height or palette in
a sheet against a continuity file, say), the registry wins and the
loser is fixed before generation.

Rules that prevent the common failures:

- New character means sheet first, registry row second, panels third.
  Never invent a character inside a panel.
- A missing view or form (expression, side or back, scale, weakened or
  alternate form, prop) means extend the sheet first, identity
  unchanged.
- A background character seen twice is the same person.
- Support characters with dialogue or recurring presence need sheets
  too. Audits fail on sheet-less support characters rendered three
  incompatible ways.
- Every generation attaches the exact sheet for every character in
  frame; a cast lineup alone is not enough. Assign each input image a
  numbered role: identity, layout, previous segment, background plate.
- Compare sheet against panel before delivery. Drift means reject,
  never accept a near-miss as canon.
- A design change is a new version note plus the owner's pick. Old
  sheets are kept and marked superseded.

`scripts/validate.py` enforces the mechanical part: every cast member
and every speaker in the script is registered, every registered sheet
exists, and no sheet file sits outside the registry.

## Idea libraries

External character-sheet collections may be studied for archetype,
silhouette, outfit logic, prop, palette, expression grid, and sheet
layout. Then generate a new original: new face, name, outfit, palette.
Shortlist by story role, credit the source in project notes, verify
commercial terms before any commercial use, and never publish library
designs as the cast. See CREDITS.md for the library credited here.

## Consistency checks

Any fail means fix before delivery:

- Black-silhouette naming test: can a reader name each main filled
  black?
- 390px phone test and 64px avatar crop test.
- Grayscale test: material and value still read without colour.
- Same-face check and recolour/differentiation check.
- Physics and material check against the world rules.
- Drift check, panel beside sheet.
- Stress test: a new pose or scene from the identity block only.
- Originality check against references and libraries.
- Owner gate: the owner's pick locks, nobody else's.
