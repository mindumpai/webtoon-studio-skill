# Generation workflow, QC and fix loop (generation owner)

## Order of work (gates, in order)
1. Intake + reference confirmation (references/intake-questions.md).
2. Story bible: world map, zones, rooms (door/window/furniture
   positions, entry sightline), routes and screen direction, place
   tonality per time of day, movement rules (how bodies move, entry/
   exit side per panel), power limits and costs, continuity ledger.
3. Cast and places first, whole cast and whole world. Characters:
   registry first, every character gets a sheet before any panel,
   and every main character a reference pack of many images
   (front/side/back/three-quarter, close face, full body,
   expressions, poses/actions, scale vs cast, outfit variants,
   signature details, do/don't drift) anchored in shared
   `characters/references/<slug>/reference-pack.md`, tracked as
   `reference_pack{}` in the registry. Places: whole-story background library
   first (references/backgrounds-world.md): inventory every
   background/room the planned story uses, gather or create top-view
   maps, interior/exterior angles, close-ups, and day/night variants
   as `library{}` anchors in shared
   `places/library/<place_id>-library.md`, sheet + situation
   notes per place, registry complete against the outline
   before episode production. New character, place, room, angle, or
   situation mid-story = library entry (map/views/sheet/registry)
   first, then panels. Weak sheet, pack, or library entry = extend
   it first, identity unchanged. Never invent a character or a
   place inside a panel.
4. Script: exact dialogue, cause->effect beats (but/therefore, never
   "and then"), hook panels 1-3, want+price early, midpoint reversal,
   cliffhanger/closing callback last 3-5 panels, power beat = showcase
   + visible cost + changed state. No mood adjectives; visual causes.
5. Segment plan: episode-plan.json with panels_detail (schema in
   templates/segment-plan.json). Run scripts/validate.py on the plan
   or episode folder. Anti-stiff failures are fixed in the plan,
   before any image exists.
6. Sample segment gate: one segment containing a dialogue panel, a
   detail insert and a white-space moment passes form, style, sheet
   identity, place/situation readability, lettering and phone-width
   checks. Fix the base, not the batch. Batch drift is never audited
   in as acceptable.
7. Generate segment by segment. Before each generation, run the
   reference selection step (below) and attach only the minimal
   sufficient set it names, in this order: layout guide (only when
   panel geometry matters), selected character references, selected
   place view, selected prop, previous finished segment (only when
   continuity across the join must match). State each input's
   numbered role and why this frame needs it. One generation per
   planned segment; fix in edit first; regenerate only the broken
   part and log it. No regeneration loops burning free limits.
8. Phone QC at 390px: text readable, bubble order/tails, faces vs
   the selected references, place reads from the background (where
   + what is happening, landmarks present, establishing shot where
   required), every background element registered and relevant,
   nothing irrelevant, panel order, white gaps as planned, no cut
   balloons, and the reference-selection record matches what was
   actually attached (minimal set, why each, cap respected).
9. Neutral reader audit: auditor did not generate the episode, reads
   blind at phone width, retells before seeing criteria, scores per
   segment (story clarity, form variety, spacing, bubble/SFX, sheet
   identity, geography and place relatability, hook/cliffhanger,
   power cost) against the explicit craft checks in
   references/design-structure-lettering-writing.md section 5. Any
   segment
   fail = episode fail. Fix, then reaudit from segment 1.
10. Reader/library, metadata, validate.py pass. Video handoff only
    after the owner approves the webtoon.
Single-owner file: this file owns generation order, the AI-mistake
prevention table, and the phone-width audit only. Lettering rules
are owned by design-structure-lettering-writing.md section 2;
geometry by form-grammar-anti-stiff.md; conflicts follow the ONE
governing order in SKILL.md.

## Order of work (STOP gates, in order)

1. Intake + reference confirmation + series LOCK sheet written
   (references/intake-questions.md, templates/series-lock.md).
2. Story bible: world map, zones, rooms, routes, screen direction,
   place tonality, movement rules, power limits, continuity ledger.
3. Cast: detailed sheets for the WHOLE cast first, registry pinned
   (references/characters-consistency.md). New character mid-story
   = sheet first, then panels.
4. Script: exact dialogue, captions, and SFX locked BEFORE layout;
   cause->effect beats, hook panels 1-3, cliffhanger/closing last
   3-5 panels, power beat = showcase + visible cost + changed state.
5. Segment plan with panels_detail, reserved `bubble_space` per
   panel; `scripts/validate.py` PASS before any image exists.
6. Sample segment gate: one segment (dialogue panel, close-up,
   caption, SFX, group staging) generated and lettered, judged by a
   neutral auditor who is not the generator (alias dressing does
   not count: gen-a vs gen-a (neutral auditor) / Gen-A. / gen_a /
   auditor-gen-a is one identity and fails), artifact recorded in
   `gates.sample_segment` with a `file` that exists, resolved
   relative to the episode folder (plan-only checks resolve
   relative to the plan file); a fabricated artifact path fails. No batch, swarm, or parallel generation
   before sample PASS. Fix the base, not the batch; batch drift is
   never audited in as acceptable.
7. Generate segment by segment. Attach, with numbered roles: one
   locked sheet per in-frame character (mandatory), then selected
   extras only (layout guide, background/place plate, previous
   finished segment). Dump-all attachment is a defect. One
   generation per planned segment; defined minor fixes in edit,
   regenerate only the broken panel in the lock, log it. No
   regeneration loops burning free limits.
8. Letter as a post layer from the locked script with the locked
   font (default text-free mode), then phone QC at 390px using the
   checklist below. Fresh-profile route (design section 2 owns the
   law): SVG/HTML overlay script route by default (overlay drawn
   from the plan's exact text + reserved bubble_space, composited
   over text-free art, overlay source kept in the episode folder),
   or Krita/Inkscape by hand under the same lock. Font source:
   Google Fonts OFL families by default (for example Patrick Hand
   + Comic Neue fallback, both SIL OFL 1.1), licences for both
   faces checked and recorded before batch.
9. Neutral reader audit of the whole episode, fixes, reaudit from
   segment 1. One episode PASS (`gates.episode_gate`) before
   scaling, swarm, inserts, or episode 2. Inserts into an audited
   episode need a fresh reaudit from the top.
10. Reader/library, metadata, validate.py pass, owner approval,
    publish gate. Video handoff only after the owner approves the
    webtoon.

## Reference selection: minimal sufficient set (per generation)

Attaching every reference to every generation is not optimal. Extra
images dilute identity, import wrong angles/outfits/backgrounds/
light, and spend the tool's limited attention on things not in the
frame. Libraries are built complete (whole cast packs, whole-story
place library) so selection can be exact; generation attaches
little, on purpose. Run this step for every panel, image, segment,
and video shot, and record it in the plan (`reference_selection`
in templates/segment-plan.json, one entry per attached reference:
`{ref, kind: character|place|prop, subject, view, why}`, plus
`expression` for characters; a column in the director breakdown /
video clip plan). Exactly one place entry (the view shown) and at
least one entry per in-frame character; a prop entry's subject
must be a visible background element or ledgered prop:

1. **List what the frame actually shows:** characters in frame with
   angle, expression, outfit, form; place view (angle + variant);
   story-critical props in frame; geometry/continuity needs.
2. **Pick the minimal set that proves exactly that:**
   - Characters: one best-matching reference per in-frame
     character (needed angle/expression/outfit). A second only if
     face or signature detail is the focal point, or relative
     scale between in-frame characters must read (lineup). Nobody
     off-screen, no outfit not worn, no form not shown.
   - Place: the one view actually shown (plate or close-up for the
     named angle and day/night variant). Situation still only when
     activity/crowd must match; top-view map only when layout
     geometry is the hard part (then it replaces, not adds to,
     other place views where possible). No other angles, rooms, or
     times of day.
   - Props: one reference per story-critical prop actually in
     frame; background props already on the plate need none.
   - Layout guide only for complex geometry; previous segment only
     when the join must match clothing/props/light/geography. These
     are extra inputs outside `reference_selection`, kept minimal
     for the same reason.
3. **Name why each attached image is needed for this frame** and
   what to ignore in it (its pose, background, outfit, expression).
   "Consistency in general" fails the step; if the why cannot name
   something visible in this frame, detach it.
4. **Check the cap:** selected references <= min(6, in-frame
   characters + 3), and never above the tool's own limit. The
   cap is a ceiling, not a target; typical is 2-4. Over cap means
   cut the weakest why, split the generation, or simplify the
   frame (fewer background characters), never dump and hope.
5. **Prompt text carries the rest:** identity blocks verbatim for
   in-frame characters and the shown place, style/form locks, exact
   dialogue. Text never justifies attaching whole packs or the
   whole place library.

Place changes carry a `transition` record in the plan
(`{from, to, route, landmarks, establishing_beat}`) and the first
panel of a scene carries `establishing_shot: true`; the plan lists
`planned_places` (every background/room for the entire story) with
`place_library_complete: true` only when the shared `places/`
registry (`library_complete: true`) covers them all.

Worked shape: close two-shot at a market stall, morning. Attach:
Mina three-quarter close face (face angle/expression), Jonah
three-quarter full body in worn outfit (stance/scale), stall
counter-two-shot morning plate (shown background/landmarks). Three
images, three whys. Not attached: back views, night plate, home
interior, cast lineup, drift sheet, prop pack.

## Copy-paste generation prompt block (fill brackets, keep the rest)
ONE vertical scroll webtoon segment [800x3200], pure white page, one
column, phone zoom. Form preset a-h-scroll: varied panel types
[types for this segment with widths/heights/offsets], thin black
square borders on bordered panels, borderless peak/fade if listed,
wide varied white gaps [gap px per panel], lone [bubble type] in
white where listed. Style lock: [style law verbatim]. Characters:
selected references only [numbered list: file, role, why needed,
what to ignore], [identity blocks verbatim for in-frame characters],
no drift, no extra characters. Place: [place_id + situation, the
one selected place view for angle + lighting/time variant],
landmarks
[landmarks that must read], background elements ONLY [registered
elements for this panel, each with its relevance reason], nothing
else in the background: no random props, signs, people, or objects.
Background must show where the characters are and what is happening.
Simple background detail near characters, empty top third for text.
Panels in order:
[per panel: place_id, situation, shot, angle, characters,
background_elements + relevance, place_state, reference_selection,
action, emotion, exact bubble text
+ type + tail target, SFX]. Only the specified texts, exact spelling,
no extra words, signs, logos or pseudo-text. No [forbidden traits].
Previous segment continuity: [clothing, props, light, geography,
place state: time, weather, damage, moved props, crowd].

Default text-free mode; the LOCK sheet text is copied verbatim,
never paraphrased:

ONE vertical scroll webtoon segment [800x3200], one column,
phone-first. Series LOCK sheet verbatim: [paste LOCK sheet]. Form
preset [name]: varied panel types [types with widths/heights/
offsets], varied gutters [gap px + intent per panel]. Text-free
art: NO dialogue, captions, SFX, signs, logos, or pseudo-text in
the image; reserved empty bubble space inside each panel exactly
where the plan states [zone per panel], clear of faces. Characters:
exact attached sheet per in-frame character, [identity blocks
verbatim], no drift, no extra characters, at most 3 named in
close/medium. Place: [place lock], background detail near
characters, negative space where bubble space is reserved. Panels
in order: [per panel: story_beat, shot, angle, action, emotion,
composition, continuity in/out]. No [forbidden drift traits].
Previous segment continuity: [clothing, props, light, geography,
state ledger].

Integrated in-art lettering replaces the text-free lines only when
the LOCK sheet declares it and the sample has proved exact text;
then the prompt lists exact bubble text + shape + tail target per
panel and QC diffs every character.

## AI mistake prevention table (check every segment)

| Failure | Prevention in plan/prompt | Check before PASS |
|---|---|---|
| Identity drift (face, hair, age, marks) | locked sheet per in-frame character attached every call; identity block verbatim; sheet is truth, fix sheet first if sheet is wrong | panel vs sheet side by side; silhouette + 390px naming test |
| Costume/colour/state slip | outfit as named objects, palette lock, state ledger per panel (held item + hand, injuries, wet/dry, light direction) | neighbour-to-neighbour delta, not single-panel beauty |
| Hands/fingers/limbs | simplify/occlude hands by design, avoid interlaced fingers and complex grips, larger hand scale when action matters | zoomed hands/limbs/props inspection; minor inpaint or regenerate panel |
| Counts/duplicates | exact cast count + who per panel, max 3 named close/medium, separate sheet references | count characters, limbs, props, bubbles; extra/missing = FAIL |
| Gibberish/baked text | text-free art default; signs are pictograms; all text in post lettering layer | vision scan for drawn text = automatic fault; remove/regenerate, never letter over |
| Style drift | one rendering lock verbatim, forbidden drift named, sustainable flat values | neighbour delta for line weight, shading, palette temperature, background detail |
| Panel incoherence | geography/screen-direction locks, relative-height statement, one freeze-frame beat per panel, continuity_link per panel | background/state ledger audit; cause before effect; no teleports |
| Pasted lettering | dialogue locked before layout, reserved bubble_space, locked font/shapes/padding/tails (design section 2); SFX capped at 4 words so narration cannot hide in sfx.text | phone-width placement/tail/reading-order audit below |
| Tagged AI image | anti-tagged fields per panel, varied panels/gutters, face floors, hook + declared ending | removing text leaves a sequence, not posters; reordering panels breaks story causality |

Repair routing: diagnose the bucket first (identity / costume-state
/ hands-props / drawn text / background / missing action frame).
Defined minor fixes in edit; anything larger regenerates the broken
panel in the lock. A lock change regenerates and re-passes the
sample; patching old panels into a new lock is banned.

## Phone-width placement/tail/reading-order audit (390px)

One scroll at about 390px, no zoom, no scroll-back on first pass:

- [ ] H1 tail target named without guessing; stubby tail stops
      short of the head, crosses no face/tail/bubble
- [ ] H2 register read from shape alone (speech / urgent thought /
      quiet thought / shout / despair / system / vote)
- [ ] H3 reading order: bare caption, in-panel bubbles (gutter bubble = FAIL, plate 22),
      SFX at source, gutter beat, next panel, top-to-bottom
- [ ] H4 no face/action covered; SFX beside its visible source
- [ ] H5 all text readable at 390px without zoom, small SFX and
      system bubbles included; contrast at least 4.5:1
- [ ] H6 caption law/place/time only, bare gutter text (capsule
      only on a dark LOCK, badged adapted)
- [ ] Faces read (speaking/emotional floors), identity vs sheets,
      hands/counts/props checked zoomed after the blind pass
- [ ] Gutter time reads as planned; hook in panels 1-3; ending beat
      lands; no two dialogue panels readable in one screen
- [ ] Exact-text diff vs locked script = zero, signs/screens included

## Video handoff (after webtoon approval only)

Audio first, one consistent voice per character (or one storyteller
with subtle shades, locked at intake), panel = shot with camera
intent, duration, dialogue, transition. Every video shot carries the
same place fields as a panel (place_id, situation, camera,
characters, background_elements with relevance reasons,
place_state, background read passing, nothing irrelevant) and runs the same reference
selection step: minimal sufficient set for that shot, why each
image, cap respected, never the whole pack or place library. Real
animated clips only;
a panned animatic is a timing proof, never the video. Code-drawn
type/overlays may use HyperFrames; stitch/loudness with FFmpeg;
generated clips for character motion. Free/watermarked/non-commercial
tools are test-only until terms are verified for the actual use.
Owner approves final cut before any upload.
intent, duration, dialogue, transition. Real animated clips only;
a panned animatic is a timing proof, never the video. Owner
approves final cut before any upload.

## Sources and method credits

Form grammar distilled from a proven scroll production build and
structure-only study of published scroll webtoons. Segment/layout-
guide/previous-segment method adapted from agent-comic-kit
(Apache-2.0, see CREDITS.md). Staged production method adapted at idea level from OpenMontage
(AGPL-3.0; no code/text/tables copied): the stage map with
inputs, outputs, and gates is references/openmontage-stage-map.md.
At generation, attach the relevant Nano visual plate (17-20,
owner's own segments, visual/structure only, never story) for
the segment's form/lettering problem, beside the locked sheets;
the sample gate records `locked_base` naming the locked
rendering base judged, never a clean-flat default. Lettering and
gutter numbers: research-reader-creator-evidence.md (URLs + access
date, sourced vs inferred labelled). No art, characters, dialogue,
or story copied from any source.

## Segment production loop (absorbed, self-contained)

**Segment math:** 3-4 panels per generated image; 1-2 for
reveal, complex action, or long lines; 5 suggested maximum; 6 or
more splits at a natural break. Count insets and borderless
moments as panels. A file boundary alone never delays a reveal.

**Reference role numbering:** every attached image is numbered
(`reference_selection[].role_number`, 1..n) with exactly one job:
identity, layout geometry, previous-segment continuity, editing
target, or reference. Order attachments sheets, then layout,
then previous segment. Style block stands verbatim on its own;
character, scene, and composition get separate blocks. The
previous approved segment attaches for continuity; continuation
starts from the last approved image.

**Panel guide:** for important geometry (shared rows, diagonals,
insets, overlaps, timed reveals) draw a blank guide first (boxes
or polygons, percent coordinates, layer order), inspect it,
attach it with the prompt, and repeat key coordinates in text.
Text-only fallback uses explicit boxes and discloses the limit.

**Prepare, generate, joined review, measure, revise:** storyboard
JSON to prepared segments; generate in order, inspect and save
each before the next; joined phone-width review page with the
planned-frame overlay (`scripts/reader_build.py` builds the
scroll reader); measure white-gap runs against the plan; revise
targeted panels only, candidate saved separately, approved
original archived before a revision is adopted.

**Checkpoint and resume:** write `production-state.json` on
entering a stage and after each finished segment or locked
sheet. Resume checks the checkpoint first. Superseded versions
are archived, never destroyed. A gated stage is complete only
with its recorded approval; an earlier "go ahead" never covers a
later gate. Each stage declares what it produces, its review
focus, its success criteria, and whether a checkpoint and human
approval are required (SKILL.md STOP gates are that manifest).

Exact-text discipline: exact wording and order in the prompt,
quotes and meaning preserved across pacing breaks, only agreed
titles, labels, and SFX in art, no planning marks or guide
numbers in output. Reading direction is recorded at intake,
stated in every prompt, first action verified on the correct
side; never flip finished art, never infer direction from
dialogue language.
