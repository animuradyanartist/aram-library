# AutoLot.am: the photo variants, ONE from each of the six packages (owner, 2026-12-05: "image-ov tarberakner el sarqi. gti unsplashic").
# The illustration / text-only set is brands/autolot.py; this one writes to brands/autolot/photo/ and does not touch it.
# Photos are free Unsplash stock (photos/stock/cars, ids in credits.json), NOT AutoLot's own cars: in real posts they should be the brand's photos.
# Facts only from the public profile and captions (see autolot.py). No prices, phone numbers or dates. Font stays the package's; colours from the brand.
import os, re, sys, shutil, json
from PIL import Image
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path.insert(0, L + 'guide')
import apply_brand
OUT = L + 'brands/autolot/photo/'; PH = L + 'photos/stock/cars/'
R = dict(dark='#011A43', light='#FFFFFF', soft='#DCE5F4', strong='#F8670E', bright='#FF8A3D', pop='#1E4FA8')
BADGE_CH = r'<div class="o" style="left:800px;top:240px.*?զեղչ</div></div>'   # the sample discount badge: the brand announced no discount
POSTS = {
 'pk-clean-line': (7, 'photo-from-usa-auction', dict(img='car-road', pos='50% 62%', t=[('Քաղաքի ռիթմով', 'ԱՄՆ աճուրդից'), ('Օրինակ խանութ · առցանց<br>Առաքում ամբողջ Հայաստանում', 'Copart և IAAI՝ մեկ կայքում<br>autolot.am')])),
 'pk-premium-frames': (1, 'photo-all-costs', dict(img='car-ship', pos='50% 45%', t=[('⌂ Նոր սեզոն', 'Աճուրդից մինչև Հայաստան'), ('Քո ճանապարհը', 'Բոլոր ծախսերը՝'), ('սկսվում է այստեղ', 'մեկ հարթակում')])),
 'pk-playful': (4, 'photo-your-car', dict(img='car-keys', pos='50% 42%', t=[('ԱՇԽԱՏԱՆՔԱՅԻՆ ԺԱՄԵՐ', 'AUTOLOT.AM'), ('Արի հյուր', 'Քո մեքենան'), ('8:00–22:00', 'ԱՄՆ-ԻՑ'), ('Ամեն օր', 'Copart և IAAI աճուրդներից')])),
 'pk-earthy': (3, 'photo-thousands-of-cars', dict(img='car-lot', pos='50% 30%', t=[('Քո ժամանակը', 'Ընտրիր քոնը'), ('Մեկ ժամ միայն քեզ համար։<br>Գրիր մեզ՝ կպահենք ժամը։', 'Հազարավոր մեքենաներ ԱՄՆ-ից։<br>Copart և IAAI՝ մեկ կայքում։')])),
 'pk-characters': (2, 'photo-calculate-the-price', dict(img='car-night', pos='50% 50%', cut=[BADGE_CH], t=[('Օրինակ խանութ', 'autolot.am'), ('Նվիրիր', 'Հաշվիր'), ('ժպիտ', 'գինը'), ('Առաջին պատվերի համար', 'Ամբողջ արժեքը Հայաստանում'), ('Պատվիրել', 'Հաշվել')])),
}
def put(name, d):
    im = Image.open(PH + name + '.jpg').convert('RGB'); r = min(1, 1800 / max(im.size)); im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS).save(f'{d}/{name}.jpg', quality=90)
os.makedirs(OUT + 'posts', exist_ok=True)
for PK, (n, name, sp) in POSTS.items():
    SRC = OUT + 'src/'; d = SRC + PK + '/set'; shutil.rmtree(SRC + PK, ignore_errors=True); shutil.copytree(L + 'variants/' + PK + '/set', d, ignore=shutil.ignore_patterns('sheet', '*.jpg'))
    h = open(d + '/index.html').read(); a, b = h.index('<main>'), h.index('</main>'); head, *posts = re.split(r'(?=<div class="p v)', h[a:b]); post = posts[n - 1]
    put(sp['img'], d); post, k = re.subn(r'(<img[^>]*?)src="[^"]+"', lambda m: m.group(1) + f'src="{sp["img"]}.jpg"', post, count=1); assert k
    post = re.sub(r'object-position:[^";]*', 'object-position:' + sp['pos'], post, count=1)
    for pat in sp.get('cut', []): post, k = re.subn(pat, '', post, count=1, flags=re.S); assert k, (PK, pat)
    for old, new in sp['t']:
        post, k = re.subn(r'>(\s*)' + re.escape(old) + r'(\s*)<', lambda m: '>' + m.group(1) + new + m.group(2) + '<', post, count=1); assert k, (PK, old)
    open(d + '/index.html', 'w').write(h[:a].replace('repeat(5,1080px)', 'repeat(1,1080px)') + head + post + h[b:])
    apply_brand.V = SRC; apply_brand.apply(PK, 'set', R, OUT + PK + '/x/set', zoom=1); json.dump(R, open(OUT + PK + '/group.json', 'w')); print('ok', PK, name)
# Editorial (package 6): full photo, the package's dark veil; fields by hand (script word -> orange).
PK = 'pk-editorial'; d = OUT + PK + '/x/set'; shutil.rmtree(d, ignore_errors=True); shutil.copytree(L + 'variants/' + PK + '/set', d, ignore=shutil.ignore_patterns('sheet', '*.jpg'))
h = open(d + '/index.html').read(); a, b = h.index('<main>'), h.index('</main>'); head, *posts = re.split(r'(?=<div class="p v)', h[a:b]); post = posts[0]
put('car-headlight', d)
for old, new in [('src="p11.jpg" style="object-position:50% 40%"', 'src="car-headlight.jpg" style="object-position:50% 50%"'), ('#131C15', R['dark']),
                 ('left:440px;top:880px;font-size:220px', 'left:150px;top:900px;font-size:200px;color:' + R['bright']), ('left:90px;top:1110px', 'left:90px;top:1160px')]: assert old in post, old; post = post.replace(old, new)
for old, new in [('Օրինակ · ստուդիա', 'AutoLot.am'), ('Օրինակ', 'ԱՄՆ աճուրդ'), ('@ orinak.studio', '@ autolot.am'), ('ՆՈՐ ՍԵԶՈՆ', 'ՔՈ ՄԵՔԵՆԱՆ'), ('արդեն', 'ամերիկայից'),
                 ('Նոր հավաքածուն<br>արդեն այստեղ է', 'Copart և IAAI աճուրդներ՝<br>մեկ կայքում')]:
    post, k = re.subn(r'>(\s*)' + re.escape(old) + r'(\s*)<', lambda m: '>' + m.group(1) + new + m.group(2) + '<', post, count=1); assert k, old
open(d + '/index.html', 'w').write(h[:a].replace('repeat(5,1080px)', 'repeat(1,1080px)') + head + post + h[b:]); json.dump(R, open(OUT + PK + '/group.json', 'w')); print('ok', PK)
