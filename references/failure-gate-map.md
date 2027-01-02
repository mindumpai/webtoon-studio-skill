# Failure to gate map (v1.5.0)

Every failure found in the owner's evidence, the skill's own files,
the fresh-agent runs and the neutral first-read audits, and what now
stops it. "Machine" means a script fails it by name; "Eye" means only
a reader can catch it, and the audit step that does so is named.
Tests that prove each machine gate are in `tests/`.

Sources: owner images (plate 22, remnant sheets 01-06, plates 05, 06,
11, 12), bugs B01-B15 (tests/test_v150_bypasses.py), fresh-agent runs
(tests/test_v150_engine_tools.py `FreshAgentFindings`), neutral audits
A-E and E2-E7 (tests/test_v150_staging_gates.py,
audit/v1.5.0/FIRST-READ-AUDITS.md).

## Balloons and tails

| Failure (where seen) | Gate | Kind |
|---|---|---|
| Balloon stranded in the white gutter (plate 22 fail 1, remnant sheets, plate 05 "urgent thought alone in gutter") | BUBBLE-OUTSIDE-PANEL; `art_check.py gutter` GUTTER-NOT-CLEAN | Machine |
| Balloon straddling the panel edge, taught as DO (plate 06, user message) | BUBBLE-OUTSIDE-PANEL; plate 06 redrawn; test_gutter_or_straddle_bubble | Machine |
| Giant, spear or antenna tail (plate 22 fail 1) | TAIL-TOO-LONG (28-60px), FAR-FROM-SPEAKER (160px) | Machine |
| Detached or floating tail (plate 22 fail 8) | DETACHED-TAIL, NO-TAIL | Machine |
| Tail stabbing a face (plate 22 fail 6) | TAIL-STABS-FACE (stops 12px short) | Machine |
| Tail pointing at the wrong person (remnant sheets, plate 06 DON'T) | TAIL-WRONG-SPEAKER, CLOSER-TO-WRONG-FACE | Machine |
| Tails crossing or running through another balloon | TAILS-CROSS, TAIL-CROSSES-BUBBLE | Machine |
| Balloons overlapping (plate 22 fail 5) | BUBBLE-OVERLAP | Machine |
| Balloon over a face or key prop | BUBBLE-COVERS-FACE, BUBBLE-COVERS-KEY-ART | Machine |
| Black despair oval or spike rim used for ordinary lines (plate 22 fail 2) | REGISTER-LOCK | Machine |
| Urgent-thought spike rim reads as a shout at phone width (plate 05) | REGISTER-LOCK (series must lock it); plate 05 redrawn | Machine |
| Tiny text (plate 11 "good" thumb) | TEXT-TOO-SMALL (34px at 800) | Machine |
| Text touching the rim or overflowing | TEXT-OVERFLOW | Machine |
| Crowded panel, long balloons | TOO-MANY-BUBBLES, TOO-MANY-WORDS, TOO-MANY-SENTENCES | Machine |
| Line cannot fit, so the agent shrinks it | NO-FIT, NO-ROOM (split or re-stage, never shrink) | Machine |
| Off-panel voice read as "could be anyone" (audits B, E, E6) | OFFPANEL-NO-VOICE, OFFPANEL-UNSEEN (shown in the next panel) | Machine |
| Off-panel tail read as a notch (audit E) | off-panel tail 48-60px | Machine |
| Balloon on the speaker's chest (audit E4) | BUBBLE-BELOW-FACE | Machine |
| Reading order unclear; later balloon higher (audits E2, E5) | READING-ORDER (staircase), FIRST-SPEAKER-RIGHT | Machine |
| Thin italic thought text hardest to read (audit E4) | thought register uses the upright dialogue font | Machine |

## Narration and SFX

| Failure (where seen) | Gate | Kind |
|---|---|---|
| Narration printed on a book page or prop (plate 22 fail 7) | TEXT-ON-PROP | Machine |
| Caption floating between panels (remnant sheets; audits A, C, D, E) | default caption_mode box-inside; CAPTION-OUTSIDE-PANEL, CAPTION-UNANCHORED (0-70px for bare) | Machine |
| Caption on the wrong panel or a beat it does not match (remnant sheets) | CAPTION-BEAT, CAPTION-ON-OTHER-PANEL | Machine |
| Caption repeating the picture | first-read audit step 3 ("what changed" answered by the art) | Eye |
| A spoken line used as a caption (bug B10) | DIALOGUE-AS-CAPTION | Machine |
| Bare and boxed captions mixed in one series | validator caption_mode lock | Machine |
| SFX with no visible source (audits A, C, D) | SFX-NO-SOURCE, SFX-SOURCE-NOT-SHOWN | Machine |
| SFX floating away from its source (audits E3, E7) | SFX-FAR-FROM-SOURCE (80px) | Machine |
| SFX drawn over a caption (audit E4) | TEXT-OVERLAP | Machine |

## Art, staging and the scroll

| Failure (where seen) | Gate | Kind |
|---|---|---|
| Image model drew balloons or text into the art (remnant sheets) | `prompt_builder.py` ASKS-FOR-TEXT; `art_check.py baked` | Machine |
| Old balloons painted out, clone ghosts, repaint repairs (remnant sheets) | ART-CHANGED-OUTSIDE-LETTERING (diff with the text-free master) | Machine |
| Prop or costume drift: phone vs watch, white tee, steel plate (remnant sheets) | character/place sheets attached per generation (`prompt_builder.py` IDENTITY, PLACE, TOO-MANY-REFS); continuity ledger | Machine + Eye |
| Stray pencil marks, second tail spike in the art (remnant sheets) | `art_check.py baked`; first-read audit | Machine + Eye |
| No room left for balloons | `prompt_builder.py` NO-BALLOON-ROOM; NO-ROOM | Machine |
| Tiny speakers (audits D, E) | SPEAKER-FACE-TOO-SMALL (90px) | Machine |
| Faces contradict the line, default smile (audit E) | EXPRESSION-MISSING; EXPRESSION-PLAN-MISMATCH | Machine |
| Huge panel, tiny event (audit E) | SUBJECT-TOO-SMALL | Machine |
| Empty scroll with no purpose (audits A, C, D, E) | GAP-NO-REASON | Machine |
| Characters swap sides (audit E2) | SIDE-SWAP | Machine |
| Speakers never named (audits B, D, E2) | NAME-NOT-ON-PAGE | Machine |
| Object drawn with a face (fresh-agent runs) | face `kind: device` | Machine |
| Props read as plain rectangles in blocking (audits A, E) | blocking prop shapes by head noun | Machine |
| Art quality, anatomy, style drift, AI slop | sample-first check (`prompt_builder.py` NN.sample-first.txt) and the neutral first-read audit | Eye |

## Story

| Failure (where seen) | Gate | Kind |
|---|---|---|
| Hook late, no payoff for 6 panels, no release, unearned cliffhanger | `story_check.py --pull`: HOOK-LATE, NO-PAYOFF, NO-RELEASE, CLIFF-UNEARNED | Machine |
| "And then" chains, missing stages, self-scored story options | `story_options.py check`: AND-THEN, STAGE-MISSING, SELF-SCORED, NOT-DISTINCT | Machine |
| Key fact only spoken, never shown (audit A: "71") | first-read audit "what changed" from the art | Eye |
| Payoff refers to something never shown (audit E: "I rang it late") | first-read audit; story-pull "closed fairly" | Eye |
| Age-10 retell misses the want | first-read audit retells (plate 25) | Eye |

## Proof and trust

| Failure (where seen) | Gate | Kind |
|---|---|---|
| Blank or partial render proofs passed (B05, B06) | PROOF-BLANK, PROOF-INCOMPLETE | Machine |
| Published with no measured lettering (B07) | LETTERING-EVIDENCE | Machine |
| Same words given to another speaker (B15) | SPEAKER-DIFF | Machine |
| Simulated auditors counted as an audit (fresh-agent runs) | SIMULATED-AUDIT | Machine |
| No first-read answers recorded | FIRST-READ-MISSING, FIRST-READ-EMPTY, FIRST-READ-FAIL | Machine |
| "not approved" accepted as an approver name (fresh-agent runs) | NOT_A_PERSON words refused | Machine |
| Shipped example claimed an audit and owner approval nobody gave (v1.3.0 reference episode) | example downgraded to story-locked; ReferenceHonesty test | Machine |
| An approver name is any text: the validator cannot tell a real owner from an invented one | none possible in code | Honest limit (GAPS) |

## Owner feedback on "The Last Bus Home" (GitHub issue #14, v1.5.1)

| Failure (where seen) | Gate | Kind |
|---|---|---|
| Thin small type "read weak" at phone width (36px) | default kit comic-caps: Kalam Bold capitals 44px (cap 33); TEXT-TOO-SMALL floor 34 | Machine + plate 26 |
| One default font, no options | 32-face library by role (references/font-library.md, plate 27); FONT-UNKNOWN, FONT-ROLE-UNKNOWN, FONT-LICENCE-MISSING, FONT-FILE-MISSING | Machine |
| Bangla line in a Latin face | FONT-SCRIPT-MISMATCH | Machine |
| Two thoughts of one speaker drawn as disconnected lobes / an outline with its seam erased open | `join_prev` union shape, one outline; JOIN-OUTLINE-OPEN, JOIN-TOO-FAR, JOIN-TAILS | Machine + plate 26 |
| Huge stabbing tail | TAIL-TOO-LONG (60px), GUTTER-TAIL-LONG (110px) | Machine |
| Balloon in the white gap above a panel (wanted, when short-tailed) | series lock `gutter_balloons`, `place: "gutter-above"`; GUTTER-NOT-LOCKED, GUTTER-NO-ROOM, GUTTER-BALLOON-OUT, GUTTER-TAIL-SHORT, GUTTER-FAR-FROM-SPEAKER | Machine + plate 28 |
| SFX timid or over a character | SFX default 72px, white fill, dark outline, -10 degree lean; SFX-COVERS-FACE, SFX-COVERS-BODY, SFX-ANGLE, SFX-FAR-FROM-SOURCE | Machine + plate 28 |
| Sample sent to the owner unviewed (open outline, huge tail) | `letter.py verify`: PROOF-NOT-VIEWED, PROOF-REVIEW-STALE, PROOF-REVIEW-FAIL; validator render_proof | Machine (the record) + Eye (the look) |
| Landscape panels squeezed into the scroll; white bands pasted after the art | references/image-prompting.md "Panel shape, space and style" | Eye (sample-first check) |
| Code-drawn stand-in art shown as a check episode | image-prompting.md: real generation for check episodes, stand-in labelled `structure_demo` | Eye + metadata |
