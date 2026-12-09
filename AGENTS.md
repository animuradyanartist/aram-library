# START HERE — every AI agent, every request (Claude, ChatGPT, Codex, any other)

This repo makes Instagram posts for small brands at a professional studio's level: own research, own references, an identity per brand, three specialists, independent reviews. This file is the ONE entry point. It tells you where to start, what is authoritative, what you must produce, and when you may deliver.

## 1. Authority, in this order
1. **`WORKFLOW.md`** — the stages, their order, inputs, outputs, done-criteria, gates. Read it in full before any brand work.
2. **The owner's recorded rules** — `docs/owner-rules/*.md` (dated; they outrank your taste).
3. **The role skills** — `skills/aram-onboarding/`, `skills/aram-planner/`, `skills/aram-architect/`, `skills/aram-art-director/`, `skills/aram-review/`: how each specialist works. Craft knowledge for the art director: `skills/aram-craft/`.
4. **The brand** — `brands/<brand>/onboarding.json` (the index of its evidence), `brands/<brand>/brand.json`, `skills/<brand-long-name>/SKILL.md` (facts with sources, its own look, verdicts). The table in `skills/README.md` maps short and long names.
Anything in `archive/` is history and a demo library, never a production source.

## 2. The non-negotiable rule
**NO SKIPPING. NO SHORTCUTS. NO SUBSTITUTIONS. NO FABRICATED EVIDENCE.** Every applicable stage, in order, for every request: one post, a carousel, six posts, a week, "use this repo", or a brand URL. Never select or recolour a ready-made package, template or another brand's look. If a stage cannot be done, HOLD the affected work and write exactly what is missing and what actually ran. Never claim research, rendering, looking at an image or an independent review happened when it did not. Cost, time, model or environment is never a reason to skip.

**BRAND COLOURS AND REFERENCES LEAD (owner, 9 Dec 2026: «the main focus must be the brand colours and the references; remember it and make it very strict»).** Every colour on a post is one of the brand's own (`brand.json` `palette` + `flat` + `ink` + white); a new colour enters the palette only with the owner. Every post object names the saved reference it builds on and the ONE concrete device it takes from it: `"ref": {"file": "<file in the brand's refs>", "takes": "<device>"}` ("flat field" or "heavy sans" is a rule, not a device); different posts of a week take different devices. `brand_lead_guard` in `kit/brand.py` enforces this in `precheck` and in `build_post`: a design without it never reaches a reviewer, and the art director fails a post that does not visibly carry its named device.

## 3. The one production path
```bash
python3 kit/aram_flow.py onboarding <brand>                     # where the brand stands: O1–O6 done / missing, what is allowed
python3 kit/aram_flow.py request <brand> --format picture       # one post (or carousel, or picture,carousel,simple), any day
python3 kit/aram_flow.py run-sunday                             # the weekly plans of enrolled brands (brands/flow.json)
python3 kit/aram_flow.py update reply.json                      # the brand's approval / change / button
python3 kit/aram_flow.py briefs <brand> <run>                   # architect, approved version only
python3 kit/aram_flow.py build <brand> <run> <post>             # art director + reviews; package only if it passes
python3 kit/aram_flow.py show <brand> <run>                     # the whole chain for one run
```
- New brand: WORKFLOW.md stage O (research, plan, photos, references, identity), then `request <brand> --format picture --look-test`, then the owner's verdict with `approve-look`.
- `kit/make.py` is the renderer the flow calls. Run by hand it makes a debug render marked NOT-FOR-DELIVERY.
- Exit code 2 and `"result": "HELD"` means a gate stopped you: do the missing stage; do not route around it.

## 4. Models and tools (model-independent)
- Specialists and reviewers are called through `kit/aram_model.py`: the Anthropic API when `ANTHROPIC_API_KEY` is set, else the `claude` CLI if installed (`ARAM_CLI_MODEL`, default opus), else set `ARAM_MODEL_BACKEND=handoff` + `ARAM_HANDOFF_DIR`: each request is written as `req-NN-<purpose>.json` and waits for `ans-NN-<purpose>.json`. With handoff, the agent running the flow answers the specialist requests itself, and MUST answer every `judge-*` and `verify` request from a fresh context that did not design the post (a new subagent / a new chat), recording which.
- `--answers file.json` replays pre-written answers (tests, or a specialist answer written by the operating agent). It is recorded everywhere; a review answered that way never counts, so the post is held.
- Research and references need a real browser (Claude in Chrome, or any browser tool you have), read-only. Without one, O1/O4 are HELD.

## 5. What you deliver, and when
Only a post whose status is `ready for publish approval` (or, during onboarding, `look test ready…` to the owner only), from `brands/<brand>/flow/<run>/package/`. With it, in plain Armenian for the owner: the files, which photo is on which, your own wording, unconfirmed facts, every check that ran (technical, judges with their backend, verification) and what did not run. Nothing is published or sent to a client without the owner's explicit yes for that post.

## 6. Setup
```bash
npm run setup                                 # the renderer (playwright-core + Chromium)
python3 -m pip install -r requirements.txt    # Pillow, numpy, opencv, anthropic
python3 -m unittest discover tests            # the gates and the chain, offline
```
Fonts: `fonts/` (Armenian display faces) and `fonts/google/` (open licence, local). `fonts/coronet.ttf` has an unknown licence: samples only.

## 7. Where things are
| Path | What |
|---|---|
| `WORKFLOW.md` | the authoritative stages |
| `kit/aram_flow.py` | the only production path (orchestrator) |
| `kit/gate.py` | onboarding evidence gate (O1–O6) |
| `kit/brand.py` | one brand's context, rules, facts guard |
| `kit/quality.py` | the one quality system: roles, rubric, thresholds, independence |
| `kit/make.py`, `kit/shot.mjs` | the renderer and its technical checks |
| `kit/aram_model.py` | model backends (api, cli, handoff) |
| `skills/` | role skills, craft knowledge, one skill per brand, vendored design skills |
| `brands/<brand>/` | brand.json, onboarding.json, refs/deep, flow/ runs, every render (history) |
| `photos/<brand>/own/` | the brand's photos; `photos/stock/` only with a recorded owner yes per brand |
| `docs/plans/`, `docs/research-notes/` | research and plans; `docs/owner-rules/` the owner's rules |
| `docs/ARCHITECTURE.md` | why the repo is shaped this way; what was consolidated and archived |
| `archive/` | the old package system, one-off scripts, demo brands, the old "new post" door: history only |

Client photos and research are private: never make this repo public.
