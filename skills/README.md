# Aram skills library

One base skill and one skill per brand. Owner's rule (8 Dec 2026): every brand keeps research, plan, images and references, and has its own skill so posts come out at the same quality.
To make posts for a brand: read `aram-posts/WORKFLOW.md` (the order of work), then `aram-posts/SKILL.md`, then the brand's skill.

| Skill | Brand | Research | Plan | Images | References | Look | Posts made |
|---|---|---|---|---|---|---|---|
| `aram-posts` | base method for all brands | — | — | — | — | — | — |
| `ket-yoga` | Ket Yoga Studio | yes | yes | 12 photos | owner's 2 + 10 studied | chosen (version e2) | week 9–13 Dec 2026 |
| `nish-design` | Nish Design Studio | numbers from the wrong account | yes | partly | owner's 5 | 5 variants, none chosen | 7 Dec post only |
| `rs-wedding` | RS Wedding Design | yes | yes | from its own Instagram (9 Dec) | 10 studied | "White cloth, fine line", built in the engine | week 14–18 Dec 2026, version d |
| `as-cleaning` | AS Cleaning Service | yes | yes | none | none | not chosen | none |
| `getap-guesthouse` | Getap Guesthouse | yes | yes | none | none | not chosen | none |
| `kapan-lodge` | Kapan Lodge (project) | yes | yes | none | none | not chosen | none |

Not in the library: GARANTLAW and AGFOOD (the links sent on 6 Dec 2026 did not open; correct links are needed).
Not connected to the Zarg app's Aram (owner, 8 Dec 2026: "do not connect yet").

## The system (9 Dec 2026)
Engine `kit/make.py` + `kit/shot.mjs`; per brand `brands/<brand>/brand.json`; per week `brands/<brand>/weeks/<week>.json`. One command builds the pictures, runs the automatic checks and writes the five judges' briefs. Set up for: nish, ket. Not yet: rs-wedding, as-cleaning, getap-guesthouse, kapan-lodge (no photos, no look).

## Looks (9 Dec 2026)
Every brand has its own look from its own deep Pinterest references (`brands/<brand>/refs/deep/`): Ket = centred serif + rings; Nish = "The working drawing"; RS Wedding = "White cloth, fine line"; AS Cleaning = «Մաքուր շերտ»; Getap = "The host drew on the photo"; Kapan Lodge = «Проектный лист». Only Ket's is built in the engine so far.

## Design skills Aram loads when he makes a post (9 Dec 2026)
Registered in `skills/catalog.json`, one master copy each in `skills/vendor/` (sources, commits, licences, our four marked changes: `skills/vendor/SOURCES.md`).

| Skill | Used for | When |
|---|---|---|
| `canvas-design` | the visual idea: main accent, composition, crop, where the text sits | every picture post; a carousel's cover and direction |
| `carousel-skill` | slide structure, preflight, assembly and export | carousels |

How Aram applies each one: `skills/aram-posts/adapters/`. The door: `kit/new_post.py` ("New post": decide → design → render → phone-size check, at most two fixes → dry preview). Tests: `tests/test_new_post.py`. `test-cafe` and `test-studio` are test brands with demo stock photos, never published.

## The weekly flow: three specialists (9 Dec 2026)
Registered in `skills/catalog.json` under `roles`; run by `kit/aram_flow.py`; enrolled brands, timezone and Sunday hour in `brands/flow.json`.

| Order | Skill | Does | Hands over |
|---|---|---|---|
| 1 | `aram-planner` | every Sunday (brand's timezone) the next Monday–Sunday plan, new in meaning; the brand approves, changes or replaces one post | the approved plan version |
| 2 | `aram-architect` | one production brief per approved post: photo checked, on-picture text apart from caption, layout, checks | `brands/<brand>/flow/<week>/briefs/` |
| 3 | `aram-art-director` | builds the post with canvas-design / carousel-skill / `kit/make.py`, looks at full size and 320 px, fixes, packages | preview + caption + files, with a separate publish approval |

```bash
python kit/aram_flow.py run-sunday --now 2026-12-13T10:05     # simulate; safe to repeat
python kit/aram_flow.py update reply.json                       # a Telegram-style update (approve / change / replace / text)
python kit/aram_flow.py briefs ket 2026-12-14
python kit/aram_flow.py build ket 2026-12-14 p1
python kit/aram_flow.py show ket 2026-12-14                     # the chain for every post
```
Everything goes to a dry outbox (`brands/<brand>/flow/<week>/outbox.json`). No scheduler, no bot and no publishing are connected in this repo. Tests: `tests/test_aram_flow.py`.
