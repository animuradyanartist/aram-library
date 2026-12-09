#!/usr/bin/env python3
"""Aram's "New post": one request in, one checked preview out. No one chooses anything for him.

  python3 kit/new_post.py --brand <brand> [--format picture|carousel] [--lang hy] [--style "..."] [--idea "..."] [--send dry|none]
  python3 kit/new_post.py --update update.json        # a Telegram update, the same door the bot uses

Order of work (each step is written to brands/<brand>/new/<run>/run.json):
  1 context   the ACTIVE brand only: brand.json, its skill (facts), plan, own photos, its last posts
  2 decide    format (kept when the owner chose it), topic, photos; a carousel's angles are briefed AND chosen here
  3 design    canvas-design (skills/catalog.json) decides accent, composition, crop, text place;
              for a carousel carousel-skill writes the card script
  4 render    picture: kit/make.py (live Armenian text layer, PNG);  carousel: carousel-skill preflight + render
  5 check     the final PNG at phone size goes back to the model; a defect -> fix that element -> render again (2 fixes at most)
  6 preview   dry send: the Telegram request is written to brands/<brand>/new/<run>/outbox.json, nothing leaves the machine.
              Publishing is not done here: the owner approves the preview in Zarg's own approval flow.
"""
import argparse, glob, json, os, re, secrets, shutil, subprocess, sys, time

L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
sys.path.insert(0, L + 'kit')
import aram_model
import workflow_gate

PY = sys.executable
MAX_FIXES = 2
BUTTON = re.compile(r'^\s*(➕\s*)?(Նոր\s+(փոստ|պոստ)|Новый пост|New post)\s*', re.I)
FORMATS = ('picture', 'carousel')
RULES = '''Rules that are never broken:
- Follow AGENTS.md and WORKFLOW.md in full; no legacy package fallback. Use the actual saved reference images and approved brand-specific identity.
- Use only this brand's own material given below. Never another brand's colours, fonts, photos or words.
- Never invent a price, a discount, a number, opening hours, stock, an award or a customer's words. A fact on the post must be in "Facts" below.
- If the material is not enough for a topic, choose another topic the material does carry and say so in `topic_reason`.
- A real product, room or finished work is shown as it is.
- Text on the post is in the post language. Armenian capitals are typed by hand; never «ԵՒ».'''


def read(path, limit=6000):
    try: return open(path, encoding='utf-8').read()[:limit]
    except OSError: return ''


def dump(obj, path):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(obj) if isinstance(obj, str) else json.dump(obj, f, ensure_ascii=False, indent=1)


def catalog(fmt):
    """The skills registered for this format, loaded from their one master copy."""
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


def context(brand):
    """Everything Aram may use for this brand, and nothing of any other brand."""
    B = L + f'brands/{brand}/'
    if not os.path.exists(B + 'brand.json'): raise SystemExit(f'unknown brand: {brand}')
    b = json.load(open(B + 'brand.json'))
    evidence = workflow_gate.require_ready(L, brand, b)
    photos_dir = L + b['photos'] + '/'
    recent = []
    for f in sorted(glob.glob(B + 'new/*/run.json'))[-6:]:
        r = json.load(open(f)); recent.append({'format': r.get('format'), 'topic': r.get('topic'), 'headline': r.get('headline'), 'photos': r.get('photos')})
    for f in sorted(glob.glob(B + 'weeks/*.json'))[-2:]:
        if '/new-' in f: continue
        try: recent += [{'format': 'carousel' if 'carousel' in p.get('name', '') else 'picture', 'headline': p.get('head'), 'photos': [p.get('photo') or (p.get('inset') or {}).get('photo')]} for p in json.load(open(f))['posts']]
        except (ValueError, KeyError): pass
    plan = ''.join(read(p) for p in glob.glob(L + f'docs/plans/{os.path.basename(os.path.dirname(b.get("skill", "x/x")))}-plan.md'))
    return {'brand': brand, 'b': b, 'B': B, 'photos_dir': photos_dir, 'evidence': evidence,
            'photo_ids': sorted(os.path.basename(p)[:-4] for p in glob.glob(photos_dir + '*.jpg')),
            'index': read(photos_dir + 'index.txt'), 'facts': read(L + b.get('skill', ''), 9000), 'plan': plan, 'recent': recent[-8:]}


