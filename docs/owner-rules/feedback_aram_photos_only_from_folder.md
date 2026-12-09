---
name: aram-photos-only-from-folder
description: Aram library posts may use only the photos the owner put in her Photos folder; the generated woman character was rejected and deleted
metadata:
  node_type: memory
  type: feedback
  originSessionId: 96bdeb2c-ab97-4554-b177-0c6f1b9c72e7
  modified: 2026-11-28T17:02:21.748Z
---

In Aram's library (packages, sample posts, brand trials) use only photos from the owner's folder `~/Downloads/Aram-library-examples/Photos`, converted into `Zarg-video/aram-library/photos/jpg` (p01–p24 as of 2026-11-28; p21–p24 are the four restaurant shots, p16–p20 were added that evening).

**Why:** on 2026-11-28 the owner wrote "նկարները օգտագործի մենակ ֆայլի միջի Photos-ից, էս աղջկա նկարներն էլ չդնես, ջնջի, ինձ դուր չի գալիս" about the Higgsfield-generated woman ("Mara") I had used in Playful and IBT posts. All her files, the old "premium photo" variant and package, and the demo built on her were deleted.

**How to apply:** never generate or reuse a photo-real character for these posts; check the Photos folder for new files before choosing pictures; still skip p04/p06 (children) and p05/p08 (visible brand names). Do not regenerate Mara. Related: [[aram-illustration-packs]], [[higgsfield-images]].

**Update 2026-12-01:** the owner asked for a big stock set by field ("library-um avelacnes liq@ liq@ nkarner ... unsplashic havaqi amen bnagavari hamar 100 nkar"). Built `aram-library/photos/stock/{education,restaurant,wedding,interior}` (100 each, Unsplash free licence only, `index.json`, `credits.json`, `overview/*.jpg`, `build_index.py`, candidates in `_cand/`). So Unsplash stock by field is now allowed for the library; "Mara" and generated people stay banned. How it was collected: search pages opened in Chrome with `?license=free`, ids read from the page, images fetched from images.unsplash.com with curl (the site's search API refuses curl; do not push against that). Not yet wired into the guide, library page or handoff zip.
