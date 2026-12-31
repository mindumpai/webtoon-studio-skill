# Stage map: story engine to panels to video (idea-level)

What this file is: the actual stage map between the story
engine, panel production, and the video handoff, so the
integration is a pipeline with inputs, outputs, and gates, not
a credit line. The staged-production idea (research, script,
scene plan, asset generation, edit/compose, audio, QC, publish
as separate gated stages with written handoffs) is adapted at
**idea level only** from OpenMontage (AGPL-3.0): no OpenMontage
code, text, tables, pipeline definitions, or schema are copied
here; every stage below is this skill's own, owned by the
reference named in the last column. See CREDITS.md.

Read top to bottom. A stage starts only when the previous
stage's gate artifact exists; handoffs travel as task packets
(`templates/task-packet.md`) plus the episode `status` state
machine in metadata (draft -> story-locked -> sample ->
generated -> audited -> approved -> published, one step at a
time, each step a `revision_log` entry with evidence).

| Stage | Inputs | Outputs | Gate (evidence) | Owner |
|---|---|---|---|---|
| 1 Intake + LOCK | owner idea/script/images, rights status | `intake.md`, series LOCK sheet (`world/series-lock.md`) | locks written, open choices listed, nano-default lettering preset + LOCK colours/fonts recorded | intake-questions, series-lock template |
| 2 Story lock | intake, story/drama research | `world/story-bible.md`, beat sheet, thread ledger, plan `story{}` + `episode_job` (question/change/ending/causality) | blind retell 10/15/20 + mute/text-only/combined relay pass; validator reads intake + bible, deleting them fails; status -> story-locked | story-first |
| 3 Sheets + place library | story cast/place lists | shared `characters/` sheets + reference packs, shared `places/` library, registries pinned | whole cast + whole-story places locked before panels; pins in metadata | characters-consistency, backgrounds-world |
| 4 Division + segment plan | story lock, sheets, genre profile | `episode-plan.json`, `segment-plan.json` (panels_detail, bubble_space, reference_selection) | `scripts/validate.py` PLAN PASS; dialogue locked before layout | episodes-division, form-grammar, adaptive-genre-profiles |
| 5 Sample segment | plan, LOCK sheet, minimal reference selection, relevant plates 05-08/17-20 | one lettered sample segment (dialogue, close-up, caption, SFX, group staging) | neutral auditor PASS recorded in `gates.sample_segment` + metadata `sample_gate` {segment, verdict, by != generator, date, locked_base naming the locked rendering base}; status -> sample | generation-qc, design-structure-lettering-writing |
| 6 Batch generation + lettering | sample PASS, plan, per-panel reference selection | text-free segment art, post lettering overlay, exact-text diff | one generation per planned segment, minor-fix edits only, script/plan text diff zero; status -> generated | generation-qc |
| 7 Continuity + blind audit | finished episode, reader criteria written blind | continuity ledger, `webtoon/blind-audit.md` (retell, criteria scores, H1-H6 ticked, generator/auditor ids) | audit PASS, unticked items fail, fixes then reaudit from segment 1; status -> audited | continuity-audit |
| 8 Reader + render proof | audited episode | reader page, library links, phone/tablet/desktop screenshots | links resolve cover-first in order; render proof is real images (magic bytes, min widths 390/768/1280) | reader-library |
| 9 Owner approval + publish | audit PASS, render proof, asset manifest, disclosure | metadata publish fields, published/scheduled episode | named `owner_approver` matches `owner_approved_by` + date, licence manifest allowlisted, status -> approved -> published, no jump | publish-gates |
| 10 Video handoff (only if planned) | approved webtoon, `video_planned: true` | clip plan with structured `video_shots[]` (place/selection per shot), audio-first clips | owner approves final cut before upload; prose-only clip plan is not a video pass; `video_planned: false` closes this stage honestly | metadata-video-free-tools |

Tool routing per stage, free tools by default: planning and
validation are this skill's scripts (`validate.py`,
`story_check.py`, `divide_episodes.py`, `scaffold_series.py`,
`--checklist` for a grouped fix list); lettering is the
SVG/HTML overlay route (`lettering_render.py`) or Krita/
Inkscape by hand under the same lock; reader build is
`reader_build.py`; video composition may use HyperFrames
(Apache-2.0, credited) for type/overlays and FFmpeg for
stitch/loudness, only after stage 9. No paid provider, boost,
or purchase without the owner's approval of that exact step.
Companion skills that actually ran are recorded in metadata
`companions_used[]`; absence changes nothing about the gates.
