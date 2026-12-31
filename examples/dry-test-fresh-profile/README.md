# Fresh-profile dry test (no prior context)

Prompt given to a fresh profile: "Make a webtoon episode: a girl who
repairs umbrellas meets a rain spirit at a night market."
Expected behaviour from SKILL.md alone: run intake questions, confirm
reference roles, lock form preset sqquishy-a-h, write segment plan,
validate it, sample segment, then generate.

- segment-plan-good.json: varied A-H form. Must PASS:
  python3 scripts/validate.py examples/dry-test-fresh-profile/segment-plan-good.json
- segment-plan-stiff-bad.json: uniform 4-box grid, same framing, oval
  bubbles only, 60px gutters. Must FAIL with plain-word reasons.
Plan only; no art generated for this test.

All plans here are synthetic dry tests, labelled as such; romance/horror test genre adaptation, stiff-bad is the anti-example. Real example: ../sqquishy-ep01-real/
