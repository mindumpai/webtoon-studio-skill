# Changed files, with reasons

A = added, M = modified, D = deleted, R = renamed.

## scripts/

Engine, checks and tools: measured lettering, staging gates, pixel checks, story options, controls, prompt builder, rights-gated reverse engineering

- A `scripts/art_check.py`
- A `scripts/controls.py`
- M `scripts/divide_episodes.py`
- A `scripts/letter.py`
- A `scripts/lettering_core.py`
- M `scripts/lettering_render.py`
- A `scripts/prompt_builder.py`
- M `scripts/re_extract.py`
- M `scripts/scaffold_series.py`
- M `scripts/story_check.py`
- A `scripts/story_options.py`
- M `scripts/validate.py`

## tests/

Tests that fail on v1.4.1 and pass now; labelled published-state fixture

- A `tests/fixtures/__init__.py`
- A `tests/fixtures/published-blind-audit.md`
- A `tests/fixtures/published-metadata.json`
- A `tests/fixtures/published.py`
- M `tests/test_v130_foldin_ops.py`
- M `tests/test_v130_lettering_gates.py`
- M `tests/test_v130_lettering_hard_gates.py`
- M `tests/test_v130_story_tools.py`
- M `tests/test_v140_story_tournament.py`
- A `tests/test_v150_bypasses.py`
- A `tests/test_v150_engine_tools.py`
- A `tests/test_v150_staging_gates.py`
- M `tests/test_webtoon_skill.py`

## references/images/

Plates rebuilt by code; every DO example passes the engine

- M `references/images/01-story-five-stage.png`
- M `references/images/02-beat-cause-effect.png`
- M `references/images/03-panel-types-a-h.png`
- M `references/images/04-gutter-rhythm.png`
- M `references/images/05-bubble-system.png`
- M `references/images/06-tail-do-dont.png`
- M `references/images/07-caption-sfx.png`
- M `references/images/08-lettering-proof-phone-width.png`
- M `references/images/09-character-sheet-example.png`
- M `references/images/10-place-sheet-map-example.png`
- M `references/images/11-good-segment-own-work.png`
- M `references/images/12-bad-segment-annotated-own-work.png`
- M `references/images/13-anti-tagged-ai-image.png`
- M `references/images/14-group-staging-do-dont.png`
- M `references/images/15-rendering-style-plates.png`
- M `references/images/16-reference-selection-minimal.png`
- M `references/images/17-nano-opening-caption-rhythm.png`
- M `references/images/18-nano-speech-thought-registers.png`
- M `references/images/19-nano-caption-soundfirst-quietthought.png`
- M `references/images/20-nano-system-shout-dark.png`
- M `references/images/21-bangla-lettering.png`
- M `references/images/22-gutter-bubble-fails.png`
- A `references/images/23-story-pull-rhythm.png`
- A `references/images/24-image-prompt-anatomy.png`
- A `references/images/25-first-read-audit.png`
- M `references/images/README.md`
- M `references/images/make_plates.py`
- A `references/images/thumbs/11-good-segment-own-work.png`
- A `references/images/thumbs/12-bad-segment-annotated-own-work.png`
- A `references/images/thumbs/17-nano-opening-caption-rhythm.png`
- A `references/images/thumbs/18-nano-speech-thought-registers.png`
- A `references/images/thumbs/19-nano-caption-soundfirst-quietthought.png`
- A `references/images/thumbs/20-nano-system-shout-dark.png`

## references/

Rules with sources: lettering law, staging, story methods and pull, image prompting, first-read audit, failure-gate map, research

- A `references/audit-first-read.md`
- M `references/bangla-lettering.md`
- M `references/design-structure-lettering-writing.md`
- M `references/evidence-ledger.md`
- A `references/failure-gate-map.md`
- M `references/form-grammar-anti-stiff.md`
- A `references/image-prompting.md`
- M `references/intake-questions.md`
- M `references/lettering-failure-catalogue.md`
- A `references/lettering-law.md`
- M `references/research-reader-creator-evidence.md`
- A `references/research-sources-2027.md`
- M `references/reverse-engineering.md`
- M `references/story-first.md`
- A `references/story-methods.md`
- A `references/story-pull.md`
- M `references/story-skill-tournament.md`
- M `references/versioning-release.md`

