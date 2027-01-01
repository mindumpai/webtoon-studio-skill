# Character sheet: TODO name

Status: proposed / locked by owner on TODO / superseded by TODO
Version: 1
Registry version: 1
Workspace: characters/sheets/ (shared, reused every episode)

## Brief

- Role:
- Age (state adult where the story requires it):
- Job:
- Home:
- Flaw:
- Desire:
- Lane:

## Identity block (verbatim prompt text, never paraphrased)

TODO: one paragraph that fully describes this character's look,
material, palette with exact values, eye construction, motif, and
movement signature. Copy it exactly as prompt text into panels/
shots where this character is in frame; it never justifies
attaching the whole pack.

## Silhouette and differentiation

- Silhouette in one line (recognisable filled black):
- Height and mass against the size anchor:
- Surface / material and light behaviour:
- Eye shape and placement:
- Mouth:
- Colour values (not only hues):
- Body-grown motif or accessory:
- Movement signature (locomotion, squash limits, idle, emotion leak):
- Voice:
- Traits shared with other mains (max 2, list them):

## Sheet contents

- Turnaround: TODO front / three-quarter / side / back, same scale.
- Expressions: TODO at least 6 (neutral, joy, anger, grief, shock, fear).
- Poses: TODO at least 3 actions this character really does.
- Palette: TODO hex for skin, hair, main outfit, accent.
- Drift to refuse: TODO what must never change between panels.

## Reference pack (many images, shared characters/references/TODO-name/)

This pack is a selection pool, not an attachment bundle. Per
generation attach only the minimal sufficient set: one reference
matching the angle/expression/outfit actually in frame (a second
only if face/signature detail is focal or scale must read), the
shown place view, relevant props; why each, cap held, never
dump-all, never attach this character when off-screen. The
registry row's `reference_pack{}` tracks which of these exist, as
anchors into `characters/references/TODO-name/reference-pack.md`
(`#front`, `#side`, `#back`, `#three-quarter`, `#close-face`,
`#full-body`) plus `expressions`, `poses_actions`,
`scale_vs_others`, `outfit_variants`, `signature_details`,
`do_drift`, `dont_drift`; a missing one for a planned shot means
extend the pack first, never improvise.

- [ ] Turnaround: front, side, back, three-quarter (full body, neutral
      background, consistent scale with size anchor)
- [ ] Close face: front + three-quarter, neutral + signature
      expression, eye construction readable
- [ ] Full body: signature stance + locomotion key poses
- [ ] Expressions: 6-12 labelled, same head angle
- [ ] Poses/actions: idle, extremes, signature action, repeated
      interaction poses, alternate/weakened forms
- [ ] Scale vs others: cast lineup at true scale; pairwise vs anchor
      and each main sharing panels; phone-shrink + grayscale versions
- [ ] Outfit variants: every locked outfit front + back, when worn
- [ ] Signature details: motif, accessory attachment, hands/feet,
      palette swatches with exact values
- [ ] Do/don't drift examples: correct beside known wrong versions,
      each labelled with why it fails
- [ ] Construction notes: height vs anchor, mass ratios

## Power or ability profile (if the genre uses it)

- Base form / best form / weak form:
- Hold duration:
- Visible limit sign:
- What restores them:

## Checks

- [ ] Black-silhouette naming test
- [ ] 390px phone test and 64px avatar crop
- [ ] Grayscale test
- [ ] Same-face and recolour checks against the cast
- [ ] Stress test: new pose from the identity block only
- [ ] Originality check against references and idea libraries
- [ ] Owner pick recorded above; registry row added

## Reuse and version history

- Used in episodes: TODO list; this pinned version governs, and
  per generation only the selected matching reference is attached
- v1: TODO date, owner pick, what locked
- Change rule: new version file/section + registry_version bump +
  owner pick; keep superseded sheet, never rewrite history in place
