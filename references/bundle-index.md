# Bundle index: markdown -> practical material

Markdown alone is not enough for visual work. Every instruction
file maps to tools, reference images, templates, good/bad examples,
and tests. Machine-readable: bundle-index.json; verify with
`python3 scripts/bundle_check.py`. Fonts: assets/fonts/README.md.
Attach only the 1-3 plates for the current step (plate 16).

## SKILL.md
- tools: scripts/validate.py, scripts/quickstart.py, scripts/bundle_check.py
- images: references/images/05-bubble-system.png, references/images/22-gutter-bubble-fails.png
- templates: templates/series-lock.md, templates/segment-plan.json
- examples: examples/dry-test-fresh-profile/segment-plan-good.json, examples/dry-test-fresh-profile/segment-plan-stiff-bad.json
- tests: tests/test_v130_lettering_gates.py, tests/test_v130_lettering_hard_gates.py

## references/story-first.md
- tools: scripts/story_check.py, scripts/validate.py
- images: references/images/01-story-five-stage.png, references/images/02-beat-cause-effect.png
- templates: templates/beat-sheet.md, templates/thread-ledger.md, templates/retell-audit.md
- examples: examples/dry-test-fresh-profile/segment-plan-good.json
- tests: tests/test_v130_story_tools.py

## references/story-skill-tournament.md
- tools: scripts/story_check.py, scripts/validate.py
- images: references/images/01-story-five-stage.png, references/images/02-beat-cause-effect.png
- templates: templates/story-bible.md, templates/beat-sheet.md, templates/story-tournament-record.md
- examples: examples/dry-test-fresh-profile/segment-plan-good.json
- tests: tests/test_v140_story_tournament.py

## references/intake-story.md
- tools: scripts/validate.py
- images: references/images/01-story-five-stage.png
- templates: templates/intake.md, templates/story-bible.md
- examples: examples/dry-test-fresh-profile/segment-plan-good.json
- tests: tests/test_v130_story_tools.py

## references/intake-questions.md
- tools: scripts/validate.py
- images: references/images/16-reference-selection-minimal.png
- templates: templates/intake.md
- examples: examples/dry-test-fresh-profile/segment-plan-good.json
- tests: tests/test_webtoon_skill.py

## references/director-dialogue.md
- tools: scripts/validate.py
- images: references/images/02-beat-cause-effect.png, references/images/05-bubble-system.png
- templates: templates/dialogue-script.md, templates/director-breakdown.md
- examples: examples/dry-test-fresh-profile/segment-plan-good.json
- tests: tests/test_v130_lettering_gates.py

## references/design-structure-lettering-writing.md
- tools: scripts/lettering_render.py, scripts/validate.py
- images: references/images/05-bubble-system.png, references/images/06-tail-do-dont.png, references/images/07-caption-sfx.png, references/images/08-lettering-proof-phone-width.png, references/images/22-gutter-bubble-fails.png
- templates: templates/dialogue-script.md, templates/series-lock.md
- examples: examples/dry-test-fresh-profile/segment-plan-good.json, examples/dry-test-fresh-profile/segment-plan-stiff-bad.json
- tests: tests/test_v130_lettering_hard_gates.py, tests/test_v130_lettering_gates.py

## references/lettering-failure-catalogue.md
- tools: scripts/lettering_render.py, scripts/validate.py
- images: references/images/22-gutter-bubble-fails.png, references/images/12-bad-segment-annotated-own-work.png
- templates: templates/blind-audit.md
- examples: examples/dry-test-fresh-profile/segment-plan-stiff-bad.json
- tests: tests/test_v130_lettering_hard_gates.py

## references/bangla-lettering.md
- tools: scripts/lettering_render.py, scripts/validate.py
- images: references/images/21-bangla-lettering.png
- templates: templates/series-lock.md
- examples: examples/dry-test-fresh-profile/segment-plan-good.json
- tests: tests/test_v130_asta_gaps.py

## references/form-grammar-anti-stiff.md
- tools: scripts/validate.py
- images: references/images/03-panel-types-a-h.png, references/images/04-gutter-rhythm.png
- templates: templates/segment-plan.json
- examples: examples/dry-test-fresh-profile/segment-plan-good.json, examples/dry-test-fresh-profile/segment-plan-stiff-bad.json
- tests: tests/test_v130_lettering_gates.py

## references/characters-consistency.md
- tools: scripts/validate.py
- images: references/images/09-character-sheet-example.png, references/images/14-group-staging-do-dont.png
- templates: templates/character-sheet.md, templates/character-registry.json
- examples: examples/dry-test-fresh-profile/segment-plan-good.json
- tests: tests/test_webtoon_skill.py

## references/backgrounds-world.md
- tools: scripts/validate.py
- images: references/images/10-place-sheet-map-example.png
- templates: templates/place-sheet.md, templates/background-plate.md, templates/situation-reference.md
- examples: examples/place-consistency/segment-plan-good.json, examples/place-consistency/segment-plan-bad.json
- tests: tests/test_webtoon_skill.py

## references/continuity-audit.md
- tools: scripts/validate.py
- images: references/images/13-anti-tagged-ai-image.png
- templates: templates/continuity-ledger.md, templates/blind-audit.md
- examples: examples/dry-test-fresh-profile/segment-plan-good.json
- tests: tests/test_v130_lettering_gates.py

