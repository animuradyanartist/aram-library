# Read `AGENTS.md` first. It is the one entry point and it is authoritative; `WORKFLOW.md` is the order of work.

Claude Code specifics (nothing here changes the workflow):
- Browser research (O1, O4): Claude in Chrome tools, read-only, your own new tab, closed when done. Method: `skills/aram-onboarding/`.
- No API key: `kit/aram_model.py` uses `claude -p` automatically (fresh process per request, so reviews are independent). If you use the handoff backend instead, answer the judge requests with at most THREE fresh subagents (one per role: craft, facts, art; owner 9 Dec 2026: max 3 reviewers, time goes to design, 7 minutes in all), none of which has seen your design reasoning; record that.
- Python: `python3` with `requirements.txt` (on the owner's Mac a ready venv exists at `illustrations/.venv-trace/bin/python` in the main checkout).
- Reports to the owner are in plain Armenian.
