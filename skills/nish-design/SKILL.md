---
name: nish-design
description: Make Instagram posts for Nish Design Studio (Yerevan interiors). Holds the studio facts, its renders, the owner references and the five variants made so far. Use within the one workflow (AGENTS.md, kit/aram_flow.py).
---

# Nish Design Studio — brand skill

Entry: `AGENTS.md` → `WORKFLOW.md`; craft: `skills/aram-craft/SKILL.md`. Last updated 8 Dec 2026.

## Facts
- instagram.com/nish.design.studio, Yerevan, interior design, 385 followers (read 7 Dec 2026)
- NOT the Hyderabad account "nichedesignstudioofficial": the plan tab is Nish's plan, only the link and the numbers in it are from the wrong account
- Posts are in Armenian (owner, 7 Dec 2026)

## The four things
| Thing | Where | State |
|---|---|---|
| Research | Claude Doc, tab "Niche Design Studio" | numbers belong to the wrong account: to be redone on the real page |
| Plan | same tab | exists; follow it exactly |
| Images | `photos/nish/own/` (studio's own renders, incl. `own4`) | right photos for posts 1 and 3 still missing |
| References | `brands/nish/dec7-refs/ref/1..5.webp` (owner's five) | done |

## Plan (follow exactly; texts go on the posts in Armenian)
1. Picture "A room that grows with them" = «Սենյակ, որը մեծանում է նրանց հետ»: a finished kids' room. The studio's renders so far show a bedroom with a desk, NOT a kids' room.
2. Carousel "Getting your keys in 2027? Decide these first": see your home in 3D before work starts; plan floor-to-ceiling storage early. (Points were read on the wrong account: confirm with the real studio.)
3. Picture "Handover day": the living room of a completed flat with the community name. SINCE 9 Dec 2026 the third post of a week is a SIMPLE post without an image (owner); "Handover day" waits as a future picture post until a real photo and the community name arrive. This week's simple post: the question «Ո՞ր սենյակից կսկսեիք ձեր տան նախագիծը» over a drawn four-room plan (`kit-2026-12-07-m`, all wording mine, states no fact).

## Look
Not chosen yet. Five looks of the 7 Dec post, one per owner reference: `brands/nish_dec7_refs.py` → `brands/nish/dec7-refs/posts/variant-1..5.jpg`; the same on render own4: `brands/nish_dec7_refs2.py` → `brands/nish/dec7-refs-2/posts`. Earlier: version A (Bebas, Clean line package), version B (condensed serif capitals + one script word).

## Version C (9 Dec 2026): posts 2 and 3 only
`brands/nish_week1_c.py` → `brands/nish/week-2026-12-07-c/posts` (carousel 1–3 on own2 / flat walnut #4A2E1F / own3 with a ceiling-to-floor dimension line; Friday picture on own4). Look = Ket e2 rules in Nish colours. No owner verdict yet.
My own wording on the posts: «Նախ որոշեք այս երկուսը», «Առաջինը», «Երկրորդը», «Որ վերանորոգման ժամանակ անակնկալներ չլինեն։», «Մեր նախագծերից», «Թերթեք», «Գրեք մեզ».
Friday's post is on a bedroom RENDER with no community name: the plan asks for a completed living room + community name. Replace before publishing.

## Version D (9 Dec 2026): C after five judges
`brands/nish_week1_d.py` → `brands/nish/week-2026-12-07-d/posts`. Cover on own3, slide 2 = walnut #5A3A27 with own2 as an inset with corner marks, slide 3 on own2 with a true ceiling-to-floor line, Friday on own4 (LAYOUT ONLY, not publishable on a render). Texts: «Բանալիները 2027-ի՞ն եք ստանում», «Տեսեք ձեր տունը 3D-ով՝ նախքան աշխատանքները սկսելը», «Հատակից մինչև առաստաղ պահարանները պլանավորեք նախապես». Not judged a second time; no owner verdict.
Nish rules learned: the TV is a dark rectangle that steals the eye (keep type off it); the track-light rail in own2 cuts the top line (brand goes below it); own1–3 and own4 are the same room, so two posts of one week look alike in the grid.

## Open
Which of the five variants the owner picks; logo file; research on the real account. Nothing has been published.

## The brand's OWN look (9 Dec 2026, from deep Pinterest research): "The working drawing"
References: `brands/nish/refs/deep/` (png files + `notes.md` with pin ids), overview `brands/nish/refs/deep-sheet.jpg`.
Noto Sans Armenian only, light to regular, slightly condensed; small headline (3.5–5% of the post height, max 3 lines); flush LEFT, never centred, baseline sitting on a real line of the room; one label turned 90° on the edge. Devices: a hairline survey grid taken from that photo's own lines with dots at the crossings; a dimension line or corner brackets round the thing discussed. White on the full render, one accent read from the renders. Carousel: grid cover → walnut field with a bracketed inset → render with one marked measurement. Never: a line that does not land on something real in the photo. This REPLACES the Ket-style serif look of versions C/D (the owner, 9 Dec: brands must not share one template).
State: a direction from references, NOT yet built in the engine, not tested with real text, not seen by the owner.

## Version F (9 Dec 2026): the first week built in the brand's own look
Built with `python3 kit/make.py nish 2026-12-07-f` from `brands/nish/weeks/2026-12-07-f.json` into `brands/nish/kit-2026-12-07-f/`. Earlier tries of the same day are kept: `kit-2026-12-07-b` (round 1), `-c` (round 2), `-e` (round 3). `brand.json` now carries the look (`head_font: sans`, `align: left`, `name_style: vertical`, `head_px: [44,68]`, `foot_px: 24`).

Judges: three full rounds of five, then one extra art-director look. After round 3 the carousel had no picture under 8 from four judges; the art director gave slide 2 a 7 and then 7.5 (no drawing device on the photo). Brackets were added after that and NOT judged again. The Friday picture never passed (6 to 7.5) and stays a layout placeholder.

Rules learned (keep):
- Never set the headline inside the TV. Dark ink on the calm plaster above it.
- A hairline is drawn only over the length where the room's edge is visible: it starts at the real corner and stops where an object stands in front (own3: x=707 from y 45 to 400, x=536 from y 88 to 806). A dot marks the end. Full-height lines read as render seams.
- Perspective renders have no true horizontals: no horizontal lines and no rectangles round room parts on own3/own4.
- When no photo shows the thing the text talks about (floor-to-ceiling cabinets), draw it: a wardrobe elevation on the walnut field with handles, top boxes, plinth and a ceiling-to-floor dimension line set apart from the carcass. Never a pale ivory field.
- One left axis for a carousel's flat slides: hairline x=198, text and pager x=222.
- One pager line at lower left ("2 / 3 · Թերթեք →"); the left-and-right footer pair is Ket's.
- The Armenian ՞ is set larger and bolder by the engine; the whole questioned word is the bold phrase («2027-ի՞ն»).
- No arrow after «Գրեք մեզ» on the last slide. No «՝» at a line end.

My own wording on the posts (not in the plan): «այս երկուսը», «01», «02», «Որպեսզի վերանորոգման ժամանակ անակնկալները քիչ լինեն։», «հասնող», «առաստաղ», «հատակ», the pager lines, «Գրեք մեզ», «ԵՐԵՎԱՆ».

Still open: both carousel tips come from the wrong account's research and need the studio's yes; Friday needs a real photo of a completed living room (another room or angle, with a calm zone for the headline) and the community name; all four renders show one room, so the grid will look repetitive; no logo file.

## Version H (9 Dec 2026, later the same day): Aram's own font
The owner asked two things: "why are you not using our fonts that we installed for Aram?" and "if the photos are not enough, take photos from Unsplash". Current build: `python3 kit/make.py nish 2026-12-07-h` → `brands/nish/kit-2026-12-07-h/`. The stock try is kept in `kit-2026-12-07-g`.

- Headline font is now **Armenian Olive** (`fonts/olive.ttf`, double-stroke capitals; digits and Latin from Train One; the hyphen from Olive, because Train One's hyphen is two strokes and reads as "="). `brand.json`: `head_font: display`, `head_file: fonts/olive.ttf`, `head_px: [34,60]`, `head_accent: #E6BE86` (sand, on walnut fields; `#7A3A16` on plaster). Small text stays Noto Sans Armenian: Aram's fonts are display faces only.
- Olive rules from the judges: it dies when small or dark-on-beige. On a photo: 48 px or more, darkest ink `#2A1A10`, `head_stroke: .7`. On walnut: 38–44 px in cream. Line-height 1.16 (owner's rule for this font). Never leave one word alone on a third line. Emphasis = accent colour on one short phrase.
- Cover moved to own2 (frontal render): headline in the plaster bay drawn by two real edges (x=572 from the ceiling edge y=188 to the TV top y=515; y=188 to the right edge).
- Stock (owner allowed it on 9 Dec): tried int038 (tall cabinet) on slide 3 and int083 (living room) on Friday. Judges failed both: a cool grey kitchen breaks the warm walnut series; the cabinet does not reach the ceiling, so the dimension line lied; and "Handover day" + the studio name + «Երևան» on someone else's room is a false work claim. Rule: stock may illustrate a TIP (never a project, handover or "our work" post), must match the brand's colour world, must really show the thing the text says, and carries a small «Նկարը՝ օրինակի համար». Slide 3 went back to the drawn wardrobe.
- Judges on H (feed stranger, typographer, art director only; photo editor and fact checker did not see H): art director passed the carousel 8 / 8 / 8.5 and failed Friday (6.5, placeholder). Feed stranger gave the cover 7 (headline weak, sub small), typographer gave slide 2 a 6 (orphan word). Both were fixed after that (thicker stroke, 36 px sub, two-line headline) and NOT judged again.

## Version L (9 Dec 2026): carousel only, `brands/nish/kit-2026-12-07-l/`
Shown to the owner after rounds i, j, k failed the judges. Round k scores: stranger 8/8/7, language 8.5/8.5/9, photo editor 8.5/7.5/8.5, art director 8/7/8, typographer 6/7/8; their fixes are in L, L itself was NOT re-judged (owner: stop spending credits on rounds).
Rules learned:
- A drawing of a render is drawn BY HAND (`inset.draw`: polylines in the photo's own pixels over `inset.src`). Automatic traces (edge filter, Canny) were failed three times as "a filter".
- The seam between drawing and render runs THROUGH one object (the chair). With the object wholly on one side nobody understood the idea.
- No horizontal stroke between chair legs (reads as a crossbar); only object edges.
- Olive headlines 48–52 px; the year is the one large accent (1.42×). Latin letters and digits get their own stroke (`num_stroke`), the hyphen is widened, «՞» needs air before the next letter.
- Cover pager sits on a flat walnut band (`panels`), not on the bedspread; pager x = 222 on all slides.
- Wardrobe diagram: carcass 4.5 px, doors 2 px, wall + ceiling + floor lines, labels 28 px in the sand accent.
- Slide 3 wording «Առաստաղին հասնող պահարանները» («Մինչև առաստաղ պահարանները» is ambiguous).
- Cost: at most ONE judges round per version; fix from their notes and check by eye, do not loop.
Own wording: «այս երկուսը», «01», «02», «Նախքան վերանորոգումը», «Այդպես անակնկալներն ավելի քիչ կլինեն։», «հասնող», «առաստաղ», «հատակ», pager lines, «Գրեք մեզ». Still open: both tips need the studio's confirmation; Friday picture needs a real photo of a finished room and the community name.

## Simple post (9 Dec 2026): `brands/nish/kit-2026-12-07-m/posts/3-simple-question.jpg`
The week's third post, no image: question «Ո՞ր սենյակից կսկսեիք ձեր տան նախագիծը» over a drawn four-room plan, «Գրեք մեկնաբանություններում». Two judges, one round: language 9 (no blocker); art director 6.5 on the first draw (four closed boxes read as a table). Fixed after: outer wall 6 px, inner 2 px, door gaps with quarter arcs (`drape` path), window marks, living room the largest, labels 28 px. Not re-judged. Rule: a floor plan needs doors and unequal rooms or it is a table.
