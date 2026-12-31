# Generation workflow, QC and fix loop

## Order of work (gates, in order)
1. Intake + reference confirmation (references/intake-questions.md).
2. Story bible: world map, zones, rooms (door/window/furniture
   positions, entry sightline), routes and screen direction, place
   tonality per time of day, movement rules (how bodies move, entry/
   exit side per panel), power limits and costs, continuity ledger.
3. Cast: registry first. Every character gets a sheet before any
   panel: front/side/back, expressions, scale vs cast, palette hex,
   motif, outfit/prop, weakened/transformed variant if story needs.
   New character mid-story = sheet first, then panels. Weak sheet =
   extend it (expressions, side/back, scale, variant, props) keeping
   identity unchanged. Never invent a character inside a panel.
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
   identity, lettering and phone-width checks. Fix the base, not the
   batch. Batch drift is never audited in as acceptable.
7. Generate segment by segment. Attach in this order: layout guide
   (blank geometry PNG when panel shapes matter), character sheets
   for EVERY character in frame, background plate, previous finished
   segment. State each input's role by number. One generation per
   planned segment; fix in edit first; regenerate only the broken
   part and log it. No regeneration loops burning free limits.
8. Phone QC at 390px: text readable, bubble order/tails, faces vs
   sheets, panel order, white gaps as planned, no cut balloons.
9. Neutral reader audit: auditor did not generate the episode, reads
   blind at phone width, retells before seeing criteria, scores per
   segment (story clarity, form variety, spacing, bubble/SFX, sheet
   identity, geography, hook/cliffhanger, power cost). Any segment
   fail = episode fail. Fix, then reaudit from segment 1.
10. Reader/library, metadata, validate.py pass. Video handoff only
    after the owner approves the webtoon.

## Copy-paste generation prompt block (fill brackets, keep the rest)
ONE vertical scroll webtoon segment [800x3200], pure white page, one
column, phone zoom. Form preset sqquishy-a-h: varied panel types
[types for this segment with widths/heights/offsets], thin black
square borders on bordered panels, borderless peak/fade if listed,
wide varied white gaps [gap px per panel], lone [bubble type] in
white where listed. Style lock: [style law verbatim]. Characters:
exact attached sheets, [identity blocks verbatim], no drift, no extra
characters. Place: [place/room/tonality lock], simple background
detail near characters, empty top third for text. Panels in order:
[per panel: shot, angle, action, emotion, exact bubble text + type +
tail target, SFX]. Only the specified texts, exact spelling, no extra
words, signs, logos or pseudo-text. No [forbidden traits]. Previous
segment continuity: [clothing, props, light, geography].

## Lettering exactness
Dialogue in the script is copied verbatim into prompts and checked
character by character in QC. Zero added, dropped or paraphrased
words. Fix text in edit overlay where possible instead of
regenerating art. Signs are pictograms; screens show shapes.

## Video handoff (after webtoon approval only)
Audio first, one consistent voice per character (or one storyteller
with subtle shades, locked at intake), panel = shot with camera
intent, duration, dialogue, transition. Real animated clips only;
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
