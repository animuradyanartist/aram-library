---
name: headline-line-spacing
description: Armenian display-font headlines in posts need generous line spacing and only marks the font really has
metadata:
  node_type: memory
  type: feedback
  originSessionId: 96bdeb2c-ab97-4554-b177-0c6f1b9c72e7
  modified: 2026-11-28T16:21:25.956Z
---

In post designs, multi-line headlines must have clear space between lines; lines and punctuation marks must never touch.

**Why:** on 2026-11-28 the owner rejected the RestoHub posts: "բոլոր տեղերում տողերի մեջ չկա հեռավորություն, իրար մեջ մտած են" and flagged the marks/letters. I had set display fonts at line-height 0.92–1.08, and marks missing from a font (e.g. "՞" in Bebas) came from a fallback font and floated.

On 2026-11-29 she then said my fix overshot: "հիմա տողերի միջև շատ տեղ ես թողել, պահի միջինը, ոչ իրար մեջ լինի ոչ իրարից շատ հեռու".

**How to apply:** use the MIDDLE line-height in Aram's packages: Bebas 1.00, Artsakh 1.05, Noto 1.08, ArmBahamas 1.10, Armenian Olive 1.16 (set in `aram-library/variants/build.py`); giant two-line poster headlines in Bebas go a little tighter (about 1.0 after the script's bump). Do not go back to the tight values (0.92–1.08) or up to the loose ones (1.08–1.24). Before using a mark in a display font, check the font has it (fontTools cmap); otherwise rephrase. After widening, look at the render: text can slide onto pictures and `check.mjs` does not catch that. English words in headlines (owner, same day: "պետք է մաքսիմալ մոտ ֆոնտ գտնենք անգլերենի համար"): every Armenian display font gets a matched Latin partner, never a random fallback. Chosen by side-by-side specimen: Armenian Olive → Train One 100 % (olive's own thin Latin switched off by unicode-range), Artsakh → Squada One at 122 %, Bebas and ArmBahamas use their own Latin; English is uppercased in the caps-only fonts. Table is in `aram-library/guide/ARAM-GUIDE.md`. For a new Armenian font, repeat the specimen comparison first. Related: [[aram-illustration-packs]], [[aram-package-font-stays]].