def brand_text(c):
    b = c['b']
    return (f'BRAND: {b["name"]}\nGoal of the business: {b.get("goal", "not recorded; infer from the facts")}\n'
            f'Brand look: {b.get("look", "see the facts")}\nApproved look: {json.dumps(c["evidence"]["look"], ensure_ascii=False)}\nReference notes:\n{c["evidence"]["notes"]}\nColours: field {b["flat"]}, ink {b["ink"]}, tone rgb({b["tone"]})\nBottom line of every post: {b.get("foot")}\n\n'
            f'Facts (the only facts allowed on a post):\n{c["facts"] or "(none recorded)"}\n\nPlan:\n{c["plan"] or "(no plan file)"}\n\n'
            f'Own photos (id, then what is in it):\n{c["index"] or ", ".join(c["photo_ids"]) or "(no photos)"}\n\n'
            f'Its last posts, oldest first (do not repeat a topic, a headline or a photo; vary the format):\n{json.dumps(c["recent"], ensure_ascii=False)}')


# ---------------------------------------------------------------- facts guard

def post_texts(design, fmt):
    if fmt == 'picture': return [str(design['post'].get(k, '')) for k in ('head', 'sub', 'label')] + [str(x) for x in design['post'].get('foot', [])]
    out = []
    for card in design['card_script']['cards']:
        out += [str(card[k]) for k in ('kicker', 'headline', 'sub', 'body', 'value', 'label', 'source', 'quote', 'attribution', 'cta', 'cta_sub') if card.get(k)]
        out += [i if isinstance(i, str) else str(i.get('label', '')) + ' ' + str(i.get('value', '')) for i in card.get('items', [])]
    return out


def facts_guard(texts, c):
    """A number, a price or a percent on a post must be in the brand's own facts."""
    corpus = c['facts'] + c['plan'] + json.dumps(c['b'], ensure_ascii=False)
    bad = []
    for t in texts:
        if re.search(r'ԵՒ', t): bad.append({'element': 'text', 'problem': f'«ԵՒ» in "{t[:40]}"', 'fix': 'write «ԵՎ»'})
        if re.fullmatch(r'\s*\d{1,2}\s*/\s*\d{1,2}\s*', t): continue   # a slide counter
        for m in re.findall(r'\d[\d\s.,:]*\s*(?:%|֏|դրամ|AMD|դր\.)|\d{2,}', t):
            if m.strip() not in corpus: bad.append({'element': 'text', 'problem': f'"{m.strip()}" in "{t[:40]}" is not in the brand facts', 'fix': 'remove the number or use one from the facts'})
    return bad


# ---------------------------------------------------------------- render

def render_picture(c, design, run, name):
    post = dict(design['post'], name=name)
    for pid in filter(None, [post.get('photo'), (post.get('inset') or {}).get('photo')]):
        if pid not in c['photo_ids']: return None, [{'element': 'photo', 'problem': f'photo {pid} is not one of this brand\'s photos', 'fix': 'choose from: ' + ', '.join(c['photo_ids'])}]
    week = f'new-{run}'
    json.dump({'week': f'new post {run}', 'posts': [post]}, open(c['B'] + f'weeks/{week}.json', 'w'), ensure_ascii=False, indent=1)
    r = subprocess.run([PY, L + 'kit/make.py', c['brand'], week, '--again'], capture_output=True, text=True, env=dict(os.environ, ARAM_PNG='1'))
    png = c['B'] + f'kit-{week}/posts/{name}.png'
    if not os.path.exists(png): return None, [{'element': 'engine', 'problem': (r.stdout + r.stderr)[-400:], 'fix': 'return a valid post object'}]
    flags = [{'element': 'text', 'problem': l.strip(), 'fix': 'move or resize that text so the flag clears (EDGE = too near an edge, OVERLAP = two texts cross, SMALL/TINY-HEAD = too small, BIG = too large)'} for l in r.stdout.splitlines() if '<--' in l]
    return [png], flags


