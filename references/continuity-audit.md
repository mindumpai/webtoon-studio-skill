# Continuity, reader criteria, blind audit

## Continuity ledger

Written in parallel with the script, before generation. Template:
templates/continuity-ledger.md. It holds:

- **Cast locks.** Sheet and registry win over bible and script on
  conflict; fix the loser file.
- **Geography locks.** Door side, table side, journey direction, who
  enters from the frame edge, who stays centre.
- **Prop locks with state chains.** First seen, each state change,
  final state. Count and identity of props are fixed.
- **Time and light.** Every change captioned; no light change without
  its caption.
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
finished segment is attached as a continuity reference (clothing,
props, lighting, scene geography) to the next generation. Continuation
episodes start from the last approved image.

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
chain test after the final panel.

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
chat memory. Each task packet names: owner, a different reviewer, exact
inputs, steps, tools allowed and forbidden, acceptance checklist,
evidence format, failure path. Verdicts, must-fixes, and lock changes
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
   sheets, form law, style law, props, anatomy, pseudo-text.
4. Output: an explicit verdict, the reader-understanding result stated
   plainly, and a numbered must-fix list with the exact fix per file.

Defect classes to checklist every time: speaker or thought tails absent
or mis-aimed; transition captions misread as current time; sheet-less
or duplicated support and crowd characters; identity drift (hair,
palette, age, bruise side); prop state breaks; edge-bleed breaking
inset rhythm; unreadable glyph-like marks inviting reading; anatomy
slips.

Fixes are edit-only batches: fix the broken part by crop, overlay, or
local edit. Never regenerate a whole segment or episode from scratch.
Archive originals before adopting a revision. Candidate revisions are
saved under unused names and rechecked against their neighbours.

Reaudit from segment 1: must-fix closure check plus a full re-read.
Gap-fix passes get their own reaudit note. The report states the
reader-understanding audit result. Self-checking is not approval, at
every stage.