## templates/

Templates aligned to the engine (box captions, expressions, SFX source, engine-measured mode)

- M `templates/blind-audit.md`
- M `templates/character-sheet.md`
- A `templates/controls.json`
- M `templates/dialogue-script.md`
- M `templates/episode-plan.json`
- A `templates/first-read-audit.md`
- M `templates/intake.md`
- A `templates/lettering-layout.json`
- M `templates/library.json`
- M `templates/metadata.json`
- A `templates/prompt-plan.json`
- M `templates/re-extraction.json`
- M `templates/re-extraction.md`
- M `templates/segment-plan.json`
- M `templates/series-lock.md`
- A `templates/story-options.json`

## examples/reference-episode/

Reference episode rebuilt on the engine; honest status; plan text from another story removed

- A `examples/reference-episode/art/01.textfree.png`
- A `examples/reference-episode/art/02.textfree.png`
- A `examples/reference-episode/art/03.textfree.png`
- A `examples/reference-episode/art/04.textfree.png`
- A `examples/reference-episode/build/build.py`
- A `examples/reference-episode/lettering/01.layout.json`
- A `examples/reference-episode/lettering/01.placed.json`
- A `examples/reference-episode/lettering/02.layout.json`
- A `examples/reference-episode/lettering/02.placed.json`
- A `examples/reference-episode/lettering/03.layout.json`
- A `examples/reference-episode/lettering/03.placed.json`
- A `examples/reference-episode/lettering/04.layout.json`
- A `examples/reference-episode/lettering/04.placed.json`
- M `examples/reference-episode/metadata.json`
- M `examples/reference-episode/proofs/desktop.png`
- M `examples/reference-episode/proofs/phone.png`
- A `examples/reference-episode/proofs/proofs.json`
- M `examples/reference-episode/proofs/tablet.png`
- M `examples/reference-episode/script/dialogue-script.md`
- M `examples/reference-episode/segment-plan.json`
- M `examples/reference-episode/webtoon/01.png`
- M `examples/reference-episode/webtoon/02.png`
- M `examples/reference-episode/webtoon/03.png`
- M `examples/reference-episode/webtoon/04.png`
- M `examples/reference-episode/webtoon/blind-audit.md`

## examples/

Example plans: off-camera captions turned into narration

- M `examples/dry-test-fresh-profile/segment-plan-action.json`
- M `examples/dry-test-fresh-profile/segment-plan-animation.json`
- M `examples/dry-test-fresh-profile/segment-plan-anime.json`
- M `examples/dry-test-fresh-profile/segment-plan-comedy.json`
- M `examples/dry-test-fresh-profile/segment-plan-fantasy.json`
- M `examples/dry-test-fresh-profile/segment-plan-good.json`
- M `examples/dry-test-fresh-profile/segment-plan-horror.json`
- M `examples/dry-test-fresh-profile/segment-plan-romance.json`
- M `examples/dry-test-fresh-profile/segment-plan-sci-fi.json`
- M `examples/dry-test-fresh-profile/segment-plan-slice.json`
- M `examples/place-consistency/segment-plan-bad.json`
- M `examples/place-consistency/segment-plan-good.json`

## evals/

Skill-creator test cases for the two fresh-agent genres

