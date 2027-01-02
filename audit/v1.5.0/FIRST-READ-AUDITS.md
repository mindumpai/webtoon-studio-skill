# Neutral first-read audits

Every audit is by a separate agent session that saw only phone screens
(390px wide, 60px overlap) and was told to scroll once and never go
back. It saw no plan, script or layout. The full transcripts are in
`first-read/`. I, the building session, started these auditor sessions,
so treat them as evidence, not as an owner's or reviewer's verdict.

| Run | What was read | Verdict | Main findings, and what they changed |
|---|---|---|---|
| A | Iteration 1, new skill, sci-fi | FAIL | Abstract props, "71" only spoken, BIP with no source, empty screens: SFX gates, prop shapes, gap gate |
| B | Iteration 1, new skill, Bangla comedy | FAIL | Nobody named, punchline not set up, flat walls: NAME-NOT-ON-PAGE, OFFPANEL gates |
| C | Iteration 1, v1.4.1 skill, sci-fi | FAIL | Thought cloud with a speech tail, BIP in the gutter, tiny opening shot |
| D | Iteration 1, v1.4.1 skill, Bangla | FAIL | Tiny payoff panel, nobody introduced, split panel, gutter SFX |
| E | Reference episode, v1.5.0 draft | FAIL | Abstract close-ups, the bell never rung, off-panel notch, smiles on refusals, tall empty panel, gutter captions: the staging gates |
| E2 | Reference episode, rebuild 1 | FAIL | Creak ambiguous, side swap, characters never named |
| E3 | Reference episode, rebuild 2 | FAIL (1 of 4 parts) | Caption out of order, SFX far from source, narration strip floating |
| E4 | Reference episode, rebuild 3 | FAIL (1 of 4 parts) | Backstory hint, balloon on a chest, thin thought text |
| E5 | Reference episode, rebuild 4 | FAIL (2 of 4 parts) | Right-first zig-zag, rope read as ringing |
| E6 | Reference episode, rebuild 5 | FAIL (1 of 4 parts) | Off-panel voice seen only before still ambiguous |
| **E7** | Reference episode, rebuild 6 | **PASS** | Notes: DONG floating (moved after the audit), tiny non-speaking figures, subtle bell-delay trick |
| A2 | Iteration 2, new skill, sci-fi (fresh agent) | narrow FAIL | Speakers, order and cliffhanger clear; memorial-photo panel unclear, device shape abstract |
| B2 | Iteration 2, new skill, Bangla (fresh agent) | FAIL | Lettering clean; stand-in figures look alike, radio changes look: blocking-art fixes |
| B3 | B2's layout re-rendered with the fixed blocking art (only change: `age: old` on Dadi) | FAIL | Characters now told apart; radio colour differed and backgrounds changed per panel: fixed after B3, not re-audited |

## Honest scope

- The art in every audit is code-drawn stand-in art. The audits prove
  staging, lettering and story clarity at phone width. They do not
  prove art quality.
- E7 is one reader. A second independent pass is listed in GAPS.md.
- The fixes made after E7 (the DONG moved, speed lines clipped) and
  after B3 (one colour per prop, one background per place, SFX off the
  border) were checked by tests and by my own look, not by a new
  neutral reader.
