# Genre, world, style, medium: four separate axes (axes owner)

Single-owner file: this file owns the setting/style/medium axes
only. Genre density/ending is owned by adaptive-genre-profiles.md;
rendering and lettering rules by
design-structure-lettering-writing.md; conflicts follow the ONE
governing order in SKILL.md.

A series is not one label. Lock four axes at intake in the LOCK
sheet, because each controls different checks and mixing them is
how a fantasy plan gets judged as drama and passes with no world
rules. Style is one lock per series: painterly or cinematic is a
lock choice made before the sample, never drift or a mid-episode
patch.

| Axis | Field | Values | Controls |
|---|---|---|---|
| Genre | `genre_profile` | romance action comedy horror drama slice fantasy sci-fi anime animation thriller mystery | ending, silent ratio, dialogue load |
| Setting | `setting_profile` | fantasy sci-fi contemporary historical mythic dystopian slice-world | world rules, exposition |
| Style | `style_lock` | anime manhwa flat painterly cel chibi cinematic minimal | rendering, forbidden drift |
| Medium | `medium` | scroll animation video | panels vs shots/timing |

Secondary flavours go in `secondary_profiles`; primary is the promise
of title, cover, and episode 1.

## Fantasy
Magic needs rules, cost, limits (`world_profile`), because unlimited
magic deletes stakes. Show the rule in action before explaining it.
Creatures/factions get sheets like cast. Forbidden: new power invented
to escape a corner, lore dump before a want.

## Sci-fi
Tech is magic with invoices: what it does, what it costs, what breaks.
UI/holograms show shapes, never unscripted pseudo-text. One
speculative change, explored deeply, beats ten gadgets. Verify real
science claims in the source ledger; invented tech is labelled
invented-fiction.

## Action
Geography first: who is where, exits, screen direction held across the
exchange. Cause, impact, consequence, reaction are separate panels.
Power beats carry cost and state change. Recovery pause after the
decisive blow, because constant impact reads as noise.

## Anime (style, not only genre)
Cel shading, expressive eyes, speed lines, chibi beats are a style
lock; the story genre still needs its own profile (anime romance,
anime action). Do not copy a studio's signature designs.

## Animation (medium)
Panels do not validate motion. `animation_shots` carry duration,
action, camera; key poses, squash/stretch, lip-sync phonemes, and
timing live in the clip plan. Animatic is timing proof, never final.

## Thriller / mystery
Fair-play clues: the reader saw the clue before the reveal. Dread from
a wrong detail in an ordinary place, not shock alone.
