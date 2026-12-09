# Vendored design skills (one master copy each)

| Skill | Folder | Source | Commit | Licence |
|---|---|---|---|---|
| canvas-design | `skills/vendor/canvas-design/` | https://github.com/anthropics/skills/tree/main/skills/canvas-design | c82f95bc9d46711013adb11f692bcd915f559ce0 | Apache-2.0, `LICENSE.txt` in the folder |
| carousel-skill | `skills/vendor/carousel-skill/` | https://github.com/moihars/carousel-skill | 4f2f5114aa74d3eb425cbef4db8bc5f565a37a89 | MIT (c) 2026 Hanna Retana, `LICENSE` in the folder |

Copied on 9 Dec 2026. canvas-design is unchanged.
carousel-skill: `scripts/render_carousel.py` carries four small changes, each marked `ARAM PATCH` in the file:
1. `type.font_files` in the brand config: extra font faces (Armenian fonts from `fonts/`).
2. `logo.text`: a live text wordmark when a brand has no logo files.
3. `css_extra` and `labels.swipe` in the brand config: the brand's own look and the Armenian swipe word.
4. `photo_path` / `photo_pos` / `scrim` / `text_at` on a card: the brand's own photo behind a slide.
Everything else (SKILL.md, references, preflight, review page, assets) is as published.
How Aram uses both: `skills/catalog.json` and `skills/aram-posts/adapters/`.
