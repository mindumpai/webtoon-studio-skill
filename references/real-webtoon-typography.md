# Real-webtoon typography and staging: measured, not guessed (v1.5.1)

Nine Episode 1s of published WEBTOON Originals were read in a browser
on 2027-01-02 and measured from screen captures at native width (800 px,
or 700 px scaled x1.143). Only numbers and our own notes are stored,
under the skill's study-only rights basis: no panel, no art, no dialogue
longer than six words. Each study is one file that passes
`python3 scripts/re_extract.py check`:

| Study | Genre | Source page |
|---|---|---|
| [lore-olympus-ep01](real-webtoon-studies/lore-olympus-ep01/extraction.json) | romance, myth | https://www.webtoons.com/en/romance/lore-olympus/episode-1/viewer?title_no=1320&episode_no=1 |
| [true-beauty-ep01](real-webtoon-studies/true-beauty-ep01/extraction.json) | romance comedy | https://www.webtoons.com/en/romance/truebeauty/episode-1/viewer?title_no=1436&episode_no=2 |
| [down-to-earth-ep01](real-webtoon-studies/down-to-earth-ep01/extraction.json) | romance fantasy | https://www.webtoons.com/en/romance/down-to-earth/episode-1/viewer?title_no=1817&episode_no=1 |
| [tower-of-god-ep01](real-webtoon-studies/tower-of-god-ep01/extraction.json) | action fantasy | https://www.webtoons.com/en/fantasy/tower-of-god/season-1-ep-1-1fheadons-floor/viewer?title_no=95&episode_no=2 |
| [omniscient-reader-ep01](real-webtoon-studies/omniscient-reader-ep01/extraction.json) | fantasy, system | https://www.webtoons.com/en/action/omniscient-reader/episode-1/viewer?title_no=2154&episode_no=2 |
| [eleceed-ep01](real-webtoon-studies/eleceed-ep01/extraction.json) | action comedy | https://www.webtoons.com/en/action/eleceed/episode-1/viewer?title_no=1571&episode_no=1 |
| [unordinary-ep01](real-webtoon-studies/unordinary-ep01/extraction.json) | school action | https://www.webtoons.com/en/super-hero/unordinary/episode-1/viewer?title_no=679&episode_no=2 |
| [sweet-home-ep01](real-webtoon-studies/sweet-home-ep01/extraction.json) | horror, thriller | https://www.webtoons.com/en/thriller/sweethome/ep-1/viewer?title_no=1285&episode_no=2 |
| [my-giant-nerd-boyfriend-ep01](real-webtoon-studies/my-giant-nerd-boyfriend-ep01/extraction.json) | slice-of-life gag | https://www.webtoons.com/en/slice-of-life/my-giant-nerd-boyfriend/001-introduction/viewer?title_no=958&episode_no=1 |

The list, with genres and what to watch for, is
[real-webtoon-studies/index.json](real-webtoon-studies/index.json);
`python3 scripts/refs.py pick --genre <genre>` picks the ones to read.

Open a link to see the real page. Never copy a panel, a character, a
line, a logo or an exact layout from one of these (each study's
`do_not_copy`).

## The numbers (all at the 800 px master; phone px = value x 0.4875)

