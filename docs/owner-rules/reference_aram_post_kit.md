---
name: aram-post-kit
description: The daily post system in aram-library — engine kit/make.py, brand.json per brand, one week JSON per week, automatic checks, five judges
metadata:
  type: reference
---

Owner, 9 Dec 2026: "create a system that works every day, not one that starts from zero for every post" and "a workflow you always keep, and do not depend on me".

The system (in `/Users/animuradyan/project/Zarg-video/aram-library`): engine `kit/make.py` + `kit/shot.mjs`; `brands/<brand>/brand.json`; `brands/<brand>/weeks/<week>.json` is the only file written for a new post. Command: `illustrations/.venv-trace/bin/python kit/make.py <brand> <week>` → pictures, 320 px copies, automatic checks, `judges.md` with five judge briefs (feed stranger, typographer, photo editor, fact and language checker, art director).

**How to apply:** never write a new per-week script; add the post to the week file, build, run the five judges as subagents, fix, and only then show the owner. Ask her only for photos, facts and a yes to publish, not for taste. Full rules: [[aram-posts-skill]] (`skills/aram-posts/SKILL.md`). Set up for nish and ket only (as of 9 Dec 2026).
