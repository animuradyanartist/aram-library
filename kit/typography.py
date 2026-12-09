"""Typography for the one workflow: which faces a brand sets, the CSS that loads them from the real files, the glyph and
Armenian checks, the gate's typography conditions, and the record of approved typography decisions.

Used by kit/make.py (renderer: faces, CSS, pre-render checks), kit/shot.mjs (in-browser proof that the faces were used:
fonts.json written by make.py), kit/gate.py (O5/O6), kit/aram_flow.py (stage D brief, stage R context, approve-look).
The registry comes from kit/fonts.py; this module needs no fontTools (it reads fonts/registry.json), except to rebuild a
stale registry after a font was added.

Brand-memory interface (for the per-brand memory, docs/typography.md):
    decision(b)               -> the typography a brand.json sets now (faces, leading, tracking, size range, case)
    approved(root, brand)     -> the typography the owner approved with the look (onboarding.json approval.typography) or None
    drift(root, brand, b)     -> differences between the two ([] = same)
"""
import hashlib, html as html_lib, json, os, re

L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
_REG = {}
ARM = (0x0530, 0x058F)
DEFAULT_SERIF, DEFAULT_SANS = 'noto-serif-armenian', 'noto-sans-armenian'
DEFAULT_FACES = (DEFAULT_SERIF, DEFAULT_SANS)
DECISION_KEYS = ('head_face', 'head_latin', 'sub_face', 'label_face', 'head_lh', 'head_track', 'head_px', 'head_weight')   # a change to any = a new look test
LEGACY_ALIASES = {'Noto Serif Armenian': DEFAULT_SERIF, 'Noto Sans Armenian': DEFAULT_SANS, 'Noto Serif Display': 'noto-serif-display',
                  'Train One': 'train-one', 'Imperial Script': 'imperial-script', 'Squada One': 'squada-one'}


class TypographyError(RuntimeError):
    pass


# ------------------------------------------------------------------ registry

def _root(root):
    return str(root).rstrip('/') + '/' if root else L


def registry(root=None):
    """fonts/registry.json, rebuilt (data only, no specimens) if a font or licence note changed since it was built."""
    root = _root(root)
    if root in _REG: return _REG[root]
    import fonts
    p = root + 'fonts/registry.json'
    reg = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None
    if reg is None or reg.get('signature') != fonts.signature(root):
        try:
            reg = fonts.build_registry(root, write=True)
        except ImportError:
            raise TypographyError('fonts/ changed since fonts/registry.json was built and fontTools is not installed here: '
                                  'pip install -r requirements.txt, then python3 kit/fonts.py build')
    _REG[root] = reg
    return reg


def face(fid, reg=None):
    reg = reg or registry()
    if fid not in reg['faces']: raise TypographyError(f'no face "{fid}" in fonts/registry.json (ids: {", ".join(sorted(reg["faces"]))}); add the file to fonts/ and run kit/fonts.py build')
    return reg['faces'][fid]


def by_file(path, reg=None, root=None):
    root = _root(root); reg = reg or registry(root)
    try: h = hashlib.sha256(open(root + path, 'rb').read()).hexdigest()[:16]
    except OSError: raise TypographyError(f'font file {path} does not exist')
    for fid, f in reg['faces'].items():
        if any(x['sha256'] == h for x in f['files']): return fid
    raise TypographyError(f'{path} is not in fonts/registry.json: run python3 kit/fonts.py build')


def codepoints(fid, reg=None):
    reg = reg or registry()
    return {c for a, b in reg['cmaps'][fid] for c in range(a, b + 1)}


# ------------------------------------------------------------------ which faces a brand sets

def partner_of(b, head, reg):
    if b.get('head_latin_face'): return b['head_latin_face']
    if b.get('head_font') == 'display' and not b.get('head_face'): return LEGACY_ALIASES.get(b.get('head_latin', 'Train One'))
    return (reg['faces'][head]['typesetting'] or {}).get('latin_partner')


