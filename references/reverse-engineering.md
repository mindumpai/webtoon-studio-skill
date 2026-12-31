# Reverse-engineer a reference (image / episode / link / video)

Adapted method from rea_video + design_reverse_engineering skills
(qualities/tokens, never copy IP). Goal: extract every webtoon
decision so an agent adapts ideas, not imagines slop.

## Rights gate first
Own work / licence-safe: extract freely. Published webtoon/video:
study structure only, store notes + measurements, never bundle
their panels, characters, dialogue, logo, or exact layout clone.
Record source, date, rights basis in the extraction file.

## Workflow
1. Get real source: image file, episode segments, download, or
   video frames (`scripts/re_extract.py --frames` via ffmpeg if
   present). Link only: fetch text/screenshots through browser
   agent; never invent unseen panels.
2. Run `python3 scripts/re_extract.py <image> --out extraction.json`:
   size, palette tokens (sampled hex), white-gutter row bands
   (panel split candidates), contact sheet. OCR only if tesseract
   installed; otherwise text fields stay MANUAL, never guessed.
3. Fill templates/re-extraction.md per panel: design theme,
   rendering/palette/line, character positions + face size,
   camera/shot, transition in/out, reaction beats, situation
   explanation means (shown / caption / dialogue / SFX),
   narration system + beat match, bubble shape/placement/tail,
   font roles/sizes, panel rhythm (heights/gaps), story beat
   cause link. Label verified / sampled / inferred.
4. Adapt list: what to take (structure, rhythm, register system),
   what NOT to take (IP, characters, dialogue, flaws in plate 22).
5. Store extraction beside the series; LOCK sheet cites it.
