---
name: aram-craft
description: Craft knowledge for Aram's art director — design rules that held up, every brand's own look, the engine and its options, Armenian typography, the owner's rejected list. Read during stage D of WORKFLOW.md. This is knowledge, not a workflow: the order of work is AGENTS.md → WORKFLOW.md → kit/aram_flow.py.
---

# Aram craft: what a good post for one of Aram's brands is made of

Knowledge for the art director (and the reviewers). It does not decide the order of work: `AGENTS.md` → `WORKFLOW.md` → `kit/aram_flow.py` do. Never start a post here; start it with `python3 kit/aram_flow.py request …` or the weekly run.
The owner's words on the standard: "until you are sure as art director that the post is good, don't send it to me".

## The engine (machinery shared by all brands)
Typography machinery: `docs/typography.md` (registry, faces, pairing, leading, fitting, the font checks). Every letter is live text from a real font file; a face's missing mark is a rewrite, never a fallback.
`kit/make.py` + `kit/shot.mjs` render engine post objects (`engine-post.md`) from `brands/<brand>/weeks/<file>.json` with the brand's `brand.json`; automatic checks EDGE, SMALL (<22 px), BIG/TINY-HEAD (outside the brand's range, default 56–92 px), UPPER-ԵՎ, OVERLAP must print CHECKS OK. Templates `photo` and `flat` and their options are tools, not looks: a layout need no option covers is added to the engine as an option, so the next brand has it too. The flow calls the engine; by hand it makes a debug render marked NOT-FOR-DELIVERY.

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

## The brand's library

Every brand has its own skill in this library: `skills/<brand>/SKILL.md` (ket-yoga, nish-design, rs-wedding, as-cleaning, getap-guesthouse, kapan-lodge; index in `skills/README.md`). Read it right after this file. Every brand keeps four things. Before designing, say which of the four is missing.

| Thing | Where |
|---|---|
| Research | the brand's research sub-tab in the Claude Doc "Aram weekly plans — all brands" |
| Plan | the brand's tab in the same doc (3 posts, dates, "why" line, client message) |
| Images | `photos/<brand>/own/` + `index.txt` (one line per photo: what is in it, colour or b/w, sharp or soft) |
| References | `brands/<brand>/refs/` (owner's own references are named `owner-*`; mine go in `refs/deep/` with `notes.md`) |

The brand skill holds what is not in those four: facts with their source, the brand's look (type, colour, layout rules), the model script, the owner's verdicts, open gaps.

Hard rules:
- Only the brand's own photos (onboarding O3). Stock only with the owner's recorded yes for that brand (`photos.stock_approval`), each photo used only for what it really shows; never generated people.
- Never invent a fact, price, hour or number. Every fact in a post comes from the plan or from a page that was opened; if a fact is unconfirmed (an hour from an old post), say so in the report.
- A plan that exists is followed exactly. Gaps are flagged, the plan is not rebuilt.
- Nothing is published or sent to a client without the owner's explicit yes.

Research, references and identity: `skills/aram-onboarding/` (WORKFLOW.md stage O).

## Design rules that held up (start here unless the brand skill says otherwise)

- The photo is the hero and keeps its own colour. No grey veil, no ivory wash, no monochrome week. Tone only the edges (a warm brown gradient, not black) so white type reads.
- Never use a soft or out-of-focus photo as the hero unless the owner picks it.
- One serif, regular weight, centred, MEDIUM size: headline about 7–8% of the width (70–92 px at 1080), one slanted word. Giant headlines were rejected.
- One small spaced-caps line near the headline. Facts (day, hour, address, phone) small, at the bottom.
- Text sits where the photo is calm. Faces and hands stay free.
- A carousel changes its ground per slide: photo → flat brand colour with text only → photo with a shape. The flat colour is read from the brand's own photos or logo.
- Armenian: Noto Serif Armenian (variable width and weight; no true italic, the browser slants it), Noto Sans Armenian for labels. Bebas Armenian has no "՞"; Garun and Zaritap have none of «՞ ՜ ՝ ։»; Artsakh has no «և ՜ «»»; no display face has «֏» (`python3 kit/fonts.py audit`). Line height in the middle (owner: Bebas 1.00, Artsakh 1.05, Noto 1.08, ArmBahamas 1.10, Olive 1.16).
- Rejected by the owner so far: ivory field with photo in a circle; whole week in black and white ("too gloomy"); colour-grade "moods" of the same post; English reference images mixed in with the posts.

## Checking by eye (every final picture)
Open EVERY picture at full size and the 320 px wide copy. Text over a face or hand, a line touching a head, text on a light area, a missing «՞» or «՝», a calque, a claim the picture cannot carry. Every word is from the brief or recorded as own wording. Reviews: `skills/aram-review/`.