- A `evals/comedy-slice-bangla/case.yaml`
- A `evals/comedy-slice-bangla/graders/01-five-story-options-exist-each-built-with.md`
- A `evals/comedy-slice-bangla/graders/02-every-dialogue-balloon-in-the-lettered-s.md`
- A `evals/comedy-slice-bangla/graders/03-all-lettered-text-is-at-least-34px-on-th.md`
- A `evals/comedy-slice-bangla/graders/04-panels-1-3-raise-a-clear-question-or-dis.md`
- A `evals/comedy-slice-bangla/graders/05-phone-390px-tablet-and-desktop-proof-ima.md`
- A `evals/comedy-slice-bangla/graders/06-each-panel-has-an-image-prompt-that-repe.md`
- A `evals/comedy-slice-bangla/graders/07-the-words-and-speakers-in-the-lettered-s.md`
- A `evals/comedy-slice-bangla/graders/08-bangla-shaped-36px.md`
- A `evals/comedy-slice-bangla/prompt.md`
- A `evals/scifi-thriller-en/case.yaml`
- A `evals/scifi-thriller-en/graders/01-five-story-options-exist-each-built-with.md`
- A `evals/scifi-thriller-en/graders/02-every-dialogue-balloon-in-the-lettered-s.md`
- A `evals/scifi-thriller-en/graders/03-all-lettered-text-is-at-least-34px-on-th.md`
- A `evals/scifi-thriller-en/graders/04-panels-1-3-raise-a-clear-question-or-dis.md`
- A `evals/scifi-thriller-en/graders/05-phone-390px-tablet-and-desktop-proof-ima.md`
- A `evals/scifi-thriller-en/graders/06-each-panel-has-an-image-prompt-that-repe.md`
- A `evals/scifi-thriller-en/graders/07-the-words-and-speakers-in-the-lettered-s.md`
- A `evals/scifi-thriller-en/prompt.md`

## audit/

Deliverables: summary, catalogue, bugs, strategy, audits, proofs, tests, gaps, install

- A `audit/v1.5.0/BUG-LIST.md`
- A `audit/v1.5.0/FAILURE-CATALOGUE.md`
- A `audit/v1.5.0/FIRST-READ-AUDITS.md`
- A `audit/v1.5.0/GAPS.md`
- A `audit/v1.5.0/GOALS-PROOF.md`
- A `audit/v1.5.0/INSTALL.md`
- A `audit/v1.5.0/STRATEGY.md`
- A `audit/v1.5.0/SUMMARY.md`
- A `audit/v1.5.0/TEST-RESULTS.md`
- A `audit/v1.5.0/first-read/A-audit.md`
- A `audit/v1.5.0/first-read/A2-audit.md`
- A `audit/v1.5.0/first-read/B-audit.md`
- A `audit/v1.5.0/first-read/B2-audit.md`
- A `audit/v1.5.0/first-read/B3-audit.md`
- A `audit/v1.5.0/first-read/C-audit.md`
- A `audit/v1.5.0/first-read/D-audit.md`
- A `audit/v1.5.0/first-read/E-audit.md`
- A `audit/v1.5.0/first-read/E2-audit.md`
- A `audit/v1.5.0/first-read/E3-audit.md`
- A `audit/v1.5.0/first-read/E4-audit.md`
- A `audit/v1.5.0/first-read/E5-audit.md`
- A `audit/v1.5.0/first-read/E6-audit.md`
- A `audit/v1.5.0/first-read/E7-audit.md`
- A `audit/v1.5.0/proof/iter1-comedy-slice-bangla-old_skill-phone.png`
- A `audit/v1.5.0/proof/iter1-comedy-slice-bangla-with_skill-phone.png`
- A `audit/v1.5.0/proof/iter1-scifi-thriller-en-old_skill-phone.png`
- A `audit/v1.5.0/proof/iter1-scifi-thriller-en-with_skill-phone.png`
- A `audit/v1.5.0/proof/iter2-bangla-rerendered-final-tools-desktop.png`
- A `audit/v1.5.0/proof/iter2-bangla-rerendered-final-tools-phone.png`
- A `audit/v1.5.0/proof/iter2-bangla-rerendered-final-tools-tablet.png`
- A `audit/v1.5.0/proof/iter2-bangla-rerendered-layout.json`
- A `audit/v1.5.0/proof/iter2-comedy-slice-bangla-desktop.png`
- A `audit/v1.5.0/proof/iter2-comedy-slice-bangla-phone.png`
- A `audit/v1.5.0/proof/iter2-comedy-slice-bangla-tablet.png`
- A `audit/v1.5.0/proof/iter2-scifi-thriller-en-desktop.png`
- A `audit/v1.5.0/proof/iter2-scifi-thriller-en-phone.png`
- A `audit/v1.5.0/proof/iter2-scifi-thriller-en-tablet.png`

## top level

Top-level docs: SKILL.md rewritten, README, CHANGELOG, VERSION

- M `CHANGELOG.md`
- M `README.md`
- M `SKILL.md`
- M `VERSION`
