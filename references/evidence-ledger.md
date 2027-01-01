# Webtoon Studio Skill v1.3.0 — Evidence Ledger (best vs not-best)

Date: 2026-12-31. Access date for web sources: 2026-12-31 unless a publication date is given.
Purpose: grade candidate rules, not dump them. Implementation copies this into skill references;
the skill should encode only the **Decision** line of each rule, with this file as its audit trail.

Inputs read: `v120-research.md`, `v120-nano.md`, `v120-audit.md` (same folder).
`v130-story-research.md` was absent when this ledger started, then landed during writing and was
read before delivery (2026-12-31). Cross-check: no contradiction requiring re-grade. It corroborates
Rules 1 (value turn), 3 (want/need/flaw/price), 5 (kishotenketsu), 8 (rotated hooks, honour next
episode), 11–12 (subtext hides nuance, never tracking facts), 16 (seed reminders, not recap dumps),
and the Reddit/Facebook inaccessibility note. Its extra gates (premise sentence, but/therefore
connector audit, setup ledger, retell/mute/text-only tests, age-clarity tiers, length-flex) are
compatible additions for implementation, not replacements for any decision below.

Access honesty:
- **Reddit:** searches for r/WebtoonCanvas / r/webtoons creator advice returned no usable results
  through this search route. No Reddit claim below is graded above *single opinion*, and none is
  load-bearing. Do not cite "Reddit says" in the skill.
- **Facebook public:** one public group post surfaced via search summary (show-and-tell debate,
  2026-02-01). Graded *single opinion / community thread*, used only where stronger sources agree.
- **Official:** WEBTOON handbook numbers reach us through secondary summaries (Bublate, BlankComic,
  FrameToon, Clip Studio tutorial) because the handbook PDF sits behind WEBTOON Academy download.
  Graded *official (via summary)* — verify on the live upload screen before hard-coding platform limits.
- Several 2026-dated guides (Mangaka.app, BubbleLoom, Multic) state precise retention percentages
  with no method. Those numbers are graded *single opinion / unverified* and rejected as evidence;
  only their qualitative craft points are used where corroborated.

Evidence grades: **Official** (platform/handbook) · **Proven creator** (named creator/studio with
shipped work, or peer-reviewed study of shipped work) · **Repeated community** (same rule in 3+
independent guides) · **Single opinion** (one blog/thread, or unverified statistic).
Verdict: **Best** = evidence supports it as default · **Not-best** = evidence shows it harms as a
default (may still be a deliberate exception) · **Mixed** = best only inside stated conditions.
Decision: **Adopt** (encode as-is) · **Adapt** (encode modified, modification stated) · **Reject**
(do not encode; reason stated). Paraphrase throughout; no copied text.

Counts: **54 rules — Adopt 25, Adapt 18, Reject 11.** (Counted by first Decision verb per rule; Rules 9/12 reject the absolute form and encode a qualified replacement.)

> **Superseded in v1.5.0**: the text floor is 34px at 800 (Bangla 36),
> enforced by `scripts/letter.py` and `validate.py`; the 26-32 band
> below is history. **Implementation resolution (v1.3.0, 2026-12-31).** Font bands: the
> ledger bands win as the **standard** scale — dialogue 26-32px,
> whisper 20-24, shout 36-48, caption 22-26 at 800 width (Rules
> 29-30). The pre-ledger branch standard (24-28 / 17-20 / 34-46 /
> 20-24) is superseded; 24px is no longer the dialogue floor, 26px
> is. The declared **large-form** house scale stays as the owner-pick
> exception (dialogue 34-38, whisper 24-30, shout 46-60, caption
> 28-34) with hierarchy preserved, per Rule 30. Mixing scales in one
> series fails the validator. Word budget: Rule 31 bands win
> (target <=14, flag >20, reject >35 words/bubble); the older
> 12-word bubble cap, 80-character cap, and 18-words-per-panel cap
> are superseded and removed from the validator, because they made
> the Rule 31 flag/waiver path unreachable. Reading-order checks
> from the same era are kept.

---

## A. Story / drama craft

### 1. Every scene must turn a value
- Source: McKee, *Story* (1997), summaries https://s15books.com/books/story and https://rd.me/books/story-mckee (accessed 2026-12-31).
- Strength: Proven creator (canonical craft text, repeatedly taught). Verdict: **Best**.
- Applies when: any dramatised scene/sequence; test is start-state vs end-state of something the character cares about (trust, safety, status, hope).
- Harms when: applied to pure transition/establishing panels — forcing a "turn" into a geography beat invents fake drama.
- Decision: **Adopt.** Skill gate: each sequence names value + start charge + end charge; identical = cut or merge. Exempt declared transition beats.

### 2. Scene = goal/conflict/disaster; sequel = reaction/dilemma/decision
- Source: Swain, *Techniques of the Selling Writer* (1965), via https://deckle.studio/wiki/workflow/organization/scene-and-sequel/ and https://pathofprose.com/guides/scenes/ (accessed 2026-12-31).
- Strength: Proven creator. Verdict: **Best** as default engine, **Mixed** as universal law.
- Applies when: plot-driven episodes; gives cause→effect chain so episodes feel caused, not consecutive.
- Harms when: slice-of-life / kishotenketsu episodes where the point is resonance, not setback; mandatory disaster every scene becomes misery treadmill.
- Decision: **Adapt.** Default chain for conflict genres; sequel (reaction) beat is mandatory after any disaster/reveal even in quiet genres — skipping reaction is the common AI-script failure. Disaster may be "yes, but" cost, not only failure.

### 3. Want vs need vs wound/lie
- Source: Truby, *Anatomy of Story* (2007); Weiland, *Creating Character Arcs* (2016), via https://strokes.ink/guides/character-development (accessed 2026-12-31).
- Strength: Proven creator (two independent frameworks converge). Verdict: **Best** for season arc, **Not-best** per episode.
- Applies when: designing protagonist + season; climax choice pits want against need.
- Harms when: every episode must visibly advance the wound — produces repetitive therapy beats and stalls plot; also harms flat-arc leads (already hold the truth, change others).
- Decision: **Adapt.** Lock want/need/lie/wound in bible; per episode only require want pursued + one pressure on the lie. Declare arc type (positive/flat/negative) so flat arcs are not "fixed" into change arcs.

