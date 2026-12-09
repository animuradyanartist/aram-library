"""One brand's material, and nothing of any other brand: brand.json, its skill (facts and look), plan, photos,
approved onboarding evidence (references, look). Also the rules every specialist prompt carries and the facts guard.

Used by kit/aram_flow.py (the only production path). The onboarding gate (kit/gate.py) is checked here, so no
specialist can start on a brand whose mandatory onboarding is incomplete.
"""
import glob, json, os, re

L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'

import gate

RULES = '''Rules that are never broken (AGENTS.md, WORKFLOW.md):
- Work from this brand's own approved identity and its saved references (attached). Never select, copy or recolour a ready-made package,
  template or another brand's look; the archive is not a production source.
- Use only this brand's own material given below. Never another brand's colours, fonts, photos or words.
- Never invent a price, a discount, a number, opening hours, stock, an award or a customer's words. A fact on the post must be in "Facts" below,
  or be marked unconfirmed and kept off the post and caption until confirmed.
- If the material cannot carry a promise (no real photo of the thing named), say so and hold; never build a placeholder.
- A real product, room or finished work is shown as it is.
- Text on the post is in the post language. Armenian capitals are typed by hand; never «ԵՒ».'''


def read(path, limit=8000):
    try: return open(path, encoding='utf-8').read()[:limit]
    except OSError: return ''


def catalog(fmt):
    """Design knowledge registered for this format (skills/catalog.json), loaded from its one master copy.
    These are craft references for the art director's thinking; rendering is always kit/make.py."""
    out = []
    for s in json.load(open(L + 'skills/catalog.json'))['skills']:
        if fmt not in s['use_when']: continue
        text = read(L + s['path'] + '/' + s['entry'], 40000)
        for e in s.get('extra', []): text += f'\n\n--- {e} ---\n' + read(L + s['path'] + '/' + e, 20000)
        if not text: raise RuntimeError(f'skill {s["id"]} is registered but its files are missing: {s["path"]}')
        out.append(dict(s, text=text, adapter_text=read(L + s['adapter'], 20000)))
    return out


def skills_prompt(skills):
    return '\n\n'.join(f'===== SKILL {s["id"]} (role here: {s["role"]}) =====\n{s["text"]}\n\n===== HOW ARAM APPLIES {s["id"]} (this overrides the skill where they differ) =====\n{s["adapter_text"]}' for s in skills)


def context(brand, level='production'):
    """Everything a specialist may use for this brand. Raises gate.WorkflowBlocked if onboarding does not allow `level`."""
    B = L + f'brands/{brand}/'
    if not os.path.exists(B + 'brand.json'): raise gate.WorkflowBlocked(f'unknown brand: {brand} (new brand: WORKFLOW.md stage O, `aram_flow.py onboarding {brand}`)')
    b = json.load(open(B + 'brand.json', encoding='utf-8'))
    evidence = gate.require(L, brand, level)
    photos_dir = L + evidence['photos_dir'] + '/'
    recent = []
    for f in sorted(glob.glob(B + 'weeks/*.json'))[-2:]:
        if re.search(r'/(flow|trial|debug)-', f): continue
        try: recent += [{'format': 'carousel' if 'carousel' in p.get('name', '') else 'picture', 'headline': p.get('head'), 'photos': [p.get('photo') or (p.get('inset') or {}).get('photo')]} for p in json.load(open(f))['posts']]
        except (ValueError, KeyError): pass
    plan = read(L + evidence['plan']) if evidence.get('plan') else ''
    return {'brand': brand, 'b': b, 'B': B, 'photos_dir': photos_dir, 'evidence': evidence, 'level': level,
            'photo_ids': sorted(os.path.basename(p)[:-4] for p in glob.glob(photos_dir + '*.jpg')),
            'index': read(photos_dir + 'index.txt'), 'facts': read(L + b.get('skill', ''), 9000), 'plan': plan, 'recent': recent[-8:]}


