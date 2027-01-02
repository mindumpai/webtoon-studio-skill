# Changelog

All notable changes to webtoon-studio are recorded here. Versions follow
Semantic Versioning. A version is published only after review, fixes,
re-test/compare, and merge; the GitHub tag/release is created from the
merged commit, never from an unreviewed branch.

## [1.6.0] - 2027-01-02 (pull request #15, merged on the owner's request after review; no release tag yet)

The owner's review: balloons looked pixelated and unclear, letters did
not look natural, and every balloon was the same flat white, unlike
modern webtoons. The cause was the drawing, not the layout.

### Fixed
- Pixelated, uneven balloons. Every balloon, joined group, caption and
  sound is now drawn alone at 4x and scaled down with Lanczos in
  premultiplied alpha (scripts/lettering_looks.py). Outlines come from
  one mask per shape grown by the line width, so they are even all
  round and close by construction.
- The notch at every tail joint: the tail was pasted over the oval and
  the outline under it painted out, leaving two stubs. Body and tail
  are now one mask, and the two inside corners of the joint are
  rounded.
- Thought clouds and bursts drew one outline per bump, crossing inside
  the shape; now one outline round the whole shape.
- Thought-cloud bumps reached up to 20% past the ellipse the engine
  checked, so a thought could spill past its panel or the canvas
  (reference episode P09). The bumps now stay inside it (test).

### Added
- Balloon looks: classic (default), soft, borderless, tint, gradient,
  glow, neon, dark, veil, impact; caption looks: paper (default), dark,
  clean, float. A series sets `balloon_look` and `caption_look`, a line
  sets `look`, `speaker_fills` tints each speaker. `system` lines are
  always neon and `despair` lines dark. New fails: LOOK-UNKNOWN,
  LOOK-CONTRAST (text under 7:1). controls.py suggests a series look
  and caption look per genre and fails a single-line look used for a
  whole series. references/lettering-looks.md owns the topic; plates
  29, 30 and 31 show every look, container and chain.
