# Lettering / narration failure catalogue (hard FAIL list)

From owner screenshots 2026-12-31 (plate 22), the v1.5.0 review of
the owner's remnant repair sheets, and anticipated modes. Every item
FAILS by name. v1.5.0: `scripts/letter.py check` measures items 1-5,
8, 10-12, 15-16 and 18 from geometry; `scripts/art_check.py` catches
baked or erased balloons, dirty gutters and repaint repairs; the full
map of failure -> code is references/failure-gate-map.md.

1. GUTTER BUBBLE: bubble stranded in white gutter between panels.
2. STRADDLE/CLIPPED: any part of a balloon on or past the panel edge
   (BUBBLE-OUTSIDE-PANEL, measured, never typed).
3. GIANT TRIANGLE / ANTENNA / SPEAR TAIL: tail >60px, or tip gap
   outside 12-45, or speaker_distance_px >160.
4. DETACHED TAIL: tail floating, not connected bubble-to-mouth.
5. TAIL STABBING: tip touches/crosses face, cheek, another bubble/tail.
6. BLACK-FILL: black oval white text for ordinary line (despair
   only, register_locks required).
7. SPIKY MISUSE: jagged starburst / spike-rim without lock or true
   shout/urgent thought.
8. BUBBLE OVERLAP: ovals overlapping each other.
9. BUBBLE BLOB: bubble covers >35% of panel art.
10. SPEAKER FAR/CROPPED: bubble far from speaker or speaker out of
    panel; reader guesses who speaks.
11. TEXT ON PROP: narration/dialogue printed on book page, sign,
    screen, object with no caption system. Diegetic text only when
    the story object truly carries it, locked in LOCK, short, and
    never carrying plot the caption/dialogue must carry. A book
    page of narration prose is always FAIL: book writing is a
    separate medium; in a webtoon the beat is shown + captioned.
12. NARRATION MISMATCH: caption beat/visual/time/place/speaker does
    not match its panel; caption floating or attached to next panel.
    caption_beat_id must equal panel_beat_id (= panel id) with
    caption_audit beat/visual/time_place match true.
13. CLOCK-BOX REPETITION: repeated time/count boxes; max 2 clock
    captions/episode, only on real time change; duplicate caption
    text FAILS.
14. CAPTION SYSTEM MIX: bare + capsule mixed, alignment/font drift.
15. READING ORDER BREAK: higher bubble read later, equal-height pair.
16. TEXT TOUCHING RIM / OVERFLOW: padding side <40, vert <28,
    pixel overflow at locked font size.
17. FONT DRIFT: dialogue/caption/SFX font changes mid-series,
    unlicensed font, generated pseudo-text in art.
18. SFX DETACHED: SFX with no visible source, in gutter with no
    next-panel source, >4 words, covering face/bubble.
19. RESERVED SPACE MISSING: art generated full, lettering pasted
    over faces/action afterwards.
20. REGISTER CONFUSION: thought looks like speech, system like
    speech, whisper same size/weight as shout.
21. PANEL ART CROPPED AWAY: lettering/panel crop removes speaker,
    hands, key prop the line refers to.
22. PHONE ILLEGIBLE: text under 34px at 800, contrast <4.5:1,
    fails 390px proof.

PASS shape: bubble fully inside panel art over reserved empty
background, adjacent to speaker, stubby connected tail stopping
short of mouth, one locked font system, narration in a box inside
its own panel matched to its panel beat (bare text hugging the panel
only when the series locks it), SFX on art beside its named source.
