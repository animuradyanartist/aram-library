# RS Wedding Design (instagram.com/rs_wedding_design): a 9-post example in Premium frames, 5 of them with photos (owner's request, 2026-11-29).
# Facts only from the public profile: "wedding design by Ruzanna and Svetlana"; "From weddings to birthdays and everything in between";
# services: decor, furshet (buffet), wedding accessories; highlights: process, idea, photo zone, furshet, bride's room, baptism, presidium;
# new service: tea and coffee at events (coffee on sand). No prices, dates, phone numbers or city.
# Photos are free Unsplash stock (owner allowed it for this brand), NOT RS Wedding's own work: in real posts they must be replaced by the brand's photos.
# Logo: the image the owner sent in chat. Font stays the package's (Noto Sans Armenian); only colours come from the brand.
import os, re, sys, shutil
from PIL import Image
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path.insert(0, L + 'guide')
import apply_brand
PK = 'pk-premium-frames'; SRC = L + 'brands/rs-wedding/src/'; OUT = L + 'brands/rs-wedding/'; PH = L + 'photos/rs-wedding/'
R = dict(dark='#1E1B18', light='#FBF7F0', soft='#EAD9D0', strong='#A8824A', bright='#D9BC85', pop='#C98B7B')
LOGO = PH + 'logo-source.png'
G = os.environ.get('GROUP')   # GROUP=5|6|7 builds the same nine posts in one of the shared colour groups, into brands/rs-wedding/g<N>/
if G:
    import colour_groups; R = {k: v for k, v in colour_groups.group(int(G) - 1).items() if k != 'name'}; OUT = OUT + 'g' + G + '/'; SRC = OUT + 'src/'
