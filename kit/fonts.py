#!/usr/bin/env python3
"""The font library: audit every font file in fonts/, build the machine-readable registry, render the specimens.

    python3 kit/fonts.py build                 # audit + fonts/registry.json + fonts/specimens/<id>.png + sheet.png (needs fonttools, brotli, node)
    python3 kit/fonts.py audit                 # the same audit as a table, nothing written
    python3 kit/fonts.py show <id>             # one face: coverage, licence, typesetting, who uses it
    python3 kit/fonts.py candidates [--brand B] [--needs "՞՜"] [--caps-only|--mixed-case]   # faces a brand may use, best first
    python3 kit/fonts.py compare --text "Ինչո՞ւ|հենց հիմա" --faces bebas,olive,artsakh [--bg #hex --ink #hex] [--out file.png]

A new font needs NO engine change: drop the TTF/OTF/WOFF2/WOFF anywhere under fonts/ with a licence note beside it
(`<file>.licence.json`, see docs/typography.md), run `build`, and use its id in brand.json (`head_face`). Without a licence
note the face is audited but its licence is "unknown" and the gate refuses it for production.

The registry is DATA about the files (read with fontTools from the files themselves) plus the owner's curated notes in
fonts/library.json (licence status, style, owner's line heights, Latin partner). Nothing in it is guessed: a field that
cannot be read from the file and is not in the notes is null.
"""
import glob, hashlib, json, os, re, subprocess, sys, datetime as dt

L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
FONT_EXT = ('.ttf', '.otf', '.woff2', '.woff')
REGISTRY = 'fonts/registry.json'
LIBRARY = 'fonts/library.json'
SPECIMENS = 'fonts/specimens/'

ARM_CAPS = [chr(c) for c in range(0x531, 0x557)]                    # Ա … Ֆ (38)
ARM_LOWER = [chr(c) for c in range(0x561, 0x587)] + ['և']            # ա … ֆ (38) + և (U+0587)
ARM_PUNCT = {'՞': 'question (on the vowel)', '՜': 'exclamation (on the vowel)', '՝': 'comma', '։': 'full stop', '՛': 'emphasis',
             '՚': 'apostrophe', '«': 'guillemet open', '»': 'guillemet close', '֊': 'hyphen', '֏': 'dram sign', '՟': 'abbreviation'}
REQUIRED_MARKS = '՞՜՝։'                                              # what a post headline in Armenian usually needs
LATIN = [chr(c) for c in list(range(0x41, 0x5B)) + list(range(0x61, 0x7B))]
DIGITS = [chr(c) for c in range(0x30, 0x3A)]
COMMON = list('.,:;!?-–—\'"()%+/&')
SCRIPTS = {'cyrillic': (0x410, 0x44F), 'greek': (0x391, 0x3C9)}
DEFAULT_FACES = ('noto-serif-armenian', 'noto-sans-armenian')       # the engine's base faces: identity comes from weight, width, case
PRODUCTION_STATUSES = ('open', 'owner-library')                     # 'client-licensed' only for the brands it names


def rel(p): return os.path.relpath(p, L)


def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def font_files(root=None):
    root = root or L
    out = []
    for p in sorted(glob.glob(root + 'fonts/**/*', recursive=True)):
        if p.lower().endswith(FONT_EXT) and os.path.isfile(p) and '/specimens/' not in p: out.append(p)
    return out


def signature(root=None):
    """Changes when a font file is added, removed or replaced, or a licence note / the library notes change."""
    root = root or L
    h = hashlib.sha256()
    extra = sorted(glob.glob(root + 'fonts/**/*.licence.json', recursive=True)) + [root + LIBRARY]
    for p in font_files(root) + extra:   # contents, not mtimes: a fresh clone has the same signature
        if os.path.exists(p): h.update(f'{os.path.relpath(p, root)}:'.encode() + hashlib.sha256(open(p, 'rb').read()).digest())
    return h.hexdigest()[:16]


