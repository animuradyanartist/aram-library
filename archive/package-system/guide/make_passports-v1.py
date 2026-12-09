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
strip = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
out = dict(version=1, note='Limits are the sample text length plus a small reserve; headlines also shrink automatically, but more than 8 shrink steps means: rewrite shorter.', packages=[])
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
    out['packages'].append(rec)
json.dump(out, open('layouts.json', 'w'), ensure_ascii=False, indent=1)
from collections import Counter
print({p['id']: dict(Counter(l['type'] for l in p['layouts'])) for p in out['packages']}); print(sum(len(p['layouts']) for p in out['packages']), 'layouts')