| Measure | Range across the nine | What the skill does |
|---|---|---|
| Dialogue cap height | 17-34 px (phone 8-17); median about 24 | default 44 px Kalam Bold capitals (about a 33 px cap); validator band 34-48 px: the top of real practice, on purpose (goal 1 wins, and the owner's issue #14 asked for bigger type) |
| Line pitch / cap height | 1.4-1.9, median about 1.6 | `LATIN_PITCH = 1.62`; Bangla keeps full ascent+descent |
| Letter case | 5 of 8 balloon titles all caps, 3 mixed case | kit `comic-caps` or `comic-mixed`, chosen per series |
| Words per balloon | median 3-6, max 10-15 (about 120 balloons read) | hard cap 15 (TOO-MANY-WORDS); aim for 3-8 |
| Words per line | 1-4 | phrase-aware lozenge breaks (see below) |
| Balloon width | 15-61 % of the canvas | one voice wraps at 60 % of the panel (480 px at most), two voices at 50 % (400 px); the engine may widen 1.2x to avoid a stranded word |
| Balloon outline | 2-8 px, median 3-4 | `OUTLINE_W = 3` |
| Inner padding | 20-70 px per side | engine fits the oval from real glyph boxes |
| Tail length | 25-90 px; off-panel up to about 250 | 28-60 px (off-panel 48-60), tip 12 px short of the face |
| Gap between panels | median 100-490 px; action 16-80, horror 270-545 | gaps over 240 px name a `gap_intent` |
| Screens before the first line | 1-14; five of eight open on 7-14 silent screens | hook by panel 3 can be visual (story-pull.md) |
| Episode length | 30,000-82,000 px (gag strip: 1,800-2,500) | length flexes with the story (episodes-division.md) |

## Typography decisions taken from the studies

1. **Two faces by role, never one face for everything.** True Beauty
   letters speech in a bouncy hand face and captions and thoughts in a
   clean sans, so the mode reads without a tail. The default kit
   `comic-caps` pairs Kalam Bold capitals (comic hand, OFL) for speech
   with Noto Sans SemiBold (clean sans) for captions; `comic-mixed`
   uses Shantell Sans in mixed case (references/font-library.md).
2. **System windows get their own face and colour.** Omniscient Reader
   letters system messages in bold sans on a dark box with a light rim,
   never in the dialogue face. The `system` register draws a dark window
   with a light frame in Chakra Petch Bold.
3. **Shouts change weight and size, not just the outline.** Measured
   shouts run 1.2-2.5x the dialogue cap. The `shout` role is 1.25x the
   dialogue size in the kit's heaviest face (Kalam Bold in comic-caps,
   Shantell at weight 800 in comic-mixed).
4. **Line breaks follow the sentence.** Real balloons break at commas
   and full stops and never end a line on "the", "a", "to" or "is". The
   engine scores every break: after punctuation is preferred, a lead-in
   word at a line end costs, a lone word left at the end (a widow) or a
   lone lead-in word on top costs, and the oval should be 1.35-2.4 times
   as wide as it is tall.
5. **Tails are inked wedges.** Tails are drawn with both sides bowing
   slightly inward, inside the measured triangle, so every tail check and
   the lettering mask still hold.
6. **Bangla has its own comic hand.** Kit `bn-comic` letters dialogue in
   Atma SemiBold (a Bangla comic hand, OFL), captions in Hind Siliguri
   SemiBold and SFX in Baloo Da 2 ExtraBold, shaped with raqm.

## Where real pages break this skill's rules, and why the rules stay

- **Balloons in the gutter or across a panel border.** All nine titles
  do this sometimes (Lore Olympus, Tower of God and Sweet Home often).
  The owner's brief for this skill requires every dialogue balloon
  fully inside its panel next to its speaker, because gutter balloons
  were the main failure in the owner's own episodes (plate 22). Inside
  the panel stays the default. Since v1.5.1 a series can opt in with
  `gutter_balloons: true` in its lettering layout: the engine then allows
  `place: "gutter-above"` balloons in the white gap above a panel, with a short
  tail that reaches into the panel to the speaker, and fails any gutter
  balloon that is far from its speaker, stranded or tailless (plate 28,
  lettering-law.md).
- **Smaller text.** Six titles letter below the skill's floor. Phone
  readers in the owner's tests squinted below 16.6 px; readability wins.
- **Tailless balloons.** True Beauty and Sweet Home drop tails in the
  gutter and attribute by placement, face or fill colour. Inside a panel
  the skill keeps the tail, which is what makes attribution certain.

## Devices worth adopting (each study's `adapt` list has the numbers)

- Dot-only balloons as silent reactions (Sweet Home, Eleceed, unOrdinary):
  write the line as "..." in the script; it is a real balloon.
- A pale balloon fill per recurring speaker (unOrdinary) or grey fill for
  bystanders (Eleceed) when many people talk: set `fill` in the layout
  item (see templates/lettering-layout.json).
- Thought in a tinted balloon with a trail of circles (Down To Earth):
  the `thought` register.
- Gap colour as a tone switch: white for ordinary life, black or dark
  red once danger starts (Omniscient Reader, Eleceed, Sweet Home).
- A silent cold open of 7-14 screens before the first line, when the
  picture alone raises the question (Lore Olympus, Tower of God, Sweet
  Home, True Beauty).
