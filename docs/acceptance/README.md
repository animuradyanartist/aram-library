# Acceptance runs, 9 Dec 2026 (branch refactor/one-workflow)

Model access on this Mac: no API key; the `claude` CLI sign-in had expired (401). Every real model step ran through the
**handoff** backend:
- Specialist requests (plan, brief, design, fix) were answered by the operating agent (Claude Opus 5.5) as that specialist.
- Every review request (5 judges, verification) was answered by a NEW subagent that read only its request file and the images, never the designer's answers.
Recorded per call in `state.json` (`review_backends`).

| # | Scenario | Command | Result | Evidence |
|---|---|---|---|---|
| 1 | Existing brand (Ket), one post through the whole chain (look-test level: O6 not approved yet) | `request ket --format picture --look-test`, simulated owner plan approval, `briefs`, `build` | **HELD**: judges 6–8/10 (bar 9); after fix 2, verification 6.8 mean. The photo k01 cannot show the chair that carries the claim. Nothing went to the owner as ready. | `A-ket-look-test/`, `brands/ket/flow/2026-12-14-r1/` |
| 2 | New brand needing full onboarding | `request zara-bakery --format picture` | held: unknown brand → stage O | `no-model-scenarios.txt` |
| 3 | Insufficient materials (GoTravel: 22 posts read, one Pinterest search, no evidence) | `request gotravel --format picture` | held at O1 | same |
| 4 | Single post | = scenario 1 (one picture) | see 1 | |
| 5 | Weekly request | `request ket --format picture,carousel,simple`, `run-sunday --brand ket` | held at O6 (production needs the owner's look approval) | same |
| 6 | Carousel | covered by tests (`test_request_goes_through_the_same_chain`, roles and rubric per slide); not run with real reviewers this time | partial | tests |
| 7 | Bypass attempts | package/template as a format; build without approved plan/brief; look test of 2 posts; approve-look without a finished test; make.py by hand; authored reviews | all refused or marked: exit 2 / NOT-FOR-DELIVERY / "held: reviews not from fresh reviewers" | `no-model-scenarios.txt`, tests |

My own mistakes during run 1, kept visible:
- Fix 1 used a 21 px line, which the engine refuses (minimum 22). The fix was spent on a render error.
- Fix 2 removed the brand's footer rule; the verifier caught it.

Simulated, not real: the owner's plan-approval button press (`sim-approve-A.json`). No message was sent to anyone.
