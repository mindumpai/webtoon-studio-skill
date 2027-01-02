# Yes, You Are Right, episode 1 (demo comedy, stand-in art)

Status: draft. Built by one agent (Claude) on 2027-01-02 with no owner and no image model.

- Art is STAND-IN: every panel is code-drawn blocking from `scripts/letter.py blocking`. It proves layout and lettering only, never art quality.
- Story: option O2 of five (`story/options.json`) was picked by the agent, not the owner. All five were scored by the same agent that wrote them: provisional self-scores, neutral scoring PENDING.
- Pending (need the owner or a neutral reader): owner pick of the story, neutral option scoring, blind retells at 10/15/20, mute / text-only / combined-relay tests, neutral P01 caption check, sample gate, first-read audit of `proofs/phone.png`, owner approval and publish.
- Builder checks done: `letter.py check` and `verify` PASS, `story_check.py --pull` PASS, `validate.py` RESULT PASS with 6 PENDING neutral judgements (v1.5.1 lets honest pending story tests stay pending at draft; they block status `sample` and later).
- `build/` holds the scripts that wrote this folder (run from outside the skill folder originally).

## v1.5.1 fresh-agent test and first-read audits (2027-01-02)

This episode is the fresh-agent test for v1.5.1: a new agent session was
given only the skill folder and the request "episode 1 of a short,
original comedy", and built this folder. The lead session then re-lettered
it after engine fixes, and ran three first-read audits, each by a NEW
agent session (same model family, no other context) given ONLY
`proofs/phone.png` and `templates/first-read-audit.md`, one pass, no zoom,
no re-reading. These are separate agent sessions, not people; the
owner's own read is still pending.

| Read | Result | What failed | Fix |
|---|---|---|---|
| 1 | 1 of 3 parts PASS | the speaker was never named before "Yessa"; a wide shout centred between two open mouths; an off-panel whisper revealed beside two people; a long white gap read as a mistake | P03 names Yessa; new engine gates BUBBLE-CENTRE-AMBIGUOUS and OFFPANEL-AMBIGUOUS; P10 shows Dilnoza whispering; segment gaps cut to a beat |
| 2 | 2 of 3 parts PASS | "Judge Yessa. Still updating." sounded like the machine; THUNK near the border; BLIP between Dilnoza and the speaker | human line "Meet Yessa. It's updating."; SFX keep the full margin; SFX placed on the side away from other characters |
| 3 | every speaker, line and sound attributed; 2 parts PASS, 1 FAIL on stand-in art | the washing panel's sink is a code-drawn box and the hands show no washing; the P02 fist floats above the speaker | art, not lettering: real image generation (references/image-prompting.md) is required for a check episode; not fixable with stand-in blocking |

Read 3, age-10 retell (auditor's words): "Two roommates fight about
whose turn it is to do the dishes. The girl brings a little robot to
decide, and it just tells everyone 'you are right.' So they both have to
wash. Then she secretly asks it if she's ever wrong, and it finishes
updating and says 'you are wrong.'"
