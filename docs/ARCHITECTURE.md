# Aram Library: architecture (refactor `refactor/one-workflow`, 9 Dec 2026)

## The shape
```
AGENTS.md ─────────────── the one entry (every model)          CLAUDE.md = pointer + Claude-only tool notes
   │
WORKFLOW.md ───────────── the one order of work: O1–O6 → P → B → D → R → S, gates and evidence
   │
kit/aram_flow.py ──────── the only production path (onboarding | request | run-sunday | update | briefs | build | approve-look | show)
   ├─ kit/gate.py         onboarding evidence gate (brands/<b>/onboarding.json), fails closed
   ├─ kit/brand.py        one brand's context: identity, references (images), photos, facts, history, facts guard
   ├─ kit/quality.py      the one quality system: 5 roles (2 for simple), 9-dimension rubric, floors, independence
   ├─ kit/aram_model.py   api | cli | handoff (+ fake/authored for tests, never counted as a review)
   └─ kit/make.py+shot.mjs  the renderer + technical checks; by hand = debug render (NOT-FOR-DELIVERY)
skills/aram-onboarding | aram-planner | aram-architect | aram-art-director | aram-review    one skill per specialist
skills/aram-craft      craft knowledge for D and R (rules that held up, every brand's look, engine schema, adapters)
skills/<brand>/        one per brand: facts with sources, its OWN look, verdicts
brands/<brand>/        brand.json, onboarding.json, refs/deep, weeks/ (engine sources), kit-*/ (renders), flow/<run>/ (state, briefs, package)
archive/               the package system, one-off scripts, demo brands, the old "new post" door: history and a design-resource library
```
Code = `kit/`; knowledge = `skills/`, `docs/`; brand data = `brands/`, `photos/`; history = `archive/`, git.

## Before → after
| | Before (main, 0e9c6fa + draft PR #3) | After |
|---|---|---|
| Entry documents an agent had to reconcile | `AGENTS.md`, `CLAUDE.md`, `README.md`, `docs/workflow-entry.md`, `skills/aram-posts/WORKFLOW.md`, `skills/aram-posts/SKILL.md` ("daily routine": write a week JSON, run make.py), `guide/ARAM-GUIDE.md` (packages) | `AGENTS.md` (entry) → `WORKFLOW.md` (authority); `CLAUDE.md` is a 6-line pointer; `README.md` for humans |
| Ways to produce a post | 4: `kit/make.py` by hand (the base skill's daily routine), `kit/new_post.py` ("New post" door), `kit/aram_flow.py` (weekly), the package system / per-week scripts | 1: `kit/aram_flow.py` (`request` for one post/carousel/week now, `run-sunday` for the week, the Telegram "➕ Նոր փոստ" button routes to `request`). make.py by hand = debug only |
| Quality systems | 4: hard-coded 5 judges text in make.py (for an agent), `quality_gate.py` (one model review), PR #3's `workflow_review.py` + `review_defects`, the designer's own "check ok" | 1: `kit/quality.py`, used by the flow and by make.py's `judges.md` |
| Onboarding enforcement | none in code (draft PR #3 added `workflow_gate.py` with stages A1–A6) | `kit/gate.py`: O1–O6 with counted, linked evidence; look-test vs production levels; O6 written only by `approve-look` from the owner's words |
| Independence of reviews | not checked: authored or self-written answers passed | every review records its backend; reviews from authored answers never deliver (held) |
| Phone copies | two conventions (320 px tall via sips; 320 px wide in the flow) | one: 320 px wide |
| Stock photos | contradiction: "no stock" (CLAUDE.md, base skill) vs owner's 9 Dec rule (Unsplash allowed) and make.py silently falling back to `photos/stock` | allowed only with the owner's recorded yes per brand (`photos.stock_approval`); make.py never falls back |
| Python in `kit/` | 1,389 lines in 5 files (+ PR #3: workflow_gate, workflow_review) | 1,534 lines in 6 files, one path |
| Tests | 9 failing on main (`test_specialist_quality`), 3 suites for 3 doors | 29 passing: the chain, the gate on real Ket evidence and synthetic breakages, quality floors, independence, bypasses, renderer debug marker |

## What happened to each piece
| Piece | Decision |
|---|---|
| `kit/new_post.py`, `tests/test_new_post.py` | archived (`archive/kit-new-post/`): its carousel-skill render path bypassed the engine checks; its door is now `request` |
| `kit/quality_gate.py`, PR #3's `workflow_gate.py`, `workflow_review.py`, `tests/test_quality_gate.py`, `test_workflow_gate.py`, `test_specialist_quality.py` | merged into `kit/quality.py` / `kit/gate.py`; removed (history in git) |
| `docs/workflow-entry.md`, `docs/quality-gate-v2.md`, `skills/aram-posts/WORKFLOW.md`, `kit/pinterest-brief.md` | merged into `WORKFLOW.md`, `skills/aram-review/`, `skills/aram-onboarding/pinterest-method.md` |
| `skills/aram-posts/` | renamed `skills/aram-craft/` and reduced to craft knowledge (no order of work, no "write a week JSON" routine) |
| package system (`guide/`, `variants/`, `groups/`, `var/`, `layouts.json`, `index.html`), per-week scripts, demo brands | archived with `git mv` (history kept); illustration packs remain usable resources, cited in design decisions |
| fonts, photos, references, brand skills, owner rules, research, plans, every render ever made | kept in place |
| `skills/vendor/canvas-design`, `carousel-skill` | kept as thinking methods for the art director; they no longer render |

## Gates (what the code enforces)
- `request`/`run-sunday`: brand exists; onboarding allows the level (production = O1–O6, look-test = O1–O5 and exactly one post); format is picture, carousel or simple (a style/package/template name is refused).
- `briefs`: only the approved plan version.
- `build`: approved plan + ready brief of the same `rev`; only the brand's approved photos; facts guard on image and caption; make.py checks; ONE judges round (5 roles, 2 for simple) with every dimension scored with evidence; floors 9/8/mean 9; ≤ 2 fixes each verified by one fresh review; all reviews from fresh backends; otherwise HELD with the defects.
- `approve-look`: a finished LOOK_READY test exists; the owner's words are saved; only then O6.
What the code cannot check (stays the specialist's duty, recorded with who and when): whether research was read well, whether a quote is real, whether a reference is good taste.

## Model independence
No instruction file is model-specific except `CLAUDE.md`'s tool notes. Any agent runs the same commands. Without API or CLI credentials, the handoff backend writes each request as a file; specialist requests may be answered by the operating agent (recorded), review requests must be answered by a fresh context (a new subagent or chat) and are recorded as handoff.

## Limits
- Brands other than Ket have no onboarding evidence yet; they are held at O1 until their research, references and look test are recorded (GoTravel: 22 posts read and one Pinterest search, so it is held honestly).
- Ket is at O6: production waits for the owner's verdict on a look test.
- `docs/owner-rules/` mixes Aram rules with rules from other projects; the planner reads only the Aram ones by name.
- The rubric is a model's judgement; scores are evidence-backed estimates, not proof. Owner approval and real results remain the measure.