def css_ranges(root):
    """unicode-range of each file named in fonts/google/fonts.css (subset files of one family)."""
    out = {}
    for css in glob.glob(root + 'fonts/**/*.css', recursive=True):
        for block in re.findall(r'@font-face\s*\{(.*?)\}', open(css, encoding='utf-8').read(), re.S):
            src = re.search(r'url\(([^)]+)\)', block); rng = re.search(r'unicode-range:\s*([^;]+);', block)
            if src: out[os.path.normpath(os.path.join(os.path.dirname(css), src.group(1).strip('\'"')))] = rng.group(1).strip() if rng else None
    return out


def _licence_from_file(t, path):
    """Licence facts written in the font itself or a licence text beside it. Never guessed."""
    n = t['name']
    text = ' '.join(filter(None, (n.getDebugName(13), n.getDebugName(14))))
    d = os.path.dirname(path)
    for lf in glob.glob(d + '/OFL*') + glob.glob(d + '/LICEN[CS]E*'):
        try: text += ' ' + open(lf, encoding='utf-8', errors='ignore').read(3000)
        except OSError: pass
    if re.search(r'SIL Open Font License|OFL|scripts\.sil\.org/OFL|openfontlicense', text, re.I): return 'open', 'SIL Open Font License (stated in the font or beside it)'
    if re.search(r'Apache License', text, re.I): return 'open', 'Apache License (stated in the font)'
    return None, text.strip()[:200] or None


def audit_file(path, ranges):
    from fontTools.ttLib import TTFont
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.pens.recordingPen import RecordingPen
    import logging; logging.getLogger('fontTools').setLevel(logging.ERROR)
    t = TTFont(path)
    n = t['name']; g = lambda i: (n.getDebugName(i) or '').strip() or None
    cm = t.getBestCmap() or {}
    gs = t.getGlyphSet(); upm = t['head'].unitsPerEm
    def rec(c):
        p = RecordingPen(); gs[cm[ord(c)]].draw(p); return p.value
    def ink(chars):
        lo = hi = None
        for c in chars:
            if ord(c) not in cm: continue
            b = BoundsPen(gs); gs[cm[ord(c)]].draw(b)
            if b.bounds: lo = b.bounds[1] if lo is None else min(lo, b.bounds[1]); hi = b.bounds[3] if hi is None else max(hi, b.bounds[3])
        return (round(lo / upm, 3), round(hi / upm, 3)) if lo is not None else None
    same = sum(1 for c in ARM_CAPS if ord(c) in cm and ord(c) + 0x30 in cm and (cm[ord(c)] == cm[ord(c) + 0x30] or rec(c) == rec(chr(ord(c) + 0x30))))
    os2 = t['OS/2']; hh = t['hhea']
    lic, lic_text = _licence_from_file(t, path)
    return {
        'path': path, 'sha256': hashlib.sha256(open(path, 'rb').read()).hexdigest(), 'format': os.path.splitext(path)[1].lower().lstrip('.'),
        'unicode_range': ranges.get(os.path.normpath(path)),
        'family': g(16) or g(1), 'style': g(17) or g(2), 'full_name': g(4), 'postscript': g(6), 'version': g(5),
        'copyright': g(0), 'designer': g(9), 'vendor': (os2.achVendID or '').strip() or None, 'licence_in_file': lic, 'licence_text': lic_text,
        'weight_class': os2.usWeightClass, 'width_class': os2.usWidthClass, 'italic': bool(t['head'].macStyle & 2) or 'italic' in (g(2) or '').lower(),
        'variable': {a.axisTag: [a.minValue, a.defaultValue, a.maxValue] for a in t['fvar'].axes} if 'fvar' in t else None,
        'glyphs': len(t.getGlyphOrder()), 'cmap': sorted(cm),
        'caps_same_as_lower': same,
        'metrics': {'upm': upm, 'ascender': round(hh.ascent / upm, 3), 'descender': round(hh.descent / upm, 3), 'line_gap': round(hh.lineGap / upm, 3),
                    'cap_height': round(getattr(os2, 'sCapHeight', 0) / upm, 3) or None, 'x_height': round(getattr(os2, 'sxHeight', 0) / upm, 3) or None,
                    'armenian_caps_ink': ink(ARM_CAPS), 'armenian_lower_ink': ink(ARM_LOWER),
                    'armenian_cap_advance': round(sum(t['hmtx'][cm[ord(c)]][0] for c in ARM_CAPS if ord(c) in cm) / max(1, sum(ord(c) in cm for c in ARM_CAPS)) / upm, 3) if any(ord(c) in cm for c in ARM_CAPS) else None},
    }


