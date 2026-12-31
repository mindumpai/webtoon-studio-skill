# Webtoon Skill

Version: 1.4.1, unreleased (see `VERSION` + `CHANGELOG.md`;
tag/release only after review, fixes, test/compare, and merge.
Rebased onto main v1.2.0 (626f141, place/character merged);
story/lettering v1.3.0 merged as PR #9; v1.4.0 five-skill
story tournament merged as PR #10; v1.4.1 fixes the two
full-suite failures found on merged main.)

Build a vertical-scroll webtoon end to end from any story: intake,
five-skill story tournament for every new story idea (install the
five story skills, same prompt, five blind options, rank, owner
chooses; references/story-skill-tournament.md), story lock first (premise, want/need/flaw/price, cause chain,
ledgers, blind retell at ages 10/15/20), episode division,
characters and their reference packs, the
whole-story place/background library, director breakdown, dialogue
and communication (exact words, bubbles, tails, and who hands what to
whom), continuity, reader criteria, blind audit, scroll reader and
library, metadata, and video clip handoff.

It works for any series because the workflow is fixed and the look is
one series LOCK sheet: form preset, one rendering lock, one
lettering system (nano-default preset for all webtoons: register
shapes, bare gutter captions, stubby tails; dialogue locked before
layout, reserved bubble space, text-free art + post lettering by
default, named dialogue + caption fonts with licences checked, SFX
at most 4 words), length class and ceiling,
chosen at intake (visual locks provisional until the owner picks the story in the tournament) and then held. Changing a lock means a
new LOCK version, regenerate, and a fresh sample PASS; patching old
panels into a new look is banned. Sample segment neutral PASS
before batch; one episode neutral PASS before scaling. Free tools
only, no copied art or text.

## Install

This is a skill folder plus plain files. Two ways to use it:

**As an agent skill.** Copy this folder into your agent's skills
directory (or point your agent at it). The agent reads `SKILL.md`,
which routes it to the reference and template for each step.

**As a human workflow.** Read `SKILL.md` top to bottom, then follow the
references in order. The templates are fill-in files; the scripts do
the counting and checking.

Requirements: Python 3 for the scripts. Standard library only
(PNG lettering composite optionally uses Pillow and says so
plainly), no accounts, no paid tools. Self-contained except the five story-tournament skills for a new
story idea; other companion skills are optional enhancements.

## Quickstart

First run intake (references/intake-questions.md): answer or delegate
the questions, confirm what each reference is for, write the series
LOCK sheet (templates/series-lock.md; form preset a-h-scroll is the
genre-neutral default; visual locks provisional until the story is
chosen). For a new story idea, run the five-skill story tournament
(references/story-skill-tournament.md) and let the owner choose one
of five options. Then lock the story before form
(references/story-first.md), lock dialogue before layout, then plan
panels with reserved bubble space and check the plan before
generating:

    python3 scripts/story_check.py examples/dry-test-fresh-profile/segment-plan-good.json
    python3 scripts/image_index_check.py
    python3 scripts/reader_build.py examples/mini-example

    python3 scripts/validate.py examples/reference-episode
    # publishable end-to-end reference (non-demo): RESULT PASS
    python3 scripts/validate.py --checklist examples/reference-episode
    python3 scripts/validate.py examples/dry-test-fresh-profile/segment-plan-good.json
    python3 scripts/validate.py examples/dry-test-fresh-profile/segment-plan-stiff-bad.json
    # good plan PLAN PASSes (sample/episode gates still pending);
    # uniform-grid stiff plan FAILs with reasons

Create an episode folder from the templates:

    python3 scripts/scaffold_series.py ~/my-series --title "My Series"

Or a library that holds webtoons and their episodes, then add episodes
to it (episode 2, 3, 4, ...). Adding an episode creates its folder and
relinks the library page (webtoon -> episodes in order -> reader):

    python3 scripts/scaffold_series.py ~/my-library --library --title "My Library"
    python3 scripts/scaffold_series.py ~/my-library --add-episode 1 --webtoon "My Series"
    python3 scripts/scaffold_series.py ~/my-library --add-episode 2 --webtoon "My Series"
    python3 scripts/validate.py ~/my-library

Plan how a story divides into episodes and segments:

    python3 scripts/divide_episodes.py --panels 112 --per-episode 56
    # Episode 1: 56 panels, 14 segments [4, 4, ...]
    # Episode 2: 56 panels, 14 segments [4, 4, ...]
    # (plus the same division as one JSON line)

Or from beats (one beat is one turn of the story):

    python3 scripts/divide_episodes.py --beats 28 --panels-per-beat 2

Check a series folder before review or publishing:

    python3 scripts/validate.py examples/mini-example
    # PASS: metadata fields complete, paths resolve, statuses valid
    # PASS: structure demo: video clip plan has no JSON video_shots
    #       with place/selection; DEMO only, not a video pass
    # PASS: episode division math (12 panels in 3 segments)
    # PASS: every speaker has a locked sheet (Jonah, Mina)
    # PASS: character sheets first: 2 detailed locked sheets,
    #       main-character reference packs complete, registry v1,
    #       episode pins match
    # PASS: place library complete before production: 1 locked
    #       places with maps/views/variants, registry v1, episode
    #       pins match
    # PASS: continuity ledger complete, checklist all ticked
    # PASS: reader criteria, background plates, and blind audit
    #       present and consistent
    # PASS: reader links resolve, cover first, segments in order
    # RESULT: DEMO PASS (structure only, not publishable)
    #         (9 passed, 0 failed)

    python3 scripts/validate.py examples/library
    # PASS: library links resolve in webtoon/episode order and
    #       every episode passes (2 structure-demo episode(s):
    #       DEMO only, not publishable)
    # RESULT: DEMO PASS (structure only, not publishable)
    #         (1 passed, 0 failed)

