# Adaptive genre profiles: same laws, different settings

Evidence base: references/research-reader-creator-evidence.md.
Rules are not applied rigidly. Every episode picks one primary
profile at intake (secondary optional), writes it in the segment
plan as `genre_profile`, and adapts density, dialogue, gaps, and
ending to that profile. The validator checks the plan against its
own profile, not against one universal shape.

## Rule priority (hard to flexible)

1. **Hard — platform/rights/owner.** Upload specs, rights status,
   owner approval, no copied art/text. Never adapted away.
2. **Hard — readability.** Phone-width legibility, bubble tails,
   one job per panel, minimal selected references per generation
   (never dump-all), establishing shots and place relatability,
   anti-stiff form law. A genre never excuses an unreadable or
   uniform episode.
3. **Strong default — retention.** Hook early, one meaningful
   change per episode (`episode_job.change`), genre promise shown
   in episode 1, ending beat paid honestly next episode, recap
   under 15% of panels, consistent schedule/buffer plan.
4. **Flexible — profile settings.** Panel count class, dialogue
   load, silent ratio, gap emphasis, ending type, peak placement.
   Adapt by genre/audience/story; record deviations with a reason
   in `adaptation_notes` instead of silently breaking a default.
5. **Opinion/heuristic — exact numbers.** Guide panel totals and
   gutter pixels are starting points. Phone test wins.

Conflict order stays: owner pick, world law, form law, style law,
then profile, then guide heuristics.
Single-owner file: this file owns genre density, silent ratio,
dialogue load, and ending type only. Conflicts follow the ONE
governing order in SKILL.md; a genre profile never overrides the
LOCK sheet, STOP gates, form geometry, or lettering law. Profile
settings are flexible within those laws; deviations need a
structured waiver in `adaptation_notes` ({rule, reason,
compensation, approved_by}), never silent drift. Silent means no
bubbles, no caption, and no SFX; dialogue panels are at least 50%
of an episode unless a structured caption-ratio waiver is recorded
(sparse horror below is the honest waiver case).

## Decision matrix (pick profile by what episode 1 delivers)

| If the reader mainly returns for... | Profile | Ending default |
|---|---|---|
| Will they get closer / confess / choose? | romance | interrupted emotional action |
| Who wins, what power, what cost? | action | threat, cost, or revelation |
| The joke / absurd escalation | comedy | soft close or small escalation |
| Dread, wrong detail, what is behind it? | horror | image scare or revelation |
| Secret, choice, relationship rupture | drama | revelation plus reaction |
| Comfort, routine, small change | slice | soft close, tiny change |

Mixed series: primary = promise of title/cover/episode 1; secondary
flavours scenes, never overrides ending/density defaults without an
adaptation note. Audience shifts settings, not laws: younger/faster
audience = shorter bubbles, clearer stakes earlier; binge audience =
softer cliffhangers, stronger arc change; weekly audience = stronger
exit hook, recap visual reminder not replayed panels.

## Profiles (validator-enforced ranges are in scripts/validate.py)

### romance
Medium panels, generous reaction space, close-ups, hand/object
detail (D), pause gaps around emotional beats. Short lines, subtext,
silence after lines. Silent ratio at least 25%. Ending: interrupted
confession/touch, message seen, rival arrival, emotional decision.
Forbidden pattern: almost-confession repeated with no change in
knowledge, courage, status, or cost.

### action
Tight quick gaps in exchanges, tall F impact reserved for largest
moment, cause-impact-consequence-reaction splits, brief recovery
pause after decisive blow. Minimal dialogue in combat; commands and
short reactions. Ending: new enemy/form, ally endangered, power
cost revealed, objective revealed. Alternate mid-fight cuts with
cost/revelation endings. Power beats need cost + state change.

### comedy
Predictable rhythm, then break it: even setup, changed gap/size/
silence for punchline, reaction panel completes joke, quick exit.
Setup dialogue economical, punchline isolated. Ending soft close or
small absurd escalation; hard cliffhanger only with adaptation note
(comedy-drama). Repeat-type panels allowed only with repeat_intent
(the rhythm is the setup).

### horror
Fewer panels, darkness/negative space, long pause/scene gaps,
delayed reveal, ordinary place then small wrong detail, repeated
approach, partial reveal, reaction, final wrong detail. Sparse
dialogue; silent ratio at least 40%, which cannot also meet the
50% dialogue-panel floor, so horror plans record a structured
caption-ratio waiver with compensation (readable close faces,
off-camera caption before the reveal). Ending image scare, door
opened, figure closer. Scare must reveal rule, identity, cost, or
proximity, never shock alone.

### drama
Flexible density: dialogue scenes breathe, revelations get tall
panels, reaction after information. More dialogue than action/
horror but one thought per bubble. Ending secret revealed, choice
forced, relationship rupture, evidence discovered, plus a face that
understands the cost.

### slice
Observational panels, food/room/weather detail, aspect-to-aspect
mood sequence, gentle rhythm, natural small talk trimmed to
character-revealing lines. Silent ratio at least 25%. Ending soft
close or tiny change; forced thriller ending needs adaptation note.
Continuity from season/relationship/goal, regular schedule matters
most here.

## Episode job (every profile, validator-checked when present)

Segment plan carries:
- `genre_profile`: romance|action|comedy|horror|drama|slice|fantasy|sci-fi|anime|animation|thriller|mystery (see genre-world-profiles.md for setting/style/medium axes)
- `episode_job`: {question, change, ending_type, recap_panels}
  question = what reader asks all episode; change = information,
  relationship, cost, or decision that is different at the end
  (empty change = filler, FAIL); ending_type from taxonomy
  (danger|revelation|dilemma|interrupted|twist|emotional|soft);
  recap_panels <= 15% of total.
- `adaptation_notes`: structured waivers only, {rule, reason,
  compensation, approved_by}, rule exactly one of ending, silent,
  dialogue, length, caption-ratio, group-wide. A keyword note
  waives nothing.

## How the agent applies this

1. Intake: ask genre promise, audience, update cadence, ending
   preference; read back profile pick for confirmation.
2. Plan episode job and ending type before paneling.
3. Panel with profile density/dialogue settings inside the LOCK
   sheet, form geometry, and lettering law.
4. Validate: locks, form, lettering, profile ranges, episode job,
   and stage gates.
5. Neutral audit checks promise delivery and change, not only art.
6. Next episode pays the ending question in panels 1-3, visual
   reminder only, then raises the next question.
