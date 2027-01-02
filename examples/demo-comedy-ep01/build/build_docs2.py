import json, os
EP='/home/claude/webtoon-studio-skill/examples/demo-comedy-ep01/'
T='2027-01-02'
def w(path, text):
    p=EP+path; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w').write(text.strip()+"\n")
w('script/dialogue-script.md', """
# Dialogue script: Yes, You Are Right, episode 1

Exact text only, locked BEFORE layout by the builder agent (Claude) on 2027-01-02; the owner has not reviewed it. Lettering copies dialogue, captions and sound effects verbatim (scripts/letter.py, type kit comic-caps: the engine draws capitals, the stored text below is what every diff compares).
Speakers: Dilnoza (lead), Bartek (flatmate), Yessa (the bargain smart speaker; a device). Place: flat-4b-kitchen, evening. Dilnoza stands left, Bartek right.

## Segment 01 (P01-P04)

Continuity in: day 19 of the dish war, plates piled on the counter.
Continuity out: the speaker is on the counter and both have promised its word is final.

- P01 C wide two-shot, plate tower between them: Caption: Flat 4B. Day 19 of the dish war.
- P01: **Dilnoza:** Your turn, Bartek. Obviously.
- P01: **Bartek:** I did them Tuesday, Dilnoza!
- P02 D detail, Dilnoza's hand slams the speaker onto the counter: SFX: THUNK
- P03 B medium, Dilnoza presents the speaker, its amber light on: **Dilnoza:** Our new judge. Still updating.
- P03 (device, tail to the speaker): **Yessa:** Hello. You are right.
- P04 C two-shot, hands meet on the counter: **Dilnoza:** Deal? Whatever it says, goes.
- P04: **Bartek:** Deal. Whatever it says, goes.

## Segment 02 (P05-P08)

Continuity in: the deal stands; the speaker sits lower right on the counter.
Continuity out: both know the judge agrees with everyone.

- P05 C close, Dilnoza grinning: **Dilnoza:** Yessa, is it Bartek's turn?
- P05 (device): **Yessa:** Yes. You are right.
- P06 E tilted close, Bartek scowling: **Bartek:** Yessa, is it Dilnoza's turn?
- P06 (device, same answer on purpose, repeat of P05): **Yessa:** Yes. You are right.
- P07 D detail: silent; the speaker sits there, light glowing. No text.
- P08 C two-shot, both shocked: **Dilnoza:** It agrees with everybody!
- P08: **Bartek:** So... we both wash?

## Segment 03 (P09-P11)

Continuity in: the plates have moved to the sink.
Continuity out: the judge has updated and now disagrees; the deal still binds them (episode 2 opens here).

- P09 B two-shot over the sink: silent; Dilnoza sulks, Bartek smiles. No text.
- P10 D detail on the speaker; Dilnoza's whisper comes from off-panel left (she is shown in P11): **Dilnoza:** Yessa... am I ever wrong?
- P10 (the speaker's light blinks): SFX: BLIP
- P11 F tall peak, both frozen behind the counter, the speaker big in front: **Yessa:** Update complete. You are wrong.
""")
w('script/director-breakdown.md', """
# Director breakdown: Yes, You Are Right, episode 1

Written by the builder agent (Claude), 2027-01-02. Stand-in art: every panel is drawn by `scripts/letter.py blocking`.

Global: one room, one camera side. Dilnoza always frame left, Bartek always frame right and a head shorter; the speaker Yessa sits on the counter, lower right in its close-ups. Eyelines go across the counter. No one enters or leaves, so no route beats are needed.

Segment 01 cause: neither will wash, therefore Dilnoza slams down a judge, therefore both swear its word is final. Shots: wide two-shot with caption, detail insert with SFX (sound with its object), medium with the device's first line, two-shot of the handshake.
Segment 02 cause: the deal is tested, but the judge agrees with both. Shots: close on Dilnoza plus device, tilted close on Bartek plus device (the tilt marks the reversal), a silent detail of the speaker (the comic pause), wide shocked two-shot.
Segment 03 cause: a useless judge forces a draw, but the update finishes. Shots: silent washing two-shot, detail on the speaker with an off-panel whisper and BLIP, tall peak with the speaker big in the lower 40 percent.

Background relevance: kitchen counter (where the judge sits), sink (where the war ends), back wall (keeps one room), stack of dirty plates (the subject of the fight). Nothing else is drawn.

Causality audit (builder self-check, not neutral): but/therefore chain holds; the update is planted at P03 (line plus amber light) before it pays at P10-P11; the deal is shown at P04 before it bites at P11.
""")
w('script/continuity-ledger.md', """
# Continuity ledger: Yes, You Are Right, episode 1

Checked by the builder agent (Claude) on 2027-01-02 against the layouts, the blocking art and the proofs. This is a builder continuity check, not the neutral first-read audit (that is still pending).

## Cast locks

Dilnoza v1, Bartek v1, Yessa v1 (device), all registry version 1. Sheets win on conflict. No other character appears or speaks.

## Geography locks

One place, flat-4b-kitchen: counter across the frame, sink centre, door off-frame left. Dilnoza frame left, Bartek frame right, in every panel that shows both. Single-character close-ups (P06) may put the character left of the speaker; no side swap between the two people.

## Place-state chains

flat-4b-kitchen, evening throughout. Plates: stacked on the counter P01; moved into the sink by P09 (story beat: they wash together). Speaker: arrives P02, stays on the counter to P11. No other change.

## Background relevance

Every visible element traces to the place registry (kitchen counter, sink, back wall) or the ledgered props (stack of dirty plates, Yessa). No unregistered element was drawn.

## Prop locks

Stack of dirty plates: six plates P01, a short stack of washed plates beside the sink P09. Yessa: one purple speaker, same colour and size class in every panel; amber light on in P03, glowing P07, blinking P10.

## Time and light

Evening, warm ceiling light, no change. One caption (P01) names the day of the war; no clock captions.

## Wardrobe

Dilnoza mustard jumper, Bartek green hoodie, every panel. Sleeves not shown pushed up in the stand-in art.

## Hard bans

No readable signs, labels or brand text; the speaker has no face. No extra characters.

## State changes

Dish war ends in a shared wash (draw). The speaker has updated and now disagrees with Dilnoza; the deal "whatever it says, goes" still binds both. Episode 2 opens on that state. Bookend: P01 two-shot of the fight, P11 two-shot frozen by the judge.

## Risk list

Bartek's height (always a head shorter), the speaker's colour and size, the amber light being readable at 390px, the plates moving to the sink.

## Checklist

- [x] Cast identity matches sheets and registry, no sheet-less speaker
- [x] Geography and screen-direction locks honoured
- [x] place_id/situation per segment matches place sheets;
      background read (where + what) passes at phone width,
      text covered
- [x] Every background element registered + relevance reasoned;
      nothing irrelevant (random props/signs/people/objects)
- [x] Place-state chains unbroken; changes have story beats/skips
- [x] Prop state chains unbroken, counts fixed
- [x] Time/light state ledgered; captions within budget, clock only on time change, unambiguous
- [x] Wardrobe and form states match segment by segment
- [x] Hard bans respected, no logos or pseudo-text
- [x] State changes ledgered and carried into the next episode
- [x] Reference selections minimal, why each, cap held, no dump-all
- [x] Route chains + establishing panels cover every scene change;
      interiors match top-view maps, no teleport confusion
- [x] Craft checks pass (scroll pacing, rhythm/gutters,
      hook/cliffhanger, bubbles, establishing, relatability,
      continuity; design-structure-lettering-writing.md section 5)
- [x] Previous segment attached only where selection named a join
      that must match
""")
w('script/reader-criteria.md', """
# Reader criteria: Yes, You Are Right, episode 1

Written by the builder before any neutral reading. A first-time reader scrolls the 390px proof once and answers from images and exact text alone. "Not sure" counts as fail.

## Segment 01 (P01-P04)

| Question | Correct answer (panel evidence) | Plausible wrong answer = FAIL |
|---|---|---|
| Who is here? | two flatmates, Dilnoza (left) and Bartek (right) (P01) | a couple, or strangers |
| Where and when? | their shared kitchen, day 19 of a fight (P01) | a restaurant |
| What do they want? | each wants the other to wash the dishes (P01) | to cook |
| What is the purple box? | a cheap smart speaker brought in as judge (P02-P03) | a radio playing music |
| What changed? | both promise the judge's word is final (P04) | nothing |

## Segment 02 (P05-P08)

| Question | Correct answer (panel evidence) | Plausible wrong answer = FAIL |
|---|---|---|
| What does the judge say to Dilnoza? | yes, it is Bartek's turn (P05) | no |
| What does it say to Bartek? | yes, it is Dilnoza's turn (P06) | it takes Dilnoza's side |
| What do they realise? | it agrees with everyone, so both must wash (P08) | it is broken and silent |

## Segment 03 (P09-P11)

| Question | Correct answer (panel evidence) | Plausible wrong answer = FAIL |
|---|---|---|
| What happens to the dishes? | they wash them together (P09) | Bartek washes alone |
| Who whispers to the speaker? | Dilnoza (P10 voice, shown in P11) | Bartek |
| What does the speaker say now, and why does it matter? | she is wrong; they promised its word is final (P11, P04) | it agrees again |

## Whole-episode chain test

Dish war, judge brought in, deal sworn, judge agrees with both, shared washing, the judge finishes updating and says Dilnoza is wrong; episode 2 opens with a judge whose word is final and who now disagrees.
""")
w('webtoon/blind-audit.md', """
# Blind audit: Yes, You Are Right, episode 1

Status: not audited. PENDING.

This episode was built by one agent (Claude) on code-drawn stand-in art (`scripts/letter.py blocking`), with no image model. No person and no separate agent session has read it, so no audit verdict is recorded here. The builder's own look at the proofs is in `proofs/proof-review.json`; it is a builder check, not this audit.

## To finish the audit

A reviewer who did not build the episode reads `proofs/phone.png` once, fills the first-read table from `templates/first-read-audit.md` under a `## First-read table` heading here, then the sample and episode gates in `metadata.json` can move (`references/audit-first-read.md`). The story-option scoring, the three retells and the mute, text-only and combined-relay tests are pending too (see README.md).
""")
w('intake.md', f"""
# Intake: Yes, You Are Right

Date: {T}
Owner: not available for this build. Every owner pick and approval below is PENDING; where the skill asks the owner to choose, the builder agent (Claude) chose and says so.

## Input as given

"Make episode 1 of a short, original COMEDY webtoon in English. Keep it small: one episode of about 8-12 panels in 2-3 segments, with a clear hook, a payoff and an ending that makes me want episode 2."

## Supplied images and their roles

| File | Role |
|---|---|
| none | no images were supplied |

## Locks (decide once, then hold)

- Audience: young adult, teen rating.
- Reading direction: left-to-right.
- Form preset: a-h-scroll, 800 wide, segments up to 4000 tall.
- Style/rendering lock: flat. This build has no image model, so the art is code-drawn stand-in blocking from `scripts/letter.py blocking`.
- Lettering lock: nano-default preset, text-free-post, type kit comic-caps (the default; the brief gave no reason to change it).
- Length: short class, 11 panels in 3 segments.
- Ending: twist (comedy profile allows emotional, soft or twist; the builder picked twist for the pull into episode 2).
- Language: English, written natively.
- Budget: free tools only; nothing paid.
- Rights: original story, original code-drawn art, bundled OFL fonts.

## Open choices for the owner

- Story option: the builder picked O2 (top of a provisional self-score); the owner has not chosen (story/options.json).
- Character and place locks: made by the builder for this draft; owner review pending.
- Approver: none named; publishing is blocked until an owner approves.
""")
w('world/story-bible.md', """
# Story bible: Yes, You Are Right

World in one line: two flatmates in a small city flat settle their fights with a bargain smart speaker whose software keeps changing.

Length: short class; episode 1 is 11 panels in 3 segments.
Engine: contrast (kishotenketsu shape) with a conflict turn at the end.

Premise: Dilnoza wants Bartek to admit it is his turn to wash the dishes, but she makes a bargain speaker the judge and swears its word is final, so she must learn that being right is not the same as winning, or lose to a machine she picked herself.
Theme: if you only want a judge who agrees with you, you get a judge who agrees with everyone.
Feeling: a laugh at the flip, then wanting to see what the new judge orders next.

Lead: Dilnoza. Want: win the dish war. Need: accept she can be wrong. Flaw: must win every argument, so she rigs the judging. Price: the judge's word is final even when it turns on her.
Supporting: Bartek wants not to wash and not to lose; he wins by waiting. Yessa is a device with no wants; its update is the world's one rule.

Geography: Flat 4B kitchen only in episode 1 (counter, sink, back wall; door off-frame left).
World rules: the speaker answers any question said out loud; a promise made at the counter is kept.
Forbidden: readable brand text, a face on the speaker, magic.
Episode 2 opens on: a judge whose word is final and who now disagrees with Dilnoza.
""")
w('world/series-lock.md', f"""
# Series LOCK sheet: Yes, You Are Right

Version: 1
Locked by: the builder agent (Claude) on {T} for this draft; NOT an owner pick. Owner review pending.
Status: locked (builder draft lock)

## Form lock

- Form preset: a-h-scroll (references/form-grammar-anti-stiff.md)
- Canvas: 800px wide, one column, phone-first, segment height up to 4000 (locked here so the white gaps between segments equal the planned pause gaps). Reading direction: left-to-right.
- Episode length class: short (8-20 panels); episode 1 has 11.

## Style / rendering lock

- Style lock: flat. Rendering law: flat colour fills, 3px dark outlines, no shading; palette mustard #dea834, green #2e8068, purple #9660b0, wall #cee0ee, wood #b09270.
- This build: code-drawn stand-in blocking art from `scripts/letter.py blocking`, labelled as stand-in; it proves layout and lettering, never art quality.
- Forbidden drift: no gradients, no glossy or painterly slide, no readable text in the art.
- Lock change = regenerate-not-patch.

## Lettering law (nano-default preset)

- Preset: nano-default. System id: lettering-v1. Mode: text-free-post.
- Type kit: comic-caps (default). Dialogue Kalam Bold, whisper Kalam, captions Noto Sans, SFX Bangers; all SIL OFL 1.1, bundled in assets/fonts with licence files, checked {T}.
- Engine: scripts/letter.py places and measures every balloon, tail, caption and SFX; layouts in lettering/NN.layout.json.
- Sizes at 800: dialogue 44 (engine default), caption 38, SFX 72; nothing under 34.
- Balloons fully inside their own panel, next to the speaker, never over a face; at most 3 per panel.
- register_locks: ["shout"]. Registers used: speech oval, shout burst, whisper dashed, device angular (tail to the speaker box).
- Caption mode: box-inside, alignment center, one caption in the episode (P01).
- Colours: page #ffffff, bubble fill #ffffff, border #14181f, text #14181f, caption ink #14181f, SFX ink #14181f. Contrast at least 4.5:1.

## Language and approval

- Language: English, written natively.
- Approver: not named; owner unavailable. Nothing publishes until an owner approves.
- Rights status: original.
""")
w('world/world-rules.md', """
# World rules: Yes, You Are Right

- The speaker Yessa answers any question said out loud, in a flat polite voice.
- Before its update it agrees with whoever is speaking; after the update (end of episode 1) it disagrees with Dilnoza.
- A promise made at the counter is kept: "whatever it says, goes".
- No magic; the speaker is a cheap gadget.
Cost: breaking the deal means losing the dish war for good.
""")
