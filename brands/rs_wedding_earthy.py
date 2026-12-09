# RS Wedding Design: the nine-post example in the Earthy package (Armenian Olive + Train One), in shared colour groups (owner, 2026-11-29: groups 4 and 1).
# Fields of five posts are recoloured (recol) so that no two neighbours on the 3x3 grid share a field colour.
# Same facts and the same five Unsplash stock photos as brands/rs_wedding.py (Premium frames); see the notes there. GROUP=<1..7> picks the colour group.
import os, re, sys, shutil, json
from PIL import Image
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path.insert(0, L + 'guide')
import apply_brand, colour_groups
PK = 'pk-earthy'; PH = L + 'photos/rs-wedding/'; G = os.environ['GROUP']; OUT = L + 'brands/rs-wedding/earthy-' + ('photo-' if os.environ.get('LOOK') == 'photo' else '') + 'g' + G + '/'; SRC = OUT + 'src/'
R = colour_groups.group(int(G) - 1)
NAMES = ['photo-decor', 'illustration-flowers', 'photo-table', 'simple-services', 'photo-furshet', 'illustration-celebration', 'photo-coffee', 'simple-about', 'photo-flowers']
if 'export' in sys.argv:
    os.makedirs(OUT + 'posts', exist_ok=True); s = Image.open(OUT + 'x/set/sheet/t_0.jpg')
    for i, n in enumerate(NAMES): s.crop(((i % 3) * 1080, (i // 3) * 1350, (i % 3 + 1) * 1080, (i // 3 + 1) * 1350)).save(f'{OUT}posts/{i+1:02d}-{n}.jpg', quality=92)
    s.resize((1620, 2025), Image.LANCZOS).save(OUT + 'rs-wedding-9.jpg', quality=88); sys.exit()
def logo(kind, style): return f'<img src="logo-{kind}.png" style="object-fit:contain;{style}">'
POSTS = [
 (4, dict(img='w1', pos='50% 70%', t=[('Մազեր Դեմք Ձեռքեր', 'Դեկոր Ֆուրշետ Պարագաներ'), ('Հարմար', 'Ձեր տոնի'), ('անկյուն', 'ձևավորում'), ('Օրինակ սրահ · Երևան', 'RS Wedding Design')])),
 (8, dict(pic='florist', recol=[('background:#F6E9D8;color:#6B4423', 'background:#9CAA80;color:#FFFDF8')], t=[('ՆՈՐ ՍԵԶՈՆ', 'ԴԵԿՈՐՆԵՐ'), ('Նոր սեզոն,', 'Ծաղիկներ'), ('նոր կերպար', 'ձեր տոնին'), ('Գրանցումը բաց է', 'Հարսանիք · Ծնունդ · Մկրտություն')])),
 (7, dict(img='w2', pos='50% 45%', recol=[('#C54F3C', '#6B4423')], t=[('Մեր ձեռքերը', 'Սեղանի դեկոր'), ('Ամեն մանրուք արվում է ուշադիր։', 'Հարսանիքից մինչև ծննդյան օր։'), ('Օրինակ սրահ · Երևան', 'RS Wedding Design')])),
 (18, dict(t=[('ԻՆՉՊԵՍ ԳՐԱՆՑՎԵԼ', 'ՄԵՐ ԾԱՌԱՅՈՒԹՅՈՒՆՆԵՐԸ'), ('Գրիր մեզ', 'Դեկորներ'), ('Instagram-ով կամ Telegram-ով', 'Ֆոտոզոնա, պրեզիդիում, հարսի սենյակ'), ('Ընտրիր ժամը', 'Ֆուրշետներ'), ('Կառաջարկենք ազատ ժամերը', 'Նաև թեյ և սուրճ միջոցառմանը'), ('Արի', 'Պարագաներ'), ('Սպասում ենք քեզ', 'Հարսանեկան պարագաներ')],
           add=logo('dark', 'left:72px;top:1176px;width:270px;height:130px'))),
 (5, dict(img='w3', pos='50% 55%', t=[('ՕՐԱԳԻՐ &nbsp;│&nbsp;', 'RS WEDDING &nbsp;│&nbsp;'), ('11.2026', 'ՖՈՒՐՇԵՏ'), ('&nbsp;│&nbsp; ԹՈՂԱՐԿՈՒՄ 1', '&nbsp;│&nbsp; ԾԱՌԱՅՈՒԹՅՈՒՆ'), ('Նոր սեզոն', 'Ֆուրշետ'), ('Աշնանը մազը և մաշկը ուրիշ խնամք են ուզում։ Պատմում ենք՝ ինչից սկսել։', 'Ֆուրշետ՝ ձեր հյուրերի համար։ Ցանկացած միջոցառման։'), ('ԿԱՐԴԱ', 'ԳՐԵԼ ՄԵԶ')])),
 (10, dict(pic='gift', t=[('ՆՎԵՐ', 'ՏՈՆ'), ('Նվեր քարտ', 'Ամեն տոն'), ('Նվեր, որ միշտ սազում է', 'Հարսանիք, ծնունդ, մկրտություն'), ('Պատվիրել', 'Գրել մեզ')])),
 (3, dict(img='w4', pos='50% 40%', recol=[('#F6E9D8', '#FFFDF8')], t=[('Քո ժամանակը', 'Թեյ և սուրճ'), ('Մեկ ժամ միայն քեզ համար։', 'Նոր ծառայություն՝ ձեր միջոցառմանը։'), ('Գրիր մեզ՝ կպահենք ժամը։', 'Սուրճ ավազի վրա։')])),
 (20, dict(recol=[('background:#FFFDF8;color:#6B4423', 'background:#9CAA80;color:#FFFDF8'), ('inset:48px', 'inset:48px;border-color:#FFFDF8'), ('color:#9CAA80', 'color:#FFFDF8')], t=[('ԿԱՐԾԻՔ', 'ՄԵՐ ՄԱՍԻՆ'), ('Դուրս եկա', 'Հարսանիքից'), ('ուրիշ մարդ,', 'մինչև'), ('շնորհակալ եմ', 'ծննդյան օր'), ('Օրինակ կարծիք', '&nbsp;')],
           add=logo('light', 'left:110px;top:1080px;width:270px;height:130px'))),
 (1, dict(img='w5', pos='50% 50%', recol=[('#C54F3C', '#F8897A'), ('#FFFDF8', '#6B4423')], t=[('ՆՈՐ ՍԵԶՈՆ', 'RS WEDDING'), ('Խնամքի', 'Ծաղիկներ'), ('ժամանակ', 'և դեկոր'), ('Գրանցումը բաց է', 'Հարսի սենյակ · Ֆոտոզոնա')])),
]
# LOOK=photo (owner, 2026-11-29): template 2 (full photo with the headline on it) takes three places, each with a different photo, so the page is not only colour fields.
# The sample "20% discount" badge is cut out: RS Wedding announced no discount.
if os.environ.get('LOOK') == 'photo':
    BADGE = r'<div class="a" style="left:800px;top:250px.*?զեղչ</div></div>'
    def full(img, pos, a, b, line): return (2, dict(img=img, pos=pos, cut=[BADGE], t=[('Օրինակ սրահ', 'RS Wedding Design'), ('Բնական', a), ('գեղեցկություն', b), ('Առաջին այցի համար՝ ամբողջ ամիս', line), ('Գրանցվել', 'Գրել մեզ')]))
    POSTS[0] = full('w1', '50% 70%', 'Ձեր տոնի', 'ձևավորում', 'Դեկոր · Ֆուրշետ · Պարագաներ')
    POSTS[4] = full('w3', '50% 55%', 'Ֆուրշետ', 'հյուրերին', 'Ցանկացած միջոցառման համար')
    POSTS[8] = full('w5', '50% 50%', 'Ծաղիկներ', 'և դեկոր', 'Հարսի սենյակ · Ֆոտոզոնա · Պրեզիդիում')
def new_svg(old_block, name):
    s = open(f'{L}illustrations/hf-c/svg/{name}.svg').read(); old_tag = re.match(r'<svg[^>]*>', old_block).group(0); new_tag = re.match(r'<svg[^>]*>', s).group(0)
    ost = re.search(r'style="([^"]*)"', old_tag).group(1); nst = re.search(r'style="([^"]*)"', new_tag).group(1)
    pos = ';'.join(x for x in ost.split(';') if x and not x.startswith('--')); var = ';'.join(x for x in nst.split(';') if x.startswith('--'))
    tag = re.sub(r'viewBox="[^"]*"', re.search(r'viewBox="[^"]*"', new_tag).group(0), old_tag); tag = re.sub(r'style="[^"]*"', f'style="{pos};{var}"', tag)
    return tag + s[len(new_tag):].strip()
d = SRC + PK + '/set'; shutil.rmtree(SRC, ignore_errors=True); os.makedirs(d); shutil.copy(L + 'variants/' + PK + '/set/olive.ttf', d)
src = Image.open(PH + 'logo-source.png').convert('L'); box = src.point(lambda v: 255 if v < 200 else 0).getbbox(); src = src.crop((box[0] - 6, box[1] - 6, box[2] + 6, box[3] + 6)); src = src.resize((src.width * 2, src.height * 2), Image.LANCZOS)
alpha = src.point(lambda v: 255 - v)
for kind, col in (('dark', R['dark']), ('light', R['light'])):
    im = Image.new('RGBA', src.size, tuple(int(col[i:i + 2], 16) for i in (1, 3, 5)) + (0,)); im.putalpha(alpha); im.save(f'{d}/logo-{kind}.png')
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
