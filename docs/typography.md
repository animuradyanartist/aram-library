# Typography in Aram: the font library, the checks, the options

Typography is part of the brand's identity (WORKFLOW.md O5), designed by the art director (D) and judged by the typographer (R). This file is the reference for the machinery: where the fonts are, how a face is chosen, what the engine can set, what the checks refuse, and where an approved decision is kept. It changes no stage of WORKFLOW.md.

## 1. The library and the registry

| Path | What |
|---|---|
| `fonts/*.ttf`, `fonts/<dir>/…`, `fonts/google/*.woff2` | the owner's curated font files (kept as they are; duplicates included) |
| `fonts/library.json` | the owner's notes per face: licence status, style (looked at on the specimen), her line heights, Latin partner |
| `fonts/registry.json` | **built by `kit/fonts.py build`**: every file audited with fontTools + the notes. Machine-readable; never edited by hand |
| `fonts/specimens/<id>.png`, `sheet.jpg` | specimens rendered by the same Chromium as the posts; missing glyphs shown in red |

Per face the registry records: family, style, PostScript and full names, version, copyright, designer; every file (path, sha256, format, unicode-range) and which one the renderer loads; duplicates; weight and width class, variable axes; glyph count; coverage — the Armenian block (38 capitals, 38 small letters + «և»), the marks «՞ ՜ ՝ ։ ՛ ՚ « » ֊ ֏ ՟», Latin letters, digits, common punctuation, Cyrillic, Greek; caps-only design (small letters drawn as capitals); metrics (ascender, descender, Armenian ink extent, average capital advance); licence and whether it allows production; style notes (classification, character, uses, what to avoid); typesetting (line height with its source, tracking, Latin partner, case); which brands use it; the specimen.

```bash
python3 kit/fonts.py build          # audit + registry + specimens (needs fonttools, brotli, node)
python3 kit/fonts.py audit          # the table, nothing written
python3 kit/fonts.py show olive     # one face in full
python3 kit/fonts.py candidates --brand <brand> --needs "՞։"      # faces this brand may use, and why the others are out
python3 kit/fonts.py compare --text "ԻՆՉՈ՞Ւ ՀԵՆՑ|ՀԻՄԱ" --faces olive,artsakh,bahamas --bg "#5A3A27" --ink "#F3EBDD" --out cmp.png
```

### What the audit found (9 Dec 2026)

