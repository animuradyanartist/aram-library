#!/usr/bin/env python3
"""Preflight for a carousel card script. Runs BEFORE render.

Two jobs:
  1. Fit budgets  - per-slot character ceilings, derived from the 1080x1350 template.
                    Copy that busts a budget gets caught here instead of silently
                    shrinking to unreadable type at render time.
  2. Voice gate   - your brand's hard rules, as defined in brand.json.

Both are configured in brand.json. Nothing brand-specific lives in this file.

Usage: python3 preflight.py card_script.json
Exit 1 on any ERROR.
"""
import json
import pathlib
import sys

import brand as brandcfg

TEXT_SLOTS = ("kicker", "headline", "sub", "body", "value", "label",
              "source", "quote", "attribution", "cta", "cta_sub")


def walk(card, budgets, url_exempt):
    """Yield (slot_key, text, raw_slot) for every string in a card."""
    t = card.get("type", "?")
    for k in TEXT_SLOTS:
        v = card.get(k)
        if isinstance(v, str):
            if k in url_exempt and "/" in v:
                continue  # URL, not prose
            key = f"{t}.{k}" if f"{t}.{k}" in budgets else k
            yield key, v, k
    for it in card.get("items", []):
        if isinstance(it, str):
            yield "list.item", it, "item"
        elif isinstance(it, dict) and isinstance(it.get("label"), str):
            yield "list.item", it["label"], "item"


def main():
    if len(sys.argv) < 2:
        print("usage: preflight.py card_script.json", file=sys.stderr)
        return 2

    try:
        cfg = brandcfg.load()
        voice = brandcfg.rules(cfg)
    except brandcfg.BrandError as e:
        print(f"ERROR  {e}", file=sys.stderr)
        return 2

    budgets = {k: v for k, v in cfg["budgets"].items() if isinstance(v, int)}
    url_exempt = set(cfg.get("url_exempt_slots", []))
    dmin, dmax = cfg["deck"]["min"], cfg["deck"]["max"]
    dlo, dhi = cfg["deck"]["ideal"]

    path = pathlib.Path(sys.argv[1])
    try:
        script = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError) as e:
        print(f"ERROR  cannot read {path}: {e}", file=sys.stderr)
        return 2

    cards = script.get("cards") or []
    if not cards:
        print("ERROR  card script has no 'cards'", file=sys.stderr)
        return 1

    errs, warns = [], []
    n = len(cards)

    if not dmin <= n <= dmax:
        errs.append(f"deck is {n} slides, allowed range is {dmin}-{dmax}")
    elif not dlo <= n <= dhi:
        warns.append(f"deck is {n} slides, house standard is {dlo}-{dhi}")

    if cards[0].get("type") != "cover":
        errs.append("slide 1 must be a cover, it is the feed thumbnail")
    if cards[-1].get("type") != "cta":
        warns.append("last slide is not a CTA")

    alt = script.get("alt_text", [])
    if len(alt) != n:
        errs.append(f"alt_text has {len(alt)} entries for {n} slides")

    known_themes = set(cfg["themes"])
    prev_theme = None
    for c in cards:
        idx = c.get("n", "??")
        theme = c.get("theme")
        if theme not in known_themes:
            errs.append(f"slide {idx}: theme {theme!r} is not defined in brand.json "
                        f"(have: {', '.join(sorted(known_themes))})")
        elif theme == prev_theme:
            warns.append(f"slide {idx}: theme '{theme}' repeats the previous slide, "
                         "alternate so the swipe has rhythm")
        prev_theme = theme

        for key, text, slot in walk(c, budgets, url_exempt):
            cap = budgets.get(key)
            if cap and len(text) > cap:
                errs.append(f"slide {idx:02d} {key}: {len(text)} chars, budget {cap}"
                            f"  ->  {text[:56]}...")
            for pat, why, except_slots in voice:
                if slot in except_slots:
                    continue
                m = pat.search(text)
                if m:
                    errs.append(f"slide {idx:02d} {key}: {why}  ->  '{m.group(0)}'")

    for plat, cap in cfg["caption_limits"].items():
        cap_text = script.get("captions", {}).get(plat, "")
        if not cap_text:
            warns.append(f"{plat} caption is empty")
        if len(cap_text) > cap:
            errs.append(f"{plat} caption is {len(cap_text)} chars, limit {cap}")
        for pat, why, _ in voice:
            m = pat.search(cap_text)
            if m:
                errs.append(f"{plat} caption: {why}  ->  '{m.group(0)}'")

    for w in warns:
        print(f"WARN   {w}")
    for e in errs:
        print(f"ERROR  {e}")
    print(f"\n{len(errs)} errors, {len(warns)} warnings across {n} slides")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
