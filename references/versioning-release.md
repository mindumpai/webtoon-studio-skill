# Versioning and release

Publish the skill as a version from now on.

- `VERSION` is the single version number. SKILL.md frontmatter
  `version:` and the top CHANGELOG heading must match it exactly.
- Semantic Versioning: MAJOR for breaking workflow/validator changes,
  MINOR for new gates/profiles/templates, PATCH for fixes/docs.
- Every change bumps the version in the same PR and adds a CHANGELOG
  entry. No silent unversioned skill changes.
- Release gate, in order: open PR -> everybody reviews (Levi + other
  agents) -> update fixes -> use it, create reference, create test,
  compare -> re-review -> merge -> only then create GitHub tag
  `vX.Y.Z` and GitHub Release from the merged commit, with the
  CHANGELOG section as release notes. Never tag/release an unmerged
  or unreviewed branch, and never claim done before the compare step.
- Character sheets are versioned the same way in the series workspace:
  registry `registry_version`, each sheet `version`, episode metadata
  pins both. A design change bumps the sheet + registry version, keeps
  the old sheet marked superseded, and never rewrites history in place.


## Migration for existing series

Episodes must pin `skill_version` (required, not optional; a
missing pin fails). The validator supports 1.1.0, 1.1.1, and
1.2.0; anything else fails plainly instead of validating clean
against rules it was never checked under. To migrate an older
series: (1) move character sheets into one shared `characters/`
workspace per webtoon (library episodes point at
`../characters/registry.json`, no per-episode copies); (2) bring
every sheet to the template sections with real content and its own
`Version: N` line; (3) pin `character_registry_version` +
`character_versions` for cast and mentioned-only; (4) set
`skill_version` to the current version only after the validator
passes; (5) record the migration in the episode `revision_log`.
Minor/mentioned-only characters: short complete sheet + pin before
they are named; move to cast when they speak or appear.