| id | Armenian | missing marks | Latin | case | licence | used by |
|---|---|---|---|---|---|---|
| noto-serif-armenian, noto-sans-armenian | full | none | yes | upper + lower, variable | open (OFL) | engine default |
| bahamas (ArmBahamasU) | full | ֏ ՟ | own | upper + lower | owner-library | GoTravel |
| olive (Armenian Olive U Bold) | full | ֏ ՟ | Train One (own Latin switched off) | caps design | owner-library | Nish |
| allegro (ArmAllegroU, script) | full | ֏ ՟ | own | script | owner-library | — |
| coronet (ArmCoronetU, script) | full | ֏ ՟ | own | script | **samples-only** | — |
| bebas (Arm Hmk's Bebas Neue) | partial | **՞** ՚ ֊ ֏ ՟ | own | caps design | owner-library | — |
| artsakh (Artsakh Font) | partial | **՜ «» և** ՚ ֊ ֏ ՟ | Squada One 122 % | caps design | owner-library | — |
| cosi (CosiArm) | partial | **՜ ՝ «»** ՚ ֊ ֏ ՟ (its «՞» looks like a Latin «?») | none | caps design | owner-library | — |
| garun, zaritap (Armeniapedia) | partial | **՞ ՜ ՝ ։** ՛ ՚ «» ֊ ֏ ՟; zaritap has no digits | none | caps design | owner-library | — |

«֏» (dram) is missing from every display face: a price in a display headline is written «դրամ» or set in the sub/label face. `bebas.ttf` = `arm-hmks-bebas-neue/…TTF`, `bahamas.ttf` = `armbahamas-unicode/…`, etc.: the same face under two names is ONE face (the gate compares faces, not file names). `fonts/dl-*/f.bin` are the zip downloads of allegro and coronet; `fonts/index.html` and `fonts/specimen/` are the owner's older specimen page: kept, not used.

Licence statuses: `open` (OFL/Apache: any use) · `owner-library` (in the owner's library and in production by her decision; no licence text inside the file — verify before handing the file to anyone) · `client-licensed` (only for the brands it names, with evidence) · `samples-only` · `unknown` (a new file without a note). Production needs `open`, `owner-library`, or `client-licensed` for that brand.

## 2. Adding a font (own or a client's): no engine change

1. Put the file anywhere under `fonts/` (TTF, OTF, WOFF2 or WOFF). A client's font: `fonts/client/<brand>/<file>`.
2. Beside it, a licence note `<file>.licence.json`:
   ```json
   {"status": "client-licensed", "holder": "Client LLC", "brands": ["<brand>"], "evidence": "brands/<brand>/fonts/licence.pdf",
    "source": "sent by the client on 2026-12-10", "note": "desktop + web licence, 1 company"}
   ```
   (or `{"status": "open", "source": "SIL OFL 1.1, OFL.txt beside the file"}`; an OFL/Apache text inside the font or as `OFL.txt`/`LICENSE` beside it is read automatically.)
3. `python3 kit/fonts.py build`, then look at `fonts/specimens/<id>.png` (the id is printed; it comes from the font's own family name).
4. Optional: describe it in `fonts/library.json` (character, uses, avoid, Latin partner, line height once judged on a render).
5. Use the id in brand.json (`head_face`). If the registry is stale, the renderer rebuilds it itself (with fontTools) or stops and says so; it never renders with an unknown face.

## 3. Choosing a face (O5) — by eye, from the brand's references

1. `candidates --brand <b> --needs "<marks the brand's copy uses>"`: faces whose licence allows it, that have the marks, that no other brand uses (the two Noto faces are shared bases: their identity comes from weight, width and case).
2. Set the brand's real headline (its question, its offer) with `compare` in its colours, for 3–5 candidates, and put the sheet beside the saved Pinterest references (`brands/<b>/refs/deep/`). Choose what the references and the concept call for — not what is "nice".
3. Check at 320 px (the sheet's `-320w` copy or `kit/make.py <b> <week> --face <id>` on a real photo): thin or inline faces (garun, olive) and scripts (allegro) fall apart in the feed first.
4. Record the decision in `onboarding.json` `look.typography` and set brand.json (see §6). The gate checks they agree.

## 4. The engine options (brand.json; all optional, additive — a brand without them renders exactly as before)

| key | meaning |
|---|---|
| `head_face` | registry id of the headline face. Loaded from its own file(s) as `F-<id>`; `*word*` = the accent colour (`head_slant: true` for a slant) |
| `head_latin_face` | registry id for Latin letters and digits; the headline face then sets only Armenian (U+0530–058F and «-»). Default: the face's partner in the registry (olive → train-one) or its own Latin |
| `head_latin_size` | size of the Latin partner relative to the Armenian (e.g. 1.22 for Squada One with Artsakh; CSS `size-adjust`) |
| `head_lh` | line height. Default: the registry value (owner's middle: Bebas 1.00, Artsakh 1.05, Noto 1.08, ArmBahamas 1.10, Olive 1.16; others a starting value from the ink extent marked "not owner-approved") |
| `head_track` | letter-spacing in em (default from the registry, e.g. ".01em") |
| `head_weight`, `head_stretch` | weight and width for variable faces (Noto: 100–900, 62.5–100 %) |
| `head_kern` | `normal` (default, the font's kerning) or `none` |
| `head_features` | OpenType features, e.g. `["kern", "liga", "ss01"]` |
| `head_px` | the headline size range `[min, max]` (default 56–92; BIG/TINY-HEAD outside it) |
| `sub_face`, `sub_weight`, `sub_track` | pairing: the second level (default Noto Sans Armenian 400) |
| `label_face`, `label_weight` | pairing: the small spaced line, footers, CTA (default Noto Sans Armenian 500, CSS capitals — so type «ԵՎ», never «և») |

Per post (`engine-post.md`): `"fit": true` shrinks the headline from `size` down to `fit_min` (default the brand's minimum) until it fits its box width; a `type_blocks` block takes `"fit": true` and `"fit_lines"` (default: the number of `|` lines + 1). If it cannot fit even at the minimum: **FIT** flag — shorten the words, never go below the brand's range. Alignment, hierarchy and placement stay where they were: `align`, `box`, `type_blocks` (head / sub / label with their own box, size, ink, alignment).

Legacy themes (`head_font`: `display` + `head_file` + `head_latin`, `sans`, `serif-caps`, default serif) keep working; they are verified the same way (the face behind `head_file` is found by its sha256).

### Pairing, tracking, leading — what held up
- One display face per brand for the headline; everything else in the quiet Noto Sans (or the brand's `sub_face`) — at most three levels.
- Caps designs (bebas, artsakh, olive, garun, zaritap, cosi) are typed in capitals by hand; never CSS-uppercase Armenian (the browser writes «ԵՒ»).
- Leading: the owner's middle, never the old tight 0.92–1.08 nor the loose 1.08–1.24; after a change look at the render — lines and marks must not touch.
- Tracking: display caps +.01 to +.02 em; condensed light sans slightly negative; spaced labels .14–.24 em at 22–26 px.
- Latin inside an Armenian headline: the face's matched partner, chosen by side-by-side specimen (owner, 29 Nov 2026), never a random fallback.
- A mark the face lacks is a rewrite, not a fallback («Ինչո՞ւ» in Bebas → a statement).

## 5. The checks (stage R1, all in `kit/make.py`; any flag = exit 1 = a defect in the flow)

Before rendering (`kit/typography.py`, from the registry cmaps):
- **MISSING-GLYPH** a character not in the face that will set it (or its partner for Latin/digits).
- **ARM-ԵՒ** «ԵՒ» typed · **ARM-CAPS-և** a word in capitals with a small «և» · **ARM-MIXED** Armenian mixed with Latin/Cyrillic look-alike letters in one word · **ARM-MARK** «՞ ՜ ՛» not right after a vowel · **ARM-QUESTION** Latin «?» after an Armenian word · **ARM-FULLSTOP** Latin «:» ending an Armenian sentence (the full stop is «։») · **ARM-SPACE** a space before «։ ՝ ,».

In the browser (`kit/shot.mjs` + `kit/fontcheck.mjs`), after rendering:
- **FONT-LOAD** a font file did not load.
- **FONT-SUBST** Chromium's own record (DevTools `CSS.getPlatformFontsForNode`) shows a letter drawn by a font that is not in that element's requested faces — a fallback or a system font (on macOS the system's own Noto Sans Armenian silently drew Bebas's missing «՞»: now caught).
- **FONT-UNREGISTERED** an element asks for a family that is not a registry face.
- `FONTS USED: <family> (<n> glyphs) …` — the evidence line in `checks.txt`: which font files drew the post.
- Plus the old EDGE, SMALL, BIG/TINY-HEAD, UPPER-ԵՎ, OVERLAP, and **FIT**.
- A flow render (`ARAM_STAGE=flow-build`) refuses a face whose licence does not cover the brand; a debug render prints `LICENCE … never deliver`.

Text in a post is always live text set by the browser from the real font files; nothing is drawn by an image model.

## 6. Where approved typography is kept (for the brand's memory)

- `brands/<brand>/brand.json` — what the renderer uses (keys of §4).
- `brands/<brand>/onboarding.json` `look.typography` — the O5 decision, written by the specialist:
  ```json
  "typography": {"head_face": "olive", "head_latin": "train-one", "sub_face": "noto-sans-armenian", "label_face": "noto-sans-armenian",
                 "head_lh": 1.16, "head_track": ".02em", "head_px": [34, 60], "case": "capitals",
                 "why": "inline caps = the studio's drawn signage (refs 03, 07); compared with artsakh and bahamas on the brand's photo",
                 "compared": ["olive", "artsakh", "bahamas"], "specimens": ["brands/nish/onboarding/type-compare.png"]}
  ```
  O5 fails if `head_face` differs from what brand.json renders or `why` is empty.
- `onboarding.json` `approval.typography` — written by `aram_flow.py approve-look` from brand.json at the moment the owner approves the look (`typography.decision`). From then on O6 fails if brand.json moves away from it (face, partner, sub/label face, leading, tracking, size range, weight): a typography change is a new look test.

Interface (`kit/typography.py`, no fontTools needed): `decision(brand_json)` → the resolved typography now · `approved(root, brand)` → the approved record or None · `drift(root, brand, brand_json)` → list of differences ([] = same) · `brief(brand_json)` → the text the art director and the typographer get (faces, gaps, leading, specimen) · `DECISION_KEYS`.

## 7. In the workflow
- **O5** (`kit/gate.py`): the face exists in the registry, has every Armenian capital, a rendered specimen, a licence for this brand; not another brand's face (by content, not file name); `look.typography` agrees with brand.json.
- **D** (`aram_flow.build_post`): the art director gets `typography.brief` and the headline face's specimen image after the references.
- **R** (`kit/quality.py`): technical flags above; the typographer's duty and the review context carry the brand's typography (a mark of another design is a substitution).
- **O6** (`approve-look`): stores the approved typography; later drift holds production.

## 8. Real renders (9 Dec 2026, TEST brand, debug)

The same picture post (`brands/test-studio/weeks/typo-trial.json`: p1 asks with «՞», p2 has no marks) in nine faces: `docs/typography/trials/same-post-9-faces-half-size.jpg`, the 320 px copies in `same-post-9-faces-320px.jpg`, every `checks-<face>.txt`. Reproduce: `python3 kit/make.py test-studio typo-trial --again --face <id>`.
- noto-serif, artsakh, olive (+Train One), bahamas, allegro: CHECKS OK, `FONTS USED` names the requested face.
- bebas, garun, zaritap: p1 held — MISSING-GLYPH «՞» before rendering and FONT-SUBST (system Noto Sans Armenian drew it) in the browser. p2 passes.
- cosi: FIT — the question does not fit 900 px even at 56 px (very wide face).
- At 320 px: bahamas, artsakh, zaritap, olive hold; garun's hairline caps and allegro's script capitals do not read in the feed.

Re-rendering older weeks as a debug check (not committed) showed silent substitutions that nobody saw before: Nish `2026-12-07-j` «→» in the carousel counter drawn by the system's Lucida Grande; GoTravel `trial-six-b` «✓ →» (Lucida Grande), «€» (Helvetica) and «★» (PingFang SC) inside Squada One / Noto lines. Such weeks now fail with MISSING-GLYPH + FONT-SUBST until the symbol is removed or set in a face that has it.

## 9. Parity with the Zarg backend (`artshamtsyan/zarg-demo`, read only — not changed, not opened from here)

What is known only from `docs/owner-rules/reference_zarg_code.md` (another session's reading at HEAD 05af779, 28 Nov 2026, not verified here): Zarg draws the 1080×1350 PNG by code in `lib/postImage.tsx` (`/api/post-image/<id>`), with an optional AI backdrop. Which rasteriser it uses (a browser, or a JSX-to-SVG renderer) is NOT recorded; nothing below assumes it.

For the same quality in both places, Zarg needs — and should be checked for — these, in this order:
1. **The same bytes.** Load fonts only from this registry's `render` files (sha256 recorded); never a CDN family by name or a system font. A missing face is an error, not a fallback.
2. **The same glyph check before drawing.** `fonts/registry.json` `cmaps` is plain JSON ranges; `typography.check_posts` / `armenian_problems` are a few lines each to port (same codes: MISSING-GLYPH, ARM-*).
3. **Proof after drawing.** In Chromium: the same `fontcheck.mjs` call. In a non-browser renderer: give it ONLY the registry faces (no fallback list) so a missing glyph fails, and log which face set each text run.
4. **Format support.** Some code renderers read TTF/OTF/WOFF but not WOFF2 and ignore `unicode-range`; for those, use the TTF of the face and split Armenian / Latin runs explicitly (the partner rule of §4).
5. **Same typesetting numbers.** line-height, tracking (em), partner size, the 56–92 px range and FIT, from brand.json/registry; CSS line-height and a code renderer's line box can differ: compare one post rendered by both, at full size and 320 px, before switching a brand.
6. **Live text only.** If Zarg's AI backdrop is used, the words stay a separate text layer over it, never inside the generated image.
Open question for whoever reads zarg-demo (read only): the rasteriser of `lib/postImage.tsx`, its font loading, and its fallback behaviour.
