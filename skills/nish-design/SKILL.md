---
name: nish-design
description: Make Instagram posts for Nish Design Studio (Yerevan interiors). Holds the studio facts, its renders, the owner references and the five variants made so far. Use with the base skill aram-posts.
---

# Nish Design Studio — brand skill

Base method: `skills/aram-posts/SKILL.md` (read it first). Last updated 8 Dec 2026.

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
3. Picture "Handover day": the living room of a completed flat with the community name.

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
