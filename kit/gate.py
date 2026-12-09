"""The onboarding gate: a brand may enter production only with recorded evidence of every onboarding stage (WORKFLOW.md, O1–O6).

    python3 kit/aram_flow.py onboarding <brand>     # which stage is done, which is missing, what to do next

Evidence lives in brands/<brand>/onboarding.json (schema in WORKFLOW.md, stage O). The gate fails closed.
It checks existence, counts, paths and the schema; it cannot check that research was read well or that a quote is real.
Those stay the specialist's duty, and every stage records who did it and when.

Levels:
  look-test   O1–O5 complete. Allows ONE look-test post through the full chain; it is labelled LOOK TEST and can only go to
              the owner for the look approval (O6), never to publishing.
  production  O1–O6 complete, O6 approved by the owner with her words saved.
"""
import json, re
from pathlib import Path
from urllib.parse import urlsplit
import typography

STAGES = ('O1 research', 'O2 draft plan', 'O3 photos', 'O4 references', 'O5 identity', 'O6 look approval')
LOOK_FIELDS = ('concept', 'typeface', 'graphic_device', 'distinction', 'colour_logic', 'layout_rules', 'carousel_rules', 'avoid')


class WorkflowBlocked(RuntimeError):
    pass


def _file(root, path, inside=None):
    p = (root / path).resolve()
    if not p.is_relative_to(root) or not p.is_file() or not p.stat().st_size:
        raise ValueError(f'missing or empty file: {path}')
    if inside is not None and not p.is_relative_to(inside):
        raise ValueError(f'{path} must be inside {inside.relative_to(root)}')
    return p


def _urls(values, minimum, label, pinterest=False):
    if not isinstance(values, list) or any(not isinstance(v, str) for v in values):
        raise ValueError(f'{label}: expected a list of URLs')
    keys = set()
    for v in values:
        u = urlsplit(v)
        if u.scheme != 'https' or not u.hostname or not u.path.strip('/'):
            raise ValueError(f'{label}: not a source URL: {v}')
        if pinterest and (not (u.hostname == 'pinterest.com' or u.hostname.endswith('.pinterest.com')) or not re.fullmatch(r'/pin/\d+/?', u.path)):
            raise ValueError(f'{label}: a reference must link to one pin (https://www.pinterest.com/pin/<id>/): {v}')
        keys.add((u.hostname.lower().removeprefix('www.'), u.path.rstrip('/')))
    if len(keys) < minimum:
        raise ValueError(f'{label}: {len(keys)} distinct, at least {minimum} needed')


def _text(d, keys, label):
    miss = [k for k in keys if not isinstance(d.get(k), str) or not d[k].strip()]
    if miss: raise ValueError(f'{label}: missing {miss}')


def _o1(root, base, d, cfg):
    r = d['research']
    _file(root, r['report']); _text(r, ('read_at', 'by'), 'O1')
    _urls(r['own_posts'], 40, 'O1 own posts read'); _urls(r['competitors'], 8, 'O1 competitor accounts')


def _o2(root, base, d, cfg):
    _file(root, d['draft_plan'])


def _o3(root, base, d, cfg):
    p = d['photos']; folder = (root / p['folder']).resolve()
    own = (root / 'photos' / base.name / 'own').resolve()
    if folder != own:
        a = p.get('stock_approval')
        if not isinstance(a, dict) or a.get('by') != 'owner' or not folder.is_relative_to((root / 'photos/stock').resolve()):
            raise ValueError(f'photos must be photos/{base.name}/own; a photos/stock folder needs stock_approval by the owner')
        _text(a, ('at', 'words', 'rule'), 'O3 stock_approval')
    _file(root, folder / 'index.txt')
    n = sum(x.is_file() and x.stat().st_size > 0 for x in folder.glob('*.jpg'))
    if n < 3: raise ValueError(f'{n} usable photos in {p["folder"]}, at least 3 needed: ask the client for photos')
    if (root / cfg['photos']).resolve() != folder: raise ValueError('brand.json photos must be the same folder as onboarding photos.folder')


def _o4(root, base, d, cfg):
    refs = d['references']; refdir = (base / 'refs/deep').resolve()
    qs = {q.strip().casefold() for q in refs['queries'] if isinstance(q, str) and q.strip()}
    if len(qs) < 6: raise ValueError(f'O4: {len(qs)} distinct Pinterest queries recorded, at least 6 needed')
    _file(root, refs['notes'], refdir)
    items = refs['items']
    if not isinstance(items, list) or not 8 <= len(items) <= 10: raise ValueError(f'O4: {len(items) if isinstance(items, list) else 0} references, 8–10 needed')
    _urls([x['url'] for x in items], len(items), 'O4 references', pinterest=True)
    seen = set()
    for x in items:
        _text(x, ('principle',), f'O4 {x.get("url")}')
        if not x.get('files'): raise ValueError(f'O4 {x["url"]}: no saved image')
        for f in x['files']:
            p = _file(root, f, refdir)
            if p.suffix.lower() not in ('.jpg', '.jpeg', '.png'): raise ValueError(f'O4 {f}: JPG or PNG only')
            if p in seen: raise ValueError(f'O4 {f}: the same image twice')
            seen.add(p)


