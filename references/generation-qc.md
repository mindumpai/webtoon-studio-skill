# Generation workflow, QC and fix loop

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

## Lettering exactness
Dialogue in the script is copied verbatim into prompts and checked
character by character in QC. Zero added, dropped or paraphrased
words. Fix text in edit overlay where possible instead of
regenerating art. Signs are pictograms; screens show shapes.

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

## Sources and method credits
Form grammar distilled from the Sqquishy Folk build (owner-approved
2026-12-30) and structure-only study of published scroll webtoons.
Segment/layout-guide/previous-segment method adapted from
agent-comic-kit (Apache-2.0, see CREDITS.md). Story/cinematic method
adapted from OpenMontage creative skills (but/therefore beats, visual
cause over mood words, named transitions, rhythm variation). No art,
characters, dialogue or story copied from any source.
