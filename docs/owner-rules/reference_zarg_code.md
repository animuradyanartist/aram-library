---
name: zarg-code-location
description: "Where Zarg's real source code is and what Aram's post pipeline already does (as of 2026-11-28), so nothing is rebuilt"
metadata:
  node_type: memory
  type: reference
  originSessionId: 96bdeb2c-ab97-4554-b177-0c6f1b9c72e7
  modified: 2026-11-28T09:00:20.119Z
---

Zarg's code is NOT on this Mac's project folder and NOT in the owner's GitHub. It is the repo `artshamtsyan/zarg-demo` (DINNO side). The linked session "Zarg: գրանցված օգտատիրոջ հաշվի դիզայն" (`local_66b9ce33-1d6b-4e5a-90b6-38a5c5afb3ac`) can read it; ask that session rather than guessing from zarg.am or from the canvas designs.

Aram's post pipeline as that session read it at HEAD 05af779 on 2026-11-28 (its report, not verified by me, and not observed in a live account):
- Brand: three colours + one of three looks (handmade, minimal, bold) + logo, auto-read from the Instagram picture or site (`lib/brand.ts`, `lib/brandExtract.ts`, `BrandPage.tsx`).
- Post styles: up to 8 named styles learned from up to 5 screenshots of the owner's own posts (`lib/postStyles.ts`).
- Photo library: up to 40 owner photos, each described once by a vision model (`lib/aramPhotos.ts`).
- Picture: 1080×1350 PNG drawn by code (`lib/postImage.tsx`, `/api/post-image/<id>`): headline + first sentence, brand colours, logo; variants quote card, list card, own-background card, photo card. Since 28 Nov an optional AI-drawn backdrop (`lib/creative/backdrops.ts`, flag `ZARG_BACKDROPS`).
- Delivery: nothing is auto-published (no Meta publish permission). Telegram draft with buttons, or the account; owner copies text and saves the picture.
- Fixed timing: weekly batch Monday 10:00 Yerevan, or daily mode (flag `OWNER_DAILY`).

**How to apply:** new post templates should extend `lib/postImage.tsx` and the three looks, not be built as a separate system. Before proposing a Zarg feature, ask the linked session whether the code already has it ([[fetch-before-inspecting]] applies in spirit).