def logo(kind, style): return f'<img src="logo-{kind}.png" style="object-fit:contain;{style}">'
# (template number in the 20-template set, spec)
POSTS = [
 (1, dict(img='w1', pos='50% 60%', t=[('⌂ Նոր սեզոն', 'Հարսանեկան դեկոր'), ('Քո ճանապարհը', 'Ձեր օրը՝'), ('սկսվում է այստեղ', 'մեր ձևավորմամբ')])),
 (17, dict(t=[('Մեր շաբաթը՝ երեք թվով', 'Երեք ծառայություն'), ('Նոր ապրանք', 'Դեկորներ'), ('24', '01'), ('Նոր գույն', 'Ֆուրշետներ'), ('+3', '02'), ('Առաքում', 'Հարսանեկան պարագաներ'), ('2 օր', '03'), ('Օրինակ թվեր', '&nbsp;')],
           add=logo('dark', 'left:390px;top:1178px;width:300px;height:144px'))),
 (7, dict(img='w2', pos='50% 60%', t=[('Օրինակ · աշուն', 'RS Wedding Design'), ('Նոր', 'Սեղանի'), ('հավաքածու', 'դեկոր'), ('Արդեն խանութում', 'Հարսանիք · Ծնունդ')])),
 (10, dict(t=[('Նվեր՝', 'Ամեն տոնի'), ('ամեն գնումից', 'ձևավորում'), ('Իմանալ ավելին →', 'Գրել մեզ →')])),
 (5, dict(img='w3', pos='50% 55%', raw=[('<br>կարևոր', ''), ('left:165px;top:220px;width:750px;height:820px', 'left:72px;top:210px;width:936px;height:570px'), ('top:640px;font-size:150px', 'top:840px;font-size:124px')], t=[('Մեր արժեքները', 'Ծառայություն'), ('Օրինակ', 'RS Wedding'), ('Ինչն է', 'Ֆուրշետ՝'), ('մեզ համար', 'ձեր հյուրերին'), ('Մեր արժեքներն ու տեսլականը։', 'Ցանկացած միջոցառման համար։')])),
 (16, dict(raw=[('color:#A9C7A0', 'color:#B8F070')], t=[('Մեր արժեքները', 'Մեր մասին'), ('Հավատում ենք լավ պատրաստված իրերին, որոնք երկար են ծառայում։', 'Հարսանիքից մինչև ծննդյան օր և այն ամենը, ինչ դրանց միջև է։'), ('Օրինակ բրենդ', '&nbsp;')],
           add=logo('dark', 'left:120px;top:1090px;width:300px;height:144px'))),
 (6, dict(img='w4', pos='50% 45%', t=[('Կարուսել · 1 / 5', 'Նոր ծառայություն'), ('3 իր, որ պետք', 'Թեյ և սուրճ՝'), ('են աշնանը', 'ձեր տոնին'), ('Թերթիր →', 'Սուրճ ավազի վրա')])),
 (8, dict(t=[('Նորություններ և առաջարկներ՝ ամեն շաբաթ։', 'Գաղափարներ և աշխատանքի ընթացքը՝ մեր էջում։'), ('Օրինակ բրենդ', '@rs_wedding_design')])),
 (2, dict(img='w5', pos='50% 50%', t=[('ՕՐԻՆԱԿ\\\\', 'RS WEDDING'), ('Ն &nbsp;', 'Դեկոր &nbsp;'), ('Մ', 'Ֆուրշետ'), ('&nbsp; Կ', '&nbsp; Պարագաներ'), ('Ժամանակակից և հանգիստ,', 'Ծաղիկներ և դեկոր՝'), ('ոճային ու պարզ', 'ձեր տոնի համար'), ('Մոդել / Ա-15417', 'Ֆոտոզոնա'), ('Աշուն · նոր հավաքածու', 'Հարսի սենյակ · Պրեզիդիում')])),
]
if 'export' in sys.argv:   # after rendering x/set/sheet/t_0.jpg: cut the nine posts and the overview
    os.makedirs(OUT + 'posts', exist_ok=True); s = Image.open(OUT + 'x/set/sheet/t_0.jpg'); names = ['photo-decor', 'simple-services', 'photo-table', 'illustration-celebration', 'photo-furshet', 'simple-about', 'photo-coffee', 'illustration-follow', 'photo-flowers']
    for i, n in enumerate(names): s.crop(((i % 3) * 1080, (i // 3) * 1350, (i % 3 + 1) * 1080, (i // 3 + 1) * 1350)).save(f'{OUT}posts/{i+1:02d}-{n}.jpg', quality=92)
    s.resize((1620, 2025), Image.LANCZOS).save(OUT + 'rs-wedding-9.jpg', quality=88); sys.exit()
d = SRC + PK + '/set'; shutil.rmtree(SRC, ignore_errors=True); os.makedirs(d)
# logo: black on white -> transparent, in the brand's dark and light
src = Image.open(LOGO).convert('L'); box = src.point(lambda v: 255 if v < 200 else 0).getbbox(); src = src.crop((box[0] - 6, box[1] - 6, box[2] + 6, box[3] + 6)); src = src.resize((src.width * 2, src.height * 2), Image.LANCZOS)
alpha = src.point(lambda v: 255 - v)
for kind, col in (('dark', R['dark']), ('light', R['light'])):
    im = Image.new('RGBA', src.size, tuple(int(col[i:i + 2], 16) for i in (1, 3, 5)) + (0,)); im.putalpha(alpha); im.save(f'{d}/logo-{kind}.png')
h = open(L + 'variants/' + PK + '/set/index.html').read(); a, b = h.index('<main>'), h.index('</main>'); head, *posts = re.split(r'(?=<div class="p v)', h[a:b]); out = []
for n, sp in POSTS:
    post = posts[n - 1]; svgs = []; post = re.sub(r'<svg class="il".*?</svg>', lambda m: (svgs.append(m.group(0)), f'§{len(svgs)-1}§')[1], post, flags=re.S)
    if 'img' in sp:
        im = Image.open(PH + sp['img'] + '.jpg').convert('RGB'); r = min(1, 1600 / max(im.size)); im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS).save(f"{d}/{sp['img']}.jpg", quality=90)
        post, k = re.subn(r'<img src="[^"]+"', f'<img src="{sp["img"]}.jpg"', post, count=1); assert k, n
        post = re.sub(r'object-position:[^";]*', 'object-position:' + sp['pos'], post, count=1)
    for old, new in sp.get('raw', []): assert old in post, (n, old); post = post.replace(old, new, 1)
    for old, new in sp['t']:
        post, k = re.subn(r'>(\s*)' + re.escape(old) + r'(\s*)<', lambda m: '>' + m.group(1) + new + m.group(2) + '<', post, count=1); assert k, (n, old)
    for k, s in enumerate(svgs): post = post.replace(f'§{k}§', s)
    if 'add' in sp: i = post.rindex('</div>'); post = post[:i] + sp['add'] + post[i:]
    out.append(post)
page = h[:a].replace('repeat(5,1080px)', 'repeat(3,1080px)') + head + ''.join(out) + h[b:]
open(d + '/index.html', 'w').write(page)
apply_brand.V = SRC; apply_brand.apply(PK, 'set', R, OUT + 'x/set', zoom=1)   # x/set so that contrast.mjs finds ../../group.json
import json; json.dump(R, open(OUT + 'group.json', 'w'))
print('ok', len(out))
