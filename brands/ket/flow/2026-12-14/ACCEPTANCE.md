# Acceptance run of the weekly flow: Ket Yoga, week 14–20 Dec 2026 (run on 9 Dec 2026, test mode)

Everything here was produced by `kit/aram_flow.py`. Nothing was sent to anyone: every message is in `outbox.json` with `sent: false`.

**Who answered the model calls.** This Mac has no `ANTHROPIC_API_KEY` and `claude -p` has an expired sign-in, so the session's own model (Claude Opus 5.5 in Claude Code) wrote the planner's, architect's and art director's answers. They went through the same code path and the same mechanical checks as an API answer: `--answers` files in `authored/` (planner, architect) and the `handoff` backend in `authored/handoff-p1/` (art director: the design, then each check written only after opening the real exported PNG at full size and at 320 px wide).

| Step | Command | Result |
|---|---|---|
| 1 Sunday run | `run-sunday --now 2026-12-13T09:40` | not due (before 10:00 Asia/Yerevan) |
| | `run-sunday --now 2026-12-13T10:05 --answers authored/01-sunday-plan.json` | plan v1, passed the repeat checks against 8 earlier ideas (3 from the old Markdown plan, 5 from the built week 7–13 Dec), sent dry as `dry-1` |
| 2 Brand reply | `update authored/u1-reply-change-topic.json` («երկրորդ պոստի թեման փոխեք», reply to `dry-1` = v1) | p2 replaced, v1's p2 recorded as rejected, v2 sent dry as `dry-2`; p1 and p3 copied unchanged (same rev) |
| | `update authored/u2-approve-v2.json` | v2 approved (`dry-3`) |
| 3 Briefs | `briefs ket 2026-12-14 --answers authored/03-briefs.json` | three briefs, all `plan_version: 2`; `briefs/p2-plan-v2-b685216f.json` holds the NEW post 2 «Չե՞ս կարող գալ դահլիճ» |
| 4 Build p1 | `build ket 2026-12-14 p1` (handoff) | first render: «՞» in the slanted line floated low, top tone too light → one fix → CHECKS OK, look ok → `package/p1-bdd591a9/` (`p1.png`, `p1-320w.png`, `caption.txt`), sent dry as `dry-4` with its own «Հրապարակել» button |
| 5 Repeat | same Sunday run (twice), same reply, same approval, a second approve click (new update id), a late approve of v1, briefs, build | nothing new: plans 2, approvals 1, briefs 3, builds 1; the late v1 approval was ignored and answered with "this is an old version" (`dry-5`) |

Earlier ideas it avoided (internal notes: `notes.md`): «Առաջին անգա՞մ ես յոգայի» / «Այստեղ չկա «կատարյալ» մարմնի չափանիշ» (p1 explains the props, not acceptance), «Ընտրիր քո ձևաչափը» (p2 v1 = styles, not formats; p2 v2 = online classes: the same fact answering a new question), Gayane's stretching invite (no class, no hour, another photo), the teachers' story (p3 asks the audience, states no fact).

Not done in this run: p2 (carousel) and p3 (simple post) were briefed but not built; no judge round; the publish approval button was not pressed; the ⚠ items (props sentence, online days/hours/platform) are not confirmed by the studio.
