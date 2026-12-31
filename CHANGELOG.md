# Changelog

All notable changes to webtoon-studio are recorded here. Versions follow
Semantic Versioning. A version is published only after review, fixes,
re-test/compare, and merge; the GitHub tag/release is created from the
merged commit, never from an unreviewed branch.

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
