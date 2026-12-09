# Kwisty Fashion School in Clean line (Bebas Neue), in the brand's own colours: the second style, chosen as the closest of the five bold packages
# to a fashion school (tall condensed poster capitals, big photos) (owner, 2026-11-29: "մի հատ էլ ուրիշ style-ով արա, որը ամենահամապատասխանն ա").
# Facts only from the public profile and site: Kwisty Fashion School, since 2012; modeling, photomodeling, design, stylistics; ages 3-26;
# "Be iconic"; "Where Style Meets Excellence"; M. Heratsi 16, Yerevan. No prices, dates, phone numbers.
# Photos are from the brand's own site kwisty.am (photos/kwisty), enlarged where small. Font stays the package's; only colours come from the brand:
# dark, cream and burgundy are read from kwisty.am; soft, bright and pop are tints of the burgundy made here.
import os, re, sys, shutil, json
from PIL import Image
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path.insert(0, L + 'guide')
import apply_brand
PK = 'pk-clean-line'; PH = L + 'photos/kwisty/'; OUT = L + 'brands/kwisty/clean/'; SRC = OUT + 'src/'
R = dict(dark='#1C1916', light='#FAF8F6', soft='#EBD9D2', strong='#771021', bright='#E2B5AC', pop='#A8323F')
NAMES = ['photo-fashion-school', 'simple-what-we-teach', 'photo-stylistics', 'illustration-photomodeling', 'photo-be-iconic', 'simple-since-2012', 'photo-modeling', 'illustration-design', 'photo-your-style']
if 'export' in sys.argv:
    shutil.rmtree(OUT + 'posts', ignore_errors=True); os.makedirs(OUT + 'posts'); s = Image.open(OUT + 'x/set/sheet/t_0.jpg')
    for i, n in enumerate(NAMES): s.crop(((i % 3) * 1080, (i // 3) * 1350, (i % 3 + 1) * 1080, (i // 3 + 1) * 1350)).save(f'{OUT}posts/{i+1:02d}-{n}.jpg', quality=92)
    s.resize((1620, 2025), Image.LANCZOS).save(OUT + 'kwisty-9.jpg', quality=88); sys.exit()
BADGE = r'<div class="a" style="left:800px;top:400px.*?−20%</h1>'   # the sample discount badge: the studio announced no discount
def full(img, pos, a, b, line): return (2, dict(img=img, pos=pos, cut=[BADGE], recol=[('rgba(51,35,92,.42)', 'rgba(28,25,22,.46)')], t=[('Օրինակ խանութ', 'Kwisty Fashion School'), ('Աշնան', a), ('հավաքածու', b), ('Տարվա ամենամեծ զեղչը՝ այս շաբաթ', line), ('Գնել հիմա', 'Գրել մեզ')]))
POSTS = [
 full('image1', '50% 20%', 'Ոճի', 'դպրոց', '2012 թվականից'),
 (17, dict(t=[('ԻՆՉՊԵՍ ՊԱՏՎԻՐԵԼ', 'ԻՆՉ ԵՆՔ ՍՈՎՈՐԵՑՆՈՒՄ'), ('Գրիր մեզ', 'Մոդելինգ'), ('Instagram-ով կամ Telegram-ով', '3–26 տարեկանների համար'), ('Ընտրիր օրը', 'Ֆոտոմոդելինգ'), ('Կհարմարվենք քեզ', 'Վստահ՝ տեսախցիկի առաջ'), ('Ստացիր', 'Դիզայն'), ('Վճարիր տեղում', 'Ոճաբանություն և պատրաստի կերպար')])),
 (7, dict(img='image4_1', pos='50% 25%', ext=1, t=[('Քաղաքի ռիթմով', 'Ոճաբանություն'), ('Օրինակ խանութ · առցանց', 'Kwisty Fashion School'), ('Առաքում ամբողջ Հայաստանում', 'Where Style Meets Excellence')])),
 (8, dict(pic='camera', t=[('ԱՌԱՔՈՒՄ', 'ԴԱՍԸՆԹԱՑ'), ('Առաքում', 'Ֆոտո-'), ('նույն օրը', 'մոդելինգ'), ('Երևանում՝ ամեն օր', 'Վստահ՝ տեսախցիկի առաջ')])),
 full('image2_1', '50% 25%', 'Be', 'iconic', '3–26 տարեկանների համար'),
 (20, dict(recol=[('background:#A9DCD9;color:#33235C', 'background:#33235C;color:#33235C'), ('top:0;width:1080px;height:640px;background:#33235C', 'top:640px;width:1080px;height:710px;background:#A9DCD9')], t=[('ԵԹԵ', 'ՆՈՐԱՁԵՎՈՒԹՅԱՆ ԴՊՐՈՑ'), ('Չսազեց', '2012-ից'), ('ԱՊԱ', 'ՀԱՍՑԵ'), ('Կփոխենք', 'Մ. Հերացի 16'), ('անվճար', 'Երևան'), ('14 օրվա ընթացքում', 'Where Style Meets Excellence')])),
 (3, dict(img='about1', pos='50% 20%', ext=1, t=[('Շարժվիր', 'Մոդելինգ'), ('Հարմար հագուստ ամեն օրվա համար', 'Դասեր 3–26 տարեկանների համար'), ('Նոր հավաքածուն արդեն կայքում է', 'Kwisty Fashion School · Երևան')])),
 (14, dict(pic='scissors', t=[('ԱՌԱՔՈՒՄ', 'ԴԱՍԸՆԹԱՑ'), ('Ամբողջ', 'Հագուստի'), ('Հայաստանում', 'դիզայն'), ('Մարզեր՝ 2–3 օրում', 'Գաղափարից մինչև պատրաստի կերպար')])),
 full('image3', '50% 10%', 'Քո ոճը', 'քո կերպարը', 'Where Style Meets Excellence'),
]
def new_svg(old_block, name):   # clean line (pack A) keeps the old tag's colour variables
    s = open(f'{L}illustrations/hf-a/svg/{name}.svg').read(); old_tag = re.match(r'<svg[^>]*>', old_block).group(0); new_tag = re.match(r'<svg[^>]*>', s).group(0)
    tag = re.sub(r'viewBox="[^"]*"', re.search(r'viewBox="[^"]*"', new_tag).group(0), old_tag); return tag + s[len(new_tag):].strip()
d = SRC + PK + '/set'; shutil.rmtree(SRC, ignore_errors=True); os.makedirs(d); shutil.copy(L + 'variants/' + PK + '/set/bebas.ttf', d)
h = open(L + 'variants/' + PK + '/set/index.html').read(); a, b = h.index('<main>'), h.index('</main>'); head, *posts = re.split(r'(?=<div class="p v)', h[a:b]); out = []
for n, sp in POSTS:
    post = posts[n - 1]; svgs = []; post = re.sub(r'<svg class="il".*?</svg>', lambda m: (svgs.append(m.group(0)), f'§{len(svgs)-1}§')[1], post, flags=re.S)
    if 'pic' in sp: assert len(svgs) == 1, n; svgs[0] = new_svg(svgs[0], sp['pic'])
    if 'img' in sp:
        im = Image.open(PH + sp['img'] + '.jpg').convert('RGB'); r = min(1, 1600 / max(im.size)); im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
        if sp.get('ext'):   # framed templates hide the lower third behind the band: extend the photo downwards (mirrored) so its lower part can sit in the window
            big = Image.new('RGB', (im.width, int(im.height * 1.5))); big.paste(im, (0, 0)); big.paste(im.transpose(Image.FLIP_TOP_BOTTOM), (0, im.height)); im = big
        im.save(f"{d}/{sp['img']}.jpg", quality=90)
        post, k = re.subn(r'<img src="[^"]+"', f'<img src="{sp["img"]}.jpg"', post, count=1); assert k, n
        post = re.sub(r'object-position:[^";]*', 'object-position:' + sp['pos'], post, count=1)
    for pat in sp.get('cut', []): post, k = re.subn(pat, '', post, count=1, flags=re.S); assert k, (n, pat)
    for old, new in sp.get('recol', []): assert old in post, (n, old); post = post.replace(old, new)
    for old, new in sp['t']:
        post, k = re.subn(r'>(\s*)' + re.escape(old) + r'(\s*)<', lambda m: '>' + m.group(1) + new + m.group(2) + '<', post, count=1); assert k, (n, old)
    for k, s in enumerate(svgs): post = post.replace(f'§{k}§', s)
    out.append(post)
open(d + '/index.html', 'w').write(h[:a].replace('repeat(5,1080px)', 'repeat(3,1080px)') + head + ''.join(out) + h[b:])
apply_brand.V = SRC; apply_brand.apply(PK, 'set', R, OUT + 'x/set', zoom=1); json.dump(R, open(OUT + 'group.json', 'w')); print('ok', len(out))
