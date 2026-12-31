# Metadata, video handoff, free tools

## Metadata

One metadata file per episode (`metadata.json`, template in
templates/metadata.json) that the library and reader consume:

- Title, library or space slug, episode number and shape (segments by
  panels).
- Synopsis, 2-3 lines, no spoilers beyond the hook.
- Cover path and the ordered segment list (in the episode plan, with
  per-segment beat titles and panel counts).
- Cast list, with mentioned-only roles marked, pinning
  `character_registry` + `character_registry_version` +
  `character_versions`.
- Place pins: `place_registry` + `place_registry_version` +
  `place_versions` from shared `places/`. In a library both
  registry paths point one level up (`../characters/registry.json`,
  `../places/registry.json`): shared at webtoon level, never
  copied per episode.
- Script, director, and video-plan paths.
- Credits: idea-library credit, adaptation note, licence notes.
- Gap-fix and revision log.
- Audit status and date. Publish status.

Canonical asset paths only. Metadata ready does not mean published.
`scripts/validate.py` checks the required fields and their types,
rejects TODO/EXAMPLE placeholders, checks audit/publish status values
(audit pass/fail needs a date and a matching blind-audit verdict), the
division math against the episode plan, and that every metadata path
(cover, script, director, video plan) resolves to a real file. On a
library folder it also checks webtoon/episode order and library-page
links (see references/reader-library.md).

Project folder pattern per story:

    intake.md
    world/story-bible.md
    characters/registry.json, characters/sheets/,
           characters/references/<slug>/reference-pack.md
    places/registry.json, places/sheets/,
           places/library/<place_id>-library.md
           (whole-story library, shared, reused every episode;
           in a library these sit at webtoon level, episodes pin
           them with ../ registry paths in metadata)
    script/dialogue-script.md, director-breakdown.md,
           continuity-ledger.md, reader-criteria.md
    episode-plan.json, metadata.json
    webtoon/                cover, segments, blind-audit.md, reaudit notes
    reader/index.html
    video/clip-plan.md

`scripts/scaffold_series.py` creates this tree from the templates.
Episodes live inside a library folder as
`<library>/<webtoon-slug>/episode-NN/`, listed in `library.json` and
linked from the library `index.html` (references/reader-library.md).

## Video handoff

Webtoon first. Video only after the owner approves the webtoon. Never a
panned animatic passed off as video: real animated clips only, real
motion synced to dialogue or narration, no slideshow.

- Director breakdown scene by scene for video: talking, scenario,
  place_id + situation, camera from the place sheet, characters,
  background_elements each with its relevance reason, place_state,
  reference_selection, sound, shot
  list, clip plan with exact seconds per clip. Each clip's
  requirement written down. One action per clip. The background of
  every shot must read (where + what is happening) with nothing
  irrelevant in it, exactly as in panels. Dialogue written to fit the
  seconds (about 2.2 words per second).
- Audio first, as a hard sequence: lock lines, record the full voice
  track (one locked voice per character, saved processing preset, lock
  test line approved once), measure. Clip edit length is audio length
  plus or minus 0.3s. A long line means cut words and re-record, never
  stretch video or regenerate to fit late audio. Tool-generated audio
  is muted; your own audio is final. Captions come from the locked
  script, not auto-transcription.
- Lip-sync: mouth timing in the prompt, short visible lines, cutaways
  and reactions where risk is high. Minor roles narrated rather than
  voiced, to save variants.
- Reference libraries before clips, complete: every character's
  reference pack (many angles, close face, full body, expressions,
  poses/actions, scale, outfit variants, signature details, do/don't
  drift) and the whole-story place library (top-view maps, sheets,
  library{} anchors: top-view map, close-ups, angle views,
  interior/exterior, day/night variants), props and effects,
  locked voice samples,
  scenario stills. Libraries are selection pools, not attachment
  bundles: each clip generation runs the reference selection step
  (references/generation-qc.md) and attaches only the minimal
  sufficient set for that shot (in-frame characters at the needed
  angle/expression, the place view actually shown, relevant props),
  why each image is needed, cap respected, never dump-all. Fix the
  libraries first (audit and repair weak plates, drift, voices)
  before generation. Still first: approve stills, then generate.
- Gate-0 reconciliation: one governing clip plan. No conflicts between
  director breakdown, shot list, and clip plan. Totals (runtime, clips,
  shots, hero clips) stated. Verify audio sample rate and speed on
  every voice pack before timing; a master at double speed from a
  missing resample is a known failure.
- Lengths from one master (for example 60s, 120s, custom): keep hook
  and ending, trim the middle. Vertical 9:16 master for short-form. A
  native version per platform, never identical dumps.

## Free tools and no regeneration

Zero cost until earning is proven. No boost, paid API, or purchase
without the owner's explicit approval of that exact step. Free is not
commercial: watermarked or non-commercial free tiers are test and
reference only, never monetised publishing. Verify live limits and
terms in-account before planning; limits change often, so never copy a
dated tool table as current fact.

Budget math before production. Split the weekly generation pool by
role: scarce high-quality generation for hero parts only (hook,
cliffhanger, payoff, talking close-ups); daily-refresh tools for
secondary and B-roll work; a code renderer, which is effectively
unlimited, for consistent geography, inserts, maps, interface elements,
and fixes. Plan at a realistic keep rate and state how many quality
episodes the pool actually supports.

No-regeneration rule, hard: plan text first, reference selection
and still approved, smallest proof first, one generation per planned panel or
clip. A second generation only for hook or payoff, with approval.
Failure is a reported gap, re-queued, never a silent regeneration and
never blind whole-episode recreation. Fix in edit or code first (trim,
crop, cutaway, overlay, code insert, audio match); regenerate only the
broken hero part. Cap batches per agent (a working cap is 4 image calls
per batch) with generators in parallel.

Keep a generation log per episode (agent or tool, prompt, calls spent,
keep or reject, remaining pool) and a rights log per episode. Update
the registry in the same turn as any asset or decision change. A lesson
becomes a skill update in the same turn. One collector owns assembly,
audio, story order, and quality. The owner approves the final cut
before any upload.
