"""Structural fail-closed production gate. Evidence is not proof of authenticity or consent."""
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

class WorkflowBlocked(RuntimeError):
    pass

def _file(root, path):
    p = (root / path).resolve()
    if not p.is_relative_to(root) or not p.is_file() or not p.stat().st_size:
        raise ValueError("missing/invalid evidence file: " + str(path))
    return p

def _urls(values, minimum, label, pinterest=False):
    if not isinstance(values, list) or any(not isinstance(v, str) for v in values):
        raise ValueError(label + ": expected URLs")
    keys = set()
    for v in values:
        u = urlsplit(v)
        if u.scheme != "https" or not u.hostname or not u.path.strip("/"):
            raise ValueError(label + ": invalid source URL")
        if pinterest and (not (u.hostname == "pinterest.com" or u.hostname.endswith(".pinterest.com")) or not re.fullmatch(r"/pin/\d+/?", u.path)):
            raise ValueError("Pinterest reference must link to an individual pin")
        keys.add((u.hostname.lower().removeprefix("www."), u.path.rstrip("/")))
    if len(keys) < minimum:
        raise ValueError(label + ": need at least " + str(minimum) + " distinct URLs")

def require_ready(root, brand, config):
    root = Path(root).resolve()
    try:
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", brand):
            raise ValueError("invalid brand")
        base = root / "brands" / brand
        d = json.loads(_file(root, base / "onboarding.json").read_text(encoding="utf-8"))
        if d.get("version") != 1 or d.get("brand") != brand:
            raise ValueError("invalid onboarding manifest")
        r = d["research"]
        _file(root, r["report"])
        _urls(r["own_posts"], 40, "A1 own posts")
        _urls(r["competitors"], 8, "A1 competitors")
        _file(root, d["draft_plan"])
        photos = (root / config["photos"]).resolve()
        if photos != (root / "photos" / brand / "own").resolve() or not photos.is_relative_to(root):
            raise ValueError("A3 requires this brand's own photo folder")
        _file(root, photos / "index.txt")
        if sum(p.is_file() and p.stat().st_size > 0 for p in photos.glob("*.jpg")) < 3:
            raise ValueError("A3 needs at least three original JPGs")
        refs = d["references"]
        if not isinstance(refs["queries"], list) or len({q.strip().casefold() for q in refs["queries"] if isinstance(q,str) and q.strip()}) < 6:
            raise ValueError("A4 needs six distinct Pinterest queries")
        refdir = (root / config["refs"]).resolve()
        if refdir != (base / "refs/deep").resolve():
            raise ValueError("A4 requires this brand's refs/deep")
        notes = _file(root, refdir / "notes.md")
        entries = refs["items"]
        if not isinstance(entries,list) or not 8 <= len(entries) <= 10:
            raise ValueError("A4 needs 8–10 distinct references")
        _urls([x["url"] for x in entries], len(entries), "A4 pins", pinterest=True)
        images = []
        for entry in entries:
            if not isinstance(entry.get("principle"),str) or not entry["principle"].strip():
                raise ValueError("A4 reference missing observed principle")
            p = _file(root, entry["file"])
            if not p.is_relative_to(refdir) or p.suffix.lower() not in (".jpg",".jpeg",".png"):
                raise ValueError("A4 reference must be a JPG/PNG in this brand's refs/deep")
            images.append(str(p))
        if len(set(images)) != len(images):
            raise ValueError("A4 duplicate image path")
        look = d["look"]
        _file(root, config["skill"])
        if look.get("source") != "brand_research_and_references":
            raise ValueError("A5 legacy styles are not a production identity")
        if not all(isinstance(look.get(k),str) and look[k].strip() for k in ("concept","typeface","graphic_device","distinction","colour_logic","layout_rules","carousel_rules","avoid")):
            raise ValueError("A5 incomplete brand-specific identity")
        a = d["approval"]
        if a.get("status") != "approved" or not all(isinstance(a.get(k),str) and a[k].strip() for k in ("by","at","verdict")):
            raise ValueError("A6 explicit test look approval is missing")
        for k in ("test_image","phone_image","review_report"):
            p = _file(root, a[k])
            if not p.is_relative_to(base.resolve()):
                raise ValueError("A6 test evidence must be inside this brand")
        return {"notes": notes.read_text(encoding="utf-8"), "images": images, "look": look}
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        raise WorkflowBlocked(f"{brand}: onboarding HELD — {exc}. Follow WORKFLOW.md A1–A6; no legacy package fallback.") from exc

def require_weekly_route(send):
    if send != "none":
        raise WorkflowBlocked("Direct New Post is diagnostic-only. Use aram_flow.py with approved planner, architect and art director; no production shortcut.")
