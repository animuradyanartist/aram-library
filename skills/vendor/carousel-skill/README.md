# Carousel Skill

A [Claude skill](https://docs.claude.com/en/docs/claude-code/skills) that turns a blog post into a
posting-ready social carousel: 1080×1350 PNGs for Instagram, a PDF document post for LinkedIn,
captions, alt text, and a self-contained HTML review page for sign-off.

Configure it once in `brand.json`. After that it renders in your brand, and refuses to render copy
that breaks your brand's rules.

---

## Why this exists

Repurposing a blog into a carousel is the kind of task that looks like it should be quick and never
is. The writing part takes twenty minutes. The rest is deciding which argument to build, cutting to
fit, laying out slides, checking that nothing overflows, exporting at the right ratio in two formats,
writing alt text, and getting it approved.

Most of that is mechanical, and mechanical work is exactly what breaks silently. A headline three
words too long does not error. It just shrinks until it is unreadable at thumbnail size, and nobody
notices until it is live.

So this skill is built around one idea: **put a gate between writing and rendering.** Copy is checked
against character budgets and brand rules *before* anything is drawn. Bad copy fails loudly at the
cheapest possible moment, instead of quietly degrading the output.

---

## What it produces

From one `card_script.json`:

- **7-ish PNGs** at 1080×1350, the 4:5 ratio Instagram and LinkedIn both favour
- **A LinkedIn PDF**, for document posts, which get more reach than image posts
- **Both captions**, checked against each platform's character limit
- **Alt text**, one entry per slide, enforced by preflight rather than optional
- **A review page**: one self-contained HTML file with images and fonts embedded, so it opens offline
  and can be emailed to a reviewer as a single attachment

---

## The pipeline

```
Blog → angle briefing (stop) → card script → preflight → render → review page
```

The **stop** is deliberate. Most posts support several carousels, and which one to build depends on
audience and campaign timing that the model does not know. So the skill briefs two or three angles
with their weaknesses stated, and waits. See `references/angles.md`.

The **card script** is the pivot. Everything downstream reads from it, so all editing happens there,
never in rendered output. Seven typed card types, each with per-slot character budgets: see
`references/card-types.md`.

---

## Setup

```bash
git clone https://github.com/moihars/carousel-skill.git ~/.claude/skills/carousel
cd ~/.claude/skills/carousel
pip install playwright img2pdf Pillow && python3 -m playwright install chromium
```

Then edit `brand.json`. Nothing brand-specific lives in the scripts.

| Block | What it controls |
|---|---|
| `brand` | Name and domain, used in logo alt text |
| `logo` | Logo directory, height, mark colour, contrast floor |
| `type` | Body and headline families, weight, optical scale |
| `themes` | Named bg/fg/accent sets. Add or remove freely; slides reference them by name |
| `deck` | Allowed and ideal slide counts |
| `caption_limits` | Per-platform caption ceilings |
| `budgets` | Per-slot character ceilings |
| `voice_rules` | Regex rules that fail the build |

Drop four SVGs into `assets/logo/` named `fullcolor-light`, `fullcolor-dark`, `mono-light`,
`mono-dark`. Here `light` means *a light logo, for dark backgrounds*. Placeholders ship so the
pipeline runs before you have swapped yours in; their wordmark is outlined rather than live text, so
they render identically wherever they are opened. Do the same with yours: a logo carrying a `<text>`
element will silently substitute a different font on any machine missing that face.

Verify with the included example, which exercises all seven card types:

```bash
python3 scripts/preflight.py examples/card_script.example.json
python3 scripts/render_carousel.py examples/card_script.example.json out/
python3 scripts/build_review.py examples/card_script.example.json out/ out/review.html
```

`$CAROUSEL_BRAND` points at an alternate config, so one checkout can serve several brands.

---

## Design notes

Four decisions worth stealing even if you rewrite the rest.

**Gate before render, not after.** `preflight.py` fails the build on copy that busts a budget or
breaks a brand rule. The budgets are derived from the template, so a bust genuinely means the slide
would have shrunk its own type. The rule that matters: *never widen a budget to make an error go
away.* The error is the system working.

**Compute the logo variant, don't look it up.** The renderer measures WCAG contrast between your
logo's coloured mark and each slide background, and falls back to mono when the mark would disappear.
On a slide whose background *is* your accent colour, the mark scores near 1.0 contrast and vanishes.
A lookup table would need updating every time someone adds a theme. This does not.

**Make the model stop and ask.** The angle decision is the one genuinely editorial call in the
pipeline, and it depends on context the model does not have. So the skill is written to brief options
with their weaknesses and halt, rather than to pick silently and be confidently wrong.

**Record what you cut.** `meta.cut_for_length` keeps the tradeoff visible. Material dropped from a
deck usually belongs in the caption anyway, and an unexplained omission looks like an oversight to
whoever reviews it.

---

## Pairs with

[**brand-voice-skill**](https://github.com/moihars/brand-voice-skill) — the written voice guide this
one assumes. Fill that in first, then port its hard rules into `voice_rules` here. One is the
language layer, the other is the layout layer.

---

## Provenance

Generalized from a production skill I built in-house for a GovTech livestreaming company, where it
ran the blog-to-social pipeline for LinkedIn and Instagram. Company-specific palette, logo,
positioning, voice rules, and case-study material have been removed, and the brand values that were
scattered through the scripts as literals are now a single config file.

Built by [Hanna Retana](https://northcivic.contra.com/) — growth marketing for GovTech.

## License

MIT for the code. See `assets/fonts/OFL.txt` for the bundled DM Sans license.
