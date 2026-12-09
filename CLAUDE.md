# Aram library: how to work in this repo

This repo makes Instagram posts for small brands at art-director quality. It holds the engine, each brand's photos, references, plan and look, the owner's recorded verdicts, and the checks every post must pass. If you are Claude (or another agent) opened in this folder, this file is your start.

## Read in this order, before making anything
1. `skills/README.md`: which brands exist and what each one has.
2. `skills/aram-posts/WORKFLOW.md`: the order of work, step by step, from a new brand to a delivered post. Follow it exactly. `skills/aram-posts/SKILL.md` beside it explains the pieces (engine, looks, the five judges).
3. `skills/<brand>/SKILL.md`: the brand's facts with sources, its own look, the owner's verdicts, open gaps. The skill folder and the plan file carry the brand's long name (`skills/nish-design/`, `docs/plans/nish-design-plan.md`), while `brands/` and `photos/` use the short one (`brands/nish/`): the table in `skills/README.md` gives both.
4. `docs/plans/<brand>-plan.md` and `<brand>-research.md`: the approved weekly plan and the research behind it. A plan that exists is followed exactly.
5. `docs/owner-rules/`: the owner's rules as they were recorded, with dates and reasons. They outrank your own taste.

All paths in the skills are relative to the repo root. Older notes may mention `/Users/animuradyan/project/Zarg-video/aram-library`, `~/lemo-opuscar` or `illustrations/.venv-trace/bin/python`: read those as the repo root, the repo root, and `python3`.

## One-time setup
```bash
npm run setup
python3 -m pip install -r requirements.txt
```
Needs Node 18+ and Python 3.9+. `npm run setup` installs the renderer and its browser; the Python packages (Pillow, numpy, OpenCV) are used by the engine for photo work and the 320 px copies.

## Fonts
Every typeface the library uses is in `fonts/`: the Armenian display faces as `.ttf` (Bebas, Olive, Bahamas, Artsakh, Cosi, Garun, Zaritap, Coronet, Allegro) and the open-licence Google faces in `fonts/google/` (Noto Sans Armenian, Noto Serif Armenian, Noto Serif Display, Train One, Imperial Script, Squada One, with `fonts.css`). The engine (`kit/make.py`) loads only these local files. The older package builders in `guide/` and `variants/` still link Google Fonts online for the same families; offline, point them at `fonts/google/fonts.css`.

## Make a week of posts
```bash
python3 kit/make.py <brand> <week>
```
`brands/<brand>/brand.json` is the brand, `brands/<brand>/weeks/<week>.json` is the only file written for a new post. Output goes to `brands/<brand>/kit-<week>/`: `posts/`, `small/` (320 px), `checks.txt`, `judges.md`. The command must end with `CHECKS OK`. It refuses to build into a folder that already has posts: add `--again` while you are still working on that week, and use a new week name once a version has been shown to the owner. Check every picture yourself first, then start the five judges from `judges.md` as five fresh subagents in one message, ONCE per version; fix, rebuild, check by eye. Nothing is shown to the owner while a BLOCKER is open.

## "New post": one request, one checked preview
```bash
python3 kit/new_post.py --brand <brand> [--format picture|carousel] [--lang hy] [--idea "..."]
python3 kit/new_post.py --update update.json     # a Telegram bot update: {"brand", "message": {"text": "➕ Նոր փոստ"}, "prefs": {...}}
```
Aram chooses what the owner did not (format, topic, photo), designs with the skills in `skills/catalog.json` (`canvas-design`, `carousel-skill`), renders, looks at the final PNG at phone size, fixes at most twice, and writes the Telegram request to `brands/<brand>/new/<run>/outbox.json` without sending it. Each run keeps `run.json` (every step and what really ran). The model is called through `kit/aram_model.py`: the Claude API when credentials are set (`ANTHROPIC_API_KEY` or `ant auth login`; no Claude Code needed), else `claude -p`. Extra setup for carousels: `python3 -m pip install playwright img2pdf anthropic && python3 -m playwright install chromium`. Tests: `python3 -m unittest tests/test_new_post.py`.

## Rules that are never broken
- Every brand has its own look from its own references (`brands/<brand>/refs/deep/notes.md`). Never one brand's look with another's colours.
- Only the brand's own photos (`photos/<brand>/own/`). No stock, no generated people in client posts.
- Never invent a fact, price, hour or number. Every word on a post comes from the plan or from a page that was opened; your own wording is listed in the report.
- If a post's picture cannot carry its claim (no real photo of the thing named), do NOT build a placeholder: hold that post, say exactly which photo is needed, deliver the others (WORKFLOW.md, step B3).
- Never overwrite a delivered version: a new iteration is a new week name (`…-b`, `-c`).
- Open every picture at full size and at 320 px before judging it. A check you did not run is reported as not run.
- Nothing is published or sent to a client without the owner's explicit yes.
- Reports to the owner are in plain Armenian.

## What is where
| Path | What |
|---|---|
| `kit/` | the post engine (`make.py`, `shot.mjs`) and the Pinterest research brief |
| `skills/` | base skill + one skill per brand |
| `brands/<brand>/` | `brand.json`, `weeks/`, `refs/`, every built version (kept as history, including rejected ones) |
| `photos/<brand>/own/` | the brand's own photos with `index.txt` |
| `docs/plans/` | weekly plans and research (copied on 9 Dec 2026 from the Claude Doc "Aram weekly plans — all brands") |
| `docs/research-notes/` | the first research notes per brand |
| `docs/owner-rules/` | the owner's recorded rules and decisions |
| `guide/`, `variants/`, `groups/`, `illustrations/`, `il-e/`, `fonts/`, `layouts.json` | the older package system: 6 packages × 20 templates × 7 colour groups. Start at `guide/ARAM-GUIDE.md` |
| `photos/stock/` | Unsplash photos by field, for package demos only, never for a client's posts |

## What this repo cannot give you
- The quality depends on the model that reads it. It was built and judged with Claude's strongest model in Claude Code; a weaker model following the same files will make weaker posts.
- Research and Pinterest references need a real browser (the owner's Chrome). Without one, work only from what is already saved here.
- `fonts/coronet.ttf` (ArmCoronet) has an unknown licence: samples only until cleared.
- Client photos and research here are private. Do not make this repo public.

## The weekly flow: planner → architect → art director (9 Dec 2026)
```bash
python3 kit/aram_flow.py run-sunday [--now 2026-12-13T10:05]    # every enrolled brand (brands/flow.json), Sunday from its hour, its timezone; safe to repeat
python3 kit/aram_flow.py update update.json                     # the brand's reply: approve / change / replace one post / a text reply, with the plan version it answers
python3 kit/aram_flow.py briefs <brand> <week>                  # architect: one brief per post of the APPROVED version
python3 kit/aram_flow.py build <brand> <week> <post>            # art director: design, kit/make.py, full size + 320 px look, fix, package
python3 kit/aram_flow.py show <brand> <week>                    # the chain: brand → week → approved version → post → brief → final picture
```
Skills: `skills/aram-planner/`, `skills/aram-architect/`, `skills/aram-art-director/`. State per brand and week in `brands/<brand>/flow/<week>/` (state.json, notes.md, briefs/, package/, outbox.json). All messages go to the dry outbox; no scheduler, bot or publishing is connected. First real run: `brands/ket/flow/2026-12-14/ACCEPTANCE.md`. Tests: `python3 -m unittest discover tests`.