def _coverage(cps):
    has = lambda c: ord(c) in cps
    caps_missing = [c for c in ARM_CAPS if not has(c)]; low_missing = [c for c in ARM_LOWER if not has(c)]
    punct = {c: has(c) for c in ARM_PUNCT}
    arm = 'none' if len(caps_missing) == len(ARM_CAPS) else 'full' if not caps_missing and not low_missing and all(punct[c] for c in REQUIRED_MARKS) else 'partial'
    lat = sum(has(c) for c in LATIN)
    return {
        'armenian': {'level': arm, 'capitals': f'{38 - len(caps_missing)}/38', 'missing_capitals': caps_missing,
                     'lowercase': f'{38 + 1 - len(low_missing)}/39', 'missing_lowercase': low_missing,
                     'ev_ligature': has('և'), 'punctuation': punct, 'missing_marks': [c for c, ok in punct.items() if not ok]},
        'latin': {'letters': f'{lat}/52', 'digits': f'{sum(has(c) for c in DIGITS)}/10', 'missing_common': [c for c in COMMON if not has(c)]},
        **{k: sum(a <= c <= b for c in cps) > 40 for k, (a, b) in SCRIPTS.items()},
    }


def _languages(cov):
    out = []
    if cov['armenian']['level'] != 'none': out.append('hy' if cov['armenian']['level'] == 'full' else 'hy (partial: see missing)')
    if cov['latin']['letters'] == '52/52': out.append('en (Latin)')
    if cov.get('cyrillic'): out.append('ru (Cyrillic)')
    if cov.get('greek'): out.append('el (Greek)')
    return out


def _primary(files):
    """The file the renderer loads: a subset family loads all its subset files; otherwise the owner's short name in
    fonts/ itself, then TTF, OTF, WOFF2, WOFF."""
    if all(f['unicode_range'] for f in files): return files
    order = {'ttf': 0, 'otf': 1, 'woff2': 2, 'woff': 3}
    best = sorted(files, key=lambda f: (os.path.dirname(f['path']) != L + 'fonts', order.get(f['format'], 9), f['path']))[0]
    return [best]


def _lh_suggestion(m):
    a, b = m.get('armenian_caps_ink'), m.get('armenian_lower_ink')
    if not a: return None
    ext = max(a[1], (b or a)[1]) - min(a[0], (b or a)[0])
    return round(min(1.20, max(1.00, 0.25 + ext)), 2)


