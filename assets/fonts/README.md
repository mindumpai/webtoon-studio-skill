# Bundled fonts (use these, do not search around)

All SIL Open Font License 1.1, downloaded from github.com/google/fonts
(ofl/): the first eight on 2026-12-31, Shantell Sans, Atma, Chakra
Petch, Galada, Noto Sans and Balsamiq Sans on 2027-01-02. The licence file sits beside
each family. OFL allows use, embedding in images, and redistribution
with the licence; do not sell the font files alone or rename
derivatives.

## Type kits (pick ONE per series: controls.json `type_kit`, copied into every lettering layout)

The engine (`scripts/lettering_core.py` TYPE_KITS) letters every role
from the kit. The kits come from nine measured real episodes
(references/real-webtoon-typography.md): speech and captions use two
different faces, system windows a third, shouts a heavier weight.

| Kit | Speech | Whisper / thought | Shout | Caption | System window | SFX | Use for |
|---|---|---|---|---|---|---|---|
| comic-mixed | Shantell Sans wght 600, informality 55 | Shantell Sans Italic 560 | Shantell Sans 800 | Noto Sans 600 | Chakra Petch Bold on a dark window | Bangers | romance, drama, slice of life, comedy, mystery |
| comic-caps (default, English) | Balsamiq Sans Bold in CAPITALS | Balsamiq Sans Bold Italic | Balsamiq Sans Bold at 1.25x | Noto Sans 650 | Chakra Petch Bold on a dark window | Bangers | the professional English webtoon look; every genre unless mixed case is chosen |
| hand | Patrick Hand | Comic Neue Italic | Kalam Bold | Kalam | Chakra Petch SemiBold | Bangers | gentle gag and diary strips |
| classic | Comic Neue Bold | Comic Neue Italic | Comic Neue Bold | Source Serif 4 SemiBold | Comic Neue Bold | Bangers | the v1.5.0 look, kept for old series |
| bn-comic (Bangla) | Atma SemiBold | Atma Regular | Atma Bold | Hind Siliguri SemiBold | Hind Siliguri Bold | Baloo Da 2 ExtraBold | all Bangla story text (needs Pillow with raqm) |

Sizes at the 800px canvas: dialogue default 42 px, a 31 px cap (floor 34; Bangla default 38, floor 36),
shout 46-60, caption 34-42, SFX small 40-52, medium 56-90, peak
100-170. Line pitch is 1.62x the cap height for Latin kits (the real
median is about 1.6). Galada (Bangla display) and the Noto Sans Bengali
body face are bundled for custom SFX and long Bangla captions.

Never mix kits mid-episode (the validator fails TYPE-KIT-MIXED). The
phone proof at 390px decides.
