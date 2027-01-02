# Bug list (code and docs)

Every bug has a test that fails without its fix. Each entry gives the
test file and a plain description.

## Bypasses found by attacking the validator (tests/test_v150_bypasses.py)

| Bug | What was wrong |
|---|---|
| B01 | `lettering_render.py` with no panel rectangle treated the whole canvas as the panel, so a gutter balloon passed. |
| B02 | The renderer had no minimum text size. |
| B03 | `in_panel_pct` and placement were trusted as typed; a balloon whose own box lay outside the panel passed. |
| B04 | The validator's own message taught "speech straddles the panel top edge". |
| B05 | A blank white PNG of the right width passed as a render proof. |
| B06 | Proofs showing only the cover and segment 1 passed for a 4-segment episode. |
| B07 | A published episode needed no measured lettering at all. |
| B08 | Nothing compared the lettered segment with its text-free master, so paint-over repairs were invisible. |
| B09-B13 | Plates and docs taught the failures the hard gate bans (gutter and straddle balloons, spike-rim misuse, tiny text, "good" example failing its own rules). |
| B14 | A fresh agent was told five third-party skills were REQUIRED before any new story. |
| B15 | The same line given to different speakers in script and plan passed the text-only diff. |

## Found by fresh agents using only the skill (tests/test_v150_engine_tools.py FreshAgentFindings, test_v150_staging_gates.py)

| Bug | What was wrong |
|---|---|
| F01 | Off-panel tail stopped short of the border. |
| F02 | Rounding in placed JSON failed the checker. |
| F03 | A speaking device was drawn and prompted with a face. |
| F04 | The text-diff mask missed angular balloon corners. |
| F05 | Bangla balloons were fitted as tight as Latin ones. |
| F06 | Short plans (< 12 panels) could not meet variety quotas made for long ones. |
| F07 | "not approved", "pending" were accepted as approver names. |
| F08 | A case rule applied to Bangla SFX. |
| F09 | `divide_episodes.py` had no short class. |
| F10 | The scaffold's registry pointer failed its own validator. |
| F11 | `letter.py first-read` printed nothing usable as an answer key. |
| F12 | The blocking mask cut a white body shape under every device. |
| F13 | The engine's shout size (45px) fell outside the validator's band (46-60px). |
| F14 | SFX were never auto-placed; agents had to type x/y. |
| F15 | Caption defaults contradicted each other across engine, templates, docs and validator. |
| F16 | Plan-level face floor applied to device and off-panel speakers. |
| F17 | Engine-measured plan mode existed but was documented nowhere, so agents copied geometry into plans by hand. |
| F18 | Simulated retells counted as passes with nothing shown. |

## Found by neutral first-read audits (tests/test_v150_staging_gates.py)

Each audit finding became a gate: SPEAKER-FACE-TOO-SMALL,
EXPRESSION-MISSING, EXPRESSION-PLAN-MISMATCH, SUBJECT-TOO-SMALL,
GAP-NO-REASON, OFFPANEL-NO-VOICE, OFFPANEL-UNSEEN, SFX-NO-SOURCE,
SFX-SOURCE-NOT-SHOWN, SFX-FAR-FROM-SOURCE, TEXT-OVERLAP,
BUBBLE-BELOW-FACE, FIRST-SPEAKER-RIGHT, READING-ORDER (staircase),
SIDE-SWAP, NAME-NOT-ON-PAGE. The rest became engine or blocking fixes:
the default box caption, the upright thought font, props drawn by name,
distinct stand-in characters, one colour per object, one background
per place, and SFX kept off the border.
