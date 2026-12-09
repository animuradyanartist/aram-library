# THE WORKFLOW: the one order of work, from a new brand to a published post

This file is authoritative for WHAT comes after WHAT, what each stage must produce, and when work may move on. `AGENTS.md` is the entry; the skills say HOW each specialist works. Where any other file disagrees with this one, this one wins; then the owner's recorded rules (`docs/owner-rules/`, dated) decide matters of taste.

**NO SKIPPING. NO SHORTCUTS. NO SUBSTITUTIONS. NO FABRICATED EVIDENCE.**
Every stage below runs in this order for every applicable post. A stage that cannot be completed HOLDS the affected work and says exactly what is missing; it is never replaced by something easier (a screenshot for research, a colour palette for an identity, a package or template for a design, a renderer pass for a review, the designer's own opinion for the reviewers). Existing evidence is reused only after it is read and recorded. The code (`kit/aram_flow.py`, `kit/gate.py`, `kit/quality.py`) enforces the gates; the rules here hold even where the code cannot check them (quality of research, truth of a quote).

Aram works alone. The owner is asked only for what only she has: photos, facts, the look approval (once per brand), and a yes to publish.

---

## Stage O — Onboarding (once per brand; skill `skills/aram-onboarding/`)

Evidence: `brands/<brand>/onboarding.json` (schema at the end). Check: `python3 kit/aram_flow.py onboarding <brand>`.

| # | Stage | Inputs | Output (evidence) | Done when (the gate checks) | If it cannot be done |
|---|---|---|---|---|---|
| O1 | **Research** the brand and its market: profile, offer, audience, positioning, commercial goal; read 40–100 own posts and 8–20 relevant accounts in a real browser, read-only. Every number from an opened page; unknown stays unknown. | the brand's account URL | `docs/plans/<brand>-research.md`; in onboarding.json: `research.report`, `read_at`, `by`, `own_posts` (URLs), `competitors` (account URLs) | report exists; ≥ 40 distinct own-post URLs; ≥ 8 distinct competitor URLs | no browser: HOLD at O1, say so; never write a research file from memory |
| O2 | **Draft plan**: business objective, the three weekly formats, one "why" per post resting on a measured number | O1 | `docs/plans/<brand>-plan.md`; `draft_plan` | file exists | research of the wrong account: every line marked "needs the client's confirmation" |
| O3 | **Photos**: the brand's own originals, each opened at full size and indexed (what is in it, sharp or soft, where it is calm) | the client's photos | `photos/<brand>/own/*.jpg` + `index.txt`; `photos.folder` (= brand.json `photos`) | ≥ 3 usable JPGs + index | fewer than 3: HOLD, ask the client for photos, build nothing. Stock (`photos/stock/<field>/`) only with the owner's recorded yes for THIS brand (`photos.stock_approval`: by owner, at, her words, the rule: each photo used only for what it really shows); never generated people |
| O4 | **Deep references** (`skills/aram-onboarding/pinterest-method.md`): 6–8 different searches; real businesses and design studios of the trade, not template packs; open pins, follow "more like this", click through carousels | O1 | `brands/<brand>/refs/deep/NN-*.png` + `notes.md` (queries, files with pin ids, shared rules, what was not taken); `references.queries`, `references.items` [{url, files, principle}] | ≥ 6 distinct queries; 8–10 references, each one pin URL with ≥ 1 saved image and an observed principle | fewer than 8 real references: HOLD identity |
| O5 | **Identity**, from O1+O3+O4 only: concept, headline font from `fonts/` and different from every other brand, colours read from the brand's photos or logo, alignment, ONE graphic device, carousel system, what it must never do. Compare with every other brand's look. Add engine options if the look needs them (additive, for every brand). | O1, O3, O4, other brands' looks | `skills/<brand>/SKILL.md` "The brand's OWN look"; `brands/<brand>/brand.json`; `look` {source: brand_research_and_references, concept, typeface, graphic_device, distinction, colour_logic, layout_rules, carousel_rules, avoid} | all fields written; font file not another brand's; not another brand's colour + type | could pass as another brand recoloured: start O5 again |
| O6 | **Look test**: ONE post through the full chain P → B → D → R in look-test mode (`request <brand> --format picture --look-test`), then the OWNER's verdict on the look | O1–O5 | the look-test build (reviews included); `approve-look` records her words in `brands/<brand>/onboarding/owner-look-<run>.txt` and `approval` | status approved, by owner, her words saved, test images exist | she rejects: back to O5 (new identity), then a new look test |

Production for a brand is allowed only when O1–O6 are done. Before O6 is approved, only the one look-test post may be built, and it can go only to the owner.

## Stage P — Planner (skill `skills/aram-planner/`; `start_plan`, `replan_post`)

- **Inputs**: brand context (gate passed), history of every earlier plan and post, rejected ideas, measured results, owner rules; the request (Sunday week, or `request <brand> --format …`).
- **Responsibilities**: one business objective for the run; ideas new in MEANING (question and promise), not reworded; each post its own job; formats and dates; materials that exist; facts unconfirmed are marked and kept off the post.
- **Output**: a plan version in `brands/<brand>/flow/<run>/state.json` + the message to the brand in the dry outbox.
- **Done when**: the mechanical checks pass (formats, days, fields, numbers in the facts, no repeat of history or rejected ideas) AND the brand approves THAT exact version. A changed post is re-approved; unchanged posts keep their `rev`.
- **Gate**: the architect sees only the approved version.

## Stage B — Architect (skill `skills/aram-architect/`; `make_briefs`)

- **Inputs**: the approved post, the candidate photos (looked at), the references, the facts.
- **Responsibilities**: one communication objective; three concepts compared, one chosen; the exact on-image words and caption; every fact checked (image AND caption); the photo read (calm zone, what steals the eye, what must stay visible); hierarchy and reading order; observable checks for the art director.
- **Output**: `briefs/<post>-plan-v<N>-<rev>.json`.
- **Done when**: the brief passes its checks, or the post is returned to the planner with the exact missing photo or fact (never a placeholder).
- **Gate**: the art director builds only from a ready brief of the approved `rev`.

## Stage D — Art director (skill `skills/aram-art-director/`, craft `skills/aram-craft/`; `build_post`)

- **Inputs**: the brief, the brand identity, the saved reference images, the approved photo, `fonts/`, the engine schema.
- **Responsibilities**: three genuinely different compositions from the brand's identity, compared against brief and references, one chosen, all three recorded; render with `kit/make.py` (the only renderer); before answering a design or a fix, run `kit/aram_flow.py precheck <brand> <design.json>` (facts guard, own photos, engine checks on a debug render; costs no fix); never select or recolour a package or another brand's layout. **BRAND COLOURS AND REFERENCES LEAD (owner, 9 Dec 2026: «the main focus must be the brand colours and the references; remember it and make it very strict»).** Every colour on a post is one of the brand's own (`brand.json` `palette` + `flat` + `ink` + white); a new colour enters the palette only with the owner. Every post object names the saved reference it builds on and the ONE concrete device it takes from it: `"ref": {"file": "<file in the brand's refs>", "takes": "<device>"}` ("flat field" or "heavy sans" is a rule, not a device); different posts of a week take different devices. `brand_lead_guard` in `kit/brand.py` enforces this in `precheck` and in `build_post`: a design without it never reaches a reviewer, and the art director fails a post that does not visibly carry its named device.
- **Output**: `brands/<brand>/weeks/flow-<run>-<post>-<rev>.json`, the render `brands/<brand>/kit-…/`, `design.json` with decisions.
- **Done when**: stage R passes.

## Stage R — Review (skill `skills/aram-review/`; `kit/quality.py`)

1. **Technical**: `kit/make.py` checks (EDGE, SMALL, BIG/TINY-HEAD, UPPER-ԵՎ, OVERLAP) print `CHECKS OK`; facts guard on image and caption; only the brand's approved photos.
2. **Judges, ONE round per version**: at most THREE fresh reviewers (owner, 9 Dec 2026: «max 3; the time goes to design; everything in 7 minutes») — typographer and photo editor (with the source photos), fact and language checker, art director (with the brand's references, who first reads the 320 px copy as a stranger in a feed). At most ONE fix, verified once. A simple post has no photo: two reviewers (fact and language checker, art director) who together score every dimension.
3. **Rubric**: hook, concept, brand, composition, typography, craft, copy_truth, action, format; each scored per slide WITH a concrete visible observation. Pass: critical (hook, concept, brand, copy_truth) ≥ 9, the rest ≥ 8, mean ≥ 9, no open defect.
4. **Fix**: at most two fixes. After each, ONE verification re-scores the whole rubric and checks every judge defect individually. Not a second judges round.
5. **Independence**: a review counts only from a fresh reviewer (a new model request through the API or CLI, or a separate handoff answer). Authored answers and the designer's own opinion never count; such a build is held.
- **Output**: `package/<post>-<rev>/` (PNG, `-320w.png`, caption, design.json, reviews.json).
- **Done when**: status `ready for publish approval` (or, for O6, `look test ready…`). Anything else is HELD with its defects listed.

## Stage S — Delivery and publishing

- The brand receives the finished post with its caption and a separate publish button; the owner's report (plain Armenian) lists the files, my own wording, unconfirmed facts, every check that ran and what did not.
- Publishing only after an explicit yes for THAT post. Plan approval, look approval and publish approval are three different decisions.
- A delivered version is never overwritten: a new attempt is a new run or week name.
- New rules and verdicts are written down: the brand's into its skill, all brands' into the right skill, the owner's words into `docs/owner-rules/`.

---

## Formats (owner, 9 Dec 2026)

| Format | Needs | If missing |
|---|---|---|
| Picture | ONE approved photo that carries the headline | the architect returns it to the planner, naming the photo |
| Carousel (cover + 2) | a cover photo; inner slides follow the brand's carousel rule (default: flat colour with text, a diagram or a drawing) | cover on flat colour |
| Simple post | the brand's field, font, device and ONE sentence (its own caption or bio line, a tip from the plan, or a question); no unconfirmed fact | never blocked; two reviewers |

## Requests and how they enter the same chain

| Request | Command | Stages |
|---|---|---|
| New brand | `onboarding <brand>` → O1–O5 → `request <brand> --format picture --look-test` → `approve-look` | O, then P B D R for one post |
| The week (Sunday) | `run-sunday` | P B D R × 3 |
| A week now / one post / a carousel | `request <brand> --format picture,carousel,simple` / `--format picture` / `--format carousel` | P B D R |
| "Use this template / style / package" | refused: a format is a format; the look is the brand's own identity | — |
| Telegram "➕ Նոր փոստ" | `update` → `request` | P B D R |

## Limits that save money without losing quality

- One judges round per version; the verification after a fix is one request. Never a new round only to raise scores.
- Research (O1) and references (O4) are done once per brand and reused; they are re-done only when stale or found wrong.
- Do not rebuild a post that waits for a photo or a fact.
- A cheaper path is never a reason to skip a stage.

## Mistakes already made (do not repeat)

| Mistake | Rule |
|---|---|
| One brand's look recoloured for another (Nish C/D in Ket's look) | O5 |
| Fonts from Google while the owner's Armenian fonts sat in `fonts/` | O5: `fonts/` first |
| A "handover day" post on a render | B: the picture must carry the claim, else hold |
| A layout sent "for now" with caveats | S: nothing half-ready goes to the owner |
| A drawing made by an edge filter, three times | drawings of a render are drawn by hand (`inset.draw`) |
| Four judge rounds on three slides | R: one round |
| A delivered folder overwritten | S: new name |
| MyGift: references saved, then only general rules taken from them; six posts from one template; colours invented (9 Dec 2026) | D: brand palette only + a named reference device per post (`brand_lead_guard`) |
| Six GoTravel posts made from one Pinterest search, 22 posts read, no look test, the designer's own "ok" as the review (9 Dec 2026) | O1, O4, O6, R5: the gate now holds such work |

## onboarding.json (version 2)

```json
{
 "version": 2, "brand": "<brand>",
 "research": {"report": "docs/plans/<long-name>-research.md", "read_at": "YYYY-MM-DD", "by": "who read it, with what tool",
              "own_posts": ["https://www.instagram.com/p/…/", "… ≥ 40"], "competitors": ["https://www.instagram.com/<account>/", "… ≥ 8"]},
 "draft_plan": "docs/plans/<long-name>-plan.md",
 "photos": {"folder": "photos/<brand>/own", "stock_approval": null},
 "references": {"notes": "brands/<brand>/refs/deep/notes.md", "queries": ["… ≥ 6"],
                "items": [{"url": "https://www.pinterest.com/pin/<id>/", "files": ["brands/<brand>/refs/deep/01-….png"], "principle": "what was taken"}]},
 "look": {"source": "brand_research_and_references", "concept": "", "typeface": "", "graphic_device": "", "distinction": "",
          "colour_logic": "", "layout_rules": "", "carousel_rules": "", "avoid": ""},
 "approval": {"status": "pending"}
}
```
`approval` is written only by `aram_flow.py approve-look` from the owner's own words. Nobody writes "approved" by hand.
