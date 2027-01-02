# Prompting the image model (any model)

The art is made text-free, with room left for the letters, and
lettered afterwards by `scripts/letter.py`. This page works for any
image model that takes a text prompt and reference images. Plate 24
shows the prompt's anatomy.

## Order of work (never skip a step)

1. **Sheets exist and are locked**: one character sheet per cast
   member (plate 09), one place sheet per place (plate 10), the
   style block in `series-lock.md` (plate 15).
2. **Lettering layout first**: write `lettering/NN.layout.json`
   (template `templates/lettering-layout.json`): panel rectangles,
   where each face will be, and every line of dialogue, caption and
   SFX. Run `python3 scripts/letter.py place lettering/NN.layout.json --out lettering/NN.placed.json`.
   If it says NO-ROOM, change the staging now (bigger panel, faces
   lower, split the line). Never shrink the text.
3. **Prompts from the plan**: fill `templates/prompt-plan.json`, then
   `python3 scripts/prompt_builder.py prompt-plan.json --out-dir prompts/`.
   It writes one prompt per panel, a guide image with the faces and
   the hatched balloon zones, and the reference list.
4. **Sample first**: generate the one hardest panel (most faces).
   Run `python3 scripts/art_check.py baked panel.png` (no baked text
   or balloon shapes) and look at it beside the sheets. Only then
   generate the rest (research notes 6.3, 9).
5. **Reject, never repaint**: a panel with text, a balloon, identity
   drift, extra fingers or a face in an empty zone is regenerated.
   The owner's v4-v7 repair sheets show what painting over does:
   ghost ovals, cloned shelves, drifting props (failure catalogue).
6. **Letter**: `letter.py render` onto the text-free master, then
   `art_check.py diff` proves the art outside the letters is untouched.

## Panel shape, space and style (GitHub issue #14, owner's check episode)

- **Real image generation for any check or sample episode.** Stand-in
  blocking art (`letter.py blocking`) proves layout and lettering only.
  When you use it, say so in the delivery message and in metadata
  (`structure_demo: true`); never present it as the art.
- **Native vertical panels.** Generate each panel at its own shape in
  the layout (portrait or square for most beats, a tall strip for a
  reveal). Ask the model for that aspect ratio directly. A landscape
  image squeezed or cropped into the scroll reads wrong: the faces come
  out small and the reserved zones land in the wrong place.
- **Reserve the letters' space in the art itself.** The empty zones in
  the guide image come from `letter.py place`, sized for the real text
  (Kalam Bold capitals at 44px, a 33px cap). Prompt them by position
  ("empty pale sky in the upper left third, no objects there"). Never
  paste white bands onto finished art to make room: a white band added
  after the art reads as a hole. If the series locks `gutter_balloons`,
  the gap above the panel is the room, so stage the speaker's head in
  the top third of the panel (plate 28).
- **Clean flat manhwa rendering** unless the series style lock says
  otherwise: clear line art, flat or two-tone cel shading, simple
  backgrounds that keep the focal figure readable at 390px. Painterly
  noise, heavy texture and busy detail fight the lettering.
- **Character sheet attached every generation.** The owner's check
  episode held identity only because the sheet was attached each time.
  Attach it even for a background figure who returns.
- **Look before you deliver.** After lettering, open the phone proof
  and run `letter.py verify` (references/lettering-law.md, "Verify
  before deliver"). A model cannot see its own output until it opens
  the file.

## What every panel prompt contains (prompt_builder writes it)

| Part | Why | Source |
|---|---|---|
| STYLE LOCK, verbatim | the same words every time keep the look from drifting | note 6.1 |
| CHARACTERS, identity block verbatim + sheet attached | repeating defining details and attaching the sheet holds identity; "do not redesign" | notes 6.1, 6.5, 6.6 |
| PLACE block + one view attached | the same place stays the same place | note 6.6 |
| SHOT + ONE action | one clear visual beat per panel | note 6.2 |
| LAYOUT: follow the guide image | faces land where the letters expect them | note 6.9 |
| EMPTY ZONES by position | a vague "leave room for dialogue" puts the room in the wrong place | note 6.9 |
| NO TEXT line | models add pseudo-lettering unless told not to | notes 6.2, 6.8 |
| CHECK line | same faces, five fingers, eyelines meet | note 6.1 |

References per panel: in-frame characters + 3, never more than 6
(plate 16). Give every attached image one named role.

## Model notes (what differs)

- Models with a negative prompt: also put "text, letters, watermark,
  speech bubble, caption" there (note 6.8).
- Models with a character-reference setting work best with one
  character per reference image; small details such as freckles may
  not carry over, so keep identity in big shapes (note 6.7).
- Many models prefer a written paragraph to a keyword list; the
  built prompt can be joined into sentences without changing content
  (note 6.4).
- If identity drifts after many edits, restart from the sheet and the
  full prompt instead of editing again (note 6.4).

## Honest limits

No script can judge identity or anatomy in pixels. `art_check.py
baked` catches white balloon-like blobs and `diff` catches edits
outside the letters; faces, hands and style drift are a human or
neutral-agent look, recorded in the blind audit.
