# Webtoon Studio v1.5.0: plain summary

## What was broken

- **The skill taught the failures you saw.** Plates 05 and 06 showed
  balloons in the gutter and across the panel edge. Plate 11's "good"
  example broke its own rules. The validator trusted typed numbers, so
  a gutter balloon could pass.
- **Nothing checked whether a reader understood a panel.** Tiny
  speakers, smiles on refusals, sounds with no source, voices nobody
  was shown, characters never named and empty scroll all passed.
- **Fifteen validator bypasses (B01-B15), each fixed with a test that
  fails without it:**
  - blank render proofs passed as proof
  - no measured lettering was needed to publish
  - repaint repairs were invisible
  - the same words given to a different speaker passed
- **The shipped reference episode claimed an audit and owner approval
  by people who do not exist.** Its plan also held text from another
  story.

## What I fixed

- **A lettering engine.** `scripts/letter.py` places and measures every
  balloon, caption and sound effect inside its own panel, next to its
  speaker, with a short tail. It refuses lines that do not fit instead
  of shrinking them.
- **16 staging gates**, found by neutral readers who saw only the phone
  proof.
- **New tools:**
  - `art_check.py`: pixel checks for dirty gutters, baked-in text and
    repaints
  - `story_options.py`: five stories from five methods, scored by
    someone else
  - `controls.py`: 12 genre presets
  - `prompt_builder.py`: image-model prompts with sheets attached,
    empty balloon zones, one action and no text, plus a sample-first
    file
  - `story_check.py --pull`: hook, payoff, release and an earned
    cliffhanger
  - reverse-engineering with a rights gate
- **All 25 plates rebuilt by code.** Each DO example passes its own
  gates.
- **Research:** 108 items with sources
  (references/research-sources-2027.md).
- **Honest records:** a path for a single agent that marks neutral
  steps PENDING instead of faking them, and the reference episode's
  records now state its real status.

## What is proven

- The tests: 376 pass, 0 fail. The same tests on v1.4.1: 21 fail and
  83 cannot run.
- Every old failure maps to a named gate or an audit step
  (references/failure-gate-map.md).
- The reference episode passed a neutral first read at phone width
  (E7), after six failing reads that each drove a fix.
- Two fresh agents, with only the skill, made a sci-fi segment in
  English and a comedy segment in Bangla. Every lettering, art and
  proof check PASSed, and both left the neutral steps honestly pending.

## What is not proven

- **No real image-model art.** All art is code-drawn stand-in.
- **Neither fresh-agent segment reached a neutral first-read PASS.**
  - Sci-fi: a narrow FAIL on one panel.
  - Bangla: it failed on look-alike stand-in figures. That is fixed,
    but no neutral reader has read it since.
- **No person has audited or approved the reference episode.**
  Recording my helper's reading as its verdict was blocked, rightly,
  so that step is yours.
- **No pull request exists.** This session has no GitHub access
  (GitHub is not connected). The branch, a git bundle and a patch are
  in the project files.

Read next: GOALS-PROOF.md, GAPS.md, FAILURE-CATALOGUE.md, BUG-LIST.md,
STRATEGY.md, FIRST-READ-AUDITS.md, TEST-RESULTS.md, INSTALL.md.