def carousel_brand(c, out):
    """This brand's config for carousel-skill, written into this run's own folder (so two brands never share one)."""
    b = c['b']; k = b.get('carousel', {})
    paper, dark = k.get('paper', '#F7F3EC'), k.get('dark', '#231F1C')
    def th(bg, fg, acc): return {'bg': bg, 'fg': fg, 'accent': acc, 'muted': fg + 'A6', 'rule': fg + '33'}
    head = L + b['head_file'] if b.get('head_file') else L + 'fonts/google/NotoSerifArmenian-armenian.woff2'
    cfg = {'brand': {'name': b['name']}, 'lang': b.get('lang', 'hy'),
           'logo': {'text': b['name'], 'height_px': 30},
           'type': {'body_family': 'AramBody', 'headline_family': 'AramHead', 'headline_weight': k.get('headline_weight', 500), 'headline_scale': k.get('headline_scale', .86),
                    'font_files': [{'family': 'AramBody', 'file': L + 'fonts/google/NotoSansArmenian-armenian.woff2'}, {'family': 'AramBody', 'file': L + 'fonts/google/NotoSansArmenian-latin.woff2'},
                                   {'family': 'AramHead', 'file': head}, {'family': 'AramHead', 'file': L + 'fonts/google/NotoSerifArmenian-latin.woff2'}]},
           'themes': {'field': th(b['flat'], b['ink'], b.get('head_accent', b['ink'])), 'paper': th(paper, dark, b['flat']), 'dark': th(dark, paper, b['ink'])},
           'deck': {'min': 3, 'max': 5, 'ideal': [3, 5]}, 'caption_limits': {'instagram': 2200},
           'labels': {'swipe': k.get('swipe', 'Թերթեք')},
           'css_extra': ('.kicker,.swipe{text-transform:none;letter-spacing:.08em}h1,h2{letter-spacing:0;line-height:1.18}'
                         '.stat .val{letter-spacing:0}.logo-text{font-size:21px;font-weight:600;letter-spacing:.2em}.statement p.body{font-size:calc(40px * var(--s));line-height:1.5;margin-top:40px}.cta p.body{font-size:calc(36px * var(--s));line-height:1.5}.case p.body{font-size:calc(36px * var(--s))}.li .t{font-size:calc(38px * var(--s))}.cover .sub{font-size:calc(36px * var(--s))}.cta .rule,.statement .rule,.cover .rule{margin-bottom:56px}.idx{font-size:26px}.btn .l{font-size:34px}' + k.get('css', '')),
           'budgets': {'kicker': 22, 'cover.headline': 70, 'cover.sub': 110, 'headline': 56, 'body': 240, 'value': 6, 'label': 110, 'list.item': 80, 'quote': 110, 'attribution': 42, 'source': 62, 'cta': 26},
           'voice_rules': [{'pattern': 'ԵՒ', 'message': 'write «ԵՎ», never «ԵՒ»'},
                           {'pattern': '[\u0531-\u0587]:', 'message': 'a Latin colon after an Armenian word: the Armenian full stop is «։»'},
                           {'pattern': r'\d[\d\s.,]*\s*(%|֏|դրամ|AMD)', 'message': 'a price or a percent: only when it is in the brand facts (checked by Aram before this step)', 'enabled': False}],
           'url_exempt_slots': ['cta_sub']}
    json.dump(cfg, open(out + 'carousel-brand.json', 'w'), ensure_ascii=False, indent=1)
    return out + 'carousel-brand.json'


