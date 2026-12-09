# Layout passports: one record per layout of every package, read from the built pages so they cannot drift from the designs.
import re, json, os, html
V = '/Users/animuradyan/project/Zarg-video/aram-library/variants/'
PK = {
 'pk-premium-frames': dict(name='Պրեմիում շրջանակներ', look=['bold', 'minimal'], needs='brand photos', recolour='full', font_head='Noto Sans Armenian 700-800', grid=['photo-hero', 'statement', 'photo-labels', 'hours', 'number-feature', 'offer', 'values', 'quote', 'carousel-cover']),
 'pk-playful':        dict(name='Խաղային', look=['bold', 'handmade'], needs='illustration pack Ե', recolour='full; see recolour.py', font_head='ArmBahamas (no ք, ձ, և) + Bebas Neue for numbers', grid=['news', 'statement', 'carousel-cover', 'hours', 'offer', 'news', 'statement', 'welcome', 'news']),
 'pk-clean-line':     dict(name='Մաքուր գծային', look=['minimal', 'bold'], needs='illustration pack Ա', recolour='full (line and accent of every drawing follow the brand)', font_head='Bebas Neue (caps only)', grid=['service', 'statement', 'carousel-cover', 'offer', 'service', 'thanks', 'statement', 'news', 'service']),
 'pk-earthy':         dict(name='Հողագույն', look=['handmade'], needs='illustration pack Գ', recolour='full; see recolour.py', font_head='Armenian Olive (caps only)', grid=['news', 'statement', 'carousel-cover', 'offer', 'free-slots', 'reviews', 'statement', 'welcome', 'carousel-step']),
 'pk-characters':     dict(name='Կերպարներով', look=['handmade', 'bold'], needs='illustration pack Դ (PNG)', recolour='full except skin and the warm coral family', font_head='Artsakh (caps only, no % sign)', grid=['team', 'hours', 'carousel-cover', 'service', 'team', 'offer', 'thanks', 'team', 'carousel-step']),
}
CAR = ['carousel-cover', 'carousel-step', 'carousel-step', 'carousel-step', 'carousel-closing']
# The finished packages: 20 templates each, in the order of the set page (photo, then illustration, then simple). (counts, content type of each)
SETS = {
 'pk-premium-frames': ((7, 6, 7), ['photo-hero', 'photo-labels', 'number-feature', 'offer', 'values', 'carousel-cover', 'news', 'welcome', 'hours', 'news', 'offer', 'quote', 'service', 'statement', 'hours', 'quote', 'numbers', 'statement', 'news', 'steps']),
 'pk-playful':        ((7, 7, 6), ['news', 'statement', 'service', 'hours', 'thanks', 'offer', 'about', 'news', 'statement', 'statement', 'offer', 'news', 'statement', 'news', 'statement', 'hours', 'reviews', 'list', 'carousel-cover', 'news']),
 'pk-clean-line':     ((7, 7, 6), ['offer', 'offer', 'news', 'statement', 'news', 'offer', 'about', 'service', 'statement', 'carousel-cover', 'offer', 'service', 'news', 'service', 'statement', 'hours', 'steps', 'reviews', 'service', 'service']),
 'pk-earthy':         ((7, 7, 6), ['news', 'offer', 'statement', 'about', 'news', 'offer', 'about', 'news', 'carousel-cover', 'offer', 'free-slots', 'reviews', 'welcome', 'carousel-step', 'statement', 'statement', 'hours', 'steps', 'carousel-cover', 'reviews']),
 'pk-characters':     ((7, 7, 6), ['news', 'offer', 'statement', 'about', 'news', 'offer', 'about', 'team', 'hours', 'carousel-cover', 'service', 'team', 'offer', 'team', 'statement', 'hours', 'steps', 'reviews', 'carousel-cover', 'service']),
}
strip = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
out = dict(version=2, note='Limits are the sample text length plus a small reserve; headlines also shrink automatically, but more than 8 shrink steps means: rewrite shorter.', packages=[])
for pk, meta in PK.items():
    rec = dict(id=pk, **{k: v for k, v in meta.items() if k != 'grid'}, layouts=[])
    for part, types in (('grid', meta['grid']), ('carousel', CAR)):
        h = open(V + pk + '/' + part + '/index.html').read(); posts = re.split(r'(?=<div class="p v)', h[h.index('<main>'):])[1:]
        for k, (post, typ) in enumerate(zip(posts, types)):
            heads = [strip(x) for x in re.findall(r'<h1(?![^>]*data-(?:deco|bleed))[^>]*>(.*?)</h1>', post, flags=re.S)]
            bodies = [strip(x) for x in re.findall(r'<div class="b"[^>]*>(.*?)</div>', post, flags=re.S)]
            head = max(heads, key=len) if heads else ''
            lines = max((len(re.split(r'<br>', x)) for x in re.findall(r'<h1(?![^>]*data-(?:deco|bleed))[^>]*>(.*?)</h1>', post, flags=re.S)), default=0)
            rec['layouts'].append(dict(id=f'{pk}/{part}-{k+1:02d}', file=f'{pk}/posts/{part}-{k+1:02d}.jpg' if part == 'grid' else f'{pk}/posts/carousel-{k+1}.jpg', type=typ,
                has_photo='<img' in post and '.jpg' in post, has_illustration='class="il"' in post or '.png"' in post,
                headline=dict(sample=head, max_chars=int(len(head) * 1.15) + 2, lines=lines), body=dict(sample=bodies[0] if bodies else '', max_chars=int(len(bodies[0]) * 1.2) + 4 if bodies else 0),
                has_number='class="num"' in post or 'data-deco' in post, has_button='class="cta"' in post or 'class="chip"' in post))
    counts, types = SETS[pk]; forms = [f for f, n in zip(('photo', 'illustration', 'simple'), counts) for _ in range(n)]; seen = dict(photo=0, illustration=0, simple=0); rec['templates'] = []
    h = open(V + pk + '/set/index.html').read(); posts = re.split(r'(?=<div class="p v)', h[h.index('<main>'):])[1:]; assert len(posts) == 20 == len(types), (pk, len(posts))
    for k, (post, typ, form) in enumerate(zip(posts, types, forms)):
        raw = re.findall(r'<h1(?![^>]*data-(?:deco|bleed))[^>]*>(.*?)</h1>', post, flags=re.S); heads = [strip(x) for x in raw]; bodies = [strip(x) for x in re.findall(r'<div class="b"[^>]*>(.*?)</div>', post, flags=re.S)]
        head = max(heads, key=len) if heads else ''; body = max(bodies, key=len) if bodies else ''; seen[form] += 1
        rec['templates'].append(dict(id=f'{pk}/set-{k+1:02d}', file=f'{pk}/templates/{k+1:02d}-{form}-{seen[form]}.jpg', form=form, type=typ,
            has_photo=form == 'photo', has_illustration='class="il"' in post or '.png"' in post,
            headline=dict(sample=head, max_chars=int(len(head) * 1.15) + 2, lines=max((len(re.split(r'<br>', x)) for x in raw), default=0)), body=dict(sample=body, max_chars=int(len(body) * 1.2) + 4 if body else 0),
            has_number='class="num"' in post or 'data-deco' in post, has_button='class="cta"' in post or 'class="chip"' in post, has_background_letter='class="pat"' in post))
    out['packages'].append(rec)
json.dump(out, open('layouts.json', 'w'), ensure_ascii=False, indent=1)
from collections import Counter
print({p['id']: dict(Counter(l['type'] for l in p['layouts'])) for p in out['packages']}); print(sum(len(p['layouts']) for p in out['packages']), 'layouts')
print(sum(len(p['templates']) for p in out['packages']), 'templates;', {p['id']: dict(Counter(t['form'] for t in p['templates'])) for p in out['packages']})