The validator checks, in one canonical schema
(`templates/segment-plan.json` is the shape, see SKILL.md
"Canonical schema"): anti-stiff form and genre profile; episode
division math; character registry completeness (every cast member
and speaker registered with a locked sheet, `main` characters'
`reference_pack{}` complete in `characters/references/`, episode
pins match); the whole-story place library (`planned_places`,
`library_complete`, `fixed_elements`, `state`, `library{}` anchors
in `places/library/<place_id>-library.md`, episode pins match);
every panel/shot's `place_id`, `situation`, `angle`/`camera`,
`background_elements` relevance, and `place_state` (changed only
with a `story_beat`/`change_reason`); minimal sufficient
`reference_selection` per generation (in-frame subjects only, why
each, capped, never dump-all); map-route `transition` records on
place changes (no teleporting); continuity checklist;
reader-criteria/background plates/blind audit; metadata fields,
It is the machine subset of the gates and never claims art or
story quality. Story lock, 5-aspect panel spec, visual-cause
lint, LOCK/lettering/rendering locks, and sample/episode STOP
gates are checked in the same pass.

Run the tests:

    python3 -m unittest discover -s tests -v

## Example run

`examples/mini-example/` is a complete tiny series, "The Last Ferry
Bell": 12 panels, 3 segments, 2 characters, with intake, story bible,
character sheets, registry and reference packs, place sheet and
library, dialogue script, continuity ledger, reader page, and
metadata. It is a labelled synthetic structure demo (DEMO PASS, not
publishable). `examples/sqquishy-ep01-real/` is the real example:
original Sqquishy Folk Ep01 thumbnails, script excerpt, and plan.
`examples/sqquishy-folk/` shows the same structure with real Ep01
segment thumbnails. `examples/library/` is a library with one
webtoon and two episodes sharing webtoon-level `characters/` and
`places/` (episodes pin them with `../` registry paths in
metadata): library page -> episodes in order -> episode readers.
`examples/place-consistency/` is a good vs bad pair of segment
plans for place/selection/transition discipline (good passes, bad
fails with one break of each kind), and
`examples/dry-test-fresh-profile/` holds genre segment plans,
including a stiff-bad plan that must fail.
`examples/sqquishy-ep01-real/` is a historical pre-1.3.0 excerpt,
annotated superseded: its gutter bubbles and legacy shapes fail
1.3.0 checks by design and must not be copied. Genre dry plans in
`examples/dry-test-fresh-profile/` cover drama, romance, action,
fantasy, sci-fi, anime, comedy, horror, slice, and animation,
each with story fields; stiff-bad must fail.

A real run goes: scaffold, fill intake, five-skill story tournament (owner chooses one of five), finalise the LOCK sheet, lock the story (retell
gates pass), lock form/style/length,
create detailed character sheets plus a many-angle reference pack
for every main character, and build the whole-story place/background
library first: inventory every background and room the planned story
uses, gather or create top-view maps, interior/exterior angles,
close-ups, and day/night variants as reference images in shared
`places/` (registry complete before episode production), in the
shared series workspace (`characters/` and `places/`, versioned,
reused every episode), divide the story, plate the backgrounds per
locked camera angle. Libraries are selection pools, not attachment
bundles: each generation attaches only the minimal sufficient set
for that frame (characters in frame at the needed angle/expression,
the place view shown, relevant props; why each; capped; never
dump-all). Every panel names its place, situation, and visible
background elements with a relevance reason each, so the viewer can
tell where the characters are and what is happening from the
background, with nothing irrelevant in it; scene changes follow the
map with route beats and establishing shots, so nobody teleports,
write director breakdown and exact dialogue, keep the continuity
ledger beside the script, generate segments, blind-audit at phone
width, fix by editing, reaudit, build the scroll reader, write
metadata, validate, get the owner's approval, then publish. Video
clips come after the webtoon is approved, never before.

## Layout

    SKILL.md          entry point: workflow, locks, gates
    VERSION           skill version (matches SKILL + CHANGELOG)
    CHANGELOG.md      version history + release gate
    references/       one file per topic, read the step you are on
    templates/        fill-in files for every production document
    scripts/          scaffold, divide, validate, story_check,
                      lettering_render, image_index_check,
                      reader_build (stdlib Python; PNG lettering
                      optionally Pillow)
    examples/         worked episodes, a library, good/bad plans
    evals/            trigger + behaviour eval prompts
    tests/            unittest suite for the scripts and repo shape
    LICENSE           MIT licence for the original work in this repo
    LICENSES/         Apache-2.0 text for the adapted form-grammar parts
    NOTICE            which parts are Apache-2.0, and the changes made

## Credits and licence

Mixed licensing, stated plainly. The original work in this repo
(scripts, tests, templates, examples, most references) is MIT, see
`LICENSE`. The scroll form grammar and style-lock method adapted from
build-scroll-webtoon and base-webtoon-style are under the Apache
License 2.0: full text in `LICENSES/Apache-2.0.txt`, the exact adapted
parts and changes listed in `NOTICE`. Sources and adaptation notes are
in `CREDITS.md`, including the documented reject list. Short
version: comic, character, and storyboard craft adapted from
Awesome Muse Skills catalog originals (MIT); segment production
from agent-comic-kit (Apache-2.0); beat/motion method from
HyperFrames (Apache-2.0, adapted with credit); character
idea-library study credited to Koda (@aimikoda); production
method inspired by OpenMontage (AGPL) at idea level only, with no
code, text, tables, or schemas copied.