def roles(b, reg=None, root=None):
    """{role: {'faces': [primary, partner…], 'armenian_only': bool}} for head, sub, label: what the CSS will ask for."""
    reg = reg or registry(root)
    if b.get('head_face'): head = b['head_face']
    elif b.get('head_font') == 'display' and b.get('head_file'): head = by_file(b['head_file'], reg, root)
    elif b.get('head_font') == 'sans': head = DEFAULT_SANS
    else: head = DEFAULT_SERIF
    for fid in (head, b.get('sub_face'), b.get('label_face'), b.get('head_latin_face')):
        if fid: face(fid, reg)
    p = partner_of(b, head, reg)
    legacy_display = b.get('head_font') == 'display' and not b.get('head_face')
    arm_only = legacy_display or bool((reg['faces'][head]['typesetting'] or {}).get('armenian_only')) or bool(p and b.get('head_face') and b.get('head_latin_face'))
    return {'head': {'faces': [head] + ([p] if p else []), 'armenian_only': arm_only and bool(p)},
            'sub': {'faces': [b.get('sub_face') or DEFAULT_SANS], 'armenian_only': False},
            'label': {'faces': [b.get('label_face') or DEFAULT_SANS], 'armenian_only': False}}


def head_id(b, root=None):
    return roles(b, root=root)['head']['faces'][0]


def _url(path, out_dir, root):
    return os.path.relpath(root + path, out_dir).replace(' ', '%20').replace("'", '%27')


def font_face_css(ids, reg, out_dir, root=None, arm_only=(), size_adjust=None):
    """@font-face rules that load each face from its real file(s), as 'F-<id>'. No local() and no other source: the
    browser either loads this file or the face fails (and shot.mjs reports it)."""
    root = _root(root); size_adjust = size_adjust or {}
    out = ''
    for fid in dict.fromkeys(ids):
        f = face(fid, reg)
        for r in f['render']:
            fmt = {'ttf': 'truetype', 'otf': 'opentype', 'woff2': 'woff2', 'woff': 'woff'}[r['format']]
            rng = 'U+0530-058F,U+002D' if fid in arm_only else r['unicode_range']
            var = f.get('variable') or {}
            desc = ''
            if 'wght' in var: desc += f'font-weight:{var["wght"][0]:g} {var["wght"][2]:g};'
            if 'wdth' in var: desc += f'font-stretch:{var["wdth"][0]:g}% {var["wdth"][2]:g}%;'
            if fid in size_adjust: desc += f'size-adjust:{size_adjust[fid] * 100:g}%;'
            out += (f"@font-face{{font-family:'{f['css_family']}';src:url('{_url(r['path'], out_dir, root)}') format('{fmt}');font-display:block;{desc}"
                    + (f'unicode-range:{rng};' if rng else '') + '}')
    return out


def brand_css(b, reg, out_dir, root=None):
    """CSS for the registry options in brand.json (head_face, sub_face, label_face, …). Empty for a brand that uses none,
    so every existing look renders exactly as before."""
    if not any(b.get(k) for k in ('head_face', 'sub_face', 'label_face')): return ''
    R = roles(b, reg, root); css = ''
    head, *partner = R['head']['faces']
    ids = [x['faces'][0] for x in R.values()] + partner
    adj = {}
    if partner and b.get('head_face'):
        ls = b.get('head_latin_size') or (reg['faces'][head]['typesetting'] or {}).get('latin_size')
        if ls: adj[partner[0]] = ls
    css += font_face_css(ids, reg, out_dir, root, arm_only=[head] if R['head']['armenian_only'] else [], size_adjust=adj)
    fam = lambda fs, generic: ','.join(f"'{reg['faces'][x]['css_family']}'" for x in fs) + ',' + generic
    if b.get('head_face'):
        ts = reg['faces'][head]['typesetting'] or {}
        lh = b.get('head_lh') or (ts.get('line_height') or {}).get('value') or 1.1
        css += (f".h{{font-family:{fam(R['head']['faces'], 'sans-serif')};font-stretch:{b.get('head_stretch', 100)}%;font-weight:{b.get('head_weight', 400)};"
                f"line-height:{lh};letter-spacing:{b.get('head_track', ts.get('tracking', '0em'))};font-kerning:{b.get('head_kern', 'normal')};"
                f"font-feature-settings:{', '.join(json.dumps(x) for x in b.get('head_features', [])) or 'normal'};text-transform:none;-webkit-text-stroke:var(--hs,0px) currentColor}}"
                f".h i{{font-style:{'italic' if b.get('head_slant') else 'normal'};color:var(--acc,inherit);font-size:var(--as,1em)}}"
                ".h .q{font-size:1em;top:0;margin:0;font-weight:inherit;line-height:inherit}.h .hy{display:inline}")
    if b.get('sub_face'):
        css += f".sub{{font-family:{fam(R['sub']['faces'], 'sans-serif')};font-weight:{b.get('sub_weight', 400)};letter-spacing:{b.get('sub_track', '0em')}}}"
    if b.get('label_face'):
        css += f".lab{{font-family:{fam(R['label']['faces'], 'sans-serif')};font-weight:{b.get('label_weight', 500)}}}"
    return css


