# Field values (generated: do not edit by hand)

Every allowed value below is read from the code that checks it (`scripts/field_values.py` writes this page; a test fails when the page and the code disagree). Use these exact spellings.

## Lettering layout (`lettering/NN.layout.json`, `scripts/letter.py`)

| Field | Allowed values | Notes |
|---|---|---|
| item `kind` | `bubble`, `caption`, `sfx` | one line of the script per item |
| item `register` | `speech`, `vote`, `whisper`, `shout`, `thought`, `system`, `device`, `despair`, `urgent-thought`, `tremble`, `electric`, `flashback`, `fuzzy-thought` | aliases: `quiet-thought=thought`, `weak=whisper`; locked only by the series: `despair`, `urgent-thought` |
| item `place` | `inside` (default), `gutter-above` | `gutter-above` needs layout `gutter_balloons: true` |
| item `join_prev` | `true` | second of two lines of one speaker in one panel |
| bubble `shape` / layout `balloon_shape` | `oval`, `box`, `rect`, `pill`, `cushion`, `cut` | plain talk only (`speech`, `vote`, `device`); other registers keep their shape (SHAPE-LOCKED) |
| item `cont` | `true` | a later piece of one chained line (`letter.py chain`); the script keeps the whole line |
| item `caption_style` | `box-inside`, `bare-inside`, `bare-above`, `bare-below` | alias `capsule` = `box-inside` |
| item `font` / layout `fonts` values | `kalam-bold`, `kalam`, `patrick-hand`, `comic-neue-bold`, `comic-neue-italic`, `balsamiq-bold`, `balsamiq-bold-italic`, `shantell`, `shantell-heavy`, `shantell-italic`, `architects-daughter`, `gloria-hallelujah`, `neucha`, `gaegu-bold`, `gaegu`, `caveat`, `shadows-into-light`, `noto-sans`, `source-serif`, `chakra-petch-bold`, `chakra-petch`, `bangers`, `luckiest-guy`, `baloo2-heavy`, `atma-semibold`, `atma-bold`, `atma`, `hind-siliguri-semibold`, `hind-siliguri-bold`, `noto-sans-bengali`, `baloo-da2-heavy`, `galada` | references/font-library.md |
| layout `fonts` keys (roles) | `dialogue`, `shout`, `whisper`, `thought`, `caption`, `system`, `sfx`, `title`, `bn-dialogue`, `bn-shout`, `bn-whisper`, `bn-thought`, `bn-caption`, `bn-system`, `bn-sfx`, `bn-title` | |
| layout `type_kit` | `comic-caps`, `bold-caps`, `comic-mixed`, `hand`, `classic`, `bn-comic` | one per series |
| SFX `angle` | -35 to 35 degrees | default -10 |
| SFX `source` | a face `who` or keep_clear `what` in the same panel | required |
| panel `gap_intent` | `breath (207-326)`, `contemplation (327-599)`, `pause (550-700)`, `reveal (600-1100)`, `scene (600-1000)` | bands in px at 800 |
| panel `tilt_deg` | -8 to 8 | type E lean; letters keep inside the leaning frame |
| fill tint `fill` | `[r, g, b]`, luminance 0.72+ | pale only |
| layout `balloon_look` / bubble `look` | `borderless`, `classic`, `cool`, `dark`, `fire`, `ghost`, `glow`, `gradient`, `grey`, `ice`, `impact`, `ink`, `neon`, `pop`, `retro`, `royal`, `sepia`, `soft`, `tint`, `toxic`, `veil`, `warm` | system lines are always `neon`, despair lines `dark`; references/lettering-looks.md |
| layout `caption_look` / caption `look` | `bar`, `clean`, `dark`, `float`, `float-dark`, `night`, `paper`, `sepia` | default `paper` |
| layout `speaker_fills` | `{speaker: [r, g, b]}` | pale tint per speaker, used by the classic, soft, borderless, tint and veil looks |

## Segment plan (`segment-plan.json`, `scripts/validate.py`)

