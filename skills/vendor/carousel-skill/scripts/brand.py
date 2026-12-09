#!/usr/bin/env python3
"""Shared config loader. Every script reads brand.json through here.

Resolution order:
  1. $CAROUSEL_BRAND, if set (lets one checkout serve several brands)
  2. brand.json next to the skill root
"""
import json
import os
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


class BrandError(RuntimeError):
    pass


def _require(cfg, key, path):
    cur = cfg
    for part in key.split("."):
        if not isinstance(cur, dict) or part not in cur:
            raise BrandError(f"{path}: missing required key '{key}'")
        cur = cur[part]
    return cur


def load():
    p = pathlib.Path(os.environ.get("CAROUSEL_BRAND", ROOT / "brand.json"))
    if not p.exists():
        raise BrandError(
            f"no brand config at {p}\n"
            "Copy brand.json from the skill root and fill it in, or point "
            "$CAROUSEL_BRAND at your own."
        )
    cfg = json.loads(p.read_text())

    for key in ("themes", "budgets", "deck", "caption_limits", "logo", "type"):
        _require(cfg, key, p)
    if not cfg["themes"]:
        raise BrandError(f"{p}: 'themes' is empty, define at least one")

    for name, t in cfg["themes"].items():
        missing = {"bg", "fg", "accent", "muted", "rule"} - set(t)
        if missing:
            raise BrandError(f"{p}: theme '{name}' missing {sorted(missing)}")

    cfg["_path"] = str(p)
    cfg["_root"] = ROOT
    return cfg


def rules(cfg):
    """Active voice rules as (compiled_pattern, message, except_slots)."""
    import re
    out = []
    for r in cfg.get("voice_rules", []):
        if "pattern" not in r or r.get("enabled") is False:
            continue
        try:
            pat = re.compile(r["pattern"], re.I)
        except re.error as e:
            raise BrandError(
                f"{cfg['_path']}: voice_rules pattern {r['pattern']!r} is not valid regex ({e})"
            )
        out.append((pat, r.get("message", "brand rule"), set(r.get("except_slots", []))))
    return out


def logo_dir(cfg):
    d = cfg["_root"] / cfg["logo"].get("dir", "assets/logo")
    if not d.exists():
        raise BrandError(f"logo dir not found: {d}")
    missing = [f"{v}.svg" for v in ("fullcolor-light", "fullcolor-dark", "mono-light", "mono-dark")
               if not (d / f"{v}.svg").exists()]
    if missing:
        raise BrandError(f"{d}: missing logo variants {missing}")
    return d


def font_dir(cfg):
    return cfg["_root"] / cfg["type"].get("font_dir", "assets/fonts")
