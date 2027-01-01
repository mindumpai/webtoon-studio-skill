# Goal-by-goal proof

## 1. Readability on first read at phone width

- **Machine:** 60+ fail codes in `letter.py check` and `validate.py`
  (references/failure-gate-map.md). Each has a test that fails without
  it.
- **Reader:** the reference episode passed a neutral first read (E7).
  Every speaker, place and change was clear with no re-read, text was
  readable at 390px, and no text covered a face. See
  first-read/E7-audit.md.
- **Fresh agents (iteration 2):**
  - Sci-fi (A2): speakers, reading order and cliffhanger clear on first
    read. One silent panel and the device shape were unclear, so the
    verdict was a narrow FAIL.
  - Bangla (B2, B3): the lettering and the Bangla shaping were clean
    and every tail was correct. The stand-in art confused who is who;
    that is fixed in the blocking art but not re-audited.
- **Not proven:** first-read with real model art (GAPS 1).

## 2. Reading satisfaction (tension and release)

- **Machine:** `story_check.py --pull` needs a release after at most 3
  rising panels and a payoff at least every 6 panels. Both iteration-2
  plans and the reference plan PASS.
- **Reader (E7), reference episode:**
  - Tension rises at the running feet, the refusal and "the bell still
    unrung at sundown".
  - It peaks at "You'd break the harbour rule?" with the thought about
    last winter.
  - It releases in the night crossing and the late DONG.
  - The reader felt "a calm, satisfied 'she did the right thing and
    she'll own it', with a little worry about what comes next".

## 3. Story pull (hook, stakes, payoff, cliffhanger)

- **Reference episode (E7):**
  - Hook in panels 1 to 3: the last bell is about to ring.
  - Want and price: Mina must choose between the rule and Jonah's
    medicine.
  - Payoffs: the medicine reveal (P07), the decision (P08), last
    winter (P09) and the late bell (P11).
  - Cliffhanger: "The harbour master will hear it from me."
  - The reader "would probably scroll to the next episode", for last
    winter and the harbour master.
- **Sci-fi, iteration 2 (A2):** the reader would scroll on. The
  cliffhanger "That's... right now." read clearly.
- **Machine:** `story_options.py` (5 options, 5 methods, separate
  scorer) and `--pull` (HOOK-LATE, NO-PAYOFF, NO-RELEASE,
  CLIFF-UNEARNED).

## 4. Quality of the skill itself

- 376 tests pass, 0 fail (TEST-RESULTS.md).
- Every visual claim has a plate. All 25 plates are built by code, and
  every DO example passes the engine's own gates.
- The contradictions found by fresh agents were fixed and tested:
  caption default, shout size, face floors, tail numbers on plate 05,
  engine-measured mode documented, and simulated retells shown as
  PENDING.
- **Not fully proven:** some valid plan values are documented only in
  validator errors (GAPS 10).

## 5. Any agent, any genre, English or Bangla

- Two fresh agents with only the skill built segments in two genres
  that differ from the evidence (sci-fi thriller in English, slice-of-
  life comedy in Bangla) in both iterations.
- In iteration 2, every lettering, art-check and proof command PASSed
  for both, and both left the neutral gates honestly PENDING.
- The v1.4.1 baseline agents (iteration 1) failed the validator, on
  12 of 18 and 13 of 14 checks by their own reports, and their neutral
  reads failed (C, D).
- `controls.py` has 12 genre presets with plain conflict failures.
  Bangla uses bundled OFL fonts with raqm shaping.
- **Not proven:** a fresh-agent segment that reaches a neutral
  first-read PASS (GAPS 3).
