# Чайный Домик / Tea Lodge / Թեյի Տնակ (instagram.com/chayniydomik) in the Earthy package, in the brand's colours, with the cafe's OWN photos
# (owner, 2026-11-29: "հիմա իրանցը սարքի իրանց նկարներով"). Earthy was chosen: a warm wooden tea house in a park, arched windows like the package's arches.
# Facts only from the public profile and captions: cafe; "Continuing traditions..."; open 9:30-00:00, weekend 10:00-00:00; Beyrut street, Yerevan;
# highlights: breakfast, desserts, cocktails, menu; captions: a sugar-free and flourless cake; "many dishes for any taste". No prices; the phone number is left out.
# Photos: the cafe's public Instagram posts, saved in photos/chayniydomik/src (file name = post code). No photo with recognisable guests is used.
# Colours: the blue #005B8F is MEASURED on a screen capture of the profile picture; navy, cream and the wood tone are added here.
# Logo (owner: "իրանց լոգոն էլի դիր"): there is no logo file, so the round badge is cut from a 344 px screen capture of the profile picture
# (photos/chayniydomik/logo) and placed small (116 px) in the top right corner of six posts; a real logo file must replace it for print or large sizes. Font stays the package's.
import os, re, sys, shutil, json
from PIL import Image
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path.insert(0, L + 'guide')
import apply_brand
PK = 'pk-earthy'; PH = L + 'photos/chayniydomik/src/'; OUT = L + 'brands/chayniydomik/earthy/'; SRC = OUT + 'src/'
R = dict(dark='#17324D', light='#FFFDF8', soft='#F3EADB', strong='#005B8F', bright='#B98A52', pop='#E9B872')
NAMES = ['photo-welcome', 'illustration-tea-coffee', 'photo-cosy-corner', 'simple-hours', 'photo-breakfast', 'illustration-dessert', 'photo-kitchen', 'simple-menu', 'photo-evening']
if 'export' in sys.argv:
    shutil.rmtree(OUT + 'posts', ignore_errors=True); os.makedirs(OUT + 'posts'); s = Image.open(OUT + 'x/set/sheet/t_0.jpg')
    for i, n in enumerate(NAMES): s.crop(((i % 3) * 1080, (i // 3) * 1350, (i % 3 + 1) * 1080, (i // 3 + 1) * 1350)).save(f'{OUT}posts/{i+1:02d}-{n}.jpg', quality=92)
    s.resize((1620, 2025), Image.LANCZOS).save(OUT + 'chayniydomik-9.jpg', quality=88); sys.exit()
BADGE = r'<div class="a" style="left:800px;top:250px.*?զեղչ</div></div>'   # the sample discount badge: the cafe announced no discount
def full(img, pos, a, b, line, dim=.6): return (2, dict(img=img, pos=pos, cut=[BADGE], raw=[('object-position:' + pos, 'object-position:' + pos + f';filter:brightness({dim}) saturate(.9)')], t=[('Օրինակ սրահ', 'Tea Lodge'), ('Բնական', a), ('գեղեցկություն', b), ('Առաջին այցի համար՝ ամբողջ ամիս', line), ('Գրանցվել', 'Ամրագրել')]))
POSTS = [
 full('DJbNdgvIATg', '50% 40%', 'Թեյի', 'Տնակ', 'Շարունակում ենք ավանդույթները'),
 (13, dict(pic='barista', t=[('ԲԱՐԻ ԳԱԼՈՒՍՏ', 'ԹԵՅ ԵՎ ՍՈՒՐՃ'), ('Սպասում ենք', 'Սպասում ենք'), ('ձեզ', 'ձեզ'), ('Երկուշաբթիից շաբաթ', 'Ամեն օր՝ մինչև կեսգիշեր')])),
 (4, dict(img='DIJCJkWIuHy', pos='50% 60%', t=[('Մազեր Դեմք Ձեռքեր', 'Նախաճաշ Աղանդեր Կոկտեյլ'), ('Հարմար', 'Հարմար'), ('անկյուն', 'անկյուն'), ('Օրինակ սրահ · Երևան', 'Թեյի Տնակ · Երևան')])),
 (17, dict(t=[('ԱՇԽԱՏԱՆՔԱՅԻՆ ԺԱՄԵՐ', 'ԱՇԽԱՏԱՆՔԱՅԻՆ ԺԱՄԵՐ'), ('Սպասում', 'Սպասում'), ('ենք ձեզ', 'ենք ձեզ'), ('10:00–20:00', '9:30–00:00'), ('Երկուշաբթիից շաբաթ', 'Շաբաթ և կիրակի՝ 10:00–00:00'), ('Գրանցվել', 'Ամրագրել')])),
 (7, dict(img='DcDfNy8CPdA', pos='50% 70%', t=[('Մեր ձեռքերը', 'Նախաճաշ'), ('Ամեն մանրուք արվում է ուշադիր։', 'Այգում՝ բաց երկնքի տակ։'), ('Օրինակ սրահ · Երևան', 'Թեյի Տնակ · Երևան')])),
 (8, dict(pic='baker', t=[('ՆՈՐ ՍԵԶՈՆ', 'ԱՂԱՆԴԵՐ'), ('Նոր սեզոն,', 'Առանց շաքարի,'), ('նոր կերպար', 'առանց ալյուրի'), ('Գրանցումը բաց է', 'Մեր տորթը')])),
 (3, dict(img='DLu2w0zor0C', pos='50% 50%', t=[('Քո ժամանակը', 'Խոհանոց'), ('Մեկ ժամ միայն քեզ համար։', 'Ուտեստներ՝ ցանկացած ճաշակի։'), ('Գրիր մեզ՝ կպահենք ժամը։', 'Առավոտից մինչև կեսգիշեր։')])),
 (18, dict(t=[('ԻՆՉՊԵՍ ԳՐԱՆՑՎԵԼ', 'ՄԵՐ ՄԵՆՅՈՒՆ'), ('Գրիր մեզ', 'Նախաճաշ'), ('Instagram-ով կամ Telegram-ով', 'Այգում կամ ներսում'), ('Ընտրիր ժամը', 'Աղանդեր'), ('Կառաջարկենք ազատ ժամերը', 'Նաև առանց շաքարի և ալյուրի'), ('Արի', 'Կոկտեյլներ'), ('Սպասում ենք քեզ', 'Երեկոյան՝ մինչև կեսգիշեր')])),
 full('DN3fuLKUDWF', '50% 45%', 'Երեկոն', 'այգում', 'Բաց ենք մինչև 00:00', .8),
]
def new_svg(old_block, name):
    s = open(f'{L}illustrations/hf-c/svg/{name}.svg').read(); old_tag = re.match(r'<svg[^>]*>', old_block).group(0); new_tag = re.match(r'<svg[^>]*>', s).group(0)
    ost = re.search(r'style="([^"]*)"', old_tag).group(1); nst = re.search(r'style="([^"]*)"', new_tag).group(1)
    pos = ';'.join(x for x in ost.split(';') if x and not x.startswith('--')); var = ';'.join(x for x in nst.split(';') if x.startswith('--'))
    tag = re.sub(r'viewBox="[^"]*"', re.search(r'viewBox="[^"]*"', new_tag).group(0), old_tag); tag = re.sub(r'style="[^"]*"', f'style="{pos};{var}"', tag)
    return tag + s[len(new_tag):].strip()
d = SRC + PK + '/set'; shutil.rmtree(SRC, ignore_errors=True); os.makedirs(d); shutil.copy(L + 'variants/' + PK + '/set/olive.ttf', d)
shutil.copy(L + 'photos/chayniydomik/logo/logo-badge.png', d + '/logo.png')
LOGO = '<img src="logo.png" style="position:absolute;right:56px;top:46px;width:116px;height:116px">'
for _n in (0, 1, 3, 5, 7, 8): POSTS[_n][1]['add'] = LOGO
h = open(L + 'variants/' + PK + '/set/index.html').read(); a, b = h.index('<main>'), h.index('</main>'); head, *posts = re.split(r'(?=<div class="p v)', h[a:b]); out = []
for n, sp in POSTS:
    post = posts[n - 1]; svgs = []; post = re.sub(r'<svg class="il".*?</svg>', lambda m: (svgs.append(m.group(0)), f'§{len(svgs)-1}§')[1], post, flags=re.S)
    if 'pic' in sp: assert len(svgs) == 1, n; svgs[0] = new_svg(svgs[0], sp['pic'])
    if 'img' in sp:
        im = Image.open(PH + sp['img'] + '.jpg').convert('RGB'); r = min(1, 1600 / max(im.size)); im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS).save(f"{d}/{sp['img']}.jpg", quality=90)
        post, k = re.subn(r'<img src="[^"]+"', f'<img src="{sp["img"]}.jpg"', post, count=1); assert k, n
        post = re.sub(r'object-position:[^";]*', 'object-position:' + sp['pos'], post, count=1)
    for pat in sp.get('cut', []): post, k = re.subn(pat, '', post, count=1, flags=re.S); assert k, (n, pat)
    for old, new in sp.get('recol', []): assert old in post, (n, old); post = post.replace(old, new)   # field colours changed so that neighbours on the grid differ
    for old, new in sp.get('raw', []): assert old in post, (n, old); post = post.replace(old, new, 1)
    for old, new in sp['t']:
        post, k = re.subn(r'>(\s*)' + re.escape(old) + r'(\s*)<', lambda m: '>' + m.group(1) + new + m.group(2) + '<', post, count=1); assert k, (n, old)
    for k, s in enumerate(svgs): post = post.replace(f'§{k}§', s)
    if 'add' in sp: i = post.rindex('</div>'); post = post[:i] + sp['add'] + post[i:]
    out.append(post)
open(d + '/index.html', 'w').write(h[:a].replace('repeat(5,1080px)', 'repeat(3,1080px)') + head + ''.join(out) + h[b:])
apply_brand.V = SRC; apply_brand.apply(PK, 'set', R, OUT + 'x/set', zoom=1); json.dump(R, open(OUT + 'group.json', 'w')); print('ok', len(out))