def alias_map(b, reg, root=None):
    """CSS family name -> the names the font files themselves carry (what the browser reports when it really used them)."""
    out = {f['css_family']: f['internal_names'] for f in reg['faces'].values()}
    for alias, fid in LEGACY_ALIASES.items():
        if fid in reg['faces']: out[alias] = reg['faces'][fid]['internal_names']
    if b.get('head_file'):
        try: out['AramHead'] = reg['faces'][by_file(b['head_file'], reg, root)]['internal_names']
        except TypographyError: pass
    return out


# ------------------------------------------------------------------ checks before rendering

def covered(ch, stack, arm_only, reg):
    for i, fid in enumerate(stack):
        if i == 0 and arm_only and not (ARM[0] <= ord(ch) <= ARM[1] or ch == '-'): continue
        if ord(ch) in codepoints(fid, reg): return True
    return False


_ARM_LETTER = r'[Ա-Ֆա-և]'
_ARM_VOWEL = 'աեէըիոօւԱԵԷԸԻՈՕՒ'


def armenian_problems(text):
    """Armenian spelling marks and capitals that a renderer cannot fix. Each item: (code, message)."""
    out = []
    t = text
    if 'ԵՒ' in t: out.append(('ARM-ԵՒ', '«ԵՒ» written: type «ԵՎ» (capitals by hand)'))
    for w in re.findall(r'\S+', t):
        for part in re.split(r'[-‐֊]', w):   # «3D-ով», «Telegram-ում» are correct: a Latin word, a hyphen, an Armenian ending
            letters = re.sub(r'[^Ա-ևA-Za-zЀ-ӿ]', '', part)
            if re.search(_ARM_LETTER, letters) and re.search(r'[A-Za-zЀ-ӿ]', letters):
                out.append(('ARM-MIXED', f'«{w}» mixes Armenian with Latin/Cyrillic letters (a look-alike letter?)')); break
        if 'և' in w and re.search(r'[Ա-Ֆ]{2,}', w):
            out.append(('ARM-CAPS-և', f'«{w}» is in capitals but keeps the small «և»: type «ԵՎ»'))
    for m in re.finditer(r'([՞՜՛])', t):
        i = m.start()
        if i == 0 or t[i - 1] not in _ARM_VOWEL: out.append(('ARM-MARK', f'«{m.group(1)}» must sit right after the stressed vowel: "{t[max(0, i - 6):i + 3]}"'))
    if re.search(_ARM_LETTER + r'\?', t): out.append(('ARM-QUESTION', 'Latin «?» after an Armenian word: put «՞» on the stressed vowel'))
    if re.search(_ARM_LETTER + r':(\s*$|\s+[Ա-Ֆ])', t): out.append(('ARM-FULLSTOP', 'Latin «:» ends an Armenian sentence: the full stop is «։» (U+0589)'))
    if re.search(r'\s[։՝,]', t): out.append(('ARM-SPACE', 'a space before «։», «՝» or «,»'))
    return out


TEXT_ROLES = (('head', 'head'), ('sub', 'sub'), ('label', 'label'), ('note', 'label'), ('cta', 'label'))


def post_texts(p, b):
    """(role, text) of every text the engine sets in the brand's faces (the ticket's codes use its own fixed face)."""
    out = [(r, str(p[k])) for k, r in TEXT_ROLES if p.get(k)]
    out += [('head', str(w)) for w, _ in p.get('rings', [])] + [('label', str(u)) for _, u in p.get('rings', [])]
    out += [('label', str(x)) for x in p.get('foot', b.get('foot', [])) if x]
    out += [('label', str(x[3])) for x in p.get('texts', [])]
    out += [('sub', str(x)) for x in (p.get('menu') or {}).get('items', [])]
    m = p.get('measure') or {}
    out += [('label', str(m[k])) for k in ('label', 'top_label') if m.get(k)]
    out += [(q.get('role', 'head'), str(q.get('text', ''))) for q in p.get('type_blocks', [])]
    return [(r, re.sub(r'[*|]', ' ', t)) for r, t in out]


