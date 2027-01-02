# v1.5.1 summary (2027-01-02)

## What was broken
- Lettering looked amateur: thin mixed-case Comic Neue at 36px, tight
  ovals, lines that broke after "the" or left one word alone, tiny
  tails, timid SFX. The owner called fonts and bubbles "the biggest
  flaw" and filed GitHub issue #14 from the check episode "The Last Bus
  Home": disconnected joined lobes, an open outline, a huge tail, SFX on
  characters, a sample sent without anyone looking at it.
- Pull request #13 review: 13 bugs (validator paths, spoofable markers,
  quote-stripping diffs, a missing caption style, a tail on a vote pair,
  a mask fallback that masked nothing...).
- A fresh agent using only the skill hit 11 problems: honest PENDING
  gates that the validator could only fail (pushing toward a faked
  pass), a string-compare self-score check, doc conflicts (15 vs 20
  words, 90 vs 120px faces, Patrick Hand vs the engine's face), a
  balloon the engine parked on another character's body, and more.
- Three neutral first reads of that agent's episode found misreads no
  gate caught: an unnamed device, a wide shout centred between two
  faces, an off-panel whisper revealed beside two people.

## What was fixed (all in the skill, with tests)
See CHANGELOG.md [1.5.1]. In short: a 32-face licence-checked font
library with a default of Kalam Bold capitals at 44px (the owner's
pick); phrase-scored line breaks; roomy ovals; joined balloons drawn as
one closed union outline; gutter balloons as a series lock with short
tails; big leaning white SFX kept off faces and bodies; the
verify-before-deliver gate; balloon-centre and off-panel ambiguity
gates; honest PENDING story gates; per-panel reference views; tilted
panels; a generated field-values page; copied-story gates; nine
study-only real-webtoon measurements; plates 26-28; the reference
episode re-staged in the new look.

## Tests
- v1.5.0 branch: 376 passed.
- v1.5.1: 485 passed, 0 failed (`python3 -m pytest -q`).
- The same 485-test suite run against the v1.5.0 code: 96 failed,
  389 passed. Of the 109 new v1.5.1 tests, 96 fail on v1.5.0 and 13
  pass (they guard behaviour v1.5.0 already had).

## Proof, goal by goal
1. **Readability**: every lettered file passes `letter.py check`;
   proofs are opened and reviewed (`letter.py verify` PASS for the
   reference episode and the demo). Demo first read 3: every balloon,
   speaker and sound attributed on one pass at 390px.
2. **Satisfaction**: demo read 3: tension rose through the two
   identical answers, released at "So... we both wash?", spiked at the
   whisper; "the last line landed"; the reader wanted episode 2.
3. **Story pull**: `story_check.py --pull` PASS on the demo; hook
   (dish war, day 19), want (win the argument), payoff (the judge agrees
   with everybody), reversal (it finally says "You are wrong"), planted
   at P03 ("It's updating").
4. **Skill quality**: 485 tests; bundle check maps all 39 instruction
   files to tool, plate, template, example and test (now a test);
   field-values page generated from the code (a test fails on drift).
5. **Any agent, any genre**: a fresh agent with only the skill built a
   comedy (a genre not in the evidence); the ten genre dry-test plans
   pass; Bangla letters in its own kit (plates 21, 27).

## Not proven / honest limits
- No image model was available: the demo and the reference episode use
  code-drawn stand-in art. Read 3's only failure was stand-in art (an
  unreadable sink, a fist not touching the speaker). Real image
  generation is required for a check episode and is untested here.
- All neutral reads were separate agent sessions of the same model
  family, not people. The owner's own read is pending.
- The verify gate proves a review was written after the final render,
  per check, for that exact render; no script can prove a model looked.
- "Use a lower-capability model to build the demo": this environment
  offers no smaller model to a sub-agent, so the fresh agent ran on the
  same model family.
- Remaining gaps: audit/v1.5.1/GAPS.md.