def render_carousel(c, design, run, out):
    script = design['card_script']
    script.setdefault('meta', {})['slug'] = 'slide'
    for i, card in enumerate(script['cards'], 1):
        card['n'] = i
        if card.get('photo'):
            if card['photo'] not in c['photo_ids']: return None, [{'element': f'slide {i} photo', 'problem': f'photo {card["photo"]} is not one of this brand\'s photos', 'fix': 'choose from: ' + ', '.join(c['photo_ids'])}]
            card['photo_path'] = c['photos_dir'] + card['photo'] + '.jpg'
    json.dump(script, open(out + 'card_script.json', 'w'), ensure_ascii=False, indent=1)
    S = L + 'skills/vendor/carousel-skill/scripts/'
    env = dict(os.environ, CAROUSEL_BRAND=carousel_brand(c, out))
    pre = subprocess.run([PY, S + 'preflight.py', out + 'card_script.json'], capture_output=True, text=True, env=env)
    open(out + 'preflight.txt', 'w').write(pre.stdout + pre.stderr)
    if pre.returncode: return None, [{'element': 'card script', 'problem': l[7:], 'fix': 'shorten or correct that slot'} for l in (pre.stdout + pre.stderr).splitlines() if l.startswith('ERROR')]
    for old in glob.glob(out + 'slides/*'): os.remove(old)
    r = subprocess.run([PY, S + 'render_carousel.py', out + 'card_script.json', out + 'slides/'], capture_output=True, text=True, env=env)
    open(out + 'render.txt', 'w').write(r.stdout + r.stderr)
    pngs = sorted(glob.glob(out + 'slides/slide-*.png'))
    if r.returncode or not pngs: return None, [{'element': 'renderer', 'problem': (r.stdout + r.stderr)[-400:], 'fix': 'return a valid card script'}]
    subprocess.run([PY, S + 'build_review.py', out + 'card_script.json', out + 'slides/', out + 'carousel-review.html'], capture_output=True, text=True, env=env)
    flags = [{'element': l.split(':')[0].strip(), 'problem': 'the copy is too long for its slot: ' + l.strip(), 'fix': 'shorter copy'} for l in r.stdout.splitlines() if 'autofit scaled' in l and float(l.rsplit(' ', 1)[-1]) < .9]
    return pngs, flags


def phone(pngs, out):
    """What the owner will really see: the picture at phone width; a carousel also as one strip."""
    from PIL import Image
    shots = []
    first = Image.open(pngs[0]).convert('RGB'); first.resize((390, 488), Image.LANCZOS).save(out + 'phone-1.png'); shots.append(out + 'phone-1.png')
    if len(pngs) > 1:
        strip = Image.new('RGB', (300 * len(pngs) + 10 * (len(pngs) - 1), 375), '#888')
        for i, p in enumerate(pngs): strip.paste(Image.open(p).convert('RGB').resize((300, 375), Image.LANCZOS), (310 * i, 0))
        strip.save(out + 'phone-strip.png'); shots.append(out + 'phone-strip.png')
    return shots


# ---------------------------------------------------------------- the run

