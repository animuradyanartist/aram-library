---
name: mygift
description: Make Instagram posts for MyGift (Ameriabank's e-gifting inside MyAmeria). Holds the product facts with sources, the brand's own look, photos rule and owner verdicts. Use within the one workflow (AGENTS.md, kit/aram_flow.py).
---

# MyGift: brand skill

Entry: `AGENTS.md` → `WORKFLOW.md`. Research: `docs/plans/mygift-research.md`. Plan draft: `docs/plans/mygift-plan.md`. Onboarded 9 Dec 2026.

## Facts (from MyGift's and Ameriabank's own captions; date = the post)
- MyGift is in Ameriabank's MyAmeria app → Apps → MyGift (3 Apr, 2 Oct 2026).
- Amount 3,000 – 100,000 ֏ (3 Apr 2026). Up to 5 brands of 150+ (6 Jun, 3 Apr; autumn posts: «մինչև 5 բրենդ»).
- 7 occasions: birthday, wedding, thanks, family, romantic moment, holiday, «Հենց այնպես» (25 Sep, 26 Jun).
- Card colour, ready greeting texts, a photo or video attached (25 Sep). The link goes by any messenger or e-mail; the recipient pays by QR at the chosen outlets; active for one year (25 Sep).
- Can be sent from anywhere to someone in Armenia (8 Oct, 5 Nov).
- ENDED, never present as current: 1000 AMP for the first 50 (Sep–Oct), Eventhub promo code (9 Oct – 7 Nov).
- UNCONFIRMED: which partner brands may be named (never show partner logos); whether the bank's legal line «ameriabank.am | 010/012 561111 / Բանկը վերահսկվում է ՀՀ ԿԲ կողմից» must be on MyGift's own posts (it is on the bank's).

## The brand's OWN look: «Ընտրությունը ներսում է» (the choice is inside)
- Concept: the gift is a CHOICE, not an object. One flat MyGift card with a bow carries it, and five empty tiles on it stand for «մինչև 5 բրենդ».
- Type: Noto Sans Armenian 800, width 100%, flush left, sentence case, 72–88 px, 2–3 lines. A sub line in 400 weight at 34–38 px. The name «MyGift» at the top left in 800, as the brand writes it.
- Colour: the logo's lime #6DCF39 (measured from a screenshot; the exact value comes from the client's logo) as the flat field. Ink #173F0E (the logo green, darkened) for type and ribbon. Card white, tiles #9ED67A (#DDF3CF was invisible at 320 px in the 9 Dec look test).
- Layout: headline in the top half on the flat field. The card in the lower half, tilted -5°, never under the type.
- Device: the engine's `giftcard` (kit/make.py). Tiles are always blank, never real logos.
- Photos (stock, owner's yes 9 Dec 2026): only as an inset showing an occasion (a dinner table, a wedding cake, a classroom, a living room), never as a MyGift customer or partner.
- Carousel: cover = the closed card with the question. Inner slides = the card step by step (occasion → amount → brands → link). Last = «MyAmeria → Apps → MyGift».
- Never: phone mock-ups, gradients, stock people with boxes, partner logos, ended promotions, giant type.
- Distinct from: Ket (photo + centred serif), Nish (thin condensed sans + survey lines), RS (light spaced serif caps), AS (heavy sans in a before/after band on photos), Getap (hand-drawn route), Kapan (drawing title block), GoTravel (boarding pass, Bahamas). MyGift is the only brand on a flat lime field with a drawn object carrying the idea.

## Owner verdicts
- 9 Dec 2026: «Yes, 29 is enough» (O1 with all 29 posts). «use ara stocki nkarner» (stock photos allowed).
