# Card types and budgets

Every slide is a typed object in `card_script.json`. Pick the type that matches
what the content is doing, not what looks varied.

A complete, rendering example lives in `examples/card_script.example.json`. It
uses all seven types.

## Script shape

```json
{
  "meta": {
    "source_url": "https://example.com/blog/...",
    "source_title": "Why New Hires Disengage in Week One",
    "persona": "people_ops_lead",
    "angle": "counterintuitive_stat",
    "platforms": ["instagram", "linkedin"],
    "slug": "onboarding-week-one",
    "cut_for_length": ["30-60-90 template section -> moved to caption"]
  },
  "cards": [ ... ],
  "captions": { "linkedin": "...", "instagram": "..." },
  "alt_text": ["one entry per slide, same order"]
}
```

Every card carries `n` (1-based), `type`, and `theme`. Theme names come from
`brand.json`; the shipped set is `ink`, `light`, `tint`, `accent`. Alternate
them so the swipe has rhythm. Preflight warns if one repeats back to back, and
errors if a theme is not defined.

## The seven types

**`cover`** — slide 1, always. `kicker`, `headline`, `sub`. This is the feed
thumbnail, so the headline has to land small. Lead with the single most
surprising true thing in the post.

**`statement`** — a claim plus its support. `kicker`, `headline`, `body`. The
workhorse. The headline is the assertion; the body earns it.

**`stat`** — one number doing the work. `kicker`, `value`, `label`, `source`.
Use for figures a reader would screenshot. One stat per slide; two numbers on
one slide means neither gets remembered. Always attribute in `source`, and if a
figure is hypothetical, say so there rather than in a footnote somewhere else.

**`ranked`** — a bar chart from `items`, each `{label, value, highlight,
callout}`. `highlight: true` accents the leading rows. `callout: true` marks the
one row that pays off the cover hook, rendered in ink so it reads as the point.
Eight rows maximum. Integer values render as integers and decimals keep two
places; set `value_format` on the card (for example `"{:.1f}"`) to override.

**`case`** — customer proof. `kicker`, `headline`, `body`, `quote`,
`attribution`. Quotes must be real and attributed. The renderer places the em
dash before the attribution itself, and `attribution` is the one slot where the
em-dash rule does not apply.

**`list`** — numbered takeaways from `items` (plain strings). Three to five.
Each has to be an action, not a category.

**`cta`** — the closer. `headline`, `body`, `cta`, `cta_sub`. One ask. Name the
company in the body, since a reader may land here without having seen the cover.

## Character budgets

Enforced by `preflight.py`, configured in `brand.json` under `budgets`. Derived
from the render template, so a bust means the slide would have shrunk its own
type to compensate. Shipped defaults:

| Slot | Max |
|---|---|
| `kicker` | 22 |
| `cover.headline` | 95 |
| `cover.sub` | 120 |
| `headline` (all other types) | 62 |
| `body` | 300 |
| `value` | 6 |
| `label` | 115 |
| list item | 85 |
| `quote` | 110 |
| `attribution` | 42 |
| `source` | 62 |
| `cta` | 26 |

Caption limits and deck length live alongside them, under `caption_limits` and
`deck`. Deck default is 5 to 12 allowed, 6 to 8 the house standard, with a warn
outside the ideal band.

## Voice rules enforced at preflight

Beyond the budgets, anything in `voice_rules` fails the build. Each rule is a
regex, a message, and an optional list of slots it does not apply to:

```json
{
  "pattern": "\\b(best|revolutionary|game[- ]chang\\w+)\\b",
  "message": "superlative or hype phrase"
}
```

The shipped set covers em dashes outside attribution lines, superlatives, AI
tell-tale phrasing, "not X but Y" constructions, and filler words. Two more are
included but disabled, as patterns worth copying: enforcing your full company
name, and catching a competitor's brand name used as a generic verb. Set
`"enabled": true` and fill in the real values.

Slots listed in `url_exempt_slots` skip prose rules when the value contains a
slash, so a bare domain in `cta_sub` does not trip the full-name rule.
