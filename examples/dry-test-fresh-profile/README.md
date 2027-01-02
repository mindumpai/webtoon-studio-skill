# Fresh-profile dry test (no prior context)

Prompt given to a fresh profile: "Make a webtoon episode: a girl who
repairs umbrellas meets a rain spirit at a night market."
Expected behaviour from SKILL.md alone: run intake questions, confirm
reference roles, lock the story first (premise, episode sentence,
cause chain, ledgers, blind retell 10/15/20), write the series
LOCK sheet (form, style, lettering law), lock dialogue before layout, write the segment plan with
reserved bubble_space, validate it, sample segment neutral PASS,
then batch. One episode PASS before scaling.

- segment-plan-good.json: varied A-H form, in-panel lettering,
  H narration-alone caption, locks + stage gates. Must PASS:
  python3 scripts/validate.py examples/dry-test-fresh-profile/segment-plan-good.json
- segment-plan-romance/horror/action/anime/animation/fantasy/sci-fi/
  comedy/slice (drama is segment-plan-good): genre proof with story
  fields in every plan, not series-preset only;
  same skeleton under different genre profiles; horror records a
  structured caption-ratio waiver (sparse by design). Must PASS.
- segment-plan-stiff-bad.json: uniform 4-box grid, same framing, oval
  bubbles only, 60px uniform gutters. Must FAIL with plain-word
  reasons, even though its locks/lettering fields are valid: the
  failure is stiffness, not schema.
- Story pull (v1.5.1): every plan above except stiff-bad marks
  tension, hook, payoff, cliffhanger + cliff_fact and the fact ledger
  (shows / tells / rests_on) per panel, and passes:
  python3 scripts/story_check.py --pull examples/dry-test-fresh-profile/segment-plan-good.json
  (same command for each segment-plan-<genre>.json)
Plan only; no art generated for this test. Production stage is
"plan" with sample/episode gates pending: a PLAN PASS is not a
batch or scaling pass.

All plans here are synthetic dry tests, labelled as such. Real
historical excerpt: ../sqquishy-ep01-real/ (pre-1.3.0, superseded
schema, annotated there).
