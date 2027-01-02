# Bangla lettering (side feature, compact)

For Bangla-language webtoons. Same nano-default geometry; script
rules below adapt sizes/padding. Bangla pipeline is native, never
word-for-word translation, never Roman Banglish as main text.
English words that a speaker would really say stay in English
script inside Bangla dialogue; where the series LOCK sets
`zero_latin_headline: true`, headlines/captions carry zero Latin
letters (numbers in Bangla digits ০১২৩৪৫৬৭৮৯).

## Fonts (licence-checked 2026-12-31, bundled since v1.4)

All SIL OFL 1.1, bundled in `assets/fonts/` with each licence file
beside the font (hindsiliguri, notosansbengali, balooda2).
`scripts/letter.py` loads them itself when a line holds Bangla
text; name them in the LOCK with their licence.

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

Bangla reads smaller than Latin at the same px, so every Bangla
line sits one step up. The engine enforces the floors: dialogue
and captions at least 36px, SFX at least 44px (TEXT-TOO-SMALL).
Line height is the Bangla font's own ascent + descent (about 1.8x
the size for Hind Siliguri, above the 1.45-1.6 minimum that matras
and below-base signs need). Balloons are fitted wider than Latin:
every line's corners keep 30px side / 20px vertical clearance
inside the oval (Latin 22/16), which measures 50px+ at the sides.
Keep lines short (about 14-18 Bangla characters).

## Dialogue, caption, SFX

- Native spoken Bangla, short lines, one idea per bubble; register
  (তুমি/আপনি/তুই) consistent per relationship, locked in voice cards.
- Captions hug the panel they narrate like every caption
  (references/lettering-law.md); time/place in Bangla (রাত ৩টা,
  ঢাকা) when zero-Latin is locked.
- SFX in Bangla script inside the panel beside its source: ধুম,
  টক টক, ঝমঝম, খটখট, হুশ. Latin SFX only if the LOCK says so.
  Lowercase/uppercase rules for SFX apply to Latin SFX only.
- Validator: `lettering.script: "bengali"` requires a known
  Bangla-capable named font for dialogue and caption faces, each
  with licence + checked_date like every font lock.
- Proof plate 21 shows Bangla lettering at phone width.
