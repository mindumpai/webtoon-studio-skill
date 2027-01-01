# First-read audit at phone width (the readability proof)

Who: a neutral auditor who did not write, plan, prompt or letter the
segment (a person, or a separate agent given only the 390px proof).
When: every segment, before the episode can pass.

## Procedure

1. Make the proof: `python3 scripts/letter.py proofs webtoon/*.png --out-dir proofs/`
   (phone 390, tablet 768, desktop 1280 column 800).
2. The auditor opens `proofs/phone.png` at 100% and scrolls ONCE. No
   zoom, no scrolling back.
3. For each panel the auditor writes, from memory: who spoke (or
   thought), where we are, what changed. For the segment: what the
   lead wants, what it costs, why the last panel matters, and a
   retell a 10-year-old would understand.
4. The author then compares the answers with the plan
   (`letter.py first-read lettering/NN.placed.json` prints the
   intended speaker order).
5. Record both in `webtoon/blind-audit.md` under "First-read table"
   (template `templates/first-read-audit.md`).

## PASS and FAIL

PASS: every answer matches the plan with no re-read and no squint.
FAIL: any wrong or missing speaker, place or change; any zoom or
scroll-back; an age-10 retell that misses the want. A FAIL sends the
segment back to the step that caused it (story, staging, lettering),
never to a caption explaining it.

Plate 25 shows a passing example. The validator requires the table to
exist for an audited episode; it cannot judge whether the answers are
honest, which is why the auditor must not be the generator.
