# Changelog

All notable changes to webtoon-studio are recorded here. Versions follow
Semantic Versioning. A version is published only after review, fixes,
re-test/compare, and merge; the GitHub tag/release is created from the
merged commit, never from an unreviewed branch.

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

### Changed
- Director breakdown, continuity ledger, generation QC, metadata/
  video handoff, story bible, and background-plate templates carry
  place/situation/relevance fields and place-state continuity.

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
