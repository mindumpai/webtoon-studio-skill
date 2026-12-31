# Changelog

All notable changes to webtoon-studio are recorded here. Versions follow
Semantic Versioning. A version is published only after review, fixes,
re-test/compare, and merge; the GitHub tag/release is created from the
merged commit, never from an unreviewed branch.

## [1.1.0] - Unreleased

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
