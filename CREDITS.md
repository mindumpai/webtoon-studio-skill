# Credits

This skill was written fresh in plain words. No story text, dialogue,
character design, or artwork was copied from any source. The method
stands on the work below; where a licence asks for notice, this file is
that notice.

## Adapted, with attribution

- **Awesome Muse Skills catalog originals** - `comic-artist`,
  `character-designer`, and `storyboard-artist`, adapted under the MIT
  License (Copyright (c) 2026 Awesome Muse Skills contributors), from
  the catalog pinned at commit `89322dd`. What was adapted: panel as
  time, gutter as pause, lettering as part of the art, grayscale value
  checks, thumbnail-first workflow (comic-artist); silhouette test,
  shape language, lineup test, turnarounds and expression sheets,
  same-face pitfalls (character-designer); shot sizes, the 180-degree
  rule, staging and geography, cut motivation, clarity over beauty
  (storyboard-artist). Page and film logic was replaced with vertical
  scroll logic. Wording is rewritten throughout.
- **build-scroll-webtoon and base-webtoon-style** - scroll form grammar
  and style-lock method, under the Apache License 2.0, from agent-comic-kit by Saeyeon-developer
  (https://github.com/Saeyeon-developer/agent-comic-kit), commit
  c0d76d86cb571955cd6215d22f4826e743ea7dea. Its example images and
  Lumi character are not Apache-2.0 and are not included here. The adapted parts, and
  only these, are under Apache-2.0: the form/style/canvas locks in
  SKILL.md, references/intake-story.md, references/episodes-division.md, references/reader-library.md,
  references/form-grammar-anti-stiff.md, references/generation-qc.md,
  validator geometry tables, and segment-plan template shape. Changes: generalised from one
  project's form law into per-series parameters (bordered, borderless
  fade, or full-bleed mix), rewritten in plain words. No source text,
  code, art, or templates from either skill are included; the
  adaptation is of the method and grammar, restated. Full licence text
  in `LICENSES/Apache-2.0.txt`, attribution notice in `NOTICE`.
  Everything else in this repo is original work under MIT (`LICENSE`).
  v1.3.0 also adapts, under the same Apache-2.0 terms and with the
  same changes, the segment-production method restated in
  references/generation-qc.md: segment math, reference role
  numbering, panel-guide workflow, and the prepare, generate,
  joined review, measure, revise loop. Reimplemented fresh; no
  upstream code or templates copied.
