---
name: aram-illustration-packs
description: "How Aram's illustration packs are made (Higgsfield sheets of 4 → vector SVG), where they live, and what failed"
metadata:
  node_type: memory
  type: project
  originSessionId: 96bdeb2c-ab97-4554-b177-0c6f1b9c72e7
  modified: 2026-11-28T15:12:06.370Z
---

Aram's library needs about 6 illustration packs (owner, 2026-11-28). Done: Pack A "hands with faces" (51 SVG) and Pack B "colour blob characters" (24 SVG), in `Zarg-video/aram-library/illustrations/hf-a` and `hf-b`; both shown on the library artifact (https://claude.ai/artifact/RruZ4GYsGDT2MFiZvvd1uU).

Working recipe:
- Higgsfield in Chrome, GPT Image 2.6 Sunburst, 1:1, High, 2K = 2 credits per image. Upload 2 of the owner's reference images, prompt for a 2x2 sheet of FOUR separate drawings on one flat background, so one image gives 4 drawings. Generations can be queued in parallel; type the prompt in two `type` actions (one long one froze the page) and check that every Generate click registered.
- Convert with `illustrations/tools/pack.py` (one accent + ink) or `tools/pack_multi.py` (several flat colours + ink), run with `illustrations/.venv-trace/bin/python`; each pack has `sheets.txt` (sheet file + 4 names), `src/`, `svg/`, `manifest.json`. Colours are CSS variables, no background, line weight evened by framing.
- Pack C "people, earthy" (32 SVG, `hf-c`): thin-line art needs `SMOOTH=1 BGCOL=DCE7F0 K=10 MERGE=30 SAT=0 INK='#6B4423'` for pack_multi.py, generated on a pale blue background so white shapes survive.
- Pack D "profession characters" (52, `hf-d`) is textured, so it is transparent PNG, not SVG: generate on flat mid grey (#B9BDC1) and cut out with `tools/cutout.py` (check pale hair and trapped background at large size on dark).
- Owner wants every pack shown on the page with background-switch buttons (`.il-bgs` groups), one shared palette per pack, and themes that cover many industries.
- Pack E "people with giant objects" (104 SVG, `hf-e`, published as separate files `il-e/` because the page hit the 16 MB limit): `MAXPAD=1.3 DIL=5 BGCOL=C9CDD2 K=10 MERGE=34 SAT=0 INK='#111111' SMOOTH=1`. In Higgsfield click Generate by element ref, not coordinates (the window size changes), max 2 prompts per batch.
- Photo character "Mara" was rejected and deleted on 2026-11-28; see [[aram-photos-only-from-folder]].
- Owner's Armenian fonts: `aram-library/fonts` (bebas, bahamas, olive, garun, zaritap, artsakh, cosi); all display, mostly caps only; ArmBahamas "ք" looks like Latin f; body text uses Noto Sans Armenian.
- Package variants built from the library: `aram-library/variants/build.py` (v1 playful/E, v2 clean line/A, v3 earthy/C, v4 premium photo/Mara), six 1080×1350 posts each. Background buttons must be the SAME four in every pack (white, cream, peach, dark), synced.
- Six full packages (9-post grid + 5-slide carousel each) live in `aram-library/variants/pk-*`; `check.mjs` measures text overflow/overlap and headlines auto-fit (owner complained about text leaving frames on 2026-11-28: always run the check, never judge by eye).
- Owner's two hard rules for Aram (2026-11-28): posts must be in the BRAND's colours (primary colour always visible as itself), and the same design must never come twice in a row. Implemented in `aram-library/guide/` (`brand_colours.py`, `pick_layout.py`, `layouts.json`, `ARAM-GUIDE.md`); not yet wired into DINNO's code; tried on Fluentra and RestoHub.
- Illustrations recolour to the brand in all five packs (`guide/recolour.py`, whole page via `guide/apply_brand.py`); pack D keeps skin and the coral family. Handoff for Aram/DINNO: `aram-library/handoff/ARAM-HANDOFF.zip` (rebuild it after changes); per-brand renders go in `aram-library/brands/<brand>/`.
- Some sheets come back with a transparent background; the scripts composite onto the pack's background colour first.

**Why:** drawing the hands by code (two attempts) was rejected by the owner as low quality; generated + traced was accepted.
**How to apply:** for the next packs use the same recipe and ask for a credit yes only if it is not "same way as before". Do not use a reference that carries someone's brand name or logo (the "Andy" sheet was left out). Related: [[higgsfield-images]], [[zarg-code-location]].

**Package = one style with three kinds of templates (owner, 2026-11-28):** photo, illustration and simple templates must sit together in one package; target about 20 templates per package (e.g. 6/6/6), built on the SAMPLE styles in their own colours (not on the IBT/RestoHub brand versions), keeping what already exists and adding to it, using the owner's references in `~/Downloads/Aram-library-examples`. Package 1 "Premium frames" is done: 7 photo + 6 illustration (pack B on cream cards) + 7 simple in `variants/pk-premium-frames/set` and `templates/`. Package 2 "Playful" is done too (7 photo + 7 illustration + 6 simple, `variants/pk-playful/set`). Package 3 "Clean line" is done too (7 photo + 7 illustration + 6 simple, `variants/pk-clean-line/set`), with its 7 colour versions and Instagram grids. Earthy and Characters still have illustration templates only. Known and reported, not yet decided by the owner: in the ORIGINAL sample colours 20 small labels or accents measure under 3:1 (cream or yellow on coral/orange/blue; Clean line 9, Playful 9, Frames 2). The owner's own first screenshot was Playful, so ask which package is next rather than assuming.

**Seven colour groups (owner approved 2026-11-28):** shared palettes any finished package can wear, built from palettes she sent; defined in `aram-library/guide/colour_groups.py` (roles dark/light/soft/strong/bright/pop), built with `groups_build.py` into `aram-library/groups/g1..g7/`. Only finished packages (20-template set) get colour versions: so far Premium frames and Playful; she stopped me from colouring the three unfinished ones. Always run `variants/contrast.mjs` (viewport must cover the whole sheet) after recolouring: 19 of 280 posts failed the first time, `--fix` repairs them. She wants to see colours first and approve before anything is built.

**Photo templates as posters (owner, 2026-11-29):** for Clean line she sent poster references and asked the photo templates to follow that form: giant capital headline working together with the photo, small spaced line above/below, thick frame with the headline on its band, headline filled with the photo, header/footer rows with a barcode. Clean line's 7 photo templates were rebuilt that way (`cph1`–`cph7` in build.py). Expect the same wish for the remaining packages' photo templates.

**Package 4 "Earthy" done (2026-11-29):** 7 photo posters + 7 illustration + 6 simple in `variants/pk-earthy/set`, with 7 colour versions and Instagram grids. Only "Characters" is left. Per-package steps that worked: add the set to build.py, register the package in `guide/groups_build.py` (PARTS), `groups_export.py` (KINDS) and `feed_mockup.py` (PACKS), then build groups with `--only <package>`, run `contrast.mjs --fix`, render, export, render feeds.

**All five packages complete (2026-11-29):** Characters done too (7 photo posters + 7 illustration + 6 simple, `variants/pk-characters/set`). Total 100 templates, each package in 7 colour groups (700 posts in `aram-library/groups`) with Instagram grids (`groups/feeds`, `variants/all-five-feeds.jpg`). Still open: 30 small labels under 3:1 in the ORIGINAL sample colours (owner has not answered), RestoHub/IBT trials not re-rendered with the middle line spacing, `layouts.json` (version 2) now has the 100 templates with form/type/text limits and `pick_layout.py` enforces the no-touching rule (tested, 0 violations), nothing wired into DINNO's code.

**Showcase with clickable colours (owner, 2026-11-29):** at the top of the library artifact each package is shown as its 9 best templates (3x3, forms and colours never touching) with 8 round swatches (own colours + 7 groups); a click swaps the grid. Built by `guide/showcase.py` → `var/pick/<package>-<0..7>.jpg` + `guide/showcase.json`. She said Zarg will show packages this way while the library keeps all variants, and that next she will name concrete brands for which 9-post examples must be made.

**Package 6 "Editorial / Նուրբ" added (2026-11-29):** for elegant brands; details and the owner's taste rules are in [[aram-elegant-brands]]. Library is now 6 packages, 120 templates, each in 7 colour groups.
