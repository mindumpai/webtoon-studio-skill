# Font library (v1.5.1)

Every face here is bundled in `assets/fonts/` with its licence file
beside it and is free for commercial and monetised use (SIL Open Font
License 1.1; Luckiest Guy is Apache 2.0). Sources and copyright lines
are in CREDITS.md. Plate 27 renders the same line in every face: look
at it before you choose. Pick by role and by what the series brief
asks for, never by guessing a name. The engine fails any font id not
in this table (FONT-UNKNOWN), a font whose licence file is missing
(FONT-LICENCE-MISSING), and Bangla text in a Latin face or Latin text
in a Bangla face (FONT-SCRIPT-MISMATCH).

## How to choose

1. Keep the default kit `comic-caps` (Kalam Bold in capitals: the
   owner's A/B/C pick in GitHub issue #14) unless the series brief
   asks for another voice. Lock ONE kit per series in controls.json
   `type_kit` and in every layout (TYPE-KIT-MIXED fails a mix).
2. To change one role for the whole series, set `"fonts": {"role":
   "font-id"}` in controls.json and every layout, for example
   `{"dialogue": "patrick-hand"}` for a gentler slice-of-life voice,
   `{"shout": "luckiest-guy"}` for a loud action series, or
   `{"bn-dialogue": "hind-siliguri-semibold"}` for a cleaner Bangla
   voice. Roles: dialogue, shout, whisper, thought, caption, system,
   sfx, title, and the same with `bn-` in front for Bangla lines.
3. One line may set `"font"` (a robot, a letter read aloud, a ghost).
   Use it rarely: a reader learns one voice per character.
4. Dialogue and caption never share a face: the reader must tell a
   voice from a narrator at a glance.
5. After any change, letter one segment and OPEN the phone proof. If a
   face reads thin or crowded at 390px, go back to the default.

Genre leanings (a starting point, not a rule; the owner's default
still wins unless the brief asks): romance and slice of life read
softer in `patrick-hand` or `comic-mixed`; comedy suits
`gloria-hallelujah` or `gaegu-bold`; action, fantasy and thriller
stay in capitals (`comic-caps`, `bold-caps`); horror whispers in
`shadows-into-light` or `caveat`; system windows and game UI use
`chakra-petch-bold`.

## Kits

| Kit | Case | Dialogue | Whisper | Caption | System | SFX |
|---|---|---|---|---|---|---|
| `comic-caps` | upper | kalam-bold | kalam | noto-sans | chakra-petch-bold | bangers |
| `bold-caps` | upper | balsamiq-bold | balsamiq-bold-italic | noto-sans | chakra-petch-bold | bangers |
| `comic-mixed` | as typed | shantell | shantell-italic | noto-sans | chakra-petch-bold | bangers |
| `hand` | as typed | patrick-hand | comic-neue-italic | kalam | chakra-petch | bangers |
| `classic` | as typed | comic-neue-bold | comic-neue-italic | source-serif | comic-neue-bold | bangers |
| `bn-comic` | as typed | atma-semibold | atma | hind-siliguri-semibold | hind-siliguri-bold | baloo-da2-heavy |

## Every face

| Font id | Roles | Script | File | Licence |
|---|---|---|---|---|
| `kalam-bold` | dialogue, shout, title | latin | kalam/Kalam-Bold.ttf | SIL OFL 1.1 |
| `kalam` | whisper, thought, caption | latin | kalam/Kalam-Regular.ttf | SIL OFL 1.1 |
| `patrick-hand` | dialogue, whisper, thought | latin | patrickhand/PatrickHand-Regular.ttf | SIL OFL 1.1 |
| `comic-neue-bold` | dialogue, shout | latin | comicneue/ComicNeue-Bold.ttf | SIL OFL 1.1 |
| `comic-neue-italic` | whisper, thought | latin | comicneue/ComicNeue-Italic.ttf | SIL OFL 1.1 |
| `balsamiq-bold` | dialogue, shout | latin | balsamiqsans/BalsamiqSans-Bold.ttf | SIL OFL 1.1 |
| `balsamiq-bold-italic` | whisper, thought | latin | balsamiqsans/BalsamiqSans-BoldItalic.ttf | SIL OFL 1.1 |
| `shantell` | dialogue | latin | shantellsans/ShantellSans.ttf | SIL OFL 1.1 |
| `shantell-heavy` | shout | latin | shantellsans/ShantellSans.ttf | SIL OFL 1.1 |
| `shantell-italic` | whisper, thought | latin | shantellsans/ShantellSans-Italic.ttf | SIL OFL 1.1 |
| `architects-daughter` | dialogue, whisper, thought | latin | architectsdaughter/ArchitectsDaughter-Regular.ttf | SIL OFL 1.1 |
| `gloria-hallelujah` | dialogue, thought | latin | gloriahallelujah/GloriaHallelujah.ttf | SIL OFL 1.1 |
| `neucha` | dialogue, caption, whisper | latin | neucha/Neucha.ttf | SIL OFL 1.1 |
| `gaegu-bold` | dialogue, shout | latin | gaegu/Gaegu-Bold.ttf | SIL OFL 1.1 |
| `gaegu` | whisper, thought | latin | gaegu/Gaegu-Regular.ttf | SIL OFL 1.1 |
| `caveat` | thought, whisper, caption | latin | caveat/Caveat.ttf | SIL OFL 1.1 |
| `shadows-into-light` | thought, whisper | latin | shadowsintolight/ShadowsIntoLight.ttf | SIL OFL 1.1 |
| `noto-sans` | caption, system | latin | notosans/NotoSans.ttf | SIL OFL 1.1 |
| `source-serif` | caption | latin | sourceserif4/SourceSerif4.ttf | SIL OFL 1.1 |
| `chakra-petch-bold` | system, title | latin | chakrapetch/ChakraPetch-Bold.ttf | SIL OFL 1.1 |
| `chakra-petch` | system, caption | latin | chakrapetch/ChakraPetch-SemiBold.ttf | SIL OFL 1.1 |
| `bangers` | sfx, title, shout | latin | bangers/Bangers-Regular.ttf | SIL OFL 1.1 |
| `luckiest-guy` | sfx, title, shout | latin | luckiestguy/LuckiestGuy-Regular.ttf | Apache 2.0 |
| `baloo2-heavy` | sfx, title, shout | latin | baloo2/Baloo2.ttf | SIL OFL 1.1 |
| `atma-semibold` | bn-dialogue | bengali | atma/Atma-SemiBold.ttf | SIL OFL 1.1 |
| `atma-bold` | bn-dialogue, bn-shout | bengali | atma/Atma-Bold.ttf | SIL OFL 1.1 |
| `atma` | bn-whisper, bn-thought | bengali | atma/Atma-Regular.ttf | SIL OFL 1.1 |
| `hind-siliguri-semibold` | bn-dialogue, bn-caption | bengali | hindsiliguri/HindSiliguri-SemiBold.ttf | SIL OFL 1.1 |
| `hind-siliguri-bold` | bn-shout, bn-system, bn-caption | bengali | hindsiliguri/HindSiliguri-Bold.ttf | SIL OFL 1.1 |
| `noto-sans-bengali` | bn-caption, bn-system, bn-dialogue | bengali | notosansbengali/NotoSansBengali.ttf | SIL OFL 1.1 |
| `baloo-da2-heavy` | bn-sfx, bn-shout, bn-title | bengali | balooda2/BalooDa2.ttf | SIL OFL 1.1 |
| `galada` | bn-sfx, bn-title | bengali | galada/Galada-Regular.ttf | SIL OFL 1.1 |

## Adding a face

Only a font whose licence allows commercial use and embedding in
images (OFL, Apache 2.0, or similar): never one marked free for
personal use only. Put it in `assets/fonts/<name>/` with its licence
file, add a line to `FONT_LIBRARY` in `scripts/lettering_core.py` with
its script and roles, add it to CREDITS.md and to plate 27
(`references/images/make_plates.py` fails if a library face is missing
from the plate), and run the tests.
