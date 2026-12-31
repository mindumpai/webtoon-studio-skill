# Characters, registry, consistency

## Rule: all character sheets first, in the workspace, reused

Before creating the entire webtoon (episode division, panel plans,
generation), create detailed sheets for the WHOLE cast first: leads,
support, recurring, speaking, and mentioned-only characters who may
appear. Start from the worked examples in this repo
(`examples/mini-example/characters/sheets/`) and add MORE detail, not
less: brief, verbatim identity block, silhouette/differentiation,
turnaround, 6-12 expressions, poses/alternate/weakened forms, detail
callouts, palette values, construction/do-not-drift, movement, voice,
power limits where used, checks, version history.

Keep them once in the series workspace and reuse throughout every
episode and the whole story:

    series-workspace/
      characters/registry.json        registry_version + one row each
      characters/sheets/<name>.md     detailed sheet, versioned
      characters/sheets/<name>-v1.md  superseded versions kept
      characters/references/<slug>/reference-pack.md
                                    reference pack anchors (below)
      episode-01/metadata.json        pins registry + sheet versions
      episode-02/metadata.json        same shared sheets, pinned

Never copy sheets into each episode folder (copies drift). A library
webtoon shares `characters/` across its episodes; episode metadata
points at it with `character_registry`. A new character mid-story
stops production: sheet + registry row + version bump first, panels
after. The pinned sheet version governs; per generation, attach
only the minimal sufficient set selected from the pack for that
frame (see "Selecting references per generation" below), never the
whole pack.
after. Attach the exact pinned sheet version for every in-frame character
to every generation (selected extras only beyond that).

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

## Reference pack: many images per main character

A sheet describes; a reference pack proves. Every main character
(`main: true` in the registry) gets a pack of many reference
images anchored in shared
`characters/references/<slug>/reference-pack.md` (image files
beside it), created with the sheet, before panels, and reused
every episode.
Support/recurring characters get the same pack scaled to their screen
time (turnaround + close face + expressions at minimum). The pack
covers, as separate named images:

- Turnaround: front, side, back, three-quarter (full body, neutral
  background, consistent scale with the size anchor).
- Close face: front and three-quarter, neutral and signature
  expression; eye construction readable.
- Full body in signature stance and in motion (locomotion cycle key
  poses).
- Expressions: 6-12, labelled, same head angle so only the face
  changes.
- Poses/actions: idle, extremes, signature action, interaction poses
  the story repeats (holding, sitting, fighting, working), alternate
  or weakened forms.
- Scale vs others: cast lineup at true relative scale, plus pairwise
  height/mass against the size anchor and each main they share panels
  with.
- Outfit variants: every locked outfit, front and back, with when it
  is worn; wardrobe changes are pack additions before use.
- Signature details: close-ups of motif, accessory attachment, hands/
  feet or equivalent, palette swatches with exact values.
- Do/don't drift examples: correct beside the known wrong versions
  (wrong hair, palette swap, same-face, age drift), each labelled
  with why it fails. Generators and auditors check against these.

The registry row's `reference_pack{}` tracks which references
exist per character (see below): a missing reference for a
planned panel or shot means extend the pack first, identity
unchanged, never improvise the angle in generation. A cast lineup
alone is not a pack.

## Selecting references per generation (minimal sufficient set)

The pack is a library, not an attachment bundle. Attaching every
reference to every generation is not optimal: extra images dilute
identity, import wrong angles, outfits, and backgrounds, and can
pull a character toward a pose or expression the frame does not
want. Before each generation, run the selection step in
references/generation-qc.md and attach, per character actually in
frame, only:

- One best-matching reference: the angle, expression, outfit, and
  form this frame actually shows (three-quarter close face for a
  three-quarter close-up; back view only if the back is shown).
- A second reference only when the frame's focal point needs it:
  close face for a face-led panel, signature-detail close-up when
  the motif/accessory is the subject, scale lineup only when
  relative height/mass between in-frame characters must read.
- The do/don't drift example only when this frame has that known
  drift risk; wrong examples attached routinely can contaminate.
- Nothing for characters not in frame, outfits not worn, forms not
  shown, or expressions not used. "For consistency in general" is
  not a reason; each attached image gets a why-needed line for
  this frame and a what-to-ignore note (pose/background/outfit).

The character's identity block is copied verbatim as prompt text
for in-frame characters; the full sheet image is attached only if
it is itself the selected reference. Cap and recording format:
references/generation-qc.md (in-frame characters + 3, ceiling 6).

## Registry: single source of truth

One row per character or recurring asset in
`characters/registry.json`, under a top-level `registry_version`:
`name`, `main`, `role`, `sheet`, `identity_block`, `palette`,
`voice`, `status` (locked before use), `version`, and for mains
`reference_pack{front, side, back, three_quarter, close_face,
full_body, expressions, poses_actions, scale_vs_others,
outfit_variants, signature_details, do_drift, dont_drift}` —
anchors into `characters/references/<slug>/reference-pack.md`
plus the named expression/pose/outfit/detail/drift lists. Same
row shape as `characters[]` in templates/segment-plan.json, the
canonical schema (scripts/validate.py is the checker), so anyone
can see which angles/expressions/poses/outfits exist and which
are missing before planning a panel that needs them. Episode metadata pins
`character_registry_version` and `character_versions` so an old
episode stays reproducible after a sheet changes. Every other file references the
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
- Every generation attaches the minimal sufficient set selected
  for that frame (above): normally one matching reference per
  in-frame character plus the one shown place view, each with a
  numbered role and why-needed line (identity, place view, prop,
  layout, previous segment). Dump-all attachment, and attaching
  anyone not in frame, are defects. A cast lineup alone is not a
  pack, and a pack attached whole is not selection.
- Every generation attaches one locked sheet per in-frame
  character (mandatory); a cast lineup alone is not enough. Place,
  prop, layout, and previous-segment references are selected extras
  with numbered roles; dump-all attachment is a defect. Sheet
  identity wins over bible/script text; a story-state override is
  stated in the prompt and audit.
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
- Selection audit: sampled generations show a written minimal set
  (why each image, cap respected, nobody off-screen attached).
- Originality check against references and libraries.
- Owner gate: the owner's pick locks, nobody else's.

## Differentiation map and stress tests (absorbed, self-contained)

Brief before drawing: role, age, job, home, flaw, desire. Every
visual choice needs a character reason. Set five shared world
style rules first, cast second. Explore silhouettes before lock
(many thumbnails for mains, fewer per direction); owner pick is
recorded, options come before lock, never after.

**Differentiation map:** table the cast on silhouette, mass,
surface, eyes, mouth, colour value, motif, movement, and voice.
No two mains share more than two; recolour-only difference is a
fail, same-face is a fail. Tests: black-fill silhouette read,
390px and 64px shrink read, grayscale value read (material
identity survives grayscale). Movement signature per character:
locomotion, squash/stretch limits, emotion leak, timing as
weight.

**Sheet completeness:** turnaround, 6-12 expressions, signature
poses, detail callouts, construction notes, do/don't drift panel
naming the three common errors, and a verbatim identity block
that is never paraphrased per generation. Cast lineup at true
scale, plus phone-shrink and grayscale versions.

**Stress test:** generate the character in a new pose and scene
from the identity block plus sheet only. Still recognisable
means the sheet works. Drift check is side-by-side against the
locked sheet. A sheet change is a new version plus owner pick;
the old version stays, marked superseded.

Pitfalls: accessory as identity, over-detail that dies at phone
size, hero then clones, skipped back view or expressions,
pretty but unreadable, motion as decoration.
