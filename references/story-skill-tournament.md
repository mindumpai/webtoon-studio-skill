# Story skill tournament: five options before visuals

> **v1.5.0: optional.** The five options are now built in
> (references/story-methods.md, `scripts/story_options.py`): five
> methods, no installs, no network. The five external skills below
> remain an optional way to write the options when they can be
> installed safely; nothing in the skill requires them. Where this
> page says "install first", read "if you choose to use them".

Owner rule (2026-12-31): whenever a new story or series idea is
introduced, the agent runs a five-option story tournament BEFORE any
visual production. Always five different options, five different
kinds. The owner reads all five short versions, sees the ranking, and
chooses one. Only then do character sheets, place library, panels,
or generation start.

This gate sits before the story lock (references/story-first.md):
the tournament produces candidate stories; the chosen one then goes
through story-first lock, retell gates, and the rest of the workflow.

## The five story skills (registry, verified 2026-12-31)

| # | Skill | Official repo | Licence | What it does | Method |
|---|---|---|---|---|---|
| 1 | oh-story | https://github.com/zenstory-ai/oh-story | MIT | Long serial manager: market/hit breakdown, outline, character sheets, chapter-by-chapter writing, foreshadowing and state tracking in files | Golden-three retention unit, payoff/state ledger, episode guards: every unit changes money, status, knowledge, or a relationship |
| 2 | webnovel-writer | https://github.com/lingfengQAQ/webnovel-writer | GPL-3.0 | Continuity accountant for long novels: init bible, volume plan, fact ledger per chapter, consistency review | Locked facts first, every unit commits facts to a ledger, who-knows-what tracked, review after each unit |
| 3 | shuohao-skills | https://github.com/eternityspring/shuohao-skills | Apache-2.0 | Short-drama production pipeline: adaptation outline, character breakdown, payoff beats, episode synopses, storyboard | Deterministic gates: hook in first beats, cliffhanger every episode, payoff at least every 3 episodes, timed dialogue |
| 4 | zenstory drama-skills | https://github.com/zenstory-ai/drama-skills | MIT | Studio production line: source breakdown, episode hook map, episode scripts, continuity locks, storyboard, prompts, QC | Episode contract (one payoff + one end hook), causal beats, emotion on objects/actions, distinct voices |
| 5 | screenwriting-skills | https://github.com/jtydhr88/screenwriting-skills | MIT (embedded book/script quotations excluded, see its NOTICE) | TV/screenwriting craft: premise, series engine and bible, season arcs, act breaks, scene conflict, dialogue subtext, cliffhanger types | Controlling idea, series engine, A/B/C story, value turns, dialogue as action |

Pinned versions seen 2026-12-31: oh-story v0.14.1,
webnovel-writer v6.2.1, shuohao-skills no version (commit
a87b18e36bcc), drama-skills v0.14.4, screenwriting-skills no
releases/tags (commit 81110874ee98). Re-verify before each install;
pins above are a record, not a promise upstream is unchanged.

First tournament evidence (2026-12-31, One Life seed, same prompt,
five workers, method-only): screenwriting-skills 9.0, oh-story 8.7,
zenstory drama-skills 8.4, shuohao-skills 8.1, webnovel-writer 7.8.
One run ranks those five stories, not the skills forever. Every new
idea gets a fresh tournament.

## Install first, safely

Safety check BEFORE any install command: read the licence, list
executable scripts and hooks, read install scripts and hook
definitions, disable or sandbox hooks, and note paid-API and
browser-login surfaces. Project-scope install by default; global
install only with owner approval, with a cleanup note. Pin the
recorded version/commit where the route allows it (clone routes:
check out the pinned commit; marketplace/npx routes: record the
installed version and stop if it differs silently). Never use a
logged-in browser session during install or tournament. No paid
generation, no API keys for a story tournament.

When this skill is used for a new story, install the five story
skills first, using each repo's official route:

- oh-story: `npx skills add zenstory-ai/oh-story -y` (project
  scope; add `-g` only with owner approval), then run its setup
  command in the writing project root, new session. Verify the
  installed version matches the pin before use; mismatch = stop,
  clone at the pinned commit, or method-only.
- webnovel-writer: Claude Code plugin marketplace add
  `lingfengQAQ/webnovel-writer`, install
  `webnovel-writer@webnovel-writer-marketplace`, then its init
  command. Its official pip step installs from an unpinned remote
  requirements URL: pin and review before running it.
