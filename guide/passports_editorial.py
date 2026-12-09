# Passports of package 6 "Editorial / Նուրբ": read from its built set page and written into guide/layouts.json.
# make_passports.py rebuilds layouts.json for the first five packages only, so run this right after it:
#   python guide/make_passports.py && python guide/passports_editorial.py
import re, json, html, os
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
strip = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
h = open(A + 'variants/pk-editorial/set/index.html').read(); posts = re.split(r'(?=<div class="p v)', h[h.index('<main>'):])[1:]; assert len(posts) == 20
forms = ['photo'] * 7 + ['inset'] * 6 + ['simple'] * 7
types = ['news', 'statement', 'service', 'about', 'statement', 'welcome', 'carousel-cover', 'news', 'welcome', 'news', 'statement', 'statement', 'statement', 'statement', 'list', 'statement', 'statement', 'statement', 'reviews', 'hours']
seen = {}; T = []
for k, (post, form, typ) in enumerate(zip(posts, forms, types)):
    caps = [strip(x) for x in re.findall(r'<div class="se"[^>]*>(.*?)</div>', post, flags=re.S)]; scr = [strip(x) for x in re.findall(r'<div class="sc"[^>]*>(.*?)</div>', post, flags=re.S)]
    body = [strip(x) for x in re.findall(r'<div class="sm"[^>]*>(.*?)</div>', post, flags=re.S)]; head = max(caps, key=len) if caps else ''; sc = scr[0] if scr else ''; b = max(body, key=len) if body else ''
    seen[form] = seen.get(form, 0) + 1
    T.append(dict(id=f'pk-editorial/set-{k+1:02d}', file=f'pk-editorial/templates/{k+1:02d}-{form}-{seen[form]}.jpg', form=form, type=typ, has_photo=form in ('photo', 'inset'), has_illustration=False,
        headline=dict(sample=head, max_chars=int(len(head) * 1.15) + 2, lines=2 if '<br>' in post and head else 1), script=dict(sample=sc, max_chars=max(len(sc) + 2, 8), note='short, lowercase, upright; one or two words'),
        body=dict(sample=b, max_chars=int(len(b) * 1.2) + 4 if b else 0), has_number=False, has_button='class="btn"' in post, has_background_letter=False))
p = A + 'guide/layouts.json'; d = json.load(open(p)); d['packages'] = [x for x in d['packages'] if x['id'] != 'pk-editorial']
d['packages'].append(dict(id='pk-editorial', name='Նուրբ', look=['elegant', 'minimal'], needs='brand photos (any; they are graded automatically)',
    recolour='full: dark -> deep fields, ink and photo cast; light -> ivory; strong -> colour field; bright or soft -> text on dark',
    font_head='script ArmCoronet (Armenian, licence unknown) / Imperial Script (English) + Noto Serif Armenian / Noto Serif Display, 62.5 % width', layouts=[], templates=T))
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1); print(len(d['packages']), 'packages;', sum(len(x['templates']) for x in d['packages']), 'templates')