def check_posts(posts, b, reg=None, root=None):
    """Flags (one line each, '<--' marked like the renderer's) for glyphs the brand's faces lack and Armenian errors.
    Run BEFORE rendering: a missing glyph is never left to a fallback font."""
    reg = reg or registry(root)
    R = roles(b, reg, root); out = []
    for p in posts:
        for role, text in post_texts(p, b):
            stack = R[role]['faces']
            miss = sorted({c for c in text if c.strip() and not covered(c, stack, R[role]['armenian_only'], reg)})
            if miss:
                out.append(f'{p.get("name", "?")} {json.dumps(text[:24], ensure_ascii=False)} {role}  <-- MISSING-GLYPH '
                           + ' '.join(f'«{c}» U+{ord(c):04X}' for c in miss) + f' not in {" + ".join(stack)}: rephrase or choose another face; never a fallback font')
            for code, msg in armenian_problems(text):
                out.append(f'{p.get("name", "?")} {json.dumps(text[:24], ensure_ascii=False)} {role}  <-- {code}: {msg}')
    return out


# ------------------------------------------------------------------ in-page fitting (written into index.html by make.py)

FIT_JS = r'''function aramFit(){for(const el of document.querySelectorAll('[data-fit-max]')){
 const max=+el.dataset.fitMax,min=+el.dataset.fitMin,w=+el.dataset.fitW,lines=+(el.dataset.fitLines||0);let s=max;el.style.fontSize=s+'px';
 const fits=()=>{const r=document.createRange();r.selectNodeContents(el);const q=r.getBoundingClientRect();
  const lh=parseFloat(getComputedStyle(el).lineHeight)||s*1.1;return q.width<=w+0.5&&(!lines||Math.round(el.getBoundingClientRect().height/lh)<=lines)};
 while(!fits()&&s>min){s-=1;el.style.fontSize=s+'px'}
 el.dataset.fitSize=s;if(!fits())el.dataset.fitFail='does not fit '+w+' px'+(lines?' in '+lines+' lines':'')+' even at '+min+' px'}}'''


# ------------------------------------------------------------------ the gate (O5) and the record of decisions

def licence_ok(fid, brand, reg):
    f = reg['faces'][fid]; lic = f['licence']
    if lic.get('status') == 'client-licensed':
        return brand in (lic.get('brands') or []) and bool(lic.get('evidence')), f'client-licensed for {lic.get("brands")}, evidence {lic.get("evidence")}'
    return bool(f['production']), lic.get('status')


def gate_problems(root, brand, b, look):
    """O5 typography conditions. [] when the brand's typography may go into a look test."""
    try:
        reg = registry(root); R = roles(b, reg, root)
    except TypographyError as e:
        return [str(e)]
    probs = []
    for role, x in R.items():
        for fid in x['faces']:
            ok, why = licence_ok(fid, brand, reg)
            if not ok: probs.append(f'{role} face {fid}: licence {why} does not allow production for {brand} (fonts/library.json or <file>.licence.json)')
    head = R['head']['faces'][0]; hf = reg['faces'][head]
    if hf['coverage']['armenian']['missing_capitals']: probs.append(f'head face {head} lacks Armenian capitals {"".join(hf["coverage"]["armenian"]["missing_capitals"])}')
    if not hf.get('specimen') or not os.path.exists(_root(root) + hf['specimen']):
        probs.append(f'head face {head} has no rendered specimen: run python3 kit/fonts.py build and look at it before choosing')
    t = (look or {}).get('typography')
    if t is not None:
        if not isinstance(t, dict) or not t.get('head_face'): probs.append('look.typography must be an object with head_face (docs/typography.md)')
        elif t['head_face'] != head: probs.append(f'look.typography.head_face {t["head_face"]} is not what brand.json renders ({head})')
        elif not str(t.get('why', '')).strip(): probs.append('look.typography.why: say why this face (brand, references, specimen comparison)')
    return probs


