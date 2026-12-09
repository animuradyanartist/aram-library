---
name: aram-onboarding
description: Onboard a new brand into Aram (WORKFLOW.md stage O, O1–O6) — research its Instagram and market, draft plan, index its own photos, deep Pinterest references, derive its OWN identity, run one look test and record the owner's verdict. Use for any brand without a complete brands/<brand>/onboarding.json, or when a gate says HELD at O1–O6.
---

# Aram's onboarding specialist (O1–O6)

You build the foundation every later post stands on. Nothing in production may start for a brand until your six stages are done and recorded in `brands/<brand>/onboarding.json` (schema: WORKFLOW.md). Check at any time: `python3 kit/aram_flow.py onboarding <brand>`.

## O1 Research (a real browser, read-only)
- The profile: bio, offer, services, prices as stated (dated), address, phones, highlights, posting rhythm, language.
- Read 40–100 own posts: each post page's description (date, likes, comments, caption). Record every post URL in `research.own_posts`.
- Find 8–20 relevant accounts (same trade, same city or market; Instagram's "similar accounts", searches). Read about 10 posts each. Record account URLs in `research.competitors`.
- Write `docs/plans/<long-name>-research.md`: the page in numbers, best and worst posts with what they say, competitors in a table, what was NOT checked (saves, shares and reach are never visible from outside: never state them). Distinguish boosted outliers.
- Understand the business: who buys, what they decide, what brings them in (calls, visits, DMs), the commercial objective. Write it in the brand skill.
- Never like, follow, comment, message, sign in or out, or download.

## O2 Draft plan
`docs/plans/<long-name>-plan.md`: one week in the approved formats (picture, carousel, simple), each with a "why" resting on a measured number from O1, the facts it uses, what must be confirmed.

## O3 Photos
Ask the client for originals. Open each at full size; write `photos/<brand>/own/index.txt` (id, what is in it, sharp or soft, colour, where it is calm, what steals the eye). Fewer than 3 usable: HOLD and ask for exactly the photos needed. Stock only with the owner's recorded yes for this brand (`photos.stock_approval`), each photo used only for what it really shows; generated people never.

## O4 References
Follow `pinterest-method.md` in full: 6–8 queries, real businesses and design studios, 8–10 references with saved images, pin URLs and the principle taken; template packs are not references. The owner's own references (`brands/<brand>/refs/owner-*`) outrank yours.

## O5 Identity
From O1, O3 and O4 only. Write "The brand's OWN look" in `skills/<long-name>/SKILL.md` and the `look` block:
- concept (one sentence: what the look means for this business), typeface (from `fonts/` first; check its Armenian marks; not another brand's), colour logic (read from the brand's own photos or logo), layout rules (alignment, where text sits, sizes), ONE graphic device tied to the trade, carousel rules (how the three slides differ), what it must never do, and the distinction from every other brand (list them: `skills/README.md`).
- Typeface, by eye: `python3 kit/fonts.py candidates --brand <brand> --needs "<marks its copy uses>"`, then `compare` the brand's real headline in 3–5 candidates in its colours, beside the saved references, and at 320 px (`docs/typography.md` §3). Record the choice in `look.typography` (with `why` and what was compared) and set `head_face` in brand.json. A client's own font: drop it in `fonts/client/<brand>/` with a licence note and run `kit/fonts.py build` (§2).
- Put it in `brands/<brand>/brand.json`; if the engine lacks an option the look needs, add it to `kit/make.py` as an additive option (re-read the file first; other work may be editing it) and document it in `skills/aram-craft/engine-post.md`.

## O6 Look test
`python3 kit/aram_flow.py request <brand> --format picture --look-test`, then the normal chain: approve the plan version (as the owner), `briefs`, `build`. It must pass stage R like any post. Show the owner the result. Record her verdict in her own words: `approve-look <brand> <run> --words her-words.txt --verdict approved|rejected`. Rejected: back to O5.

## Done when
`onboarding <brand>` says `"allowed": "production"`.