- shuohao-skills: clone the repo and run `./scripts/install.sh`
  (symlinks skills in; upstream pulls take effect immediately, so
  pin a commit). Manual symlink/copy is also documented upstream.
- zenstory drama-skills: `npx skills add zenstory-ai/drama-skills
  -y` (project scope; `-g` only with owner approval), or clone
  at the pinned commit and symlink `skills/*` into the worker
  workspace skills dir. Verify version matches the pin before use.
- screenwriting-skills: plugin marketplace add
  `jtydhr88/screenwriting-skills`, install
  `screenwriting@screenwriting-skills`; or clone and copy
  `plugins/screenwriting/skills/*` into the host skills dir.
  Markdown-only skills, safest surface; do not redistribute its
  embedded book/script quotations.

Safety gates, never skipped:

1. Licence + code safety check read-only BEFORE install: read the
   licence, list executable scripts/hooks, note paid-API and
   browser-login surfaces (oh-story browser session reuse,
   drama-skills paid production APIs, webnovel-writer hooks and
   unpinned pip). Never run untrusted repo code blindly.
2. GPL-3.0 (webnovel-writer): running the installed skill as a
   tournament tool is allowed only if the owner accepts GPL terms
   for that use, recorded in the tournament record; an agent
   never accepts on the owner's behalf. Without that recorded
   acceptance, that worker is method-only. Either way,
   never copy its code, prompts, or text into this skill or into
   a story file. Same for any skill: method and ideas,
   attributed; no copied text, prompts, or assets without licence
   compliance. This is a working rule, not legal advice.
3. No paid generation during install or tournament. No API keys
   handed to a story skill for a story tournament.
4. Method-only only for a named reason: licence not accepted,
   unreviewed hooks/scripts, paid/login surface that cannot be
   disabled, host cannot install it, or pinned version
   unavailable. Record the reason and report it to the owner with
   the ranking. Never fake `installed`.
5. Record per skill: installed or method-only, version/commit,
   install date, licence read. Unrecorded use is a defect.

## Tournament procedure

1. **Common prompt.** Write one prompt from the owner's idea: seed,
   locks (episodes/arcs, language, audience, clarity age gate),
   must-keep facts, forbidden moves. Same prompt for all five.
   Same output format and length cap for all five: logline + season
   question, main cast (want/need/wound/secret), arcs, every
   episode one line (event + hook), episode 1 in beats, ending +
   lesson, why viewers keep watching + biggest risk.
2. **Five separate workers.** One skill each, in parallel where
   possible, each in a separate session/workspace with only its
   assigned skill installed there and the other four unavailable;
   a global install never counts as worker isolation.
   Workers are blind to each other and to any existing
   story/production files for this idea; those files are withheld,
   not merely mentioned. Each worker applies only its assigned
   skill's method and names it at the top of its file.
3. **Distinctness check, then rank.** Five different kinds, not
   five copies: if two options match on any two of spine, cast
   shape, and ending, send the weaker back for a divergent rewrite under
   its skill's method before ranking. A reviewer who wrote none
   of the five (and did not write the common prompt, where
   possible) ranks them: each criterion scored 0-10, total is the
   mean of the seven, equal weight: hook, clarity, character,
   causality, cliffhangers, local truth (the story's real place
   and life), ending payoff. Per-criterion scores are recorded in
   the tournament record so the total can be checked. Scores with
   one-line evidence each; name the biggest weakness of each.
4. **Owner chooses.** Present all five short versions in plain
   words plus the ranking. The owner reads each five and chooses
   one to go forward, or asks for a named merge (for example spine
   from one, payoff ledger from another, cast warmth from a third).
   No visual production before this choice.
5. **Record.** Fill templates/story-tournament-record.md and copy
   the choice into the story bible: tournament date, common
   prompt, five files, installed/method-only status per skill
   with version/commit, install date, licence read, and any
   method-only reason, ranking, chosen option, and why. Losing options stay filed, marked
   superseded, never silently mixed in.
6. **Then story-first.** The chosen story goes through
   references/story-first.md lock and retell gates before sheets
   or art, exactly as before. The tournament never replaces the
   story lock; it feeds it.

Skip rule: an existing locked series adding an episode inside its
locked story does not re-run the tournament. A new series, a reboot,
or a story-direction change the owner calls new, does.
