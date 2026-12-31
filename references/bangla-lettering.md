# Bangla lettering (side feature, compact)

For Bangla-language webtoons. Same nano-default geometry; script
rules below adapt sizes/padding. Bangla pipeline is native, never
word-for-word translation, never Roman Banglish as main text.
English words that a speaker would really say stay in English
script inside Bangla dialogue; where the series LOCK sets
`zero_latin_headline: true`, headlines/captions carry zero Latin
letters (numbers in Bangla digits ০১২৩৪৫৬৭৮৯).

## Fonts (licence-checked 2026-12-31, not bundled)

All SIL OFL 1.1 via Google Fonts; name + source + fallback in the
LOCK, font files are not bundled in this skill (OFL allows
bundling with licence kept alongside; we choose not to).

| Use | Font | Source | Fallback |
|---|---|---|---|
| Dialogue | Hind Siliguri Medium/SemiBold | Google Fonts, Indian Type Foundry | Noto Sans Bengali |
| Caption/narration | Noto Sans Bengali / Noto Serif Bengali | Google Fonts | Hind Siliguri |
| Display/SFX/headline | Baloo Da 2 ExtraBold, Anek Bangla Bold | Google Fonts, Ek Type | Hind Siliguri Bold |

Avoid Nikosh/Kalpurush/SolaimanLipi for publishable work unless
their licence is verified for the exact use; "free download" is
not a licence.

## Shaping (যুক্তাক্ষর + matra)

- Render with a real shaping engine (HarfBuzz/Pango/browser/
  Pillow libraqm). Never place glyphs letter by letter; conjuncts
  (ক্ষ, স্ত্র, বৃ) and matra vowel signs break silently.
- Proof words before batch: ক্ষত্রিয়, স্ত্রী, বৃষ্টি, স্বপ্ন,
  কৃষ্ণ, ঐশ্বর্য. Any broken conjunct or dotted-circle = wrong
  font/engine, stop.
- Unicode NFC text only; no Bijoy/ANSI encoding anywhere.

## Sizes at 800px master (390px phone)

Bangla reads smaller than Latin at the same px, so dialogue sits
one step up: dialogue 36-42, whisper 34, shout 48+, caption
34-38, SFX 40-72 by band. Line-height 1.45-1.6 (matra + below-base
signs need the air). Bubble padding wider than Latin preset:
side >= 56px, vertical >= 36px; bubbles run wider, lines shorter
(about 14-18 Bangla characters per line). No text below 34px.

## Dialogue, caption, SFX

- Native spoken Bangla, short lines, one idea per bubble; register
  (তুমি/আপনি/তুই) consistent per relationship, locked in voice cards.
- Captions bare in gutter like the preset; time/place in Bangla
  (রাত ৩টা, ঢাকা) when zero-Latin is locked.
- SFX in Bangla script on the art at the source: ধুম, টক টক,
  ঝমঝম, খটখট, হুশ. Latin SFX only if the LOCK says so.
- Validator: `lettering.script: "bengali"` requires a known
  Bangla-capable named font for dialogue and caption faces, each
  with licence + checked_date like every font lock.
- Proof plate 21 shows Bangla lettering at phone width.
