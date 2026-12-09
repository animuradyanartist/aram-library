---
name: aram-posts
description: Make a brand's weekly Instagram posts (picture post, 3-slide carousel, simple post without an image) at art-director quality from the brand's own library. Use when asked for posts, a weekly plan or designs for any brand Aram serves (Ket Yoga, Nish, RS Wedding, AS Cleaning, Getap, Kapan Lodge, or a new one), or to add a brand to the library.
---

# Aram posts: one brand, one week, high quality

Library root: the folder that holds this `skills/` folder (the repo root; on the owner's Mac `/Users/animuradyan/project/Zarg-video/aram-library`). Everything below is relative to it. Setup on a new machine and the map of the repo: `CLAUDE.md`. Plans and research are also kept as files in `docs/plans/`; the owner's recorded rules in `docs/owner-rules/`.
Written 8 Dec 2026 from the Ket Yoga and Nish work. The owner's words on the standard: "until you are sure as art director that the post is good, don't send it to me".

**The order of work, step by step, is in `WORKFLOW.md` next to this file. Read it first and follow it; the sections below explain the pieces.**

**Mandatory:** read AGENTS.md and WORKFLOW.md in full. Every applicable step is required. Existing layouts are demos, not production shortcuts. Use actual saved reference images and their principles; never design a brand look before research and reference collection.

## THE SYSTEM (9 Dec 2026). Use it every day; never start a post from zero.

The owner: "create a system that works every day, not one that starts from zero for every post."

| Piece | File | Changes how often |
|---|---|---|
| Engine: templates, rendering, automatic checks, judge briefs | `kit/make.py`, `kit/shot.mjs` | rarely; a fix here fixes every brand |
| Brand: name, flat colour, ink, tone, footer, photo / reference / skill folders | `brands/<brand>/brand.json` | once per brand |
| Week: per post the template options, photo name, the words, the plan line, my own wording | `brands/<brand>/weeks/<week>.json` | this is the ONLY file written for a new post |

Daily routine:
1. Read the brand skill and the plan tab; find today's post.
2. Add the post to the week file (copy the nearest post of the same kind and change photo + words). Templates: `photo` (label / headline / sub stacked on the calm zone; `align` centre or left, `anchor` top or bottom, optional `measure`, `rings`, `cta`, `note`) and `flat` (brand colour, optional `inset` with corner marks). `*word*` slants, `|` breaks the line.
3. `python3 kit/make.py <brand> <week>` (from the repo root) → `brands/<brand>/kit-<week>/` with `posts/`, `small/` (320 px), `checks.txt`, `judges.md`. It refuses to overwrite a folder that has posts (`--again` only while still working; a delivered week gets a new name, `…-b`).
4. Automatic checks must print CHECKS OK: EDGE, SMALL (<22 px), BIG / TINY-HEAD (headline outside 56–92 px), UPPER-ԵՎ, OVERLAP.
5. Own check by eye at full size and 320 px, then ONE round of the five judges from `judges.md` (five subagents, one message). Fix in the week file, rebuild, check by eye. No second round for the same version (owner, 9 Dec 2026: "you are eating credits").
6. Report; write new rules into the brand skill. A layout need that no template covers is added to the ENGINE as an option, so the next brand has it too.

Proof (9 Dec 2026): the Nish week (version D) and the Ket week (version e2) were rebuilt from two JSON files through the engine: `brands/nish/kit-2026-12-07`, `brands/ket/kit-2026-12-07`. The UPPER-ԵՎ check caught «ԵՒ» in the delivered Ket carousel slide 3.
Old per-week scripts (`brands/*_week1*.py`) are history; do not copy them for new work.

## EVERY BRAND HAS ITS OWN LOOK (owner, 9 Dec 2026)

"Make all brands different. I do not want the same templates given to everyone to save credits."
The engine is shared MACHINERY only (rendering, checks, judges). The LOOK (typeface and weight, alignment, where text sits, graphic device, colour logic, how a carousel moves) belongs to one brand, comes from that brand's own deep references (`brands/<brand>/refs/deep/notes.md`) and is written in its skill under "The brand's OWN look". Before building for a brand, its look is added to the engine as that brand's theme; a brand never borrows another brand's theme with new colours (Nish versions C/D did exactly that with Ket's look: a mistake). The art-director judge also gets the other brands' latest sheets and must fail a post that could be mistaken for another brand.

| Brand | Look | In one line |
|---|---|---|
| Ket Yoga | centred serif, rings | regular serif with one slanted word, warm edge tone, flat brick-red slide, three thin rings |
| Nish | "The working drawing" | light condensed sans flush left on the room's own lines, survey grid with dots, brackets and dimension lines |
| RS Wedding | "White cloth, fine line" | light serif spaced capitals, low left, one hairline drape curve running across slides, white and blush |
| AS Cleaning | «Մաքուր շերտ» | heavy sans inside one flat band that divides before / after, machine yellow and dark grey |
| Getap | "The host drew on the photo" | small sans top-left, a hand-drawn dashed river line with dots and labels, cream note card |
| Kapan Lodge | «Проектный лист» | narrow caps + monospace, a drawing title block with «ПРОЕКТ» on every post, numbered markers on the render |

## THE WORKING ORDER (fixed on 9 Dec 2026; the owner: "a workflow you always keep, and do not depend on me")

Nine steps, always in this order. The owner is asked only for what only she has: photos, facts, a yes to publish. Taste questions are settled by the judges, not by her.

1. **Brief in one line per post.** Who sees it, the ONE thing it says, the one thing the viewer should do. From the plan; if I cannot write the line, the post is not ready to design.
2. **Truth check before design.** List every word that will be on the post and mark it: from the plan / from an opened page / my own wording. Check the picture can carry the claim (a 3D render cannot carry "handover day"; a bedroom cannot carry "living room"). A post whose claim the picture cannot carry is built as LAYOUT ONLY and reported as not publishable.
3. **Look at the references again**, the owner's first. Name the ONE device this post takes from them (a shape tied to the photo's geometry, off-centre type in the calm zone, an inset with corner marks...). "Headline on a photo" is not an idea.
4. **Read the photo.** Where is it calm, where is the dark rectangle that will steal the eye (a TV, a window), which lines (rails, edges) will cut through type. Choose the crop and the text zone from that.
5. **Build** (section 5). Tone only behind the text; compare with the untouched source so the photo has not gone muddy.
6. **Own check** (section 6): EDGE list empty, every picture opened at full size AND at 320 px.
7. **Five judges, ONE round per version, before the owner sees anything.** Five fresh subagents in one message, each sees the pictures and not my reasoning, each returns a score 1-10 per picture and defects marked BLOCKER / MINOR with an exact fix:
   - **Feed stranger**: only the 320 px copies; what is understood in 2 seconds, eye order, what is unreadable, would the cover make one swipe.
   - **Typographer**: hierarchy (max 3 levels), headline 60-92 px, line breaks at meaning, one slanted word, spacing, punctuation, type crossing an object.
   - **Photo editor**: posts beside the untouched sources; muddy toning, crop, text on the calm zone, does every drawn shape tell the truth about the picture.
   - **Fact and language checker**: every phrase against the plan and the brand skill; natural Armenian, spelling (CSS uppercase breaks «և»: type capitals by hand), anything implied that is not known.
   - **Art director**: the posts beside the owner's references and the rejected list; is there one idea per post; the weakest picture; the one change that raises each most.
