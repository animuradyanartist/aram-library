---
name: rs-wedding
description: Make Instagram posts for RS Wedding Design (wedding decor and buffets, Yerevan area). Holds the studio facts, the measured numbers, the week plan and what is still missing before design. Use within the one workflow (AGENTS.md, kit/aram_flow.py).
---

# RS Wedding Design — brand skill

Entry: `AGENTS.md` → `WORKFLOW.md`; craft: `skills/aram-craft/SKILL.md`. Last updated 8 Dec 2026.
State: research and plan exist. NO weekly posts have been designed. Photos for the plan and references are missing.

## Facts (read on instagram.com/rs_wedding_design, 6 Dec 2026)
- "wedding design by Ruzanna and Svetlana"; 2,079 posts, 3,630 followers
- Bio: from weddings to birthdays; Ֆուրշետներ, Դեկորներ, Հարսանեկան պարագաներ; two +374 phones (take them from the page, they are not copied here)
- Highlights: Ընթացքը, Идея, Ֆոտոզոնա, Ֆուրշետ, Հարսի սենյակ, Սրբ. Մկրտություն, Պրեզիդիում, Կարծիքներ
- Places named in captions: Masis ("our city"), Parakar
- Look of their own work: white and blush drapery, flowers, chandeliers, buffet tables
- Captions mostly Russian, a few Armenian, many empty

## Numbers (last 102 posts, 24 Jul – 1 Dec 2026)
- 101 reels, 1 carousel. Median 12–13 likes
- Best: bride with her friend 94; shoe ransom 89; "they came for the bride" 69 and 55; mother-in-law and bride dance 64
- Weak: buffet clips 8–30, photo zone 9–15, presidium 9, registry zone 3
- Pinned picture of a tagged family at the flower wall: 12.1K likes (why so many was not checked)
- Competitors: carousels are the best post of nine on four Armenian decor pages (Narine 98, Linat 112, Aleksandra 126, Roka 48)

## The four things
| Thing | Where | State |
|---|---|---|
| Research | Claude Doc "Aram weekly plans — all brands", tab "RS Wedding Design"; notes file `rs-wedding-design-research.md` | done |
| Plan | same tab | done, dates 7 / 9 / 11 Dec 2026 have passed: move them before use |
| Images | `photos/rs-wedding/own/` | EMPTY. `photos/rs-wedding/m*.jpg`, `cand*/` are from the older package work; their source was not checked, do not use them as the studio's own |
| References | `brands/rs-wedding/refs/` | none yet |

## Plan (follow exactly)
1. Picture «Եկանք հարսին տանելու»: the bride in her decorated room at her parents' home.
2. Carousel «Ի՞նչ ենք անում ձեր հարսանիքի օրը»: cover; «Դեկոր» (հարսի սենյակ, ֆոտոզոնա, պրեզիդիում); «Ֆուրշետ» (at the bride's home and the groom's home).
3. Picture «Ֆոտոզոնա, որտեղ բոլորն են նկարվում»: a couple or family at the flower wall, tagged by their Instagram name.

The client sends: one photo of a bride in a room the studio decorated; one photo of clients at the photo zone with their Instagram name.

## Look
Not chosen. Older experiments exist for the package library (`brands/rs_wedding_*.py`: elegant, script, earthy, system); none was made for this plan or approved for it.
Before designing: do the deep reference search (base skill, step 3) on real wedding decorators, and show the owner.
Starting point, my suggestion only: the studio's own white and blush with one script word; package 6 "Editorial" was made for elegant brands.

## Open
- Language: bio Armenian, captions mostly Russian. The plan is in Armenian; the owner decides.
- Posts 1 and 3 show clients: they need the clients' agreement.
- No New Year post: whether the studio takes such orders is not known.
- No logo file checked for this plan (`photos/rs-wedding/logo-source.png` exists; its source was not verified).

## The brand's OWN look (9 Dec 2026, from deep Pinterest research): "White cloth, fine line"
References: `brands/rs-wedding/refs/deep/` (png files + `notes.md` with pin ids), overview `brands/rs-wedding/refs/deep-sheet.jpg`.
Noto Serif Armenian Light in spaced capitals, small (capital height about 4–5% of the post), a small Noto Sans Armenian second line; no script, no slanted word. Text left-aligned and low, on the calm part of the photo; never centred. Devices: one hairline "drape" curve hanging from the top and running on across the carousel slides; a tiny top row with the studio name and «01/03». Colour: drapery white field, warm grey-brown text, blush as the only accent (to be read from RS's own photos); an even light wash, no gradients. Carousel: full-photo cover → white slide with a tall photo on the right → white slide with a buffet photo strip across the bottom. Never: script fonts, frames, ornaments.
State: a direction from references, NOT yet built in the engine, not tested with real text, not seen by the owner.

## Built: week 14–18 Dec 2026 (9 Dec 2026)
- Photos: `photos/rs-wedding/own/` now holds covers taken from the studio's own Instagram (owner's yes, 9 Dec 2026); `index.txt` lists them, `_grid/` has all 264 with links. Instagram serves 640–1320 px: never enlarge, set a photo at 1:1 or smaller on the pale field.
- Engine: `brands/rs-wedding/brand.json` (theme `serif-caps`, `name_style: toprow`), options `drape`, `menu`, `panels`. Week file `weeks/2026-12-14-d.json` → `kit-2026-12-14-d/` (versions a–c kept beside it).
- Departures from the written look, both forced by the photos: single pictures are a photo bleeding off the field's edges, not full-bleed; the cover headline sits on a flat block of the field colour because that photo has no calm area.
- Judges: round 1 (five) 6–9; round 2 (three) 6–9; round 3 (two): photo editor 8/8/7/7/8, art director 7/7.5/7/6.5/6.5. Version d answers round 3 and was NOT judged. Owner's verdict: not yet known.
- Before publishing: agreement of the bride (post 1) and of the family with children (post 3) plus their Instagram name; the couple's initials are visible on the «Դեկոր» slide; the family photo was shot by another photographer whose mark was cropped off, so credit them in the caption.
