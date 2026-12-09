# Nish Design Studio (instagram.com/nish.design.studio): a 9-post example in Clean line (Bebas Neue), 5 photo posts, the full-photo template in three places (owner, 2026-11-29).
# Facts only from the public profile and captions: architecture and interior design; "from concept to completion", designs tailored to your vision; free quote by message or call;
# a design project with full drawings saves from surprise costs; every interior starts with style, mood, materials; styles shown: Scandinavian, modern, minimalism;
# highlights: living room, bedroom, kitchen, bathroom, work process, before/after. No prices, dates, phone number or address.
# Photos are free Unsplash stock, NOT the studio's own projects: real posts must use the studio's renders and photos. The logo was not provided: the name is set as text.
import os, re, sys, shutil, json
from PIL import Image
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path.insert(0, L + 'guide')
import apply_brand
PK = 'pk-clean-line'; PH = L + 'photos/nish/'; OUT = L + 'brands/nish/'; SRC = OUT + 'src/'
R = dict(dark='#141414', light='#F5F1EA', soft='#DAD2C6', strong='#8A6F58', bright='#C8B69B', pop='#5C5C5C')
NAMES = ['photo-living', 'simple-vision', 'photo-bedroom', 'illustration-project', 'photo-kitchen', 'simple-before-after', 'photo-bathroom', 'illustration-quote', 'photo-style']
if 'export' in sys.argv:
    os.makedirs(OUT + 'posts', exist_ok=True); s = Image.open(OUT + 'x/set/sheet/t_0.jpg')
    for i, n in enumerate(NAMES): s.crop(((i % 3) * 1080, (i // 3) * 1350, (i % 3 + 1) * 1080, (i // 3 + 1) * 1350)).save(f'{OUT}posts/{i+1:02d}-{n}.jpg', quality=92)
    s.resize((1620, 2025), Image.LANCZOS).save(OUT + 'nish-9.jpg', quality=88); sys.exit()
BADGE = r'<div class="a" style="left:800px;top:400px.*?−20%</h1>'   # the sample discount badge: the studio announced no discount
def full(img, pos, a, b, line): return (2, dict(img=img, pos=pos, cut=[BADGE], recol=[('rgba(51,35,92,.42)', 'rgba(20,20,20,.46)')], t=[('Օրինակ խանութ', 'Nish Design Studio'), ('Աշնան', a), ('հավաքածու', b), ('Տարվա ամենամեծ զեղչը՝ այս շաբաթ', line), ('Գնել հիմա', 'Գրել մեզ')]))
POSTS = [
 full('n1', '50% 60%', 'Ինտերիերի', 'դիզայն', 'Գաղափարից մինչև ավարտ'),
 (17, dict(t=[('ԻՆՉՊԵՍ ՊԱՏՎԻՐԵԼ', 'ԱՄԵՆ ԻՆՏԵՐԻԵՐ ՍԿՍՎՈՒՄ Է ՏԵՍԼԱԿԱՆԻՑ'), ('Գրիր մեզ', 'Ոճ'), ('Instagram-ով կամ Telegram-ով', 'Սկանդինավյան, ժամանակակից, մինիմալիզմ'), ('Ընտրիր օրը', 'Տրամադրություն'), ('Կհարմարվենք քեզ', 'Տարածք, որը եզակի է ձեզ համար'), ('Ստացիր', 'Նյութեր'), ('Վճարիր տեղում', 'Լավ մտածված համադրություն')])),
 (7, dict(img='n2', pos='50% 62%', ext=1, t=[('Քաղաքի ռիթմով', 'Ննջասենյակ'), ('Օրինակ խանութ · առցանց', 'Nish Design Studio'), ('Առաքում ամբողջ Հայաստանում', 'Ճարտարապետություն և ինտերիերի դիզայն')])),
 (8, dict(pic='write', t=[('ԱՌԱՔՈՒՄ', 'ՆԱԽԱԳԻԾ'), ('Առաքում', 'Դիզայն'), ('նույն օրը', 'նախագիծ'), ('Երևանում՝ ամեն օր', 'Լրիվ գծագրերով, առանց անակնկալ ծախսերի')])),
 full('n3', '50% 50%', 'Խոհանոցի', 'դիզայն', 'Մտածված և գեղեցիկ ինտերիեր'),
 (20, dict(recol=[('background:#A9DCD9;color:#33235C', 'background:#33235C;color:#33235C'), ('top:0;width:1080px;height:640px;background:#33235C', 'top:640px;width:1080px;height:710px;background:#A9DCD9')], t=[('ԵԹԵ', 'ՎԵՐԱՆՈՐՈԳՈՒՄԻՑ'), ('Չսազեց', 'Առաջ'), ('ԱՊԱ', 'ԵՎ'), ('Կփոխենք', 'Հետո՝'), ('անվճար', 'մեր էջում'), ('14 օրվա ընթացքում', 'Աշխատանքի ընթացքը և արդյունքը')])),
 (3, dict(img='n4', pos='50% 72%', ext=1, t=[('Շարժվիր', 'Լոգարան'), ('Հարմար հագուստ ամեն օրվա համար', 'Ինտերիեր ամբողջ տան համար'), ('Նոր հավաքածուն արդեն կայքում է', 'Հյուրասենյակ · Ննջասենյակ · Խոհանոց')])),
 (12, dict(pic='phone-chat', t=[('ՆՎԵՐ', 'ԱՆՎՃԱՐ'), ('Փաթեթավորում', 'Գնի հաշվարկ՝'), ('անվճար', 'անվճար'), ('Ասա՝ ում համար է, մնացածը մենք', 'Գրիր կամ զանգիր մեզ')])),
 full('n5', '50% 55%', 'Քո տունը', 'քո ոճով', 'Ձեր տեսլականին համապատասխան'),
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
