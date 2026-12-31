# Resource library: legally usable, verified, use-don't-copy

Checked 2026-12-31. Recheck licence and terms before commercial use;
a link here is a lead, not a rights pass. Log every asset actually
used in the per-episode asset manifest (source, licence, date).
The locked dialogue font is an asset too: named font + fallback +
allowlisted licence spellings for both faces below (default source
Google Fonts OFL families), checked date recorded in the
LOCK sheet and plan before batch.

## Platform and format (official)
- WEBTOON CANVAS specs via Clip Studio guide: 800x1280 slices,
  spacing, phone preview. https://tips.clip-studio.com/en-us/articles/7417
- Clip Studio webtoon page guide (workspace, canvas, materials).
  https://www.clipstudio.net/how-to-draw/archives/172579

## Free tools (official docs)
- Krita animation + storyboard docker (frame-by-frame, free).
  https://docs.krita.org/en/reference_manual/dockers/storyboard_docker.html
- OpenToonz: only official sites are opentoonz.github.io and its
  GitHub repo; avoid other download domains.

## Public-domain story sources
- Project Gutenberg science-fiction and fantasy shelf; public domain
  in the USA, check your country and translation rights.
  https://www.gutenberg.org/ebooks/bookshelf/638

## Images and reference (check per item)
- Smithsonian Open Access: CC0 items usable commercially, no
  attribution required; non-CC0 items restricted, trademarks excluded.
  https://www.si.edu/openaccess/faq
- NASA media: generally not copyrighted in the US; logos/insignia are
  not public domain, no implied endorsement, third-party items marked.
  https://www.nasa.gov/nasa-brand-center/merchandise-approvals/

## Exact licence spellings for the publish gate

The validator matches the whole licence string, not a token inside
it: "Fake CC0 Trust Me", "not CC0", and "CC0 revoked" all fail.
Write exactly one of these (case does not matter), with a version
only where shown: `CC0` / `CC0 1.0`, `CC BY` / `CC BY 4.0`,
`CC BY-SA` / `CC BY-SA 4.0`, `OFL` / `SIL OFL 1.1`,
`MIT License`, `Apache License 2.0` (or `Apache 2.0`),
`public domain`, `Pexels` / `Pexels License`,
`Clip Studio Assets` / `Clip Studio Assets terms`,
`Blambot indie` / `Blambot indie licence`,
`Wapopo` / `Wapopo export terms`,
`NASA media` / `NASA media use guidelines`,
`original` / `original own work`. Bare `MIT` and `Apache-2.0`
fail closed; use the full spellings above. NC, ND, and GPL-only
licences block commercial publishing.

## Licence source URLs (checked 2026-12-31)

One row per allowlisted licence: read the source, then log the
asset with its own source URL + checked date in the manifest.
Recheck before commercial use; terms change.

| Licence spelling | Source URL | Checked |
|---|---|---|
| `CC0 1.0` | https://creativecommons.org/publicdomain/zero/1.0/ | 2026-12-31 |
| `CC BY 4.0` | https://creativecommons.org/licenses/by/4.0/ | 2026-12-31 |
| `CC BY-SA 4.0` | https://creativecommons.org/licenses/by-sa/4.0/ | 2026-12-31 |
| `SIL OFL 1.1` | https://openfontlicense.org/ (font's own OFL file governs; Google Fonts families ship it) | 2026-12-31 |
| `MIT License` | https://opensource.org/license/mit | 2026-12-31 |
| `Apache License 2.0` | https://www.apache.org/licenses/LICENSE-2.0 | 2026-12-31 |
| `Pexels License` | https://www.pexels.com/license/ | 2026-12-31 |
| `Clip Studio Assets terms` | https://assets.clip-studio.com/en-us/information/terms (per-material terms govern) | 2026-12-31 |
| `Blambot indie licence` | https://www.blambot.com/ (licence page per font governs) | 2026-12-31 |
| `Wapopo export terms` | https://www.wapopo.com/ (export terms per asset govern) | 2026-12-31 |
| `NASA media use guidelines` | https://www.nasa.gov/nasa-brand-center/merchandise-approvals/ | 2026-12-31 |
| `public domain` | per-work source (for example Project Gutenberg above); country + translation rights checked per work | 2026-12-31 |
| `original own work` | own production record in the episode manifest | 2026-12-31 |

## Boxes (structure to fill, not content to copy)
- Character box: silhouette, palette, motif, sheet, voice, flaw/wound.
- World box: rules, cost, limits, map, factions, economy, history.
- Episode box: question, change, ending, recap budget.
- Resource box: purpose, licence, verified date, used-where.
Templates for each live in `templates/`.