| Field | Allowed values |
|---|---|
| panel type (geometry bands w x h at 800) | `A (400-560 x 90-180)`, `B (560-700 x 350-700)`, `C (800-800 x 600-950)`, `D (380-560 x 300-600)`, `E (560-800 x 500-850)`, `F (800-800 x 1150-1500)`, `G (560-800 x 500-950)`, `H (0-0 x 0-0)` |
| `gap` kinds | `beat (120-206)`, `breath (207-326)`, `contemplation (327-599)`, `continuous (30-50)`, `cut (67-119)`, `normal (300-550)`, `pause (550-700)`, `quick (120-200)`, `reveal (600-1100)`, `scene (600-1000)` |
| caption mode (series lock) | `box-inside`, `bare-gutter`, `capsule` |
| caption placement by mode | box-inside: `in-panel-corner`, `in-panel-center`; bare-gutter: `gutter-above`, `gutter-below`; capsule: `gutter-above`, `gutter-below`, `in-panel-corner` |
| caption `kind` | `clock`, `law`, `narration`, `place`, `time` |
| bubble `type` (shape) | `angular`, `black-fuzzy`, `dashed`, `fuzzy-cloud`, `jagged`, `oval`, `scalloped-cloud`, `spike-rim`, `system-oval`, `vote-oval`, `wavy`, `zigzag` |
| bubble placement (in panel) | `in-panel-bottom`, `in-panel-left`, `in-panel-right`, `in-panel-top` |
| gutter placements (refused unless locked) | `gutter`, `gutter-above`, `gutter-below`, `straddle-top`, `white`, `white-before` |
| `bubble_space.zone` | `lower-left`, `lower-right`, `none`, `top-center`, `top-left`, `top-right`, `upper-left`, `upper-right`, `white-gutter` |
| SFX size band | `medium (56-90)`, `peak (100-170)`, `small (34-52)` |
| `lettering_mode` | `integrated-in-art`, `text-free-post` |
| production stage | `batch`, `episode`, `plan`, `sample`, `scaling` |
| character view in a reference selection | `back`, `close-face`, `front`, `full-body`, `side`, `three-quarter` |
| ending type | `danger`, `dilemma`, `emotional`, `interrupted`, `revelation`, `soft`, `twist` |
| style lock | `anime`, `cel`, `chibi`, `cinematic`, `flat`, `manhwa`, `minimal`, `painterly` |
| medium | `animation`, `scroll`, `video` |
| form preset | `a-h-scroll`, `sqquishy-a-h`, `borderless-cinematic` |
| setting profile | `contemporary`, `dystopian`, `fantasy`, `historical`, `mythic`, `sci-fi`, `slice-world` |
| place state fields | `time`, `weather`, `damage`, `props`, `crowd`, `layout` |

## Episode metadata (`metadata.json`)

| Field | Allowed values |
|---|---|
| `status` (one step at a time) | `draft` -> `story-locked` -> `sample` -> `generated` -> `audited` -> `approved` -> `published` |
| `revision_log` entry | object `{date, from_status, to_status, by, note}`; each step moves one status forward (or stays); a new draft may start with an empty list `[]` |
| `audit_status` | starts with `not audited`, `pass` or `fail` |
| `publish_status` | starts with `unpublished`, `published` or `scheduled` |
| `render_proof` | `{phone, tablet, desktop, review}` image paths (390 / 768 / 1280 px wide) and `proof-review.json` beside them |
| `skill_version` | `1.1.0`, `1.1.1`, `1.2.0`, `1.3.0`, `1.4.0`, `1.4.1`, `1.5.0`, `1.5.1`, `1.6.0` |

## Series controls (`controls.json`, `scripts/controls.py`)

| Control | Allowed values |
|---|---|
| `audience` | `adult`, `all-ages`, `kids`, `teen`, `young-adult` |
| `background` | `detailed`, `mood-only`, `simplified` |
| `camera` | `balanced`, `close-led`, `wide-led` |
| `character_design` | `chibi`, `creature`, `realistic`, `stylised` |
| `density` | `dense`, `light`, `medium` |
| `dialogue` | `natural`, `sparse`, `talky` |
| `ending` | `danger`, `dilemma`, `emotional`, `interrupted`, `revelation`, `soft`, `twist` |
| `form` | `a-h-scroll`, `borderless-cinematic` |
| `language` | `bn`, `en` |
| `length` | `full-story`, `indie`, `long-drama`, `short`, `standard` |
| `lettering` | `custom`, `nano-default` |
| `narration` | `none`, `sparse`, `voice` |
| `pacing` | `fast`, `medium`, `slow-burn` |
| `rating` | `all-ages`, `mature`, `teen` |
| `rendering` | `cel`, `cinematic`, `flat`, `lineart-tone`, `painterly`, `soft-cel` |
| `style` | `anime`, `cel`, `chibi`, `cinematic`, `flat`, `manhwa`, `minimal`, `painterly` |
| `tone` | `absurd`, `bittersweet`, `dark`, `eerie`, `epic`, `light`, `tense`, `warm`, `wholesome` |
| `type_kit` | `comic-caps`, `bold-caps`, `comic-mixed`, `hand`, `classic`, `bn-comic` |
| `fonts` | `{role: font id}` (roles and ids above) |
| `gutter_balloons` | `true`, `false` |
| `balloon_look` | `classic`, `soft`, `borderless`, `tint`, `gradient`, `ink`, `grey`, `retro`, `pop` (series looks; the others are for single lines) |
| `caption_look` | `bar`, `clean`, `dark`, `float`, `float-dark`, `night`, `paper`, `sepia` |
| `palette` | a short description in words |
| `content` | a short description in words |
