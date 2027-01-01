# Blind audit: TEST FIXTURE ONLY

This file is test data. It lets the test suite check the audited,
approved and published gates against a copy of the reference episode.
It is not a real audit: no person read this build. The real episode's
audit status is in examples/reference-episode/webtoon/blind-audit.md.

Generator: test-generator-fixture
Generator ID: test-generator-fixture
Auditor: test-auditor-fixture (fictional role for tests)
Auditor ID: test-auditor-fixture

## Blind retell per segment

Segment 01: at the ferry dock before sundown, keeper Mina holds the
bell rope and states the rule that the last bell rings at sundown.
Segment 02: Jonah runs up and begs one more crossing, Mina refuses,
and sundown comes while she still has not rung the bell. Segment 03:
Jonah shows medicine for the far bank, Mina decides to cross, and her
thought hints at a mistake last winter. Segment 04: they cross in the
dark, Mina comes back alone and rings the bell late.

## Criteria scores

Segment 01 critical questions passed 4 of 4, failed none. Segment 02
passed 4 of 4, failed none. Segment 03 passed 4 of 4, failed none.
Segment 04 passed 4 of 4, failed none. Reader-understanding result:
fixture values for tests.

## Lettering H-checks (nano-default, 390px, one scroll)

- [x] H1 tail target: every tail's speaker named without guessing
- [x] H2 register read: shape alone tells speech/thought/shout/system
- [x] H3 reading order: caption, bubble, SFX, panel top-to-bottom
- [x] H4 no face or action covered; SFX beside its visible source
- [x] H5 390px legibility: all text read at phone width, no zoom
- [x] H6 caption content law/place/time only, boxed inside its panel

## First-read table

| Segment | Who spoke | Where | What changed | Re-read needed? | Verdict |
|---|---|---|---|---|---|
| cover | nobody | dock | sets the scene | No | PASS |
| 01 | Mina | dock at the bell | rule stated | No | PASS |
| 02 | Jonah, Mina | dock | refusal; bell not rung | No | PASS |
| 03 | Jonah, Mina | dock | she decides to cross | No | PASS |
| 04 | Mina | boat, then dock | late bell, confession | No | PASS |

## Verdict

Verdict: PASS (fixture value for tests).
Must-fix list: none. Reaudit: not needed.