def decision(b, root=None):
    """The typography brand.json sets now, resolved through the registry. Stored with the look approval."""
    reg = registry(root); R = roles(b, reg, root); head = R['head']['faces'][0]; ts = reg['faces'][head]['typesetting'] or {}
    return {'head_face': head, 'head_latin': R['head']['faces'][1] if len(R['head']['faces']) > 1 else None,
            'head_files': [r['path'] for r in reg['faces'][head]['render']],
            'sub_face': R['sub']['faces'][0], 'label_face': R['label']['faces'][0],
            'head_lh': b.get('head_lh') or (ts.get('line_height') or {}).get('value'), 'head_track': b.get('head_track') or ts.get('tracking'),
            'head_px': b.get('head_px', [56, 92]), 'head_weight': b.get('head_weight'), 'theme': b.get('head_face') and 'registry' or b.get('head_font') or 'serif',
            'case': 'capitals' if reg['faces'][head]['caps_only'] else 'as typed'}


def approved(root, brand):
    p = os.path.join(str(root), 'brands', brand, 'onboarding.json')
    try: d = json.load(open(p, encoding='utf-8'))
    except (OSError, ValueError): return None
    a = d.get('approval') or {}
    return a.get('typography') if a.get('status') == 'approved' else None


def drift(root, brand, b):
    a = approved(root, brand)
    if not a: return []
    now = decision(b)   # the font library is the repo's; the brand's memory is under root
    return [f'{k}: approved {a.get(k)!r}, brand.json now {now.get(k)!r}' for k in DECISION_KEYS if k in a and a.get(k) != now.get(k)]


# ------------------------------------------------------------------ what the art director and the typographer read

def brief(b, root=None):
    reg = registry(root); R = roles(b, reg, root); out = []
    for role, x in R.items():
        fid = x['faces'][0]; f = reg['faces'][fid]; a = f['coverage']['armenian']; ts = f['typesetting'] or {}
        out.append(f'{role}: {fid} ({f["family"]}{" " + f["style"] if f["style"] not in (None, "Regular", "Normal") else ""}; {ts.get("case")}; '
                   f'Armenian {a["level"]}, missing marks: {" ".join(a["missing_marks"]) or "none"}; '
                   f'Latin {f["coverage"]["latin"]["letters"]}, digits {f["coverage"]["latin"]["digits"]}'
                   + (f'; Latin/digits from {x["faces"][1]}' if len(x['faces']) > 1 else '')
                   + (f'; leading {(ts.get("line_height") or {}).get("value")} ({(ts.get("line_height") or {}).get("source")})' if role == 'head' else '')
                   + f'; specimen {f.get("specimen")})')
    return ('TYPOGRAPHY (fonts/registry.json; the renderer refuses a glyph the face lacks and proves in the browser which font drew every letter):\n- '
            + '\n- '.join(out) + f'\n- headline size range {b.get("head_px", [56, 92])} px; never CSS-uppercase Armenian (type capitals by hand, «ԵՎ» not «ԵՒ»); '
            'leading in the middle (owner: Bebas 1.00, Artsakh 1.05, Noto 1.08, ArmBahamas 1.10, Olive 1.16), neither touching nor loose; '
            'a "fit" option shrinks a headline inside its box within the brand range (docs/typography.md).')


def candidates(brand=None, needs='', caps=None, root=None):
    """Faces this brand may use, with the reason a face is out. Best first: production licence, full Armenian, unused."""
    root = _root(root); reg = registry(root); out = []
    taken = {}
    for fid, f in reg['faces'].items():
        for u in f['used_by']:
            if brand is None or not u.startswith(brand + ' '): taken.setdefault(fid, []).append(u)
    for fid, f in reg['faces'].items():
        a = f['coverage']['armenian']; why = []
        if a['level'] == 'none': continue
        ok, lic = licence_ok(fid, brand or '', reg)
        if not ok: why.append(f'licence {lic}')
        miss = [c for c in needs if ord(c) not in codepoints(fid, reg)]
        if miss: why.append('lacks ' + ''.join(miss))
        if caps is not None and f['caps_only'] != caps: why.append('caps design' if f['caps_only'] else 'mixed case')
        if fid in taken and fid not in DEFAULT_FACES: why.append('already ' + ', '.join(taken[fid]))
        score = (bool(why), a['level'] != 'full', fid)
        out.append((score, fid, ('OK: ' if not why else 'out: ') + '; '.join(why or [f'Armenian {a["level"]}, missing marks {"".join(a["missing_marks"]) or "none"}, licence {lic}'])))
    return [(fid, why) for _, fid, why in sorted(out)]
