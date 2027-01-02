# v1.5.1 remaining gaps, ranked

1. **Real image generation untested.** The image-prompting rules are
   written and checked for shape (prompt_builder), but no real model
   output has been lettered in this environment. Next: one sample
   panel from a real model through `art_check.py baked` and the
   lettering engine.
2. **Neutral reads by people.** Three agent reads are recorded; the
   owner's read is the real test. Next: owner reads
   examples/demo-comedy-ep01/proofs/phone.png once at phone size.
3. **Box balloons are measured by their circumscribing oval** (about
   1.41 times the box), so device and system boxes claim more room
   than they draw. Next: rectangle-aware collision for box shapes.
4. **The honest word "placeholder" trips the placeholder check** when
   an agent labels stand-in work (fresh-agent finding). Next: allow it
   inside an explicit `stand_in_note` field.
5. **The validator re-checks a plan without the shared registries** in
   one path, so an agent copied registries into the plan against the
   scaffold note (fresh-agent finding). Next: pass the registry base
   into that second check.
6. **Joined balloons in the gutter** are refused (GUTTER-JOIN); the
   owner's reference shows them. Next: extend `_join_spot` to the gap.
7. **A forced short last line** can still appear when a centre or room
   rule narrows a balloon (reference P07 "BANK."); the wrap scores it
   but space wins. Next: let the engine try a wider balloon position
   before narrowing.

## v1.6.0 (clean drawing and looks)

- Not tried on art from a real image model. The looks and the 4x
  drawing were judged by eye on code-drawn stand-in art (plate 29, the
  demo and reference episodes). Next: letter one segment of real model
  art in two looks and have a person read it at phone width.
- Glow, gradient, the neon glow and the impact ring are our additions;
  no studied title was measured using them. Next: measure two titles
  that use coloured or glowing balloons and adjust the values.
- No hand-drawn wobble, brush texture or fuzzy radiating thought edge.
  Every line is smooth. Next: an optional `ink` look with slight width
  variation, tested for the same sharpness and closed-outline gates.
- Glow and shadow spill about 10px past the balloon; the face and panel
  checks use the balloon itself. Next: include the spill in the
  face-clearance check for dark looks.