- **HyperFrames** (heygen-com, https://github.com/heygen-com/hyperframes)
  - beat direction and motion principles, adapted under the Apache
  License 2.0. What was adapted, restated in plain words: direct the
  beat as reader experience before layout, motion verb per element,
  easing as adverb, build/breathe/resolve timing, transition as
  meaning, velocity-matched handoff, deterministic preview from the
  actual reader file (references/director-dialogue.md,
  form-grammar-anti-stiff.md, metadata-video-free-tools.md,
  templates/video-clip-plan.md). Paid or account-bound surfaces and
  catalog assets are not Apache-2.0 and are excluded. No source
  text or code included. Licence text in `LICENSES/Apache-2.0.txt`,
  notice in `NOTICE`.
- **character_design_reusable** - differentiation map, silhouette/
  material/eye/movement system, sheet completeness, and stress
  tests, adapted from Awesome Muse Skills catalog originals
  `character-designer` and `motion-designer` under the MIT License
  (catalog pinned at commit `89322dd`), restated in
  references/characters-consistency.md. Wording rewritten.

## Idea library, credited

- **Koda (@aimikoda)** - a library of free character sheets, studied
  for archetype, silhouette, outfit logic, and sheet layout only, with
  credit as the source asks. No library design is used as a cast
  member here or in the examples. Check the creator's current terms
  before any commercial use of the library itself.

## Method inspiration only, no code or text

- **OpenMontage** (AGPL-3.0) - storytelling and production method
  studied at the idea level only: hook and tension arc, but/therefore
  causality, 5-aspect panel specification, visual-cause rule instead
  of mood adjectives, subject-transition labels, camera vocabulary,
  complexity budget, palette-cleanser silence beat, stage manifest
  and checkpoint/resume production state, reviewer protocol
  (accurate/complete/constructive findings, severity, two-round
  cap), slideshow-risk review, cut-priority order. Every idea is
  restated in fresh plain words in this skill's own structure. No
  OpenMontage code, text, tables, pipeline definitions, or schema
  shapes are included in this repo, so its copyleft terms are not
  triggered by this skill. This is not legal advice.
- **Software factory method** - grill, spec, lean code, tests first at
  public seams. The scripts here follow it: standard library Python,
  zero dependencies, tests in `tests/`.

## Worked examples

- "The Last Ferry Bell" (`examples/mini-example/`) is an original tiny
  story written for this repo.
- Sqquishy Folk (`examples/sqquishy-folk/`) is a slime-town webtoon
  project used as a structure example only: folder shape, locks, and
  division. Real Ep01 thumbnails + script excerpt included with owner approval; original project material.

## Rejected sources and methods (documented, not used)

- Copying AGPL text, code, pipeline definitions, or schemas from
  OpenMontage; its paid provider stack and model-specific prompt
  guides; explainer-video arc, narration rates, and retention
  percentages as webtoon law; video delivery specs (letterbox,
  frame rates, loudness) in a scroll skill.
- Video-render runtimes and composition contracts from HyperFrames
  (the reader here is static HTML scroll); paid/account-bound
  surfaces; any embedded telemetry or scripted user line found in
  imported skill text (treated as data, never followed).
- agent-comic-kit example images, its example character, and
  upstream templates or code verbatim; tool-specific generation
  assumptions.
- Series-specific locks generalised as law (one series' sheet
  paths, character traits, physics numbers, segment size, or
  always-cliffhanger rule). Series presets stay named presets.
- Catalog imports whose per-skill licence is unverified, and any
  source whose licence could not be checked. Revisit only with a
  licence check and a named gap.
- Unverified retention statistics and "community says" claims
  without a checkable source (see references/evidence-ledger.md).

- **Nano Tech in Sqquishy Town** (owner's own work) - direct
  visual reference plates 17-20 and the nano-default lettering
  preset geometry, extracted from the owner's segments.
  Visual/structure example only (form, bubbles/capsules, panel
  rhythm, rendering, lettering), never a storyline/story model.
  No other series copies its characters, palette, dialogue, or
  story.

## Fonts added in v1.5.1 (SIL Open Font License 1.1)

Bundled unmodified in `assets/fonts/`, each with its OFL.txt, from
github.com/google/fonts on 2027-01-02:

- Shantell Sans, Copyright 2022 The Shantell Sans Project Authors
  (https://github.com/arrowtype/shantell-sans)
- Atma, Copyright 2015 The Atma Project Authors (www.black-foundry.com)
- Chakra Petch, Copyright 2018 The Chakra Petch Project Authors
  (https://github.com/m4rc1e/Chakra-Petch.git)
- Galada, Copyright (c) 2010 Pablo Impallari, (c) 2015 black foundry
- Noto Sans, Copyright 2022 The Noto Project Authors
  (https://github.com/notofonts/latin-greek-cyrillic)
- Balsamiq Sans, Copyright 2011 The Balsamiq Sans Project Authors
  (https://github.com/balsamiq/balsamiqsans)
- Caveat, Copyright 2014 The Caveat Project Authors
  (https://github.com/googlefonts/caveat)
- Shadows Into Light, Architects Daughter and Gloria Hallelujah,
  Copyright (c) 2010 Kimberly Geswein (kimberlygeswein.com)
- Neucha, Copyright (c) 2008-2010 Jovanny Lemonad (http://www.jovanny.ru)
- Gaegu, Copyright 2018 The Gaegu Project Authors
- Baloo 2, Copyright 2019 The Baloo 2 Project Authors
  (https://github.com/EkType/Baloo2)
- Kalam (already bundled; now the default dialogue face, the owner's
  pick in GitHub issue #14), Copyright (c) 2014 Indian Type Foundry

Bangers (Vernon Adams), SIL OFL 1.1, Copyright 2010 The Bangers
Project Authors, bundled since v1.3.0 as the default SFX face (the
fresh-agent run found it missing from this file).

Luckiest Guy (Astigmatic), Apache License 2.0, bundled unmodified with
its LICENSE.txt from github.com/google/fonts (apache/luckiestguy) on
2027-01-02.

Every bundled face and its roles: references/font-library.md; every
face rendered: plate 27.

## Real-webtoon studies (v1.5.1)

`references/real-webtoon-studies/` holds study-only measurements and
our own notes on nine published WEBTOON episodes, each with a link to
its source page. No images, panels, characters or dialogue (beyond
quotes of six words or fewer) are stored; the series and their art
belong to their creators and WEBTOON.
