---
name: aram-review
description: Aram's reviewers (WORKFLOW.md stage R) — the five fresh judges (feed stranger, typographer, photo editor, fact and language checker, art director; two for a simple post), the 9-dimension rubric with evidence, the 9/10 bar, one round per version, verified fixes. Use when reviewing any rendered Aram post, or when answering a judge-* or verify request.
---

# Aram's reviewers

Code: `kit/quality.py` (prompts, rubric, thresholds, independence). `kit/aram_flow.py build` runs it; `kit/make.py` writes the same roles as `judges.md` for an agent that runs reviewers itself. One system, one rubric.

## Who reviews
A reviewer is FRESH: it did not design the post and has not seen the designer's reasoning. A new API or CLI request, or a new subagent/chat answering a handoff request. The designer's own opinion, and answers written in advance, are never a review; a build reviewed that way is held.

| Role | Sees | Scores | Looks for |
|---|---|---|---|
| Feed stranger | the 320 px copies only | hook, action | what is understood in 2 seconds; eye order; unreadable text; would the cover make one swipe |
| Typographer | full size + 320 px | typography, craft | ≤ 3 levels; headline in the brand's range (default 56–92 px; giant was rejected); breaks at meaning; one slanted word; Armenian marks «՞ ։ ՝», capitals by hand, no «ԵՒ»; every letter and mark in the brand's face (a mark of another design = a substituted font; `checks.txt` "FONTS USED"); leading in the middle; type crossing an object |
| Photo editor | full + 320 + the untouched source photo | composition, craft | muddy toning; crop; text on the calm zone; a dark or bright area stealing the eye; every drawn shape true to the picture |
| Fact and language checker | full + 320, brief, facts, caption | copy_truth, action | every phrase on the image AND in the caption against the brief and facts; natural Armenian; one form of address; anything implied but unknown; exact corrected text |
| Art director | full + 320 + the brand's saved references | concept, brand, composition, format, hook | one idea or just a headline on a ground; beside the references or plainer; could it be another brand recoloured; the weakest picture; the ONE change that raises each most; the owner's rejected list |

A simple post has no photo: two reviewers. The fact and language checker adds typography; the art director adds craft, typography and action, so every dimension is still scored.

## The rubric (per slide, every dimension, each with a concrete visible observation)
hook · concept · brand · composition · typography · craft · copy_truth · action · format (definitions in `kit/quality.py`).
5–6 generic but usable; 7 clean; 8 strong but ordinary; 9 distinctive and highly resolved; 10 exceptional. Do not inflate to meet a target. A generic card layout without a visual idea cannot score 9 for concept. A score without an observation does not count.

**Pass**: critical (hook, concept, brand, copy_truth) ≥ 9; the rest ≥ 8; mean ≥ 9 per slide (lowest score per dimension across reviewers); no open defect.

## Order
1. Technical checks first (`CHECKS OK`, facts guard, own photos): reviewers never spend effort on what a script catches.
2. ONE judges round per version. Never a second round only to raise scores (owner, 9 Dec 2026: "you are eating credits").
3. Defects return to the art director: fix the named element; redesign when concept or brand fails. At most two fixes.
4. After each fix ONE verification (a fresh art director): every judge defect resolved or not, with evidence; the whole rubric re-scored.
5. Still failing after two fixes: HELD, defects kept, never delivered.

## Disagreements
The owner's recorded verdicts first, then facts and language, then the art director, then the rest. If a reviewer asks for something the owner rejected (e.g. bigger type), the owner wins; record why.

## Answering a judge-* or verify request yourself (handoff)
Open every attached image with your image tool, full size and 320 px; read the Armenian letter by letter; answer exactly the JSON asked. If you cannot see an image, say so and return ok false with that defect.