### 4. Three-act structure as the only structure
- Source: Field (1979) tradition vs kishotenketsu comparisons https://overnightauthors.com/articles/kishotenketsu-vs-three-act-structure/ and https://www.typetak.com/en/blog/kishotenketsu (accessed 2026-12-31).
- Strength: Repeated community. Verdict: **Not-best** as sole template.
- Applies when: commercial genre seasons (thriller/romance/quest) needing escalating opposition.
- Harms when: forced onto slice-of-life, comedy, healing, or 4-panel-scale episodes — invents antagonists, kills the contrast/turn that was the point.
- Decision: **Reject** as sole template. See Rule 5 for the replacement.

### 5. Kishotenketsu (ki/sho/ten/ketsu) as an equal-status template
- Source: same comparisons as Rule 4; East Asian four-part form, conflict-optional, turn + reconciliation.
- Strength: Repeated community + long tradition in manga/yonkoma. Verdict: **Best** inside its conditions.
- Applies when: slice-of-life, comedy, quiet drama, single-episode stories, B-plots inside a three-act season; also usable nested (season/arc/episode each four-part).
- Harms when: used for a season that promised escalation/payoff — ten-turn without opposition can read as "nothing happened" to conflict-genre readers; western serial pacing expectations differ.
- Decision: **Adopt** as declared choice at intake: structure = three-act | kishotenketsu | hybrid (three-act season, kishotenketsu episodes). Skill must not silently convert one to the other.

### 6. Hook in first panels, but with an anchor (who / where / immediate want)
- Source: in-medias-res guides https://authr.app/en/blog/glossary-in-medias-res/ , https://www.revise.net/blog/in-medias-res-definition-examples , https://just-write.ai/blog/how-to-write-a-cold-open (accessed 2026-12-31); Nano hook-first practice (v120-nano §3, unproven with readers).
- Strength: Repeated community. Verdict: **Best**.
- Applies when: episode 1 and every episode opening; urgency from a person wanting something with something in the way.
- Harms when: hook = unexplained explosion/chase with no one to follow (noise), or five new names in panel 1 (roll call), or hook promises a genre the series is not (broken contract).
- Decision: **Adopt.** Gate: by panel 3 reader can answer who we follow, roughly where, what they want now; one live question open. Backstory debt must start being repaid inside the same episode.

### 7. Cut the lore prologue; start where something is already breaking
- Source: episodic-webcomic retention guides https://www.multic.com/guides/reader-engagement-techniques/ (accessed 2026-12-31); Nano/Night Ledger failure pattern in v120-audit (caption-heavy exposition).
- Strength: Repeated community. Verdict: **Best** for episode 1, **Mixed** later.
- Applies when: world-history, kingdom/god/system explanation before character stakes.
- Harms when: the "prologue" is actually the emotional contract (e.g. a quiet normal-life baseline the fall needs) — cutting it removes the contrast. Kishotenketsu ki/sho is not a lore prologue.
- Decision: **Adapt.** Ban history-before-stakes; allow short normal-life baseline if it establishes want/lie and is dramatised, not narrated. Lore enters only when a character needs it (Rule 10).

### 8. End every episode on a cliffhanger
- Source: IJIBC 2024 comparative study, Solo Leveling vs Tower of God https://koreascience.kr/article/JAKO202435143254292.page (2024); cliffhanger guides https://www.mangaka.app/blogs/how-to-design-cliffhangers-episodic-webcomics (unverified percentages, qualitative only).
- Strength: Proven creator / peer-reviewed for the two named series; repeated community beyond that. Verdict: **Mixed**.
- Applies when: paid/wait-unlock or weekly serial where next-episode return is the metric; Solo Leveling pattern = resolve, then immediately introduce new threat/question.
- Harms when: every ending withholds the same way — fatigue by ~episode 8 if only physical peril; reflective/emotional endings (Tower of God pattern) build attachment that cliffhangers spend; cliffhanger before a hiatus frustrates; binge readers experience constant interruption.
- Decision: **Adapt.** Declared ending type per episode, rotated: threat / reversal / dilemma-choice / unmasking / interrupted action / reflective-emotional. Default for monetised serial = open question; at least one reflective ending per arc. Never end mid-scene arbitrarily (that is not a cliffhanger, it is a cut).

### 9. Withhold information to create mystery (mystery-box)
- Source: fair-play mystery tradition (Van Dine 1928, Knox) via https://sagascope.com/en/glossary/fair-play and https://blog.arwy.life/posts/how-to-plant-clues-in-a-mystery (accessed 2026-12-31).
- Strength: Proven creator (century-old genre contract). Verdict: **Not-best** as withholding; **Best** as fair-play planting.
- Applies when: any twist/reveal the reader is invited to guess at.
- Harms when: solution needs facts never shown, culprit/ability introduced at reveal, POV character knows and hides from reader — reader feels cheated, reread collapses.
- Decision: **Reject** withholding-as-technique. **Adopt replacement inside this rule's decision:** every load-bearing reveal needs clues on-page before it (working habit: three mentions, differently framed — background, misread, click), red herrings must have honest explanations after. Skill keeps a clue ledger: planted panel → payoff panel.

### 10. Exposition as ammunition; never "as you know, Bob"
- Source: McKee via https://writers-atlas.com/entry/exposition-as-ammunition/ and https://skrib.com/blog/exposition-through-dialogue-delivering-information-without-info-dumping (accessed 2026-12-31).
- Strength: Proven creator. Verdict: **Best**.
- Applies when: backstory, world rules, relationships both speakers already know.
- Harms when: minor facts get a manufactured fight (inflation), or all exposition is forced into arguments so every scene sounds like a quarrel.
- Decision: **Adopt.** Test per fact: who in-scene does not know it, or who can weaponise/conceal/extract it? If neither, cut it or show it visually. Question before answer: make reader want the fact first.

### 11. Dialogue is verbal action with subtext; on-the-nose is failure
- Source: McKee, *Dialogue*, via https://cipherwrite.com/guides/the-architecture-of-dialogue (accessed 2026-12-31).
- Strength: Proven creator. Verdict: **Best**, with clarity limit.
- Applies when: any two-hander; each line labelled with a tactic verb (baiting, deflecting, pleading…); tactics change when one fails.
- Harms when: subtext so deep a first-time phone reader cannot follow who wants what — webtoon has no rewind-friendly density; plot-critical facts must be sayable plainly once.
- Decision: **Adapt.** Tactic label per line in script; subtext for emotion/relationship, plain speech allowed for one plot fact per scene. Blind-audit question: can reader state each speaker's want from page alone?