def brand_text(c):
    b, e = c['b'], c['evidence']
    return (f'BRAND: {b["name"]}\nGoal of the business: {b.get("goal", "not recorded; infer from the facts")}\n'
            f'Approved identity (onboarding O5): {json.dumps(e["look"], ensure_ascii=False)}\n'
            f'Reference notes (onboarding O4; the reference images are attached after the brand photos):\n{e["notes"]}\n'
            f'Colours: field {b["flat"]}, ink {b["ink"]}, tone rgb({b["tone"]})\nBottom line of every post: {b.get("foot")}\n'
            + (f'PHOTO RULE: {e["photo_rule"]}\n' if e.get('photo_rule') else '') +
            f'\nFacts (the only facts allowed on a post):\n{c["facts"] or "(none recorded)"}\n\nPlan:\n{c["plan"] or "(no plan file)"}\n\n'
            f'Photos (id, then what is in it):\n{c["index"] or ", ".join(c["photo_ids"]) or "(no photos)"}\n\n'
            f'Its last posts, oldest first (do not repeat a topic, a headline or a photo; vary the format):\n{json.dumps(c["recent"], ensure_ascii=False)}')


def palette(b):
    """The brand's colours. Owner, 9 Dec 2026: «the main focus must be the brand colours and the references»."""
    return {norm_hex(x) for x in (b.get('palette') or []) + [b['flat'], b['ink'], '#FFFFFF']}


def norm_hex(x):
    x = x.strip().upper()
    return '#' + ''.join(ch * 2 for ch in x[1:]) if re.fullmatch(r'#[0-9A-F]{3}', x) else x[:7]


def brand_lead_guard(posts, c):
    """STRICT (owner, 9 Dec 2026): every colour on a post is one of the brand's own colours (brand.json `palette` + flat + ink
    + white), and every post names the saved reference it takes its device from: "ref": {"file": <a file in the brand's
    refs folder>, "takes": <the one concrete device taken>}. A design that fails this never reaches a reviewer."""
    pal, bad = palette(c['b']), []
    refs = {os.path.basename(x) for x in c['evidence'].get('images', [])}
    def hexes(o):
        if isinstance(o, dict): return [h for v in o.values() for h in hexes(v)]
        if isinstance(o, list): return [h for v in o for h in hexes(v)]
        return re.findall(r'#[0-9A-Fa-f]{6}\b|#[0-9A-Fa-f]{3}\b', o) if isinstance(o, str) else []
    for p in posts:
        off = sorted({norm_hex(h) for h in hexes(p)} - pal)
        if off: bad.append({'element': 'colour', 'problem': f'{p.get("name")}: {off} are not the brand colours {sorted(pal)}', 'fix': 'use only the brand palette (add a colour to brand.json "palette" only with the owner)'})
        r = p.get('ref') or {}
        if not refs: bad.append({'element': 'reference', 'problem': 'the brand has no saved references (onboarding O4)', 'fix': 'save deep references first'}); break
        if r.get('file') not in refs or len(str(r.get('takes', '')).strip()) < 12:
            bad.append({'element': 'reference', 'problem': f'{p.get("name")}: no saved reference named with the device taken from it (have {sorted(refs)})',
                        'fix': 'add "ref": {"file": one of the brand\'s references, "takes": the one concrete device this post takes from it}'})
    return bad


def facts_guard(texts, c):
    """A number, a price or a percent on a post must be in the brand's own facts; «ԵՒ» is never written."""
    corpus = c['facts'] + c['plan'] + json.dumps(c['b'], ensure_ascii=False)
    bad = []
    for t in texts:
        if re.search(r'ԵՒ', t): bad.append({'element': 'text', 'problem': f'«ԵՒ» in "{t[:40]}"', 'fix': 'write «ԵՎ»'})
        if re.fullmatch(r'\s*\d{1,2}\s*/\s*\d{1,2}\s*', t): continue   # a slide counter
        for m in re.findall(r'\d[\d\s.,:]*\s*(?:%|֏|դրամ|AMD|դր\.)|\d{2,}', t):
            if m.strip() not in corpus: bad.append({'element': 'text', 'problem': f'"{m.strip()}" in "{t[:40]}" is not in the brand facts', 'fix': 'remove the number or use one from the facts'})
    return bad
