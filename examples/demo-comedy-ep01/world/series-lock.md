# Series LOCK sheet: Yes, You Are Right

Version: 1
Locked by: the builder agent (Claude) on 2027-01-02 for this draft; NOT an owner pick. Owner review pending.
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
- Type kit: comic-caps (default). Dialogue Kalam Bold, whisper Kalam, captions Noto Sans, SFX Bangers; all SIL OFL 1.1, bundled in assets/fonts with licence files, checked 2027-01-02.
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
