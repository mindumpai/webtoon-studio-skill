# Bundled fonts (use these, do not search around)

Every family here is free for commercial and monetised use and ships
with its licence file beside it: SIL Open Font License 1.1, except
Luckiest Guy (Apache License 2.0). All were downloaded unmodified from
github.com/google/fonts: the first eight on 2026-12-31, the rest on
2027-01-02 (sources and copyright lines: CREDITS.md). OFL allows use,
embedding in images, and redistribution with the licence; do not sell
the font files alone or rename derivatives.

The full list, by role, with font ids: references/font-library.md.
Every face rendered on one sheet: plate 27
(references/images/27-font-library.png).

## Type kits (pick ONE per series: controls.json `type_kit`, copied into every lettering layout)

| Kit | Speech | Whisper / thought | Shout | Caption | System window | SFX | Use for |
|---|---|---|---|---|---|---|---|
| comic-caps (default) | Kalam Bold in CAPITALS | Kalam | Kalam Bold at 1.25x | Noto Sans 650 | Chakra Petch Bold on a dark window | Bangers | the owner's pick (GitHub issue #14); every genre unless the brief asks for another voice |
| bold-caps | Balsamiq Sans Bold in CAPITALS | Balsamiq Sans Bold Italic | Balsamiq Sans Bold | Noto Sans 650 | Chakra Petch Bold | Bangers | a rounder, printed capital look |
| comic-mixed | Shantell Sans wght 600 | Shantell Sans Italic 560 | Shantell Sans 800 | Noto Sans 650 | Chakra Petch Bold | Bangers | a softer mixed-case romance or slice of life |
| hand | Patrick Hand | Comic Neue Italic / Caveat | Kalam Bold | Kalam | Chakra Petch SemiBold | Bangers | gentle gag and diary strips |
| classic | Comic Neue Bold | Comic Neue Italic | Comic Neue Bold | Source Serif 4 SemiBold | Comic Neue Bold | Bangers | the v1.5.0 look, kept for old series |
| bn-comic (Bangla) | Atma SemiBold | Atma | Atma Bold | Hind Siliguri SemiBold | Hind Siliguri Bold | Baloo Da 2 ExtraBold | all Bangla story text (needs Pillow with raqm) |

A series may swap one role with `"fonts": {"role": "font-id"}`; one
line may set `"font"`. The engine fails an unknown font, a font with no
licence file, and Bangla text in a Latin face.

Sizes at the 800px canvas: dialogue default 44 px, a 33 px cap (floor
34; Bangla default 38, floor 36), shout 46-60, caption 38 (floor 34),
SFX 72 by default (floor 40), peak 100-170. Line pitch is 1.62x the
cap height for Latin kits (the real median is about 1.6).

Never mix kits mid-episode (the validator fails TYPE-KIT-MIXED). The
phone proof at 390px decides, and you open it before anything is
delivered (`letter.py verify`).