## references/generation-qc.md
- tools: scripts/validate.py
- images: references/images/13-anti-tagged-ai-image.png, references/images/15-rendering-style-plates.png, references/images/22-gutter-bubble-fails.png
- templates: templates/blind-audit.md
- examples: examples/dry-test-fresh-profile/segment-plan-good.json, examples/dry-test-fresh-profile/segment-plan-stiff-bad.json
- tests: tests/test_v130_lettering_hard_gates.py

## references/publish-gates.md
- tools: scripts/validate.py
- images: references/images/08-lettering-proof-phone-width.png
- templates: templates/production-state.json, templates/task-packet.md
- examples: examples/reference-episode/segment-plan.json
- tests: tests/test_v130_asta_gaps.py

## references/episodes-division.md
- tools: scripts/divide_episodes.py, scripts/validate.py
- images: references/images/04-gutter-rhythm.png
- templates: templates/episode-plan.json
- examples: examples/dry-test-fresh-profile/segment-plan-good.json
- tests: tests/test_webtoon_skill.py

## references/adaptive-genre-profiles.md
- tools: scripts/validate.py
- images: references/images/15-rendering-style-plates.png
- templates: templates/intake.md
- examples: examples/dry-test-fresh-profile/segment-plan-romance.json, examples/dry-test-fresh-profile/segment-plan-horror.json
- tests: tests/test_webtoon_skill.py

## references/genre-world-profiles.md
- tools: scripts/validate.py
- images: references/images/15-rendering-style-plates.png, references/images/10-place-sheet-map-example.png
- templates: templates/world-rules.md
- examples: examples/dry-test-fresh-profile/segment-plan-fantasy.json
- tests: tests/test_webtoon_skill.py

## references/anti-hallucination-writing.md
- tools: scripts/validate.py
- images: references/images/13-anti-tagged-ai-image.png
- templates: templates/source-ledger.md, templates/resource-ledger.md
- examples: examples/dry-test-fresh-profile/segment-plan-good.json
- tests: tests/test_webtoon_skill.py

## references/benchmark-famous-webtoons.md
- tools: scripts/validate.py
- images: references/images/11-good-segment-own-work.png, references/images/17-nano-opening-caption-rhythm.png
- templates: templates/reader-criteria.md
- examples: examples/dry-test-fresh-profile/segment-plan-good.json
- tests: tests/test_webtoon_skill.py

## references/research-reader-creator-evidence.md
- tools: scripts/validate.py
- images: references/images/11-good-segment-own-work.png
- templates: templates/reader-criteria.md, templates/retell-audit.md
- examples: examples/dry-test-fresh-profile/segment-plan-good.json
- tests: tests/test_v130_story_tools.py

## references/evidence-ledger.md
- tools: scripts/bundle_check.py
- images: references/images/17-nano-opening-caption-rhythm.png, references/images/18-nano-speech-thought-registers.png, references/images/19-nano-caption-soundfirst-quietthought.png, references/images/20-nano-system-shout-dark.png
- templates: templates/resource-ledger.md
- examples: examples/dry-test-fresh-profile/segment-plan-good.json
- tests: tests/test_webtoon_skill.py

## references/resource-library.md
- tools: scripts/image_index_check.py, scripts/bundle_check.py
- images: references/images/16-reference-selection-minimal.png
- templates: templates/asset-manifest.json, templates/resource-ledger.md
- examples: examples/dry-test-fresh-profile/segment-plan-good.json
- tests: tests/test_v130_asta_gaps.py

## references/reader-library.md
- tools: scripts/reader_build.py, scripts/quickstart.py
- images: references/images/08-lettering-proof-phone-width.png
- templates: templates/library.json, templates/library.html
- examples: examples/reference-episode/segment-plan.json
- tests: tests/test_v130_asta_gaps.py

## references/metadata-video-free-tools.md
- tools: scripts/validate.py
- images: references/images/03-panel-types-a-h.png
- templates: templates/metadata.json, templates/video-clip-plan.md
- examples: examples/dry-test-fresh-profile/segment-plan-good.json
- tests: tests/test_webtoon_skill.py

## references/openmontage-stage-map.md
- tools: scripts/validate.py
- images: references/images/02-beat-cause-effect.png
- templates: templates/director-breakdown.md, templates/task-packet.md
- examples: examples/dry-test-fresh-profile/segment-plan-good.json
- tests: tests/test_v130_story_tools.py

## references/versioning-release.md
- tools: scripts/bundle_check.py
- images: references/images/16-reference-selection-minimal.png
- templates: templates/production-state.json
- examples: examples/dry-test-fresh-profile/segment-plan-good.json
- tests: tests/test_webtoon_skill.py
## references/reverse-engineering.md
- tools: scripts/re_extract.py
- images: references/images/11-good-segment-own-work.png, 12-bad-segment-annotated-own-work.png, 22-gutter-bubble-fails.png
- templates: templates/re-extraction.md, templates/re-extraction.json
- examples: examples/dry-test-fresh-profile/segment-plan-good.json
- tests: tests/test_v130_lettering_hard_gates.py
