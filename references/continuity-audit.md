# Continuity, reader criteria, blind audit (audit owner)

Single-owner file: this file owns the continuity/state ledger,
reader criteria, and audit roles only. Lettering checks are owned
by design-structure-lettering-writing.md section 4; AI-mistake
checks by generation-qc.md; conflicts follow the ONE governing
order in SKILL.md.

## Continuity ledger

Written in parallel with the script, before generation. Template:
templates/continuity-ledger.md. It holds:

- **Cast locks.** Sheet and registry win over bible and script on
  conflict; fix the loser file.
- **Geography locks.** Door side, table side, journey direction, who
  enters from the frame edge, who stays centre. Place and situation
  per segment (`place_id`, `situation`, `angle` used), from
  the shared whole-story `places/` library; sheet, top-view map, and
  registry win on conflict, fix the loser. Route chains per scene
  change: exit used, route landmark passed, entry used, travel time
  implied, establishing panel id. A place change with no route or
  establishing panel is teleport confusion, a defect.
- **Place-state chains.** Per place: time, weather, damage, moved or
  missing props, crowd, open/closed, decoration, with first seen,
  each change and its `story_beat` / `change_reason` (on-screen
  beat or captioned time skip), and final state carried to the next
  episode. No silent redecorating, repairing, moving, or
  repopulating.
- **Background relevance.** Every visible background element traces to
  the registry row's `fixed_elements` / place sheet, or a
  ledgered story prop, with its relevance reason. Unregistered or
  irrelevant elements (random props, signs, people, objects) are
  defects, listed and removed, never canonised.
- **Prop locks with state chains.** First seen, each state change,
  final state. Count and identity of props are fixed.
- **Time and light.** State per segment in the ledger; shown in art
  and gutter first. A caption marks a change only when the reader
  cannot tell, within the caption budget; clock captions only on a
  real time change (design section 2).
- **Wardrobe by segment.**
- **Form-state rules.** Alternate or weakened forms, injuries appearing
  and fading on schedule.
- **Hard bans.** Content limits, logos, readable signs, extra speaking
  characters, impossible appearances. Bans are generation constraints,
  not post-hoc hopes.
- **State changes.** After power, fight, or vote beats, record what
  changed (injury, debt, knowledge, relationship, object ownership)
  and carry it forward. Bookend elements (outfit, place, prop, line)
  are declared so the ending can mirror the opening deliberately.
- **Risk list** for generators and auditors: the places this episode is
  most likely to break.

Segment-level continuity in and out lives in the script. The previous
finished segment is attached as a continuity reference only when the
reference selection step names a join that must match (clothing,
props, lighting, scene geography); it counts toward the cap like any
other attachment. Continuation episodes start from the last approved
image.

The ledger ends in a checklist. `scripts/validate.py` fails while any
item is unticked, so ticking is a claim someone checked, not a formality.

## Reader criteria

Written before, or without, seeing finished art, in parallel with the
script. Per segment: the critical questions a first-time reader must
answer from images and exact text alone, scrolling first to last, no
scroll-back, at phone width (about 390px). Each question carries the
correct answer with panel evidence and a plausible wrong answer that
means fail.

Coverage: who, where, when, want, cause, consequence, relationship
state, what a panel proves and does not prove, and a whole-episode
chain test after the final panel. Where/when questions must be
answerable from the background itself (place, situation, time,
activity), not only from captions: cover the text and the place must
still read.

Rules: any segment fail means episode fail. Confusion about who,
where, want, cause, or consequence is a fail. No guessing: if the
reader must guess, the panel set is wrong, not the reader. "Not sure"
counts as fail. A story that reads well is not a pass if identity,
geography, visual rules, or text size break.

## Blind audit, fixes, reaudit

