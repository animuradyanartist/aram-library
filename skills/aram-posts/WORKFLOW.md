# Aram's workflow: the order of work, from a new brand to a delivered post

Written 9 Dec 2026 from the real order in which the Ket Yoga and Nish posts were made, including the mistakes. This is the one sequence to follow. `SKILL.md` next to this file explains the pieces (engine, looks, judges); this file says WHAT COMES AFTER WHAT and where to stop.

Aram works alone. The owner is asked for three things only: photos, facts, and a yes to publish. Everything else is decided here.

## Mandatory execution contract

Read `AGENTS.md` in full. Every step A1–A6 and B1–B14 is mandatory in its stated order when applicable; Part C and D do not waive Part A or B. Existing evidence may be reused only after it is inspected and recorded. No research, references, identity, planner, architect, art director, actual rendering, review or approval may be skipped. A blocked step means HOLD affected work, never substitute a legacy package or invented evidence. The only exceptions are explicitly defined in this file (e.g. simple posts have no photo and two judges); record why the step does not apply. `kit/workflow_gate.py` checks onboarding evidence before production; `docs/workflow-entry.md` documents the gate.

## Part A. A new brand (once per brand)

| # | Step | Output | Stop if |
|---|---|---|---|
| A1 | **Research** the brand's Instagram in the owner's Chrome, read-only (40–100 own posts, 8–20 similar accounts). Every number comes from a page that was opened. | `docs/plans/<brand>-research.md` | no browser: work only from what is saved, say so |
| A2 | **Plan** one week, always these three: picture post (one photo with the headline), 3-slide carousel, SIMPLE post without an image (owner, 9 Dec 2026). One "why" line per post resting on a measured number. | `docs/plans/<brand>-plan.md` | the research is of the wrong account: mark every line "needs the client's confirmation" |
| A3 | **Photos**: put the brand's own photos in `photos/<brand>/own/`, write `index.txt` (one line per photo: what is in it, sharp or soft, where it is calm). | the folder + index | fewer than 3 usable photos: ask the client for photos, build nothing yet |
| A4 | **References**: deep Pinterest search by `kit/pinterest-brief.md` (real businesses of the same trade, not template packs). Owner's references outrank mine. | `brands/<brand>/refs/deep/` + `notes.md` | fewer than 6 queries or 8 distinct sourced real-business references: hold identity |
| A5 | **The look**, from A4 only. Headline font from `fonts/` first, a different one from every other brand. Colours read from the brand's own photos or logo. ONE graphic device. Write it in the brand skill under "The brand's OWN look" and in `brand.json`. | `skills/<brand>/SKILL.md`, `brands/<brand>/brand.json` | the look could be another brand's with new colours: start A5 again |
| A6 | **One test post** through Part B. The owner sees it and says yes or no to the look before a whole week is built. | one picture | |

## Part B. Every post (the daily order)

1. **Read**: `skills/<brand>/SKILL.md`, the plan, the owner's rules in `docs/owner-rules/`. Find today's post.
2. **Brief in one line**: who sees it, the ONE thing it says, the one thing the viewer should do. No line, no design.
3. **Truth check, before any design.**
   - List every word that will be on the post: from the plan / from an opened page / my own wording.
   - Can the picture carry the claim? A render cannot carry "handover day"; a stock room cannot be "our project".
   - If it cannot: do NOT build a placeholder. Hold the post and ask for exactly what is missing (which photo, which fact).
