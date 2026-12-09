# Archive: kept for history and as a design-resource library, NOT a production path

Nothing in this folder is used to make a real brand's post. The production path is the one in `AGENTS.md`.
Moved here on 9 Dec 2026 (refactor branch `refactor/one-workflow`) with `git mv`, so every file keeps its history (`git log --follow`).

| Folder | Was | What it still is good for |
|---|---|---|
| `package-system/guide/`, `variants/`, `groups/`, `var/`, `layouts.json`, `index.html` | the 28–29 Nov package system: 6 packages × 20 templates × 7 colour groups, its builders and viewer | a DEMO library: layout ideas, colour-role thinking, the owner's verdicts on packages (`docs/owner-rules/`). Never applied or recoloured for a real brand. |
| `package-system/il-e/`, `package-system/illustrations/` | the SVG icon set and the hand-drawn illustration packs (hf-a…hf-e, set-a, v2) | design resources a brand's art director MAY use when the brand's own look calls for illustration; cite the file in the design decisions |
| `brand-scripts/` | one-off per-week scripts (`ket_week1*.py`, `nish_*.py`, `rs_wedding_*.py`, `autolot*.py` and their `*_shot.mjs`) from before `kit/make.py` | history of how earlier versions were built; paths inside them are relative to the old place and they are not runnable from here |
| `demo-brands/` | package demo outputs for autolot, chayniydomik, ibt-school, kwisty, restohub, restohub-text (no brand.json, no research) | history only |

Old paths in `docs/owner-rules/` (e.g. `guide/ARAM-GUIDE.md`, `groups/g4`) now live under `archive/package-system/`.
The local Python venv `illustrations/.venv-trace` (untracked) is not moved; use `python3` with `requirements.txt` (see `AGENTS.md`).