### 12. Show, don't tell (absolute)
- Source: https://www.multic.com/guides/showing-vs-telling-mistakes/ ; Facebook public thread summary 2026-02-01 https://www.facebook.com/groups/2897555983861383/permalink/4452956331654666/ (single opinion, corroborating only).
- Strength: Repeated community for the qualified version. Verdict: **Not-best** as absolute; **Best** as "don't tell what the panel already shows."
- Applies when: emotion/action visible in art — caption/dialogue repeating it is redundant and slows scroll.
- Harms when: interior states, smell/memory, abstract rules, long time passage, unreliable narration — showing these costs many panels or is impossible; absolute rule produces storyboard-like comics with no interiority.
- Decision: **Reject** absolute form. Encode qualified form: text must add what art cannot carry (time/place, interior turn, offscreen voice, contradiction with image). See also Rule 33 caption budget.

### 13. Character voice must be identifiable with names covered
- Source: https://www.comicworld.me/blog/how-to-write-comic-dialogue and https://www.narrink.com/blog/how-to-write-dialogue-for-comics (accessed 2026-12-31).
- Strength: Repeated community. Verdict: **Best**.
- Applies when: cast ≥3 recurring speakers; voice = word length, habits, what they avoid, era/place markers — small specific choices.
- Harms when: voice = catchphrase/gimmick repeated every line, or dialect spelled phonetically until unreadable at phone size.
- Decision: **Adopt.** Bible holds 3 voice markers + 1 avoidance per main; audit samples lines name-covered. One local phrase, then stop.

### 14. Silent / reaction panels carry heavy moments
- Source: comic dialogue guides above; manga pacing observation https://yarnsaga.com/learn/manga-panel-conventions (accessed 2026-12-31); Nano silence-after-reveal beat (v120-nano §3).
- Strength: Repeated community. Verdict: **Best**.
- Applies when: after reveal, argument, proposal, loss — empty room, held face, hands; also sequel reaction (Rule 2).
- Harms when: silence quota (e.g. "a third of panels silent") applied mechanically — padding, scroll fatigue, AI panels with nothing to read.
- Decision: **Adapt.** No quota. Require ≥1 reaction/silence beat after each major turn; forbid dialogue explaining the emotion in that beat.