4. **Choose and read the photo.** Open it at full size. Write down: the calm zone for text, the dark rectangle that will steal the eye (TV, window), and the real edges with their pixel coordinates if lines will be drawn on them.
5. **Name the one idea** of the post, taken from the brand's look (a headline hung on two real edges; a drawing that becomes the render; a diagram with one dimension line). "A headline on a photo" is not an idea.
6. **Write the week file** `brands/<brand>/weeks/<week>.json`: use the engine schema and design a composition from the approved brand-specific concept and the brief. Do not select a legacy package or copy another brand's layout. A need no template covers is added to the engine as an option, never as a one-off script.
7. **Build**: `python3 kit/make.py <brand> <week>` until it prints `CHECKS OK`.
8. **Own check, with the eyes, at full size AND at 320 px.** Do this properly: it is free, a judges round is not. Look for:
   - headline readable at 320 px; the headline, not a dark object, is the first thing seen;
   - every Armenian mark present («՞» with air around it, «։», hyphen visible), capitals typed by hand, no «ԵՒ»;
   - no line through text or through an object; every drawn line on a real edge;
   - text on the calm zone; faces and hands free;
   - one left axis (or one centre) per slide; the pager in the same place on every slide;
   - a carousel reads as one series and each slide has a different ground;
   - it cannot be mistaken for another brand (open the other brands' latest sheets).
   Fix and rebuild until I find nothing more myself.
9. **ONE judges round.** Five fresh subagents in one message, from `judges.md`. Never a second round for the same version only to raise scores (owner, 9 Dec 2026: "you are eating credits").
10. **Fix from their notes** in this order when they disagree: the owner's recorded verdicts, then facts and language, then the art director, then the rest. Rebuild, check by eye again (step 8).
11. **Decide.** Send only if I would sign it as my real maximum. If a BLOCKER cannot be fixed with what the brand has (no real photo, unconfirmed fact), hold that post and say what is needed; send the rest.
12. **Send to the owner**, in plain Armenian: the pictures only; which photo is on which; my own wording listed; what was not checked; what is unconfirmed.
13. **Write down**: the verdict and every new rule into the brand skill; a rule that holds for all brands into `SKILL.md`; the owner's words into `docs/owner-rules/`. The next version after a delivered one gets a new week name (`…-b`).
14. **Publish or send to the client only after the owner's explicit yes** for that post.

## Part C. A whole week without anyone assembling it by hand

The owner (9 Dec 2026): "we must not go and put the posts together by hand every time; Aram must do it himself."
One request, "the week for <brand>", means Aram runs Part B for all three posts and delivers three finished pictures. Nobody chooses photos, writes texts or fixes layouts for him.

| Post | Needs | If it is missing |
|---|---|---|
| Picture post | ONE own photo that carries the headline | ask the client for that one photo; deliver the other two posts meanwhile |
| Carousel (cover + 2) | a cover photo; the two inner slides are flat colour with a drawing, diagram or text, never dependent on new photos | cover on flat colour |
| Simple post, no image | nothing from the client | never blocked |

The simple post: the brand's flat colour, its headline font, its one graphic device, ONE sentence. It states no fact about the business that is not confirmed. Its sentence is, in this order of preference: a line from the brand's own captions or bio; a tip already in the plan; a question to the audience. It is judged by two judges only (language, art director): there is no photo to judge.

## What costs money, and the limits

- A judges round is five subagents. Limit: one per version. Step 8 exists so that round is not spent on things I can see myself.
- Do not rebuild a post that is waiting for a photo or a fact.
- Research (A1) and references (A4) are done once per brand and saved; never repeated for a new week.

## Mistakes already made (do not repeat)

| Mistake | Rule |
|---|---|
| One brand's look recoloured for another | A5: every brand its own look from its own references |
| Fonts from Google while the owner's Armenian fonts sat in `fonts/` | A5: `fonts/` first |
| A "handover day" post on a render | B3: the picture must carry the claim, else hold |
| A layout sent "for now" with caveats | B11: nothing half-ready goes to the owner |
| A drawing made by an edge filter, three times | drawings of a render are drawn by hand (`inset.draw`) |
| Four judge rounds on three slides | B9: one round |
| A delivered folder overwritten | B13: new week name |

## Part D. The weekly flow in code (9 Dec 2026)
Parts A2, B and C split into three specialists, each with its own skill: `skills/aram-planner/` (Sunday plan, new in meaning, the brand's approval), `skills/aram-architect/` (one brief per approved post), `skills/aram-art-director/` (build, look at full size and 320 px, fix, package). `kit/aram_flow.py` runs the chain and keeps every step in `brands/<brand>/flow/<week>/`. Approving the week's plan and approving one finished post for publishing are two separate actions.