def _o5(root, base, d, cfg):
    look = d['look']
    if look.get('source') != 'brand_research_and_references': raise ValueError('O5: the identity must come from this brand\'s research and references, not a package')
    _text(look, LOOK_FIELDS, 'O5 identity'); _file(root, cfg['skill'])
    probs = typography.gate_problems(None, base.name, cfg, look)   # the repo's font library: licence, capitals, specimen, look.typography
    if probs: raise ValueError('O5 typography: ' + '; '.join(probs))
    mine = typography.head_id(cfg)                                   # the face itself (same file under another name is the same face)
    for other in (root / 'brands').glob('*/brand.json'):
        if other.parent == base or other.parent.name.startswith('test-'): continue
        o = json.loads(other.read_text(encoding='utf-8'))
        try: theirs = typography.head_id(o)
        except typography.TypographyError: theirs = None
        if theirs == mine and mine not in typography.DEFAULT_FACES:
            raise ValueError(f'O5: headline face {mine} is already {other.parent.name}\'s; every brand needs its own')
        if o.get('flat') == cfg.get('flat') and theirs == mine and o.get('head_font') == cfg.get('head_font'):
            raise ValueError(f'O5: same field colour and type as {other.parent.name}: a recoloured look is not an identity')


def _o6(root, base, d, cfg):
    a = d['approval']
    if a.get('status') != 'approved': raise ValueError('O6: the owner has not approved the look test yet')
    _text(a, ('by', 'at', 'verdict'), 'O6')
    if a['by'] != 'owner': raise ValueError('O6: only the owner approves a look')
    _file(root, a['words_file'], base.resolve())
    for k in ('test_images', 'phone_images'):
        if not a.get(k): raise ValueError(f'O6: {k} missing')
        for f in a[k]: _file(root, f, base.resolve())
    if a.get('typography'):                                          # the approved typography is part of the approved look
        t, now = a['typography'], typography.decision(cfg)
        moved = [f'{k}: {t[k]!r} -> {now.get(k)!r}' for k in typography.DECISION_KEYS if k in t and t[k] != now.get(k)]
        if moved: raise ValueError(f'O6: typography changed after the owner approved the look ({"; ".join(moved)}); a new look test is needed')


CHECKS = (_o1, _o2, _o3, _o4, _o5, _o6)


def report(root, brand):
    """[(stage, ok, problem)] for O1–O6, and the manifest (or None)."""
    root = Path(root).resolve(); base = root / 'brands' / brand
    if not re.fullmatch(r'[a-z0-9_-]+', brand): return [(s, False, 'invalid brand name') for s in STAGES], None
    try:
        cfg = json.loads((base / 'brand.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        cfg = None
    try:
        d = json.loads((base / 'onboarding.json').read_text(encoding='utf-8'))
        if d.get('version') != 2 or d.get('brand') != brand: raise ValueError('onboarding.json: version 2 and this brand expected')
    except (OSError, ValueError) as e:
        return [(s, False, f'brands/{brand}/onboarding.json missing or invalid ({type(e).__name__})') for s in STAGES], None
    out = []
    for s, f in zip(STAGES, CHECKS):
        try:
            if cfg is None: raise ValueError(f'brands/{brand}/brand.json missing')
            f(root, base, d, cfg); out.append((s, True, ''))
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
            out.append((s, False, f'{type(e).__name__}: {e}' if not isinstance(e, ValueError) else str(e)))
    return out, d


def require(root, brand, level='production'):
    """Evidence for the specialists, or WorkflowBlocked naming the first stage that is missing."""
    if level not in ('look-test', 'production'): raise ValueError(level)
    rep, d = report(root, brand)
    need = STAGES[:5] if level == 'look-test' else STAGES
    for s, ok, why in rep:
        if s in need and not ok:
            raise WorkflowBlocked(f'{brand}: HELD at {s} — {why}. Complete it (WORKFLOW.md stage O); nothing is skipped or substituted.')
    root = Path(root).resolve()
    notes = (root / d['references']['notes']).read_text(encoding='utf-8')
    images = [str((root / f).resolve()) for x in d['references']['items'] for f in x['files']]
    a = d['photos'].get('stock_approval')
    return {'notes': notes, 'images': images, 'look': d['look'], 'plan': d['draft_plan'], 'photos_dir': d['photos']['folder'],
            'photo_rule': a['rule'] if isinstance(a, dict) else None, 'level': level,
            'look_approved': rep[5][1]}