- More options for more scenes (owner's request): series looks ink,
  grey, retro, pop; single-line looks warm, cool, sepia, ghost, fire,
  ice, toxic, royal; caption looks night, sepia, bar, float-dark; and
  four new registers: tremble (wavy, shaking voice), electric (toothed
  edge: phone, radio, TV), flashback (wavy, always sepia) and
  fuzzy-thought (fine radiating edge, seen in True Beauty). The
  validator knows every engine register (test). Plate 30 shows them.
  22 balloon looks, 8 caption looks, 13 shapes in all.
- Any container (owner: "it doesn't have to be a bubble always"):
  plain talk may sit in an oval, box, sharp rect, pill, cushion or
  cut-corner box, per line (`shape`) or per series (`balloon_shape`).
  Registers whose shape carries meaning keep it (SHAPE-LOCKED);
  unknown shapes fail (SHAPE-UNKNOWN). Plate 31.
- Long lines are chained, never cut (owner: "I don't want to consider
  the length of the narration"): `letter.py chain` splits a line over
  15 words or 2 sentences, or a narration over 18 words, word for word
  into joined balloons or caption boxes stacked in the panel; a piece
  may move to the next panel. The text checks rejoin the pieces
  (`chain_texts`), so the script keeps each line whole; CHAIN-BROKEN
  fails a stray piece. Captions in one panel now stack instead of
  overlapping, and a lifted joined pair no longer climbs onto a caption.
- Story pull: every segment but the last must end pulling (rising, a
  `pull_next` question, or a payoff); `story_check.py --pull` fails
  SEGMENT-NO-PULL. references/story-pull.md adds the rule and "the story
  decides the words; the lettering never cuts them". All 14 example and
  dry-test plans now name the question each flat segment end leaves.
- HD lettering: `letter.py render` takes art at exactly 2x or 3x the
  canvas and letters it at that size; `--master-out` also writes the
  800px master.
- tests/test_v160_looks.py (23 tests): every look passes its gates and
  draws, unknown and low-contrast looks fail, edges are sharp (at most
  3 in-between pixels) and smooth, the outline is closed round body and
  tail, each balloon is one piece, every shape stays in its checked
  space, HD art is lettered at its own size, and the series controls.

### Changed
- The reference episode and the demo episode were re-lettered with the
  new drawing; every proof was opened and the proof reviews rewritten.
  All plates were regenerated. Dead v1.5.1 drawing code was removed from
  lettering_core.py.
- Version 1.6.0 (validate.py accepts skill_version 1.6.0).

### Not proven
- Looks and drawing were judged by eye on code-drawn stand-in art, not
  on art from a real image model, and not by a person. Glow, gradient,
  the neon glow and the impact ring are our additions (no studied title
  was measured using them).

## [1.5.1] - 2027-01-02 (pull request #13, merged on the owner's request after review; no release tag yet)

Lettering and typography rebuilt to the owner's reference screenshots
and GitHub issue #14 (feedback on the check episode "The Last Bus
Home"), the review of pull request #13, and the last v1.5.0 gaps.

### Added
- Start-here map at the top of SKILL.md: where every reference,
  example, plate, template, font, check and gap list lives, so a fresh
  agent with no other context knows where to look at each step.
- Real published webtoons as references, by genre:
  `scripts/refs.py pick --genre <genre>` names 2-3 of the nine studied
  WEBTOON Originals with the link to read each one, what to watch for,
  the measured numbers and the rules to adapt; `show` prints one study
  in full; `check` fails on an index/folder mismatch, an unknown genre,
  a non-viewer link, a study that fails `re_extract.py check`, or a
  genre with no study. Index: references/real-webtoon-studies/index.json.
  Fast-path step 6 now starts by reading those episodes. Studies stay
  study-only (numbers and our notes, no images or dialogue), because
  the art belongs to its creators and WEBTOON's Terms of Use 6(b)(iii)
  bar automated downloading.
- `re_extract.py` now measures speech balloons too: position, size,
  aspect, fill, line count and glyph height at the 800 master, with a
  per-image median. Found 14 of 14 balloons with the right line counts
  on the demo episode and 7 of 8 on the reference episode (it misses
  tinted balloons); untested on published pages (tests/test_v151_refs.py).
  A folder's cover* and thumb* files are skipped as not episode pages.
- A fresh-agent orientation test (a new agent given only the skill
  folder) answered where the references, example episodes, plates,
  fonts and gaps are from the start-here map alone; its six findings
  were fixed: nearest-genre fill-up in `refs.py pick`, a no-browser
  fallback (`refs.py show`), study output kept in the series folder,
  a default-lettering row, cover pages skipped, and a step-to-plate
  list.
- Font library: 32 bundled faces by role (dialogue, shout, whisper,
  thought, caption, system, SFX, title, and Bangla roles), each with
  its licence file (SIL OFL 1.1; Luckiest Guy Apache 2.0), listed in
  references/font-library.md and shown on plate 27. Kits
  `comic-caps` (default), `bold-caps`, `comic-mixed`, `hand`,
  `classic`, `bn-comic`; a series may swap a role (`fonts`), a line
  may set `font`. New fails: FONT-UNKNOWN, FONT-ROLE-UNKNOWN,
  FONT-LICENCE-MISSING, FONT-FILE-MISSING, FONT-SCRIPT-MISMATCH.
- Joined balloons (`join_prev`): lobes, neck and one tail drawn as one
  filled union with one closed outline; JOIN-TAILS, JOIN-TOO-FAR,
  JOIN-BROKEN, JOIN-NO-ROOM, JOIN-OUTLINE-OPEN.
- Gutter balloons as a series lock (`gutter_balloons: true`,
  `place: "gutter-above"`): wholly in the gap above the panel, tail at
  most 110px crossing into the panel; GUTTER-NOT-LOCKED,
  GUTTER-NO-ROOM, GUTTER-BALLOON-OUT, GUTTER-TAIL-SHORT,
  GUTTER-TAIL-LONG, GUTTER-FAR-FROM-SPEAKER, GUTTER-JOIN,
  PLACE-UNKNOWN. Plate 28.
- SFX drawn big (72px default), white with a thick dark outline,
  leaning (-10 degrees default, cap 35), placed beside or on its
  source and never on a character: SFX-COVERS-BODY, SFX-ANGLE.
- Verify before deliver: `letter.py proofs` writes image hashes and a
  review template; `letter.py verify` PASSes only when every proof was
  opened after the last render and each check has a PASS and a real
  note; the validator applies it to `render_proof`
  (PROOF-NOT-VIEWED, PROOF-REVIEW-STALE, PROOF-REVIEW-FAIL).
- Nine study-only real-webtoon episode measurements
  (references/real-webtoon-studies/, references/real-webtoon-typography.md):
  numbers and notes with source links, no images or copied text.
- Story logic: `story_check.py --pull` fact ledger (RESTS-ON-MISSING,
  KEY-FACT-ONLY-SPOKEN, SETUP-MISSING); validator STALE-PANEL-SPEC,
  STORY-LEAD-NOT-IN-CAST, SPEAKER-NOT-IN-CAST, POWER-USER-NOT-IN-CAST,
  DUPLICATE-PANEL-BEAT, DUPLICATE-PANEL-LINE (`repeat_of` marks a
  deliberate callback).
- Prompt builder per-panel reference views (`views` / `refs`,
  VIEW-UNKNOWN); tilted type E panels drawn leaning, with letters kept
  inside the lean (`tilt_deg`, PANEL-TILT); references/field-values.md
  generated from the code (`scripts/field_values.py --check`).
- Plates 26 (professional lettering), 27 (font library), 28 (gutter
  balloons and SFX).

### Changed
- Default lettering: Kalam Bold in capitals at 44px at 800 (cap 33px,
  16px on a phone), the owner's A/B/C pick; captions in Noto Sans;
  system windows dark with a light rim in Chakra Petch; 3px outlines;
  line pitch 1.62x the cap; ovals fitted 1.3-2.1 wide per unit tall
  with about one cap height of air.
- Line breaks scored for every candidate: breaks at phrase ends, never
  after a lead-in word, no widow; a balloon widens up to 20 % rather
  than strand a word, and narrows into more lines before NO-ROOM.
- The reference episode is re-staged and re-lettered in the new look;
  its proofs were opened and reviewed (proofs/proof-review.json).
- The genre dry-test plans no longer carry another story's blocks,
  wrong speakers or a repeated panel.
- image-prompting.md: real image generation for check episodes, native
  vertical panels, letter space reserved in the art, clean flat manhwa
  rendering, sheet attached every generation.

### Fixed
- Thirteen review findings on pull request #13
  (tests/test_v151_review_fixes.py), each with a test that failed on
  v1.5.0.

## [1.5.0] - Unreleased (branch fix/v1.5.0-readability-story-proof, not merged)

Readability first, then reading satisfaction, story pull and skill
quality. Full record: audit/v1.5.0/ (summary, failure catalogue, bug
list, research, strategy, test results, gaps).

### Added
- Geometry lettering engine: `scripts/lettering_core.py` and the
  `scripts/letter.py` CLI (place, check, render, blocking, proofs,
  first-read). Every balloon is placed and measured inside its own
  panel next to its speaker, with a short tail; a line that cannot
  fit fails NO-ROOM instead of shrinking.
- Staging gates from seven neutral first-read audits: small speaking
  faces, missing expressions, tiny subjects in big panels, empty
  scroll with no reason, off-panel voices nobody is shown, SFX with
  no source or far from it, text on text, balloons under faces,
  first speaker on the right, a later balloon higher than an earlier
  one; in the validator: characters swapping sides, speakers never
  named on the page, the plan's expression differing from the art's.
- `scripts/art_check.py` (gutter, baked text or balloons, diff with
  the text-free master), `scripts/story_options.py` (five options from
  five methods, separate scorer, ranking), `scripts/controls.py`
  (12 genre presets, plain conflict fails), `scripts/prompt_builder.py`
  (identity and style repeated verbatim, empty balloon zones, one
  action, no text, minimal references, sample-first file),
  `scripts/story_check.py --pull` (hook, payoff, release, earned
  cliffhanger), `scripts/re_extract.py` rewritten with a rights gate.
- References: lettering-law, story-methods, story-pull,
  image-prompting, audit-first-read, failure-gate-map and
  research-sources-2027 (108 sourced items). Plates 23-25.
- Bangla lettering on bundled OFL fonts with raqm shaping and wider
  balloon padding.
- Blocking (stand-in) art that tells characters apart, draws props by
  name (bell, bottle, radio...) and draws devices as objects.
- Validator `PENDING` lines: simulated or missing neutral judgements
  are listed and never counted as passes.

### Changed
- Default caption is a box in a corner of its own panel; bare gutter
  captions only when the series locks them (4 of 5 neutral readers
  took gutter captions as floating).
- Tails 28-60px (off-panel 48-60px), 12px short of the face; text
  floor 34px at 800 (Bangla 36px); shout 46-60px; thought text
  upright; SFX within 80px of its source.
- Plates 05, 06, 07, 08, 14, 21, 22, 25 redrawn by the engine so each
  DO example passes its own gates; plate 05 and 06 no longer teach
  gutter or edge-straddling balloons.
- SKILL.md rewritten (383 lines): one fast path with gates, a path
  for a single agent with no neutral judge, engine-measured plans.

### Fixed
- Bugs B01-B15 (tests/test_v150_bypasses.py), the fresh-agent
  findings (tests/test_v150_engine_tools.py) and the audit findings
  (tests/test_v150_staging_gates.py); each has a test that fails
  without the fix.
- The reference episode claimed an audit and owner approval by
  invented people (v1.3.0). It is rebuilt on the engine, its status is
  now story-locked and unaudited, and the publish-gate tests use a
  labelled fixture copy instead.
- The reference plan held text from another story (umbrella spirit)
  and contradicting expressions; both corrected.

## [1.4.1] - Unreleased

### Fixed
- Full-suite run on merged main v1.4.0 (276 tests) found two
  failures: the PR5 docs gate still expected the pre-tournament
  step table (story lock at step 2), and the versioning doc did
  not list 1.4.0 as a supported skill_version. Step table test
  now asserts tournament (2) before story lock (3) before
  characters/places (4) before form (6); versioning doc and
  validator supported set list 1.4.0 and 1.4.1.

## [1.4.0] - Unreleased

### Added
- Five-skill story tournament (references/story-skill-tournament.md),
  owner rule 2026-12-31: every new story/series idea first installs
  the five story skills (oh-story MIT, webnovel-writer GPL-3.0,
  shuohao-skills Apache-2.0, zenstory drama-skills MIT,
  screenwriting-skills MIT with quotation carve-out; official repos,
  install routes, pins, and safety gates recorded), then five
  separate workers get the same common prompt, one skill each, blind
  to each other and to existing story files, same output format.
  Ranked on hook, clarity, character, causality, cliffhangers, local
  truth, and ending; owner reads all five short versions and chooses
  one before any visual production. Always five different options.
  A skill that cannot install safely is method-only and labelled so.
  Chosen option and why are recorded in the story bible; the chosen
  story then passes the story-first lock as before. First evidence:
  One Life tournament 2026-12-31 (screenwriting 9.0, oh-story 8.7,
  zenstory 8.4, shuohao 8.1, webnovel-writer 7.8, method-only run).

## [1.3.0] - Unreleased

> Rebased and reconciled/rebased onto that merged main (v1.2.0,
> commit 626f141: PR6 + PR8, place/character consistency). Both
> lines are kept: v1.2.0 place/character gates and v1.3.0
> story/lettering gates. Version 1.3.0 everywhere; not pushed,
> not merged, pending other-agent review.

### Add
- Lettering hard gates from owner screenshots (plate 22, 8 fails):
  in-panel-only bubbles, no clipping/overlap/blob, connected stubby
  tail, black/spiky only with register lock, no text on props,
  narration beat-match audit, no clock-box repetition. Bundled OFL
  fonts in assets/fonts/ with licences. Bundle index mapping every
  instruction markdown to tool+image+template+example+test
  (scripts/bundle_check.py).
ed
- Story-first module (references/story-first.md) governing before
  form: premise sentence, theme/feeling, want/need/flaw/price,
  five stages at season/arc/episode scale, but/therefore cause
  chain with shuffle test, setup-payoff ledger, subplot cap
  B + 2, episode sentence, subtext hides feeling never basics,
  human-touch specifics, machine-story failure prevention, length
  flexes never crams. Templates: story-bible story lock,
  beat-sheet, thread-ledger, retell-audit. Gates: story lock
  before sheets/art; blind retell ages 10/15/20 by non-author
  auditors with confusion list; mute, text-only, and combined
  relay tests; unresolved confusion FAILs. Validator fields:
  story.episode_sentence, beat cause links (and-then FAIL),
  thread setup/payoff pairing, retell scores with auditor !=
  author.
- Evidence ledger (references/evidence-ledger.md): 54 graded
  rules, adopt 25 / adapt 18 / reject 11, with sources, access
  dates, and verdicts. Font decision recorded there: ledger
  bands are the standard scale (dialogue 26-32, whisper 20-24,
  shout 36-48, caption 22-26 at 800; floor 26), declared
  large-form house scale kept (34-38 dialogue, hierarchy
  preserved), older 24-28 standard superseded. Word budget:
  target 14, flag over 20, reject over 35; older 12-word,
  80-character, and 18-words-per-panel caps removed as
  superseded, reading-order checks kept.
- Self-contained routing: companions are optional enhancements
  with fallbacks, series presets stay named presets only.
  Integration absorption, idea-level or licence-credited in
  CREDITS.md/NOTICE with a documented reject list: 5-aspect panel
  spec, visual-cause lint, subject transitions, palette cleanser,
  checkpoint production-state, reviewer findings with severity
  and two-round cap (OpenMontage AGPL, idea-level only, no text
  or code); motion verb, transition meaning, video handoff
  fields (HyperFrames Apache-2.0, adapted with credit); segment
  math, reference role numbering, prepare-generate-joined
  review-measure-revise loop (agent-comic-kit Apache-2.0);
  differentiation map and stress tests (character_design MIT).
- Tools, plain errors, no paid APIs: scripts/story_check.py,
  scripts/lettering_render.py (bubbles/tails/caption/SFX overlay
  from plan JSON onto text-free panel, SVG stdlib, PNG via
  Pillow, 390px proof mode), scripts/image_index_check.py
  (plates links/alt/size), scripts/reader_build.py (static
  scroll reader from an episode folder). Existing scaffold,
  validate, and divide tools kept.
- Genre dry plans with story fields pass for drama, romance,
  action, fantasy, sci-fi, anime, comedy, horror, and slice
  (plus animation); not series-preset only. Image reference
  plates 01-20 with index.
- Nano-default lettering preset (DEFAULT for all webtoons, owner
  direction): register shapes (spike-rim urgent thought, scalloped
  quiet thought, jagged shout, black-fuzzy despair, system oval,
  vote pair), oval aspect 1.25-2.3, width 220-680 at 800, padding
  side 40+ / vertical 28+, stubby tail stopping short, bare gutter
  caption (capsule only as badged adapted fallback on dark LOCK),
  SFX size bands at source, strict top-bottom reading order,
  computed contrast. Nano Tech is a visual/structure example only,
  never a story model; plates 17-20 embed the owner's Nano
  segments as direct annotated visual reference (each under
  600KB), plates 05-08 redrawn to the preset. Ledger/large-form
  font bands superseded by the preset.
- Ops hardening: one publishable end-to-end reference episode
  (examples/reference-episode, RESULT PASS non-demo, CI-asserted);
  validator reads intake + story bible (deleting them fails) with
  meaningful-text floors; blind-audit content checked (unticked,
  retell/criteria, generator/auditor ids, H1-H6); render proof
  magic bytes + min widths 390/768/1280; named owner_approver;
  status state machine draft -> published with validated
  revision_log, sample_gate record, task-packet template;
  OpenMontage stage map (idea-level AGPL); SKILL one numbered
  pipeline; script/plan exact-text diff; licence source URLs +
  checked dates; companions_used metadata; sample gate locked
  base named; validate --checklist grouped fix list.

### Changed
- Director breakdown, continuity ledger, generation QC, metadata/
  video handoff, story bible, and background-plate templates carry
  place/situation/relevance fields and place-state continuity.
- One governing order in SKILL.md (owner pick > series LOCK sheet >
  STOP gates > single-owner references > genre profile > validator
  machine subset > examples/research as evidence). Every other
  precedence statement removed; references are single-owner
  (form = geometry/spacing, design = rendering/lettering/writing,
  genre = density/ending, axes, director, division, generation,
  audit) and point to the owner instead of restating rules.
- Series LOCK sheet template (`templates/series-lock.md`, scaffolded
  to `world/series-lock.md`): one lock per series for form, style,
  lettering law, caption budget, length ceiling, language. Lock
  change = new version + regenerate + sample re-pass, never patch.
- Lettering law (design section 2, restored): dialogue locked
  before layout, reserved `bubble_space` per panel, one lettering
  system per series, text-free art + post lettering default
  (integrated only with sample exact-text proof), locked shapes
  (oval/dashed/spiky/cloud/wavy/angular, rectangle caption-only, no
  rounded-rect pills), bubbles inside the panel (white gutter only
  for the H narration-alone beat), padding about 1 letter width,
  tails to mouth stopping 50-60% with `tail_target` +
  `reading_order`, named font + fallback + both licences checked
  before batch (default source Google Fonts OFL families, default
  route SVG/HTML overlay script or Krita/Inkscape), canvas-relative
  sizes at 800 in one declared scale (standard dialogue 26-32,
  whisper 20-24, shout 36-48, caption 22-26; declared large-form
  dialogue 34-38, whisper 24-30, shout 46-60, caption 28-34;
  floor 26; see evidence-ledger decision), at most 3 bubbles/panel, target 14 words, flag
  over 20, hard 35, caption at most 12 words, SFX at most 4 words
  counted in words/panel, dialogue panels at
  least 50% unless structured caption-ratio waiver, clock captions
  only on time change.
- Rendering/form gates: one style lock per series, patch/overlay
  ban except defined minor fixes, anti-tagged-AI-image panel fields
  (story_beat, composition, continuity_link, bubble_space,
  camera_purpose), max 3 named characters in close/medium, speaking
  face 120px / emotional 200px at 800 (inferred gate, labelled),
  group wide establishing only or structured waiver, gutter = story
  time bands from research, uniform panels/gutters FAIL, contrast
  floor 4.5:1 at phone 390px.
- STOP gates with artifacts: sample segment neutral PASS
  (auditor != generator) before batch, one episode PASS before
  scaling/swarm/inserts, length ceiling, phone-width placement/
  tail/reading-order audit checklist, AI-mistake prevention table
  with a check per failure. Validator enforces plan stage gates and
  publish sample/episode artifacts; new adversarial tests include a
  Night-Ledger-like plan (rounded pills, gutter bubbles, no
  bubble_space, caption-heavy, 108 panels, 8-character dialogue
  panel, same generator/auditor, no font lock) failing with named
  reasons while good plans pass and stiff-bad still fails.
- Research section with source URLs, access date 2026-12-31, and
  sourced vs inferred labels for gutter, lettering, face-floor, and
  AI-failure numbers.

### Changed
- Examples migrated to the 1.3.0 schema (in-panel lettering, H
  narration-alone caption, locks, gates pending at plan stage;
  horror records a caption-ratio waiver). Historical
  sqquishy-ep01-real excerpt annotated superseded instead of
  rewritten. Templates, evals, README, and metadata pins updated to
  1.3.0. Pre-1.3.0 plans without the lock/gate fields fail the new
  checks by design; migration steps are in
  references/versioning-release.md.
- `templates/segment-plan.json` is now a valid multi-panel schema
  example aligned with `templates/episode-plan.json` (same 3
  segments, 4 panels each, 12 total), not a 1-panel fragment.
  Scaffold LAYOUT copies `asset-manifest.json`; the metadata
  folder pattern names `segment-plan.json` and
  `world/series-lock.md`.

### Fixed
- Independent reviewer items, each with a permanent adversarial
  test (`tests/test_v130_lettering_gates.py`): SFX caption bypass
  (`sfx.text` capped at 4 words, counted in profile words/panel;
  19-word narration as SFX on 7/11 panels fails by name);
  auditor alias dressing (identities normalized for punctuation,
  spaces, and case; token-subset aliases such as gen-a vs
  gen-a (neutral auditor) / Gen-A. / gen_a / auditor-gen-a fail);
  gate artifact existence (`gates.*.file` must exist in folder and
  publish validation, plan-only resolves relative to the plan
  file; `series_lock.file` must exist in folder validation;
  fabricated paths fail); length waiver honoured consistently in
  metadata and plan; fallback font licence validator-checked;
  banned-placement phrases (pill, floating in white, straddling,
  rounded rect) in composition/story_beat prose fail by name;
  declared large-form scaling bands for the whole hierarchy
  (dialogue 34-38, whisper 24-30, caption 28-34, shout 46-60)
  validator-enforced, standard bands unchanged, reconciling the
  lettering proof (36/28/32/54) with the law.

## [1.2.0] - Unreleased


### Added
- Place-sheet-first gate, mirroring the character gate: detailed,
  versioned sheets for every recurring place plus a prose situation
  note per recurring situation, kept once in shared `places/`
  (registry + sheets + `places/library/<place_id>-library.md`
  anchors) and reused every episode, never copied per episode
  (library episodes pin the shared registries from metadata). New
  templates: `place-sheet.md`, `place-registry.json`,
  `situation-reference.md`.
- Background discipline: every panel, image, and video shot names
  `place_id`, `situation`, `angle` (panels) / `camera` (video
  shots), `background_elements` each `{element, relevance}`, and
  `place_state`; the background read (where + what is happening,
  text covered) must pass at phone width with nothing irrelevant
  in it (no random props, signs, people, or objects). Registry
  rows carry `fixed_elements[]` + default `state{}`; place state
  changes only with a `story_beat` / `change_reason`, ledgered.
- Character reference packs: many reference images per main
  character (`main: true`; front/side/back/three-quarter, close
  face, full body, expressions, poses/actions, scale vs others,
  outfit variants, signature details, do/don't drift) anchored in
  shared `characters/references/<slug>/reference-pack.md`, tracked
  as `reference_pack{}` in the registry.
- One canonical schema: `templates/segment-plan.json` panel/shot
  shape and registry row shapes are the single schema across
  SKILL, references, templates, and examples, with
  `scripts/validate.py` as checker (see SKILL.md "Canonical
  schema"). Director/video templates use the plan field names.
- Reference selection per generation (owner correction 2026-12-31):
  attaching every reference to every generation is not optimal.
  Libraries are selection pools; each panel/image/video shot attaches
  only the minimal sufficient set (characters in frame at the needed
  angle/expression/outfit, the place view shown, relevant props),
  names why each image is needed, and stays under the cap
  (min(6, in-frame characters + 3)). Never dump-all, never attach
  off-screen characters, angles, outfits, or places.
- Whole-story place/background library at story start: inventory
  every background/room the planned story uses (`planned_places`),
  gather/create top-view maps, close-ups, interior/exterior angles,
  and day/night variants in shared `places/`; registry
  `library_complete` before episode production. New place mid-story
  requires map/views/sheet/registry first. Place changes follow
  map/landmarks/routes with establishing shots (transition record),
  no teleport confusion; the story feels like a real, walkable place.
- Explicit real-webtoon craft checks (design-structure-lettering-
  writing.md section 5): vertical-scroll pacing, panel rhythm/
  gutters, hook/cliffhanger, readable dialogue/bubbles, establishing
  shots, place relatability, continuity. Researched general craft,
  credited; no copied art or text.

## [1.1.1] - Unreleased

### Fixed
- Igris PR5 review bypasses, each with a permanent adversarial test:
  detailed-sheet section/content gate (keyword stuffing fails),
  whole-cast enforcement (mentioned-only sheet+pin, exact pin set,
  int pins, cast type), shared-workspace path containment (absolute
  and traversal paths fail; library example migrated to one shared
  workspace), anchored sheet Version line, skill_version validation.
- Publish gate now requires owner approval, plain AI disclosure, and
  a per-episode asset/licence manifest; structured waivers with
  approver; plain-word type guards (no tracebacks); length-class
  ceiling; divide_episodes never splits a long episode silently.
- SKILL table reordered to workflow order (sheets before form/
  generation); companion-skills routing added with fallbacks.
- Igris PR6 re-review bypasses, each with a permanent test
  (`tests/test_pr6_review_fixes.py`): divide_episodes length class
  now bounds (splits above the ceiling, explicit --per-episode over
  the ceiling stops without a structured length waiver); publish
  licence allowlist (invented licences fail closed) and real-date
  owner approval; exactly one sheet `Version: N` line and unique
  registry sheet paths; filler-word sheets, duplicate cast names,
  missing `skill_version`, and token AI disclosures fail.

## [1.1.0] - 2026-12-31

### Added
- Character-sheet-first gate: create detailed, versioned sheets for the
  whole cast in the series workspace before episode/panel generation,
  and reuse/pin them across episodes.
- Skill versioning (`VERSION`, SKILL frontmatter, this changelog) and
  the review-before-release process in `references/versioning-release.md`.

### Changed
- Validator enforces locked detailed sheets, registry/sheet versions,
  and episode version pins. Scaffold libraries share one character
  workspace per webtoon across episodes.

## [1.0.0] - 2026-12-31

- First versioned baseline: anti-stiff form grammar, adaptive genre
  profiles, intake/generation QC, anti-hallucination ledger, resource
  library, famous-webtoon benchmark, examples, and validator.
