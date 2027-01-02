# Dialogue script: TODO episode

Exact text only, locked BEFORE layout. Lettering copies dialogue,
captions, and sound effects verbatim and never paraphrases. Art is
generated text-free by default; only scripted text is lettered, in
a post layer with the locked font. No extra words, signs, logos,
titles, or page numbers.

Speakers are written in bold followed by a colon, and every speaker
must be in characters/registry.json (sheet first, then panels).
Lettering law (shapes, sizes, placement, tails, caption budget) is
owned by references/lettering-law.md (enforced by scripts/letter.py)
and locked on the LOCK sheet (nano-default preset): oval speech,
spike-rim urgent thought, scalloped-cloud quiet thought, jagged
shout, black-fuzzy despair, system-oval, vote-oval, dashed
whisper, wavy weak, angular device; caption is a box inside its own panel (bare gutter text only if the series locks it),
no rounded-rect pills; every bubble inside the panel art adjacent to its speaker, gutter bubble = FAIL.
Exact-text lines the validator diffs against the plan:
`**Name:** line`, `Caption: text`, `SFX: text`. Keep them exact.

## Segment 01 (P01-P04)

Continuity in: TODO state the segment opens on.
Continuity out: TODO state the next segment must open on.

### P01
- Place: TODO (plate: backgrounds/TODO.md)
- Characters: TODO Name (sheet: characters/sheets/TODO.md)
- Camera: TODO angle / shot / movement
- Blocking and eyeline: TODO
- Action: TODO visual cause, not a mood adjective
- Story beat / composition / continuity link / camera purpose: TODO
- Bubble space reserved: TODO zone, width, height, clear of faces
- Caption: TODO exact text (box inside its panel, max 12 words, kind
  time/place/law/narration/off-camera/clock; clock only on time
  change; delete this line when the panel has no caption)
- **TODO Name:** TODO exact line (target max 14 words, flag over 20,
  hard max 35; at most 3 bubbles per panel)
- Bubble: register TODO, shape per register table, in-panel-top
  first, tail target TODO Name, stubby triangle stopping short,
  padding side at least 40 / vertical at least 28, reading order TODO
- SFX: TODO exact text (beside its visible source, or sound-first
  in the gutter before the source panel; delete when none)
- Gutter after: TODO px + intent (continuous/cut/beat/breath/
  contemplation/scene/reveal; gutter is story time)
- Transition: TODO

Repeat per panel. Hook in P01-P03. Cliffhanger or closing callback in
the last 3-5 panels.