def new_post(brand, fmt=None, lang=None, style=None, idea=None, send='dry', chat=None):
    workflow_gate.require_weekly_route(send)
    c = context(brand); n0 = len(aram_model.CALLS)
    if style and style != c['b'].get('look'):
        raise workflow_gate.WorkflowBlocked('Style change needs new approved brand identity; no package fallback.')
    run = time.strftime('%Y%m%d-%H%M%S-') + secrets.token_hex(3)
    out = c['B'] + f'new/{run}/'; os.makedirs(out, exist_ok=True)
    lang = lang or c['b'].get('lang', 'hy')
    log = {'run': run, 'brand': brand, 'asked': {'format': fmt, 'lang': lang if lang else None, 'style': style, 'idea': idea}, 'steps': [], 'backend': aram_model.backend()}
    def save(): dump(log, out + 'run.json')
    def step(name, **kw): log['steps'].append(dict(step=name, **kw)); save()
    chosen = f'The owner chose: format={fmt or "not chosen"}, language={lang}, style={style or "not chosen"}, idea={idea or "none"}. What she chose is kept exactly.'

    # 2 decide (no waiting: Aram chooses himself)
    d = aram_model.ask('You are Aram, the marketing designer of one small business. You make its next Instagram post alone.\n' + RULES,
        f'{brand_text(c)}\n\n{chosen}\n\nDecide the next post. Formats: "picture" (one photo with a headline) or "carousel" (3 to 5 slides). '
        'When the format is not chosen, choose it from the goal, the material that exists and the last posts. '
        'Return {"format", "format_reason", "topic", "topic_reason", "photos": [up to 3 photo ids worth looking at, best first]}.', purpose='decide', cwd=L)
    if fmt: d['format'] = fmt
    if d.get('format') not in FORMATS: d['format'] = 'picture'
    fmt = d['format']
    d['photos'] = [p for p in d.get('photos', []) if p in c['photo_ids']][:3] or c['photo_ids'][:2]
    step('decide', format=fmt, format_by='owner' if log['asked']['format'] else 'aram', reason=d.get('format_reason'), topic=d.get('topic'), topic_reason=d.get('topic_reason'), photos=d['photos'])

    # 3 design with the registered skills
    skills = catalog(fmt)
    log['skills'] = [{'id': s['id'], 'commit': s['commit'], 'path': s['path']} for s in skills]
    system = 'You are Aram, the marketing designer of one small business.\n' + RULES + '\n\n' + skills_prompt(skills)
    imgs = [c['photos_dir'] + p + '.jpg' for p in d['photos']] + c['evidence']['images']
    if fmt == 'picture':
        shape = ('Return {"philosophy_md", "decisions": {"accent", "composition", "crop", "text_place"}, "post": {...}, "caption", "own_wording": [...]}.\n\n' + read(L + 'skills/aram-posts/adapters/engine-post.md'))
    else:
        themes = 'field (brand colour), paper (light), dark'
        shape = ('Return {"philosophy_md", "decisions": {"accent", "composition", "crop", "text_place"}, "card_script": {"meta": {"angles": [...], "angle", "angle_reason"}, "cards": [...], "captions": {"instagram"}, "alt_text": [...]}, "own_wording": [...]}. '
                 f'Themes of this brand: {themes}. Photo ids are the ones listed; a photo may be used on the cover only.')
    ask_text = (f'{brand_text(c)}\n\n{chosen}\nFormat: {fmt}. Topic: {d.get("topic")}. Post language: {lang}.\n'
                f'The candidate photos are attached in this order: {", ".join(d["photos"])}. Look at them: where is each calm, what steals the eye. Remaining images are brand references, not client photos.\n\n{shape}')
    design = aram_model.ask(system, ask_text, imgs, purpose='design', cwd=L)
    dump(str(design.get('philosophy_md', '')), out + 'philosophy.md')
    step('design', decisions=design.get('decisions'), angle=(design.get('card_script', {}).get('meta', {}) or {}).get('angle'), angle_reason=(design.get('card_script', {}).get('meta', {}) or {}).get('angle_reason'))

    # 4 render + 5 check, at most MAX_FIXES fixes
    pngs, fixes, verdict = None, 0, None
    while True:
        defects = facts_guard(post_texts(design, fmt), c)
        if not defects:
            pngs, defects = render_picture(c, design, run, 'post') if fmt == 'picture' else render_carousel(c, design, run, out)
        source = 'mechanical checks'
        if pngs and not defects:
            shots = phone(pngs, out)
            verdict = aram_model.ask('You check a finished Instagram post exactly as its owner will see it on a phone. Be strict and concrete. The text is ' + lang + '.',
                f'Brand: {c["b"]["name"]}. Format: {fmt}. The designer wanted this seen first: {json.dumps(design.get("decisions"), ensure_ascii=False)}.\n'
                'The image(s) are the final export at phone size' + (' (first the cover, then all slides in one strip).' if len(pngs) > 1 else '.') + '\n'
                'Check: can every Armenian word be read at this size; is any text cut or outside the picture; is the contrast of text on its ground enough; what does the eye meet first, and is that the intended thing.\n'
                'Return {"ok": true|false, "first_seen": "...", "defects": [{"element": "headline|sub|photo crop|slide N ...", "problem": "...", "fix": "..."}]}. Only real defects that the owner would notice; none -> ok true.', shots, purpose='check', cwd=L)
            defects = [] if verdict.get('ok') else verdict.get('defects', [])
            source = 'phone-size look'
        step('render+check', attempt=fixes + 1, rendered=bool(pngs), source=source, first_seen=(verdict or {}).get('first_seen'), defects=defects)
        if not defects or fixes == MAX_FIXES: break
        fixes += 1
        key = 'post' if fmt == 'picture' else 'card_script'
        fixed = aram_model.ask(system, f'{brand_text(c)}\n\n{chosen}\nFormat: {fmt}. Post language: {lang}.\nYour design:\n{json.dumps({key: design[key]}, ensure_ascii=False)}\n\n'
            f'Defects found in the exported picture ({source}):\n{json.dumps(defects, ensure_ascii=False)}\n\nRefine ONLY the named elements (the skill\'s final step: refine, do not add). Return {{"{key}": ...}} in the same shape.',
            (phone(pngs, out) if pngs else imgs), purpose='fix', cwd=L)
        design[key] = fixed.get(key, design[key]); pngs = None

    ok = bool(pngs) and not defects
    final = []
    for i, p in enumerate(pngs or [], 1):
        dst = out + (f'preview-{i:02d}.png' if fmt == 'carousel' else 'preview.png'); shutil.copy(p, dst); final.append(dst)
    caption = design.get('caption') or (design.get('card_script', {}).get('captions', {}) or {}).get('instagram', '')
    head = design['post'].get('head') if fmt == 'picture' else design['card_script']['cards'][0].get('headline')
    log.update(format=fmt, topic=d.get('topic'), headline=head, photos=d['photos'], fixes=fixes, status='preview ready' if ok else 'held: defects left after the allowed fixes',
               files=final, own_wording=design.get('own_wording'), model_calls=[p for b, p in aram_model.CALLS[n0:]])
    dump(design, out + 'design.json')

    # 6 preview: a dry send writes the Telegram request and sends nothing
    if send == 'dry':
        buttons = {'inline_keyboard': [[{'text': '✅ Հաստատել', 'callback_data': f'approve:{brand}:{run}'}, {'text': '✏️ Փոխել', 'callback_data': f'redo:{brand}:{run}'}]]}
        if not ok: req = {'method': 'sendMessage', 'chat_id': chat, 'text': 'Այս փոստը չուղարկեցի. ստուգումից հետո թերություն մնաց։', 'left': defects}
        elif fmt == 'picture': req = {'method': 'sendPhoto', 'chat_id': chat, 'photo': final[0], 'caption': caption, 'reply_markup': buttons}
        else: req = {'method': 'sendMediaGroup', 'chat_id': chat, 'media': [{'type': 'photo', 'media': f, **({'caption': caption} if i == 0 else {})} for i, f in enumerate(final)], 'then': {'method': 'sendMessage', 'text': 'Հաստատե՞լ', 'reply_markup': buttons}}
        dump({'dry_run': True, 'sent': False, 'note': 'Nothing was sent. Publishing happens only after the owner approves in Zarg.', 'request': req}, out + 'outbox.json')
        log['outbox'] = out + 'outbox.json'
    save()
    return log


def handle_update(update, send='dry'):
    """The door Telegram uses: a bot update. `brand` is the business the chat belongs to (Zarg resolves it from the chat id)."""
    msg = update.get('message', {}); text = msg.get('text', '')
    m = BUTTON.match(text)
    if not m: return None
    prefs = update.get('prefs', {})
    return new_post(update['brand'], prefs.get('format'), prefs.get('lang'), prefs.get('style'), text[m.end():].strip() or prefs.get('idea'), send, (msg.get('chat') or {}).get('id'))


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--brand'); a.add_argument('--format', choices=FORMATS); a.add_argument('--lang'); a.add_argument('--style'); a.add_argument('--idea')
    a.add_argument('--update'); a.add_argument('--send', default='dry', choices=('dry', 'none'))
    A = a.parse_args()
    log = handle_update(json.load(open(A.update)), A.send) if A.update else new_post(A.brand, A.format, A.lang, A.style, A.idea, A.send)
    if not log: raise SystemExit('not a "New post" message')
    print(json.dumps({k: log.get(k) for k in ('run', 'brand', 'format', 'topic', 'headline', 'fixes', 'status', 'files', 'outbox')}, ensure_ascii=False, indent=1))
