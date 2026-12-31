# Publish gates: owner, rights, disclosure, prevention

Machine-checkable gates live in `scripts/validate.py` and fail closed.
The rest are explicit checklist gates with named owner/auditor fields.
Never claim a checklist gate passed without the named person's check.

## Enforced by the validator (fail closed, derived not declared)

- Published/scheduled needs audit PASS + date, phone/tablet/desktop
  render-proof screenshots, `owner_approved_by` +
  `owner_approved_date`, plain `ai_disclosure`, and an
  `asset_manifest` licence log (below).
- Counts are derived: segment panels vs `panels_detail`, bubble word
  counts from bubble text, panel ids unique, pins exactly the whole
  cast (cast + mentioned-only), sheet sections with real content.
- Waivers are structured only: `{rule, reason, compensation,
  approved_by}` with rule exactly one of ending/silent/dialogue/
  length. Keyword notes waive nothing.
- Sheet attached to every panel: every panel character needs a
  `sheets_attached` entry; speakers must be in the panel.
- Length ceiling (ceiling-only): declared length class ceiling
  binds every episode, the floor does not; over 76 panels in one
  episode fails without an approved length waiver.
  divide_episodes.py splits above the class ceiling and stops on an
  explicit --per-episode over the ceiling without a waiver.
- Every bad case found in review becomes a permanent test fixture
  (`tests/test_pr5_review_fixes.py`, `tests/test_pr6_review_fixes.py`);
  a fixed bypass that can return silently is not fixed.
- Licence allowlist: CC0, CC BY, CC BY-SA, OFL, or a named stock
  licence from the resource library (Pexels, Clip Studio Assets,
  Blambot indie, Wapopo, NASA media, public domain). The whole
  licence string must match an exact spelling in
  `references/resource-library.md`; a string merely containing an
  allowlisted token ("Fake CC0 Trust Me", "not CC0") fails.
  Unknown or invented licence names fail closed; NC/ND/GPL-only
  blocks publish.
  `owner_approved_date` and asset `date_checked` must be real
  dates, and owner approval cannot be dated in the future (a
  scheduled episode still needs approval already given).
  Sheets hold exactly one `Version: N` line and registry sheet paths
  are unique per character. `skill_version` pin is required;
  `ai_disclosure` is a plain full sentence.

## Per-episode asset/licence manifest (rights log)

Third-party assets are never bundled with this skill and never
redistributed standalone. Each episode logs what it used in
`asset-manifest.json` (template: `templates/asset-manifest.json`):
name, creator, source URL, licence + version, date checked,
attribution, modifications, commercial basis. Preference order:
original, CC0, OFL fonts, CC BY with credit, custom stock licence
inside a finished panel only. Reject NC, ND, GPL-only art, and
"free" with no licence page. A quality pass is never a rights pass.

## Checklist gates (named owner/auditor, not machine-judged)

Record each in the blind audit with Auditor and Generator named
(different people; the validator checks they differ):

- [ ] Scene-state ledger: props, wardrobe, geography, time/light
      state per segment matches `script/continuity-ledger.md`;
      adjacent-panel diff checked, unscripted changes are fails.
- [ ] Letter separately: dialogue lettered from the script with a
      real font, then verbatim diff of every bubble/caption/SFX
      against the script, including signs and screens.
- [ ] Mute/speaker test at 390px: with text covered, every speaker
      is identifiable from tail, mouth, and staging alone.
- [ ] Gutter map: each gap's intent (quick/normal/pause/scene)
      matches its pixels and the story time it claims; reveals sit
      below the fold.
- [ ] Hands, anatomy, identity drift in pixels, art quality: human
      audit at 100% and phone size. The validator cannot judge
      these; never claim it did.
- [ ] AI disclosure in the series description and episode 1, plain
      and specific: what AI made, what a person made. Never claim
      hand-drawn for generated work.
- [ ] Auditor independence: auditor did not generate, letter, or
      fix the episode they judge; reaudit from segment 1 after fixes.
- [ ] Waiver approvers: the validator checks a waiver is structured
      and names an `approved_by`, but it cannot verify that person
      really approved it. The owner/auditor checklist owns that
      check: confirm every waiver `approved_by` is the real approver
      before publish.

## Honest limits

The validator enforces structure, counts, pins, paths, versions, and
publish fields. It cannot judge art quality, identity drift in
pixels, whether an auditor was truly independent, or whether a
licence reading is legally correct (recheck source pages before
commercial use; this file is not legal advice).
