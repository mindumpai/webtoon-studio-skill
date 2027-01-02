# Versioning and release

Publish the skill as a version from now on.

- `VERSION` is the single version number. SKILL.md frontmatter
  `version:` and the top CHANGELOG heading must match it exactly.
- Semantic Versioning: MAJOR for breaking workflow/validator changes,
  MINOR for new gates/profiles/templates, PATCH for fixes/docs.
- Every change bumps the version in the same PR and adds a CHANGELOG
  entry. No silent unversioned skill changes.
- Release gate, in order: open PR -> everybody reviews (owner + other
  agents/reviewers) -> update fixes -> use it, create reference, create test,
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
missing pin fails). The validator supports 1.1.0, 1.1.1, 1.2.0
(the merged place/character release), 1.3.0, 1.4.0, 1.4.1, 1.5.0, 1.5.1, and 1.6.0; anything else
fails plainly instead of validating clean against rules it was
never checked under. Note: a pre-1.3.0 segment plan without the
LOCK/lettering/gate fields (gutter speech bubbles, legacy bubble
shapes) fails the 1.3.0 plan checks by design; migrate the
plan, do not weaken the checks. To migrate an older series:
(1) move character sheets into one shared `characters/` workspace
per webtoon (library episodes point at
`../characters/registry.json`, no per-episode copies); (2) bring
every sheet to the template sections with real content and its own
`Version: N` line; (3) pin `character_registry_version` +
`character_versions` for cast and mentioned-only; (4) write the
series LOCK sheet and migrate the segment plan to the 1.3.0 schema
(templates/segment-plan.json: story lock with retell record,
locks, lettering at ledger font bands, caption, reserved
bubble_space, 5-aspect panel_spec, numbered reference selection,
stage gates); (5) set
`skill_version` to the current version only after the validator
passes; (6) record the migration in the episode `revision_log`.
Version-number collisions across unmerged branches must be resolved
by rebase/renumber before merge; never merge two different releases
under one version number. Resolved case: main v1.2.0 (626f141,
place/character) merged first; the story/lettering branch was
rebased onto it as v1.3.0, keeping both gate sets. Review by
other agents still gates push and merge.
Minor/mentioned-only characters: short complete sheet + pin before
they are named; move to cast when they speak or appear.