### 15. Launch with 3 episodes + buffer; consistency beats speed
- Source: WEBTOON handbook via summaries (v120-research §1); serial-fiction practice (Wildbow/Edala via https://github.com/sagargupta16/sagas/blob/HEAD/.claude/skills/writing-craft/references/serial-fiction.md , accessed 2026-12-31).
- Strength: Official (via summary) for launch-3; proven creator for backlog/consistency. Verdict: **Best**.
- Applies when: any serial intended to publish.
- Harms when: buffer becomes excuse to generate 10 episodes before one passes audit (Nano lesson, v120-nano §10) — buffer of unproven episodes is inventory of defects.
- Decision: **Adapt.** One episode through full audit + owner approval first; then build buffer of 3 audited episodes before launch. Cadence locked to what production can sustain; slower-reliable beats fast-sporadic.

### 16. Recap at episode top for weekly readers
- Source: v120-research §8 (brief recap); serial practice: seed reminders 2–3 chapters before payoff instead of recap paragraphs (Edala, Rule 15 source).
- Strength: Repeated community, conflicting forms. Verdict: **Mixed**.
- Applies when: weekly cadence, complex plot, returning readers.
- Harms when: recap panels bore binge readers, repeat last episode's cliffhanger answer flatly, eat the hook position.
- Decision: **Adapt.** Max 2 recap panels, only load-bearing facts, placed after hook beat or woven into first scene as reminder-in-action. No recap in episode 1–3 binge launch set beyond one line.

---

## B. Webtoon form / pacing

### 17. Canvas 800 delivery, work at 1600, slice ≤1280 in gutters
- Source: WEBTOON CANVAS specs via https://bublate.com/guides/how-to-letter-a-webtoon and https://blankcomic.com/blog/webtoon-canvas-size-pixels (checked Dec 2026); Clip Studio creator https://tips.clip-studio.com/en-us/articles/7417 .
- Strength: Official (via summary) + proven creator. Verdict: **Best**.
- Applies when: WEBTOON CANVAS delivery; scale proportionally for other platforms.
- Harms when: treated as universal — other platforms differ; specs move (episode thumbnail size already changed in 2026 help pages).
- Decision: **Adopt** with verify-on-upload-screen step. Never scale art up; slice in blank gutter, never through face/balloon; ≤100 files / 20MB / 2MB each as current stated limits.

### 18. Gutter = time; gap varies by transition, never uniform
- Source: WEBTOON handbook guidance (≥200px same scene, 600–1000px scene/time change, ≤2 panels on screen, "rules meant to be broken") via https://frametoon.com/en/blog/webtoon-panel-spacing ; FrameToon studio finer bands; Nano bands 120–200 / 300–550 / 550–700 (v120-nano §3).
- Strength: Official (via summary) + proven studio practice + Nano production. Verdict: **Best**.
- Applies when: every panel; gap_before is a named transition (continuous/cut/beat/breath/scene/reveal), not a global constant.
- Harms when: handbook minimum applied to continuous action (kills motion — one movement split into 4 panels needs small gaps), or huge gaps everywhere (reads as images not loading).
- Decision: **Adapt.** Encode transition enum with bands at 800 width (continuous 30–80, cut 80–160, beat 160–280, breath 280–450, scene 600–1000, reveal/fall 600–1100); lint requires variance + scene-change floor. This reconciles handbook vs studio vs Nano (see Conflict 2).

### 19. One beat per phone screen; max 2 panels visible
- Source: WEBTOON handbook via FrameToon (Rule 18); Nano one-beat/screen, never two dialogue panels readable on one screen.
- Strength: Official (via summary) + Nano production. Verdict: **Best**.
- Applies when: dialogue and reveal beats; phone viewport ~390×844 shows ~1730px of an 800 strip.
- Harms when: rapid banter/action montage deliberately stacks small panels — forcing one-per-screen destroys comic timing.
- Decision: **Adapt.** Default one dialogue beat/screen; declared rapid sequence may stack if bubbles stay in y-order and faces stay readable. Proof at 390px scroll, not desktop.

### 20. Panel size = importance; vary height/aspect/scale
- Source: Clip Studio design guide via v120-research §3; https://gootaku.com/blog/manga-panel-composition-rules ; Rachel Smythe interview on expanding/condensing panels for effect https://www.themarysue.com/lore-olympus-on-webtoon/ (proven creator).
- Strength: Proven creator + repeated community. Verdict: **Best**.
- Applies when: every sequence; impact/reveal panel is tallest/full-bleed in its sequence, flanked by smaller.
- Harms when: variation for its own sake (tilts/overlaps everywhere) — overlap >2–3/episode confuses; tilt needs clearance or corners collide.
- Decision: **Adopt.** Lint: no >3 consecutive panels same height ±10% + same shot scale; ≥1 scale change per sequence; overlaps ≤3/episode.

### 21. Borderless panels everywhere (fade-to-white default)
- Source: border grammar https://yarnsaga.com/learn/manga-panel-conventions and https://www.multic.com/guides/panel-layout-basics/ ; Nano border conflict unresolved (v120-nano §2, v120-audit C6).
- Strength: Repeated community. Verdict: **Not-best** as universal default; **Best** as signal.
- Applies when: memory/dream/interiority, peak emotion, scale/reveal, scene/time shift — border dissolving is the meaning.
- Harms when: every panel borderless — signal value destroyed, panels merge at small gaps, geography/time changes unreadable, AI fade edges look like rendering errors.
- Decision: **Reject** as default. Encode: bordered (or clean inset) = present-tense default; borderless/full-bleed = declared signal (memory, reveal, peak, scale). Series LOCK picks one default + its exceptions; changing mid-episode = new lock version. See Conflict 3.

### 22. Bubbles mostly in white gutter (gutter-lettering default)
- Source: v120-audit C3 (skill mandated white bubbles; 5 of 6 example bubbles in white) vs Nano practice (bubbles inside panel / straddling edge) and FrameToon placement https://frametoon.com/en/blog/webtoon-lettering-speech-bubbles .
- Strength: Nano production + repeated community. Verdict: **Not-best** as default.
- Applies when: overheard-before-seen, sound-before-source, transition caption, lone thought in white — gutter placement is a timing device.
- Harms when: default — dialogue detached from speaker, tails point into empty sky (repeated Nano audit failures), reading order ambiguous, panels feel empty.
- Decision (v1.5.0, superseding v1.2-1.4): **Reject**. Every dialogue balloon sits fully inside its panel next to its speaker; straddling the edge is banned too, because the owner's evidence (plate 22, remnant sheets) shows it drifting into the gutter. Only a caption or a sound-first SFX may sit in a declared narration-only strip. Enforced by `scripts/letter.py` (BUBBLE-OUTSIDE-PANEL). See Conflict 4.

### 23. Episode length: 40–60 panels standard
- Source: WEBTOON contest signal 40+ action/romance/thriller, 15+ comedy/slice (v120-research §1); Nano production 66–76 panels (v120-nano §6); honeytoon 40–90 range https://honeytoon.blog/webtoon-art-styles-explained/ .
- Strength: Official (contest, via summary) + production evidence. Verdict: **Mixed**.
- Applies when: planning length class by genre before scripting.
- Harms when: panel count becomes target — padding to 60 or compressing a 76-panel story into 40 by shrinking text/gaps (explicitly forbidden in Nano scripts).
- Decision: **Adapt.** Declare length class + ceiling at intake (default ceiling 76, waiver structured); story beats decide count inside class; never shrink lettering/spacing to fit — split episode instead.

### 24. Face-size floor at phone width
- Source: v120-research §4 (inferred gates from 0.49× phone scaling); Nano Ep04 small-face failure (v120-nano §6); no numeric floor existed in Nano.
- Strength: Repeated community qualitative + production failure evidence; numbers inferred. Verdict: **Best** as gate, numbers provisional.
- Applies when: dialogue/emotion panels; establishing wide exempt only if no expression must read and next panel cuts closer.
- Harms when: floor forces close-ups everywhere — geography, scale, crowd, and action choreography need wides.
- Decision: **Adapt.** Speaking face ≥120px tall at 800 width, emotional turn ≥200px; ≤3 named characters in close/medium; thumbnail test at 390 then 195px — expression + who-speaks must read, else crop closer, do not caption-explain the face. Mark numbers *inferred, retest on sample*.

### 25. Geography / screen-direction lock; establish wide once, then dialogue
- Source: Nano geography lock (v120-nano §2–3); panel-composition eye-flow guides (Rule 20).
- Strength: Nano production + repeated community. Verdict: **Best**.
- Applies when: recurring places, entrances (exterior→door detail→interior), speaker left/right consistency.
- Harms when: lock prevents a deliberate disorientation beat (dream, panic) — must be declared, not accidental.
- Decision: **Adopt.** Place sheet + screen direction in LOCK; never flip finished art to fix direction; audit checks neighbour-panel continuity.

### 26. Sound before source / detail before reveal / emotion before action
- Source: Nano form principles (v120-nano §2–3): overheard bubbles, SFX in white before source panel, detail insert before reveal.
- Strength: Nano production (script grammar), not reader-proven. Verdict: **Best** as available devices, **Not-best** as mandatory sequence.
- Applies when: suspense entrances, threat introduction, power/reveal showcase.
- Harms when: every scene uses same ladder — predictable; sound-first with wrong next panel breaks cause→effect.
- Decision: **Adapt.** Devices in toolkit with cause-before-effect constraint: sound-first source must be next panel, same place. Audit checks the pairing.

### 27. Thumbnail / title / first-panel promise must match genre contract
- Source: retention guides (Rule 7); launch-3 as editor pitch (v120-research §1).
- Strength: Repeated community. Verdict: **Best**.
- Applies when: packaging + episode 1; if romance, chemistry visible early; if power, glimpse of power; if comedy, a joke that lands.
- Harms when: clickbait promise the series never pays — short-term clicks, long-term distrust and drop.
- Decision: **Adopt.** Intake declares genre promise; blind audit checks episode 1 delivers a sample of it, not only setup for it.

### 28. Uniform grid / identical panels (print page squeezed into strip)
- Source: panel guides (Rule 20); AI failure mode "normal AI image tagged webtoon" (v120-research §11).
- Strength: Repeated community. Verdict: **Not-best**.
- Applies when: — (failure mode, not a technique).
- Harms when: always in scroll form: no rhythm, tiny faces, dialogue paragraphs, reorderable panels = no causality.
- Decision: **Reject.** Encode as QC fail: if panels can be reordered without story loss, or removing text leaves a poster not a sequence, episode fails form gate.


---

## C. Lettering

### 29. Dialogue font size 12–30px at 800 width (WEBTOON range as target)
- Source: WEBTOON handbook via https://bublate.com/guides/how-to-letter-a-webtoon , https://frametoon.com/en/blog/webtoon-fonts (updated 2026-11-28), https://voicedpanels.com/guides/how-to-letter-a-comic (checked 2026-12-25).
- Strength: Official (via summary) for the range existing; repeated community for where in range to sit. Verdict: **Not-best** if read as "anywhere in 12–30 is fine."
- Applies when: standard dialogue at 800 delivery; 24px displays ~12pt on 390pt phone, 12px displays ~6pt (unreadable), 30px ~15pt.
- Harms when: low end used for dialogue — squint/zoom friction, drop-off; handbook range likely mixes canvas widths/fonts and is undated.
- Decision: **Adapt.** Dialogue default **26–32px at 800** (upper end + slight above, justified by phone arithmetic + Nano readability locks), whisper 20–24, shout 36–48 bold, caption 22–26. Judge on real phone preview, font-dependent (wide round face at 26 can beat condensed at 30). See Conflict 1.

### 30. Nano font lock 34–38px for all text including captions
- Source: Nano production lock + audits (v120-nano §4–5); caption-size drift caught/fixed Ep01→Ep02.
- Strength: Nano production (internal consistency proven; reader retention unproven). Verdict: **Mixed**.
- Applies when: young/all-ages readers, low-vision friendliness, dialogue-heavy drama where big bubbles (450–680px wide) are the house form.
- Harms when: 34–38 for captions erases hierarchy (caption = dialogue size), bubbles eat art, fewer words/panel forces more panels/files; above WEBTOON stated range may look oversized next to platform peers.
- Decision: **Adapt.** Keep Nano's *floor discipline* (never shrink to fit, split instead; no text below floor) but set series floor by sample test at 390px within Rule 29 bands; captions one step smaller than dialogue, same family, letterspaced. If owner locks 34–38 as house style, record as owner pick with hierarchy preserved (caption 30–34). See Conflict 1.

### 31. ≤3 bubbles/panel, 1–2 sentences/bubble, word budget
- Source: WEBTOON handbook via FrameToon/Bublate; Clip Studio 35 words/balloon ceiling; print tradition 25/balloon, 35/panel (v120-research §6); dialogue guides ~10–25 words/balloon (Rule 13 sources).
- Strength: Official (via summary) + proven creator. Verdict: **Best**.
- Applies when: all dialogue; long line fix order: cut → split linked bubbles (second lower) → move half to next panel reaction/detail.
- Harms when: word cap applied to a deliberate monologue/confession beat — split across panels with reaction inserts instead of one paragraph bubble.
- Decision: **Adopt.** Target ≤14 words/bubble, flag >20, reject >35; panel total flag >35 words; ≤3 bubbles/panel hard, ≤2 preferred. Never shrink font to fit words.

### 32. Bubble padding ≈ one letter width, even on all sides; diamond text block
- Source: Clip Studio Liz Staley https://tips.clip-studio.com/en-us/articles/10294 ; Blambot/Comicraft tradition via https://blankcomic.com/blog/speech-bubble-layout-webcomics and https://www.multic.com/guides/speech-bubble-design/ .
- Strength: Proven creator + repeated community. Verdict: **Best**.
- Applies when: every bubble/caption; text set first, balloon drawn around it; centre-aligned, breaks at phrase boundaries, short–long–short lines.
- Harms when: padding so generous bubble covers faces/art — fix by cutting words or splitting, not by cramming; deliberate small-text-in-big-balloon (mutter/lonely) is a declared exception.
- Decision: **Adopt.** Gate: padding ≥0.8× cap-height all sides, even within ±30%; text never touches outline. This fills Nano's missing numeric padding rule (v120-nano §4).

### 33. Captions: time/place/law/internal-turn only, budgeted
- Source: Blambot caption types (v120-research §8); Nano caption law (v120-nano §5); v120-audit C5 (captions invisible to validator → caption-heavy by design).
- Strength: Proven creator + production failure evidence. Verdict: **Best**.
- Applies when: time/place change, offscreen voice, internal turn art cannot show, world law at moment of use.
- Harms when: caption narrates visible action/emotion, repeats image, or carries plot the scene should dramatise; uncapped captions turn webtoon into illustrated prose.
- Decision: **Adopt.** ≤1 caption/panel, ≤10% of panels, ≤12 words target (hard flag >15), rectangular thin-border box inside panel top-left, never rounded pill, distinct fill per narrator. Plan schema must have a caption field; validator counts caption words + silent ratio correctly. See Conflict 5.

### 34. Tail to mouth/head, stops 50–60% of way, never crosses
- Source: Blambot/Nate Piekos via BlankComic (Rule 32); Clip Studio Manny Guevarra https://tips.clip-studio.com/en-us/articles/7417 ; Nano tail failures Ep01/03/05 (v120-nano §4).
- Strength: Proven creator + production failure evidence. Verdict: **Best**.
- Applies when: every in-panel bubble; thought→head, device→device, offscreen→inverted/edge/tailless declared.
- Harms when: tail mandatory even when speaker is only figure and bubble adjacent — clutter; multiple bubbles same speaker need not all carry tails.
- Decision: **Adopt.** Tail target named per bubble in script; audit raycast: tail aims at speaker mouth/head, no tail-tail crossing, no tail over face/neck, no tail into empty sky except declared overheard. If tails must cross, restage — move bubbles, not tails.

### 35. Reading order = height staircase (higher bubble first)
- Source: FrameToon lettering (Rule 22); Clip Studio Staley top-left → step down-right for Western readers.
- Strength: Proven creator + repeated community. Verdict: **Best** for LTR languages.
- Applies when: English/Korean/horizontal text; consecutive bubbles separated ≥40–80px vertically at 800; same-height pair is a trap.
- Harms when: applied to Japanese vertical-text edition (top-right → down-left) without re-lettering plan.
- Decision: **Adopt.** Lint: bubbles sorted by y-centre must equal script order. Language/direction locked at intake; never flip art to change direction.

### 36. Bubble shape = register, locked vocabulary of 3–4 shapes
- Source: v120-research §6 shape table (Blambot/Clip Studio tradition); Nano shape=register, wrong shape = segment FAIL (v120-nano §4).
- Strength: Proven creator + Nano production. Verdict: **Best**.
- Applies when: normal oval/rounded-rect, whisper dashed, shout burst, thought caption-box (modern) or cloud (traditional), device angular, menace black — pick story's set.
- Harms when: full shape zoo used — reader must relearn code each episode; changing whisper style mid-series reads as new meaning.
- Decision: **Adopt.** LOCK sheet draws each shape + stroke weight matched to art line; shape vocabulary fixed episode 1→last. Rounded-rect vs oval either, if padding even.

### 37. Plan lettering at storyboard; letter last on own layer; art textless
- Source: Clip Studio creators (Rules 32/34: text/balloons placed before art final to reserve space); FrameToon textless archive for translation; AI gibberish failure (v120-research §11).
- Strength: Proven creator. Verdict: **Best**.
- Applies when: all production, doubly for AI generation — generated text/bubbles/signs are a defect class.
- Harms when: "letter last" misread as "think about text last" — bubbles then cover faces/hands/key info.
- Decision: **Adopt.** Rough balloons in thumbnail/prompt (quiet headroom, empty sky/wall), final lettering post-layer with named font + licence checked, clean textless episode archived. Lettering mode (generated-in-panel vs lettered-separately) chosen once at intake; default = separately. See Conflict 6.

### 38. One dialogue font/size; size changes only for volume; comic font, licence checked
- Source: FrameToon fonts guide (Rule 29); Blambot grammar (crossbar-I, emphasis bold-italic) via v120-research §5.
- Strength: Repeated community + proven creator. Verdict: **Best**.
- Applies when: dialogue system; sentence-case (webtoon common) or ALL-CAPS (Western print) — pick one, document it.
- Harms when: system sans/Arial/Comic Sans signals amateur; thin hairlines vanish at phone scale/JPEG; unlicensed font blocks monetisation.
- Decision: **Adopt.** Named font + fallback in LOCK, even stroke, open counters, real bold-italic; emphasis = bold-italic, not colour/underline. Punctuation tradition (interrupted dash, 3-dot ellipsis) follows chosen case style, consistently.

### 39. SFX drawn/integrated, sized by volume, at source, ≤1 major/panel
- Source: Blambot/Comicraft via https://captainepub.com/blog/comic-sound-effects/ (updated 2026-12-29) and https://voicedpanels.com/guides/how-to-letter-a-comic ; Clip Studio SFX tutorial https://tips.clip-studio.com/en-us/articles/5157 ; Nano one-per-action-panel (v120-nano §5).
- Strength: Proven creator + repeated community. Verdict: **Best**.
- Applies when: action/ambient sound; word = what, size/weight/shape/position = how loud/where; tilt along movement, occlude behind figure, break border sparingly.
- Harms when: SFX on every panel (noise, no silence contrast), typed flat in corner (label, not sound), covering faces/dialogue, exclamation punctuation by default (childish unless intended).
- Decision: **Adopt.** SFX lettered in post layer then warped/rotated/occluded to integrate — never baked by generator. Reserve largest size for episode's loudest moment; consistent spelling per sound type; silence is a declared choice.

### 40. Print lettering sizes/rules applied to phone (6–8pt, 1/8-inch caps)
- Source: print tradition via VoicedPanels size table (Rule 29): print page 6.6in vs phone <3in; 7pt print → ~3pt on phone.
- Strength: Proven creator (for print). Verdict: **Not-best** for webtoon.
- Applies when: print edition only, re-lettered at print size.
- Harms when: imported to scroll — unreadable without zoom, the exact friction readers drop over.
- Decision: **Reject** for scroll skill. Keep only transferable print craft: padding, diamond block, tail geometry, shape grammar (Rules 32/34/36).

---

## D. Rendering / art system

### 41. Flat colour + 1–2 cel shadow values as sustainable default
- Source: https://honeytoon.blog/webtoon-art-styles-explained/ (phone/deadline constraints); Clip Studio fast-colouring https://tips.clip-studio.com/en-us/articles/17459 ; Smythe: choose visual elements you enjoy for years-long production https://www.comicsbeat.com/interview-rachel-smythe-lore-olympus/ (2022).
- Strength: Proven creator + repeated community. Verdict: **Best** as default, **Mixed** as mandate.
- Applies when: weekly serial, solo/small team, AI generation (flat + cel drifts less than painterly gloss).
- Harms when: series promise is painterly/cinematic (romance fantasy, horror atmosphere) — flat default breaks genre contract; soft shading can be the differentiator if team can sustain it.
- Decision: **Adapt.** Default clean-flat serial; painterly/cinematic only as locked series style with sample proving repeatability at episode pace. Forbidden-drift list in LOCK (e.g. no airbrush/volumetric/gloss unless locked). One style law, not three patched locks (v120-audit C6).

### 42. Backgrounds: detail near characters, desaturated/simplified elsewhere; top third quiet
- Source: HoneyToon (backgrounds pushed down in saturation/contrast); Nano 2–4 flat planes, empty top third for text (v120-nano §4); simplification strategies https://github.com/patroninc/patron/blob/HEAD/website/src/content/blog-posts/how-to-make-a-webtoon/index.mdx .
- Strength: Repeated community + Nano production. Verdict: **Best**.
- Applies when: dialogue panels; establishing/key moments get full detail.
- Harms when: every background abstract gradient — place never becomes real, geography lock (Rule 25) unenforceable, Dhaka/place-specific stories lose their subject.
- Decision: **Adapt.** Detail budget by panel job: establish = rich + specific; dialogue = simplified + quiet headroom; peak = colour field. Reuse place plates; detail concentrated face/hands/place-signatures.

### 43. Colour does separation work (figure/ground, near/far, mood) — palette locked per character/place
- Source: HoneyToon colour-separation analysis; Smythe colour approach (Rule 41); Nano palette locks.
- Strength: Proven creator + repeated community. Verdict: **Best**.
- Applies when: full-colour scroll; character palette 2–3 colours, place palette, gutter colour = next panel's colour (black before night/memory).
- Harms when: palette lock so rigid lighting/time-of-day cannot shift — night scene tinting costume is a state change to declare, not drift to forbid absolutely.
- Decision: **Adopt.** Palette values in sheet/LOCK; audit neighbour-panel delta for undeclared tint/temperature drift; declared light change needs caption or visual cue (Rule 33).

### 44. Line weight / silhouette readable at 390px and thumbnail
- Source: v120-research §4; Nano silhouette + 64px avatar + grayscale-distinct checks (v120-nano §6).
- Strength: Repeated community + Nano practice. Verdict: **Best**.
- Applies when: character design + panel QC; bold silhouettes, simplified hands, detail in face/hands.
- Harms when: chibi/big-head simplification forced on realistic drama — readability via crop/scale instead of proportion change.
- Decision: **Adopt.** Cast differentiation map: no two mains share >2 of silhouette/mass/surface/eyes/mouth/colour-value/accessory/movement/voice. Grayscale + shrink test in sample gate.

### 45. Detailed rendering on every panel to prove quality
- Source: production-load evidence: 40–90 panels/episode weekly, 30+ hrs/episode, burnout risk (Patron guide Rule 42; HoneyToon Rule 41); Smythe burnout/update-approach interview.
- Strength: Repeated community + proven creator. Verdict: **Not-best**.
- Applies when: — (failure mode).
- Harms when: schedule collapses, style drifts as shortcuts creep in, episode 40 never arrives; readers scroll past detail in seconds.
- Decision: **Reject.** Encode detail budget (Rule 42) + sustainable-style sample: style must be repeatable at declared cadence by declared team/AI pipeline, proven on sample segment before batch.

---

## E. AI generation failure modes

### 46. Reference sheet attached to every generation; sheet wins over text
- Source: Nano sheets-attached rule (v120-nano §8); AI consistency guides https://ezcreate.org/blog/consistent-character-art , https://ai-comic-maker.app/blog/consistent-characters-ai-comics , https://www.underdogtoons.com/guides/ai-character-sheet/ (2026-12-28).
- Strength: Nano production + repeated community. Verdict: **Best**.
- Applies when: every character in frame, every call; front/3-4/side/back + expressions + scale + palette + do/don't drift panel; new character/prop/form = sheet first, generation after.
- Harms when: dump-all attachment (every sheet/place every call) — attention dispersion, grid sheet read as many copies, wrong-character bleed. Audit C9 conflict.
- Decision: **Adapt.** Mandatory: one locked sheet per in-frame character. Selected extras only: place plate / prop / previous segment, each with numbered role (identity vs geometry vs continuity), cap total references. Sheet wrong → fix sheet first, never accept near-miss as canon.

### 47. Verbatim identity/style lock block, never paraphrased
- Source: consistency guides (Rule 46); Nano form/style blocks verbatim (v120-nano §2).
- Strength: Repeated community + Nano production. Verdict: **Best**.
- Applies when: identity (face ≤3 features, hair, outfit objects, relative height, palette), style clause, hard negatives — identical wording every call; only pose/camera/scene sentence changes.
- Harms when: lock block so long it crowds out scene instruction, or contains tiny readable lettering/details model cannot hold (badges, exact button counts) — simplify design instead.
- Decision: **Adopt.** Separate permanent identity / current look / narrative state; state override declared in prompt + audit when story state beats sheet.

### 48. Prompt-only consistency (same description, no reference image)
- Source: consistency guides (Rule 46): text re-sampled each run, no persistent identity; model-switch = style break.
- Strength: Repeated community + Nano drift evidence. Verdict: **Not-best**.
- Applies when: never for recurring characters; acceptable only for one-off background silhouettes.
- Harms when: face/hair/outfit drift panel to panel; reader reads new person; errors compound if comparing to previous panel instead of sheet.
- Decision: **Reject.** Reference-anchored workflow required; stay on one model per series or regenerate sheets on new model first; compare generated panel vs sheet, not vs neighbour alone.

### 49. Design hands/counts/crowds to be generatable; inspect zoomed
- Source: v120-research §11 failure table (hands, counts, duplicates); consistency guides on simplifying detail.
- Strength: Repeated community + benchmark summaries (exact-count reliability low). Verdict: **Best**.
- Applies when: prompts avoid interlaced fingers/complex grips/exact counts >5; hands larger when action matters, occluded/simplified by design where genre allows; crowd = silhouettes, no dialogue from tiny faces.
- Harms when: simplification becomes avoidance of all hand acting — emotion lives in hands; use detail-insert panels with larger scale + inpaint repair instead.
- Decision: **Adopt.** QC zoom check hands/limbs/props/counts; repair routing: inpaint masked zone for hand/face/strap, redraw/re-stage for count/angle wrong. Never promise exact count from prompt.

### 50. State ledger per panel (held item+hand, injury, wet/dry, light, costume state)
- Source: Nano continuity codes / one-direction state meters (v120-nano §7); v120-research §11 costume/state slips.
- Strength: Nano production. Verdict: **Best**.
- Applies when: any prop/injury/costume change; removed helmet must not return, key must not switch hands silently.
- Harms when: ledger tracks trivia nobody can see — audit time wasted; track only reader-visible state.
- Decision: **Adopt.** Continuity in/out per panel entry; neighbour-delta audit; state meters move one direction unless story event reverses them on-page.

### 51. Exact-text lock before generation; transcription diff in audit
- Source: Nano exact-text discipline (v120-nano §5, §9); lettering-separately default (Rule 37).
- Strength: Nano production. Verdict: **Best**.
- Applies when: all dialogue/caption/SFX/sign text; signs in art = pictograms unless lettered in post.
- Harms when: exact-text lock freezes dialogue before blind audit finds it unclear — lock after script audit, allow script revision loop before generation, not silent paraphrase during generation.
- Decision: **Adopt.** Script locks every word pre-generation; auditor transcribes on-page words and diffs character-for-character; extra word/gibberish = FAIL.

### 52. Neutral blind audit → edit-only fixes → reaudit from top; reviewer ≠ doer
- Source: Nano audit loop Ep01 two loops to PASS (v120-nano §9); v120-audit C8 (gates that are not stops).
- Strength: Nano production (strongest transferable asset). Verdict: **Best**.
- Applies when: every episode; auditor generated none of the images, answers reader-criteria per segment from page alone at 390px, no scroll-back first pass, wrong-but-plausible = fail.
- Harms when: audit becomes averaging ("mostly passes") or spot-checking fixed files — upstream fixes change downstream knowledge.
- Decision: **Adopt.** Any segment FAIL = episode FAIL; fixes edit existing file (backup first, max 4/batch), never regenerate from scratch silently; reaudit whole episode from segment 1 until zero must-fixes; sample segment must PASS before batch generation, with sample artifact + approver + date recorded in plan (machine stop, not prose).

### 53. Batch-generate whole season, fix later / regenerate until pretty
- Source: Nano scaling lesson (v120-nano §10: Ep02–Ep10 generated, audits still FAIL, inserts into audited episodes); consistency guide: generate one, check, then next (Rule 46).
- Strength: Production failure evidence. Verdict: **Not-best**.
- Applies when: — (failure mode).
- Harms when: defects replicated at scale, free-generation limits burned, audited episodes invalidated by inserts, no reader proof at any point.
- Decision: **Reject.** One episode clean + owner-approved (ideally published/reader-checked) before episode 2 batch; max 4 image calls/batch/agent; failed panel reported as gap with evidence and re-queued, no silent regeneration loops.

### 54. Generic advice: "make it engaging / high quality / viral hook" without test
- Source: retention-percentage guides with no method (Mangaka.app cliffhanger/accessibility statistics, accessed 2026-12-31); v120-audit examples teaching bypasses.
- Strength: Single opinion / unverified. Verdict: **Not-best**.
- Applies when: never as skill rule.
- Harms when: agent optimises for slogan, claims QC pass with no falsifiable check, invents statistics to justify choices.
- Decision: **Reject.** Every skill rule must name its observable test (panel, px, word count, audit question) or be labelled owner taste pick. Unverified percentages must not enter skill, reports, or reader-facing claims.

---

## Conflicts resolved explicitly

**Conflict 1 — Font size: Nano 34–38 vs WEBTOON 12–30.**
Both numbers are real, measuring different things. WEBTOON range is undated, font/canvas-dependent,
and its low end displays ~6pt on a phone — unreadable. Nano 34–38 displays ~17–19pt — very readable,
but erases caption hierarchy and eats art. Resolution (Rules 29–30): dialogue 26–32px at 800,
caption one step smaller, floor discipline from Nano (split, never shrink), final size proven on
390px sample with the actual font. Owner may lock larger as house style; hierarchy must survive.

**Conflict 2 — Gutter: handbook ≥200 vs studio 30–280 vs Nano 120–700.**
Handbook minimum assumes one panel = one beat; studio/Nano split one movement into several panels,
so continuous-action gaps must be small or motion dies. Resolution (Rule 18): transition enum with
bands; handbook numbers govern scene change (600–1000) and normal dialogue spacing, studio bands
govern continuous/cut/beat. Uniform gap at any value is the failure.

**Conflict 3 — Borderless vs bordered.**
Form skill said thin black borders; FORM.md/E override said fade-to-white, no borders; examples
taught both. Evidence: borderlessness is a signal (memory/peak/scale), signals die when universal.
Resolution (Rule 21): bordered/inset default for present tense, borderless as declared signal,
one LOCK default per series. A series whose identity *is* borderless-fade may lock that — then
bordered becomes its signal, and gap/palette must carry scene-change clarity instead.

**Conflict 4 — Bubbles in gutter vs inside panel.**
Skill validator mandated white bubbles; Nano production put bubbles in/astride panels and audits
caught tails into empty sky when bubbles detached. Resolution (Rule 22, v1.5.0): inside the panel only;
no straddle. Captions and sound-first SFX may use a declared narration-only strip. Timing comes from
gap size and panel order, never from stranded balloons.

**Conflict 5 — Caption amount: "caption every change" vs "caption economy."**
Continuity files demanded captioning every change; design file demanded economy; validator counted
neither. Resolution (Rule 33): budget + field + validator count. Every *reader-invisible* change
(time/place/law) gets exactly one short caption; visible changes get none. Both rules survive,
scoped.

**Conflict 6 — Lettering mode: generated-in-art vs pasted-after vs lettered-separately.**
Three defaults coexisted (v120-audit C2), font never named. Evidence: generated text = gibberish
defect class; pasted-after without reserved space = covered faces. Resolution (Rule 37): plan
balloon space at storyboard, generate art textless, letter separately with named licensed font.
Generated-in-panel only if owner locks it knowing exact-text audit still applies.

**Conflict 7 — Cliffhanger withholding vs fair-play / reflective ending.**
Monetised serial evidence favours open-question endings; mystery contract forbids withholding the
facts a reveal needs; Tower of God evidence shows reflective endings build attachment. Resolution
(Rules 8–9): end on an open *question*, never on withheld *evidence*. Rotate ending types; clues
for next reveal already on-page. Withholding consequence is craft; withholding clues is cheating.

**Conflict 8 — Show-don't-tell vs caption/internal monologue.**
Absolute show-don't-tell kills interiority; caption-heavy telling kills scroll. Resolution
(Rules 12, 33): art shows action/emotion; text adds only what art cannot carry, inside caption
budget. Facebook thread's "show AND tell" phrasing agrees but is graded single opinion — the
qualified rule stands on stronger sources.

**Conflict 9 — Three-act vs kishotenketsu.**
Not a contest: different engines (opposition vs contrast), different genre promises. Resolution
(Rules 4–5): declared at intake, hybrid allowed (three-act season / kishotenketsu episodes),
skill must not convert one into the other during fixes.

**Conflict 10 — Hook speed vs clarity.**
Fast hook with no anchor = confusion; slow orientation = drop before stakes. Resolution (Rule 6):
hook + anchor together by panel 3 (who/where/want + one question); backstory repaid inside episode.
Speed is measured in panels-to-stakes, not panels-to-explosion.

**Conflict 11 — Sheet attachment: attach-everything vs minimal-set.**
Custom skill: exact sheet every character every call. Repo: minimal sufficient set, dump-all is
defect. Resolution (Rule 46): in-frame character sheets mandatory; extras selected, role-numbered,
capped. Both halves were Nano's lesson; neither alone is.

---

## Implementation notes (for the copying agent)

1. Encode Decision lines only; keep this ledger as `references/evidence-ledger.md` audit trail.
2. Validator stops implied: caption field+budget, white-bubble share cap, panel ceiling+waiver,
   sample PASS artifact before batch, gap-variance lint, bubble y-order lint, word budgets.
3. Numbers marked inferred (face floor Rule 24, gap bands Rule 18, font bands Rule 29) must be
   retested on the sample segment at 390px and adjusted in LOCK — they are starting gates, not physics.
4. `v130-story-research.md` cross-checked 2026-12-31: compatible; merge its premise/connector/setup-ledger/test-battery gates alongside Rules 1–16.
5. Do not import unverified retention percentages or "Reddit/Facebook says" claims into the skill.

## Addendum 2026-12-31: narration/fonts research (owner screenshots)

Sources checked 2026-12-31: bublate.com/guides/how-to-letter-a-webtoon
(WEBTOON handbook summary: 800px canvas, <=3 bubbles/panel, 1-2
sentences/bubble, phone preview); frametoon.com/en/blog/
webtoon-lettering-speech-bubbles (bubble next to speaker, tail to
mouth/head, never cover face, never touch another bubble, caption =
time/place/narrator); frametoon.com/en/blog/webtoon-fonts (dialogue/
narration/SFX different faces, OFL options, licence check);
fansubpanel.com/guides/how-to-typeset-manga-and-webtoons (font roles
fixed before chapter 1, diamond line breaks, padding >= one letter,
consistent sizes); sketchvalley.com/blog/manga-font (Patrick Hand /
Comic Neue dialogue, Bangers SFX, all OFL on Google Fonts).
Adopted: font roles + bundled OFL fonts, <=3 bubbles, padding,
phone proof, caption=narration system. Rejected for this skill:
gutter/straddle dialogue bubbles and narration boxes floating in
gutter (owner hard gate: bubbles in-panel only, bare caption only
in gutter), all-caps print-manga dialogue (manhwa sentence case).
