# Aram skills library

Entry: `AGENTS.md` → `WORKFLOW.md` (the one order of work). Skills say HOW each part is done.

## Role skills (one per specialist, in the order of `WORKFLOW.md`)
| Stage | Skill | Code |
|---|---|---|
| O onboarding | `aram-onboarding` (+ `pinterest-method.md`) | `kit/gate.py`, `aram_flow.py onboarding / request --look-test / approve-look` |
| P planner | `aram-planner` | `start_plan`, `replan_post`, `handle_update` |
| B architect | `aram-architect` | `make_briefs` |
| D art director | `aram-art-director` + craft `aram-craft` | `build_post`, `kit/make.py` |
| R reviewers | `aram-review` | `kit/quality.py` |

Design thinking methods the art director reads (not renderers): `canvas-design`, `carousel-skill` in `skills/vendor/` (sources and licences: `skills/vendor/SOURCES.md`), adapted in `aram-craft/adapters/`, registered in `catalog.json`.

## Brand skills (one per brand: facts with sources, its OWN look, verdicts, gaps)
Onboarding state is NOT tracked here: run `python3 kit/aram_flow.py onboarding <brand>` (evidence in `brands/<brand>/onboarding.json`).

| Skill | Brand (short name) | Look |
|---|---|---|
| `ket-yoga` | Ket Yoga Studio | chosen (version e2) |
| `nish-design` | Nish Design Studio | 5 variants, none chosen |
| `rs-wedding` | RS Wedding Design | "White cloth, fine line", built in the engine |
| `as-cleaning` | AS Cleaning Service | not chosen |
| `getap-guesthouse` | Getap Guesthouse | not chosen |
| `kapan-lodge` | Kapan Lodge (project) | not chosen |
| `gotravel` | GO TRAVEL (gotravel) | "The boarding pass" |

Every look comes from that brand's own deep references; none may be another's recoloured: Ket = centred serif + rings; Nish = "The working drawing"; RS Wedding = "White cloth, fine line"; AS Cleaning = «Մաքուր շերտ»; Getap = "The host drew on the photo"; Kapan Lodge = «Проектный лист»; GoTravel = "The boarding pass".
Short names: ket = ket-yoga, nish = nish-design, getap = getap-guesthouse, as-cleaning, rs-wedding, kapan-lodge, gotravel. `test-cafe`, `test-studio` are test brands, never published.
Not in the library: GARANTLAW and AGFOOD (the links sent on 6 Dec 2026 did not open).
Not connected to the Zarg app's Aram (owner, 8 Dec 2026: "do not connect yet").