def build_registry(root=None, write=True):
    root = root or L
    lib = json.load(open(root + LIBRARY, encoding='utf-8')) if os.path.exists(root + LIBRARY) else {'faces': {}}
    ranges = css_ranges(root)
    audits = [audit_file(p, ranges) for p in font_files(root)]
    groups = {}
    for a in audits: groups.setdefault((a['family'], a['style']), []).append(a)
    by_family = {}
    for (fam, sty), files in groups.items():
        for fid, note in lib['faces'].items():
            if note.get('family') == fam and note.get('style', sty) == sty: break
        else:
            fid = slug(fam if sty in (None, 'Regular', 'Normal', 'Book') else f'{fam} {sty}')
        by_family[fid] = (files, lib['faces'].get(fid, {}))
    used = {}
    for bj in sorted(glob.glob(root + 'brands/*/brand.json')):
        b = json.load(open(bj, encoding='utf-8')); name = os.path.basename(os.path.dirname(bj))
        for k in ('head_face', 'sub_face', 'label_face'):
            if b.get(k): used.setdefault(b[k], []).append(f'{name} ({k})')
        if b.get('head_file'):
            h = hashlib.sha256(open(root + b['head_file'], 'rb').read()).hexdigest() if os.path.exists(root + b['head_file']) else None
            for fid, (files, _) in by_family.items():
                if any(f['sha256'] == h for f in files): used.setdefault(fid, []).append(f'{name} (head_file)')
    faces = {}
    for fid, (files, note) in sorted(by_family.items()):
        cps = sorted({c for f in files for c in f['cmap']}); cov = _coverage(set(cps))
        prim = _primary(files); f0 = prim[0]
        hashes = {}
        for f in files: hashes.setdefault(f['sha256'], []).append(os.path.relpath(f['path'], root))
        side = {}
        for f in files:
            p = f['path'] + '.licence.json'
            if os.path.exists(p): side = json.load(open(p, encoding='utf-8')); side['note_file'] = os.path.relpath(p, root)
        lic = dict(note.get('licence') or {}); lic.update(side)
        if not lic.get('status'):
            st, txt = f0['licence_in_file'], f0['licence_text']
            lic = {'status': st or 'unknown', 'source': 'read from the font file' if st else None,
                   'note': txt if st else 'No licence note. Add <file>.licence.json (docs/typography.md) before any production use.'}
        caps_only = cov['armenian']['level'] != 'none' and f0['caps_same_as_lower'] >= 30
        m = f0['metrics']
        typeset = dict(note.get('typesetting') or {})
        lh = typeset.get('line_height') or {'value': _lh_suggestion(m), 'source': 'starting value from the Armenian ink extent; not owner-approved: check on a render'}
        typeset['line_height'] = lh
        typeset.setdefault('case', 'caps design: lowercase draws capitals' if caps_only else 'upper and lower case')
        faces[fid] = {
            'id': fid, 'css_family': f'F-{fid}', 'family': f0['family'], 'style': f0['style'], 'postscript': f0['postscript'], 'full_name': f0['full_name'],
            'internal_names': sorted({x for f in files for x in (f['family'], f['full_name'], f['postscript']) if x}),
            'version': f0['version'], 'copyright': f0['copyright'], 'designer': f0['designer'] or note.get('designer'), 'vendor': f0['vendor'],
            'files': [{'path': os.path.relpath(f['path'], root), 'sha256': f['sha256'][:16], 'format': f['format'], 'unicode_range': f['unicode_range']} for f in files],
            'render': [{'path': os.path.relpath(f['path'], root), 'unicode_range': f['unicode_range'], 'format': f['format']} for f in prim],
            'duplicates': [v for v in hashes.values() if len(v) > 1],
            'weight_class': f0['weight_class'], 'width_class': f0['width_class'], 'italic': f0['italic'], 'variable': f0['variable'],
            'glyphs': max(f['glyphs'] for f in files), 'codepoints': len(cps), 'coverage': cov, 'languages': _languages(cov),
            'caps_only': caps_only, 'metrics': m,
            'licence': lic, 'production': lic.get('status') in PRODUCTION_STATUSES, 'client_brands': lic.get('brands') if lic.get('status') == 'client-licensed' else None,
            'style_notes': note.get('character') or {'classification': None, 'characteristics': None, 'uses': None, 'avoid': None, 'source': 'not described yet: look at the specimen and write fonts/library.json'},
            'typesetting': typeset, 'used_by': used.get(fid, []),
            'specimen': SPECIMENS + fid + '.png' if os.path.exists(root + SPECIMENS + fid + '.png') else None,
        }
    reg = {'version': 1, 'built_at': dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'), 'signature': signature(root),
           'how': 'python3 kit/fonts.py build (docs/typography.md)', 'faces': faces,
           'cmaps': {fid: _ranges_of(sorted({c for f in by_family[fid][0] for c in f['cmap']})) for fid in faces}}
    if write:
        json.dump(reg, open(root + REGISTRY, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return reg


def _ranges_of(cps):
    """Compact codepoint list: [[start, end], …] so the renderer can check glyphs without fontTools."""
    out = []
    for c in cps:
        if out and c == out[-1][1] + 1: out[-1][1] = c
        else: out.append([c, c])
    return out


# ------------------------------------------------------------------ specimens (rendered by the same browser as the posts)

SAMPLE_HEAD = 'Ինչո՞ւ է ամեն ինչ|սկսվում մի բաժակ սուրճից։'
SAMPLE_CAPS = 'ԻՆՉՈ՞Ւ ՀԵՆՑ ՀԻՄԱ՝ ԵՎ ՈՉ ՎԱՂԸ։'


def _missing_spans(text, cps):
    import html as h
    return ''.join(f'<b class="miss" title="U+{ord(c):04X} missing">{h.escape(c)}</b>' if c.strip() and ord(c) not in cps else h.escape(c) for c in text)


def specimen_html(reg, root=None, out_dir=None):
    import typography
    root = root or L; out_dir = out_dir or root + SPECIMENS
    faces = reg['faces']; css = typography.font_face_css(faces.keys(), reg, out_dir, root)
    cards = ''
    for fid, f in faces.items():
        cps = set(c for a, b in reg['cmaps'][fid] for c in range(a, b + 1))
        cov = f['coverage']['armenian']; lh = (f['typesetting'].get('line_height') or {}).get('value') or 1.1
        lic = f['licence']['status']; tag = '' if f['production'] else f' · NOT FOR PRODUCTION ({lic})'
        head = SAMPLE_CAPS if f['caps_only'] else SAMPLE_HEAD
        cards += (f'<section class="card" data-face="{fid}"><div class="meta">{fid} · {f["family"]} {f["style"] or ""} · Armenian {cov["level"]} '
                  f'({cov["capitals"]} caps, {cov["lowercase"]} lower) · missing marks: {" ".join(cov["missing_marks"]) or "none"} · licence {lic}{tag}</div>'
                  f'<div class="s" data-vf-face="{fid}" style="font-family:\'{f["css_family"]}\';font-size:88px;line-height:{lh}">{_missing_spans(head, cps).replace("|", "<br>")}</div>'
                  f'<div class="s abc" data-vf-face="{fid}" style="font-family:\'{f["css_family"]}\';font-size:46px">{_missing_spans("".join(ARM_CAPS), cps)}</div>'
                  f'<div class="s abc" data-vf-face="{fid}" style="font-family:\'{f["css_family"]}\';font-size:46px">{_missing_spans("".join(ARM_LOWER), cps)}</div>'
                  f'<div class="s" data-vf-face="{fid}" style="font-family:\'{f["css_family"]}\';font-size:46px">{_missing_spans(" ".join(ARM_PUNCT) + "   0123456789 ABCabc %", cps)}</div>'
                  f'<div class="s small" data-vf-face="{fid}" style="font-family:\'{f["css_family"]}\';font-size:22px">{_missing_spans("22 px: Պատվիրեք այսօր, ստացեք վաղը։ Երևան, Աբովյան 12", cps)}</div></section>')
    return ('<!doctype html><html lang="hy"><meta charset="utf-8"><style>' + css +
            'html,body{margin:0;background:#F4EFE6;color:#1d1d1b}.card{width:1080px;box-sizing:border-box;padding:36px 56px 40px;border-bottom:2px solid #0002;background:#F4EFE6}'
            '.meta{font:600 19px/1.4 Menlo,monospace;color:#555;margin-bottom:18px}.s{margin:10px 0}.abc{word-break:break-all}.miss{background:#E3412B;color:#fff;font-family:Menlo,monospace;font-weight:400;padding:0 4px}'
            '</style><body>' + cards + '<script>document.fonts.ready.then(()=>{window.READY=true})</script></body></html>')


def node_cwd():
    return L if os.path.isdir(L + 'node_modules/playwright-core') else os.path.expanduser('~/lemo-opuscar')


def render_specimens(reg, root=None):
    root = root or L; d = root + SPECIMENS; os.makedirs(d, exist_ok=True)
    open(d + 'index.html', 'w', encoding='utf-8').write(specimen_html(reg, root))
    json.dump({'aliases': {f['css_family']: f['internal_names'] for f in reg['faces'].values()}}, open(d + 'fonts.json', 'w'), ensure_ascii=False)
    r = subprocess.run(['node', L + 'kit/specimen.mjs', d], cwd=node_cwd(), capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr.strip())
    if r.returncode: raise SystemExit('specimens failed: ' + r.stderr[-800:])
    for fid in reg['faces']: reg['faces'][fid]['specimen'] = SPECIMENS + fid + '.png' if os.path.exists(d + fid + '.png') else None
    return r.stdout


def compare(text, faces, reg, out, bg='#F4EFE6', ink='#1d1d1b', size=84):
    """The same words in several faces, each set with its own registry leading, for choosing by eye."""
    import typography, tempfile, html as h
    d = tempfile.mkdtemp(prefix='aram-compare-') + '/'
    css = typography.font_face_css(faces, reg, d, L)
    cards = ''
    for fid in faces:
        f = reg['faces'][fid]; cps = set(c for a, b in reg['cmaps'][fid] for c in range(a, b + 1))
        lh = (f['typesetting'].get('line_height') or {}).get('value') or 1.1
        cards += (f'<section class="card" data-face="{fid}" style="background:{bg};color:{ink}"><div class="meta">{fid} · lh {lh} · {f["licence"]["status"]}</div>'
                  f'<div class="s" data-vf-face="{fid}" style="font-family:\'{f["css_family"]}\';font-size:{size}px;line-height:{lh};letter-spacing:{f["typesetting"].get("tracking", "0em")}">{_missing_spans(text, cps).replace("|", "<br>")}</div></section>')
    open(d + 'index.html', 'w', encoding='utf-8').write('<!doctype html><html lang="hy"><meta charset="utf-8"><style>' + css +
        '.card{width:1080px;box-sizing:border-box;padding:30px 56px 40px}.meta{font:600 18px Menlo,monospace;opacity:.6;margin-bottom:14px}.miss{background:#E3412B;color:#fff;font-family:Menlo,monospace}body{margin:0}'
        '</style><body>' + cards + '<script>document.fonts.ready.then(()=>{window.READY=true})</script></body></html>')
    json.dump({'aliases': {f['css_family']: f['internal_names'] for f in reg['faces'].values()}}, open(d + 'fonts.json', 'w'), ensure_ascii=False)
    r = subprocess.run(['node', L + 'kit/specimen.mjs', d, '--sheet-only'], cwd=node_cwd(), capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr.strip())
    if r.returncode: raise SystemExit(r.stderr[-800:])
    import shutil; shutil.copy(d + 'sheet.png', out); return out


def load(root=None):
    import typography; return typography.registry(root)


def main():
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = ap.add_subparsers(dest='cmd', required=True)
    s.add_parser('build'); s.add_parser('audit')
    x = s.add_parser('show'); x.add_argument('id')
    x = s.add_parser('candidates'); x.add_argument('--brand'); x.add_argument('--needs', default=''); x.add_argument('--caps-only', action='store_true'); x.add_argument('--mixed-case', action='store_true')
    x = s.add_parser('compare'); x.add_argument('--text', required=True); x.add_argument('--faces', required=True); x.add_argument('--bg', default='#F4EFE6'); x.add_argument('--ink', default='#1d1d1b'); x.add_argument('--out', default='compare.png'); x.add_argument('--size', type=int, default=84)
    A = ap.parse_args()
    sys.path.insert(0, L + 'kit')
    if A.cmd == 'build':
        reg = build_registry(); render_specimens(reg)
        json.dump(reg, open(L + REGISTRY, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f'{len(reg["faces"])} faces -> {REGISTRY}, specimens in {SPECIMENS}')
    elif A.cmd == 'audit':
        reg = build_registry(write=False)
        for fid, f in reg['faces'].items():
            a = f['coverage']['armenian']
            print(f'{fid:22} {a["level"]:8} caps {a["capitals"]} lower {a["lowercase"]} missing {"".join(a["missing_marks"]) or "-":8} latin {f["coverage"]["latin"]["letters"]:6} '
                  f'{"caps-only " if f["caps_only"] else ""}licence {f["licence"]["status"]}{" (production)" if f["production"] else ""}  used by {", ".join(f["used_by"]) or "-"}')
    elif A.cmd == 'show':
        import typography; f = typography.registry()['faces'].get(A.id)
        if not f: raise SystemExit(f'no face {A.id}; ids: {", ".join(typography.registry()["faces"])}')
        print(json.dumps(f, ensure_ascii=False, indent=1))
    elif A.cmd == 'candidates':
        import typography
        for fid, why in typography.candidates(A.brand, A.needs, caps=True if A.caps_only else False if A.mixed_case else None): print(f'{fid:22} {why}')
    elif A.cmd == 'compare':
        import typography; reg = typography.registry()
        faces = [x.strip() for x in A.faces.split(',') if x.strip()]
        bad = [x for x in faces if x not in reg['faces']]
        if bad: raise SystemExit(f'unknown faces {bad}')
        print('->', compare(A.text, faces, reg, os.path.abspath(A.out), A.bg, A.ink, A.size))


if __name__ == '__main__': main()