8. **Fix, then check by eye; do not judge again.** Every BLOCKER is fixed or the post is held. A new version = a new week name. Judges contradict each other (the stranger asks for bigger type, the owner rejected giant type): the owner's recorded verdicts win, then facts, then the art director. Send only what I would sign as my real maximum; a post whose BLOCKER cannot be fixed with what the brand has is held, with what is needed named.
9. **Report and write down.** Posts only; scores per judge; what is my own wording; what is not publishable and why. Then the brand skill gets the new rules.

First run (Nish, 9 Dec 2026, version C -> D): my own check had passed C; the judges scored it 2-7 and found a false dimension line, «ԵՐԵՒԱՆ», a calque headline, unreadable 22 px lines and a claim the picture could not carry. Version D was NOT judged a second time.

## 0. The brand's library comes first

Every brand has its own skill in this library: `skills/<brand>/SKILL.md` (ket-yoga, nish-design, rs-wedding, as-cleaning, getap-guesthouse, kapan-lodge; index in `skills/README.md`). Read it right after this file. Every brand keeps four things. Before designing, say which of the four is missing.

| Thing | Where |
|---|---|
| Research | the brand's research sub-tab in the Claude Doc "Aram weekly plans — all brands" |
| Plan | the brand's tab in the same doc (3 posts, dates, "why" line, client message) |
| Images | `photos/<brand>/own/` + `index.txt` (one line per photo: what is in it, colour or b/w, sharp or soft) |
| References | `brands/<brand>/refs/` (owner's own references are named `owner-*`; mine go in `refs/deep/` with `notes.md`) |

The brand skill holds what is not in those four: facts with their source, the brand's look (type, colour, layout rules), the model script, the owner's verdicts, open gaps.

Hard rules:
- Only the brand's own photos in its posts. No stock, no generated people.
- Never invent a fact, price, hour or number. Every fact in a post comes from the plan or from a page that was opened; if a fact is unconfirmed (an hour from an old post), say so in the report.
- A plan that exists is followed exactly. Gaps are flagged, the plan is not rebuilt.
- Nothing is published or sent to a client without the owner's explicit yes.

## 1. Research the brand (only if the tab is missing)

In the owner's Chrome: open the profile, collect the grid links, read each post page's `og:description` (likes, comments, date, caption). 40–100 own posts; 8–20 competitors found through "Similar accounts", about 10 posts each. No private API endpoints; no like, follow, comment or message. Saves, shares and reach are not visible from outside: never state them.

## 2. Plan

A week is 3 posts: picture post (one photo with the headline), 3-slide carousel, SIMPLE post without an image (owner, 9 Dec 2026); see WORKFLOW.md Part C. Each has one "why" line resting on a measured number. Carousel points come from the brand's own captions and bio. The client is asked only for photos.

## 3. References: go deep, not first-screen

The first screens of a Pinterest search are Canva/Etsy template packs (grids of nine small posts). They are not references.

1. Search 6–8 different ways (the trade, the post type, the layout idea).
2. Find a pin made by a REAL business of the same kind, open it.
3. Read the "more like this" feed under it; open carousels and click through every slide.
4. Keep 8–10 screenshots in `brands/<brand>/refs/deep/`, each with its pin id.
5. Write `notes.md`: what the good ones share, as rules; what was deliberately not taken.

Take principles, never copy a layout whole. If the owner sends references, they outrank mine; a reference shows type and layout, not a licence to change the brand's colour or light.

## 4. Design rules that held up (start here unless the brand skill says otherwise)

- The photo is the hero and keeps its own colour. No grey veil, no ivory wash, no monochrome week. Tone only the edges (a warm brown gradient, not black) so white type reads.
- Never use a soft or out-of-focus photo as the hero unless the owner picks it.
- One serif, regular weight, centred, MEDIUM size: headline about 7–8% of the width (70–92 px at 1080), one slanted word. Giant headlines were rejected.
- One small spaced-caps line near the headline. Facts (day, hour, address, phone) small, at the bottom.
- Text sits where the photo is calm. Faces and hands stay free.
- A carousel changes its ground per slide: photo → flat brand colour with text only → photo with a shape. The flat colour is read from the brand's own photos or logo.
- Armenian: Noto Serif Armenian (variable width and weight; no true italic, the browser slants it), Noto Sans Armenian for labels. Bebas Armenian has no "՞". Line height in the middle (1.10–1.16).
- Rejected by the owner so far: ivory field with photo in a circle; whole week in black and white ("too gloomy"); colour-grade "moods" of the same post; English reference images mixed in with the posts.

## 5. Build

OLD WAY, kept as history only; build with `python3 kit/make.py <brand> <week>` (THE SYSTEM above). A Python script writes one HTML page of 1080×1350 `.p` posts; a node script renders each to JPG and flags text near the edges.

```bash
cd brands && ../illustrations/.venv-trace/bin/python <brand>_week<N>.py
cd ~/lemo-opuscar && node <library>/brands/<brand>_week<N>_shot.mjs posts | grep EDGE
```

Model to copy: `brands/ket_week1_e2.py` + `ket_week1_e2_shot.mjs` (helpers `photo()`, `brand()`, `foot()`, `ring()`).
Never overwrite a delivered version: every iteration is a new script and a new folder (`week-YYYY-MM-DD`, `-b`, `-c` …).

## 6. Check before sending

- `grep EDGE` prints nothing.
- Open EVERY post at full size, not only the sheet. Look for: text over a face or hand, a line touching a head, unreadable text on a light area, a missing "՞" or "՝".
- Every word on the post is from the plan, or is listed in the report as my own wording.
- For a new look, have an independent reviewer subagent look at the pictures before the owner does.

## 7. Report (to the owner, in plain Armenian)

Send only the posts (references separately, and only if asked). Say what changed, which photo is on which post, and plainly what was not checked or is unconfirmed. Then update the brand skill (verdict, new rule) and `skills/README.md`.
