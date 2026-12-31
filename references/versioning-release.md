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