Roles: showrunner (packets, collect, edit, audio, quality, report),
script writer, continuity auditor, reader-criteria writer, generators
in parallel, neutral auditor, fixers, reauditor, artifact builder,
skills librarian. The doer is never the reviewer. The owner is the only
approver. Team communication runs through written task packets, not
chat memory (template: templates/task-packet.md). Each task packet
names: owner, a different reviewer, exact inputs, steps, tools
allowed and forbidden, acceptance checklist, evidence format,
failure path, and the one status transition it serves. Episode
`status` moves draft -> story-locked -> sample -> generated ->
audited -> approved -> published, one step at a time, each step
evidenced in a validated `revision_log`; no jump to published.
The blind audit file itself is content-checked: unticked items,
empty retell/criteria sections, missing generator/auditor ids,
and unticked H1-H6 lettering checks fail validation. Verdicts, must-fixes, and lock changes
are communicated in the audit and ledger files themselves, so the next
person or agent reads the same record.

Audit method:

1. Blind first read: one scroll, about 390px wide, no scroll-back.
   Write the blind retell per segment (who, where, when, want, cause,
   consequence, next state), marking every confusion or guess during
   the pass. Do not clean it up afterwards.
2. Only then read the criteria, script, and sheets. Score the critical
   questions segment by segment.
3. Then quality checks: exact text, bubble tails, identity against
   the selected references (and the selection records themselves:
   minimal set, why each, cap, nobody off-screen attached),
   place/situation against place sheets and top-view maps
   (landmarks, layout, angle, lighting variant), background
   relevance (every element registered and reasoned, nothing
   irrelevant), form law, style law, props, anatomy, pseudo-text,
   and the explicit craft checks (scroll pacing, panel rhythm/
   gutters, hook/cliffhanger, bubble readability, establishing
   shots, place relatability, continuity) in
   references/design-structure-lettering-writing.md section 5.
3. Then quality checks: design section 4 phone checklist plus
   generation-qc AI-mistake table (identity, hands, counts,
   gibberish, style drift, duplicates, state ledger).
4. Output: an explicit verdict, the reader-understanding result stated
   plainly, and a numbered must-fix list with the exact fix per file.

Defect classes to checklist every time: speaker or thought tails absent
or mis-aimed; transition captions misread as current time; sheet-less
or duplicated support and crowd characters; identity drift (hair,
palette, age, bruise side); dump-all reference attachment or missing
why/cap record; wrong or unreadable place (landmarks missing, layout
flipped against the top-view map, angle not in the library);
teleport confusion (scene change with no route/establishing panel,
implausible travel time); irrelevant background elements; silent
place-state changes (time, weather, damage, moved props, crowd);
prop state breaks; edge-bleed breaking inset rhythm; unreadable
glyph-like marks inviting reading; anatomy slips; failed craft
checks (pacing, rhythm/gutters, hook/cliffhanger, bubbles,
establishing shots, relatability, continuity).

Fixes are defined minor fixes only (crop, lettering/SFX
replacement, colour balance, small-prop inpaint, bubble-tail fix)
or regenerate the broken panel in the lock. Patch/overlay
restyling and lock changes by patching are banned; a lock change
is a new LOCK version plus regenerate plus sample re-pass. Archive
originals before adopting a revision; recheck neighbours. Inserts
into an audited episode need a fresh reaudit from segment 1.

Reaudit from segment 1: must-fix closure check plus a full re-read.
Gap-fix passes get their own reaudit note. The report states the
reader-understanding audit result. Self-checking is not approval, at
every stage.

## Reviewer protocol (findings, severity, round cap)

Review the artifact, not the process; locks are law. Schema and
validator run first. Every finding is:

- **Accurate** — points at the panel, field, or frame.
- **Complete** — the rest of the same class was scanned.
- **Constructive** — every critical finding carries a concrete
  proposed fix, or it is downgraded to investigation.

Severities: critical, suggestion, nitpick, investigation.
Record each finding with severity, proposed fix, and status in
the blind audit. Maximum two revision rounds, then
pass-with-warnings; review never blocks indefinitely and never
loops regeneration. Slideshow-risk check at plan and finished
stages: static or repetitive framing, no subject motion, uniform
transitions, text-heavy panels are stiff-panel findings by name.
When a cut or scroll break is disputed, decide in order: emotion,
story, rhythm, eye trace, screen geography, spatial continuity.
Final delivery check: the episode matches the intake promise
(genre, ending type, length class, style lock), and locked
choices with their reasons are in the decision log.
