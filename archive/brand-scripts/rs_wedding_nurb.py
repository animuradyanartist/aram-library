# RS Wedding Design in package 6 "Editorial" (Նուրբ) as it was finished on 2026-11-29 (owner: "սարքի իրանցը, նուրբի style-ով մեր նոր").
# Nine posts = nine of the package's 20 templates (numbers in TPL), texts changed, nothing else: same type, sizes, photo grade v2 and fields.
# Grid rule kept: 3 photo + 3 inset + 3 simple, the same form never side by side or one under another, neighbouring fields differ.
# Facts only from the public profile (see brands/rs_wedding.py): decor, furshet, wedding accessories; photo zone, bride's room, presidium, baptism;
# new service tea and coffee (coffee on sand); "From weddings to birthdays and everything in between". No prices, dates, phones, city.
# Photos are free Unsplash stock (owner allowed it for this brand), NOT the brand's own work. ArmCoronet licence is still unknown.
# GROUP=1..7 builds the same nine posts in one of the shared colour groups, into brands/rs-wedding/nurb-g<N>/.
import os, sys, shutil, math, colorsys
from PIL import Image, ImageOps, ImageEnhance, ImageStat
import numpy as np
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; PH = L + 'photos/rs-wedding/'
DEEP, GREEN, IVORY, PALE, INK, CAST, DEEP2, BLACK = '#131C15', '#6C8C6C', '#F6F3EC', '#E9E4C6', '#23372B', '#1F3A28', '#1C2A20', '#07100a'
G = os.environ.get('GROUP'); OUT = L + 'brands/rs-wedding/nurb' + ('-g' + G if G else '') + '/'; D = OUT + 'x/set/'
if G:
    sys.path.insert(0, L + 'guide'); import colour_groups; from brand_colours import contrast
    R = colour_groups.group(int(G) - 1); DEEP = DEEP2 = INK = CAST = R['dark']; IVORY = R['light']; GREEN = R['strong']
    PALE = next((c for c in (R['bright'], R['soft']) if contrast(c, R['dark']) >= 4.5), R['light'])
    BLACK = '#%02x%02x%02x' % tuple(int(int(R['dark'][i:i + 2], 16) * .35) for i in (1, 3, 5))
    import json; json.dump({k: v for k, v in R.items() if k != 'name'}, open(OUT.rstrip('/') + '-group.json', 'w'))
TPL = [1, 16, 13, 8, 2, 15, 14, 10, 3]
NAMES = ['photo-wedding-decor', 'simple-your-day', 'inset-photo-zone', 'inset-tea-coffee', 'photo-every-detail', 'simple-services', 'simple-every-celebration', 'inset-furshet', 'photo-flowers']
if 'export' in sys.argv:
    shutil.rmtree(OUT + 'posts', ignore_errors=True); os.makedirs(OUT + 'posts'); s = Image.open(D + 'sheet/t_0.jpg')
    for i, n in enumerate(NAMES): s.crop(((i % 3) * 1080, (i // 3) * 1350, (i % 3 + 1) * 1080, (i // 3 + 1) * 1350)).save(f'{OUT}posts/{i+1:02d}-{n}.jpg', quality=93)
    s.resize((1620, 2025), Image.LANCZOS).save(OUT + 'rs-wedding-9.jpg', quality=90); sys.exit()
os.makedirs(D + 'sheet', exist_ok=True); shutil.copy(L + 'fonts/coronet.ttf', D)
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def grade(src, dst, target):   # the package's grade v2, unchanged (variants/build_editorial.py)
    im = Image.open(src).convert('RGB'); r = min(1, 1600 / max(im.size)); im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
    mean = ImageStat.Stat(im.convert('L')).mean[0] / 255; g = max(.75, min(2.4, math.log(target) / math.log(max(.02, min(.98, mean)))))
    im = im.point(lambda v: int(255 * (v / 255) ** g + .5))
    im = im.point(lambda v: int(255 * (.5 - .5 * math.cos(math.pi * (v / 255))) * .55 + v * .45 + .5))
    hsv = np.asarray(im.convert('HSV')).astype(float); h = hsv[..., 0]; ch = colorsys.rgb_to_hsv(*[v / 255 for v in rgb(CAST)])[0] * 255
    cold = np.clip(np.minimum(h - 120, 230 - h) / 18, 0, 1) * (0 if 120 < ch < 230 else 1); hsv[..., 1] *= 1 - .62 * cold
    im = Image.fromarray(hsv.astype('uint8'), mode='HSV').convert('RGB')
    im = ImageEnhance.Color(im).enhance(.86); Lm = im.convert('L'); mid = '#%02x%02x%02x' % tuple(min(255, int(v * 2.0)) for v in rgb(CAST))
    toned = ImageOps.colorize(Lm, BLACK, '#f1f0e4', mid=mid); mask = Lm.point(lambda v: int(255 * min(1, .30 + (1 - v / 255) ** 1.1 * .50)))
    Image.composite(toned, im, mask).save(dst, quality=92)
FULL = ['m5', 'm4', 'm2']; INS = ['w1', 'w4', 'w3']
for n in FULL: grade(PH + n + '.jpg', D + n + '.jpg', .27)
for n in INS: grade(PH + n + '.jpg', D + n + '-i.jpg', .31)
src = Image.open(PH + 'logo-source.png').convert('L'); box = src.point(lambda v: 255 if v < 200 else 0).getbbox(); src = src.crop((box[0] - 6, box[1] - 6, box[2] + 6, box[3] + 6)); src = src.resize((src.width * 2, src.height * 2), Image.LANCZOS)
im = Image.new('RGBA', src.size, rgb(INK) + (0,)); im.putalpha(src.point(lambda v: 255 - v)); im.save(D + 'logo-dark.png')
SHADE = '<i class="t" style="background:linear-gradient(180deg,rgba(6,10,8,.42),rgba(6,10,8,0) 22%,rgba(6,10,8,0) 52%,rgba(6,10,8,.62))"></i>'
def frame(c, left='Հարսանիք · Տոն'):
    return (f'<div class="lab" style="left:60px;top:54px;color:{c}">{left}</div><div class="lab" style="right:60px;top:54px;color:{c}">RS Wedding</div>'
            f'<div class="lab" style="left:0;width:1080px;text-align:center;bottom:50px;color:{c}">@ rs_wedding_design</div>')
def photo(img, pos, body): return f'<div class="p v10" style="background:{DEEP};color:{IVORY}"><img class="bg" src="{img}.jpg" style="object-position:{pos}">' + SHADE + frame(IVORY) + body + '</div>'
def field(bg, fg, body, left='Հարսանիք · Տոն'): return f'<div class="p v10" style="background:{bg};color:{fg}">' + frame(fg, left) + body + '</div>'
def sc(t, st): return f'<div class="sc" style="{st}">{t}</div>'
def se(t, st): return f'<div class="se" style="{st}">{t}</div>'
def sm(t, st): return f'<div class="sm" style="{st}">{t}</div>'
def btn(t, st): return f'<div class="btn" style="{st}">{t}</div>'
def inset(img, pos, st): return f'<div class="a" style="{st};overflow:hidden"><img class="bg" src="{img}-i.jpg" style="object-position:{pos}"></div>'
C = 'left:0;width:1080px;text-align:center;'; U = ';text-decoration:underline;text-underline-offset:7px;text-decoration-thickness:1px'
ROW = lambda n, t, y: (f'<div class="sm" style="left:120px;top:{y}px;font-size:27px;opacity:.75">{n}</div><div class="sm" style="left:200px;top:{y - 12}px;font-size:46px">{t}</div>'
                       f'<div class="a" style="left:120px;top:{y + 66}px;width:840px;height:1px;background:currentColor;opacity:.35"></div>')
POSTS = [
 # 1 · template 1 (photo)
 photo('m5', '50% 40%', se('ՀԱՐՍԱՆԵԿԱՆ', 'left:84px;top:810px;font-size:128px') + sc('դեկոր', 'left:470px;top:870px;font-size:220px') + sm('Ձևավորում՝<br>ձեր տոնի համար', 'left:90px;top:1110px;font-size:27px')),
 # 2 · template 16 (simple, ivory)
 field(IVORY, INK, se('ՁԵՐ ՕՐԸ', C + 'top:420px;font-size:170px;letter-spacing:.01em') + sc('մեր ձեռքով', C + 'top:580px;font-size:210px')
       + sm('մեր ձևավորմամբ', C + 'top:850px;font-size:25px;letter-spacing:.2em;text-transform:uppercase')
       + '<img src="logo-dark.png" style="position:absolute;object-fit:contain;left:420px;top:960px;width:240px;height:116px">'),
 # 3 · template 13 (inset, deep)
 field(DEEP, IVORY, se('ՁԵՐ ՏՈՆԻ', 'left:120px;top:400px;font-size:150px') + sc('ֆոտոզոնա', 'left:250px;top:500px;font-size:210px') + sm('ՀԱՐՍԱՆԻՔ · ԾՆՈՒՆԴ · ԿՆՈՒՆՔ', 'left:126px;top:760px;font-size:22px;letter-spacing:.2em')
       + inset('w1', '50% 45%', 'left:600px;top:850px;width:360px;height:330px')),
 # 4 · template 8 (inset, ivory)
 field(IVORY, INK, se('ՆՈՐ ԾԱՌԱՅՈՒԹՅՈՒՆ', 'left:140px;top:220px;font-size:86px') + inset('w4', '50% 45%', 'left:140px;top:360px;width:540px;height:430px')
       + sc('թեյ և սուրճ', 'left:330px;top:720px;font-size:180px') + sm('Ձեր միջոցառմանը։<br>Նաև սուրճ ավազի վրա։', 'left:140px;top:950px;font-size:27px') + btn('Գրել մեզ', 'left:140px;top:1070px;width:190px')),
 # 5 · template 2 (photo)
 photo('m4', '50% 50%', se('ԱՄԵՆ', 'left:90px;top:290px;font-size:150px') + sc('մանրուք', 'left:230px;top:380px;font-size:210px') + sm('ձեր տոնի համար', 'left:96px;top:640px;font-size:27px' + U)),
 # 6 · template 15 (simple, colour field)
 field(GREEN, IVORY, sm('Երեք ծառայություն՝<br>մեկ տեղում', 'left:120px;top:190px;font-size:27px') + ROW('01', 'Դեկորներ', 400) + ROW('02', 'Ֆուրշետներ', 520) + ROW('03', 'Հարսանեկան պարագաներ', 640)
       + se('ՄԵԿ ՏԵՂՈՒՄ', 'left:64px;top:990px;font-size:180px;letter-spacing:-.01em'), '01 — 03'),
 # 7 · template 14 (simple, deep)
 field(DEEP2, PALE, sm('հարսանիքից մինչև ծննդյան օր', C + 'top:330px;font-size:23px;letter-spacing:.28em;text-transform:uppercase') + se('ԱՄԵՆ', C + 'top:430px;font-size:170px')
       + sc('տոնի համար', C + 'top:560px;font-size:210px') + '<div class="pill" style="left:300px;top:850px;width:480px">և այն ամենը, ինչ դրանց միջև է</div>'
       + sm('From weddings to birthdays<br>and everything in between', C + 'top:1040px;font-size:27px')),
 # 8 · template 10 (inset, colour field)
 field(GREEN, IVORY, sm('Ձեր հյուրերին', 'left:420px;top:300px;font-size:60px') + sc('ֆուրշետ', 'left:120px;top:370px;font-size:230px') + inset('w3', '50% 35%', 'left:120px;top:640px;width:840px;height:330px')
       + sm('Ցանկացած միջոցառման համար։<br>Գրեք մեզ, և կպատմենք', 'right:120px;top:1010px;font-size:27px;text-align:right' + U)),
 # 9 · template 3 (photo)
 photo('m2', '50% 30%', sc('ծաղիկներ', C + 'top:800px;font-size:200px') + se('ՁԵՐ ՏՈՆԻՆ', C + 'top:1016px;font-size:76px;letter-spacing:.04em') + sm('պրեզիդիում · հարսի սենյակ · ֆոտոզոնա', C + 'top:1112px;font-size:27px')
       + btn('Գրել մեզ', 'left:445px;top:1182px;width:190px')),
]
assert len(POSTS) == 9
CSS = ("@font-face{font-family:'coronet';src:url('coronet.ttf');unicode-range:U+0530-058F,U+FB13-FB17}html,body{margin:0;background:#1b1b1b}main{zoom:1;display:grid;grid-template-columns:repeat(3,1080px);gap:0}"
       ".p{width:1080px;height:1350px;position:relative;overflow:hidden;box-sizing:border-box}.p *{box-sizing:border-box;margin:0}.a{position:absolute}"
       ".v10 img.bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}.v10 i.t{position:absolute;inset:0;display:block}"
       ".v10 .sc{position:absolute;font-family:'coronet','Imperial Script',cursive;line-height:1;white-space:nowrap;font-weight:400;word-spacing:.28em;letter-spacing:-.012em}"
       ".v10 .se{position:absolute;font-family:'Noto Serif Display','Noto Serif Armenian',serif;font-stretch:62.5%;font-weight:500;line-height:.94;letter-spacing:-.005em;white-space:nowrap}"
       ".v10 .sm{position:absolute;font-family:'Noto Serif Armenian','Noto Serif Display',serif;font-stretch:75%;font-weight:400;line-height:1.28;letter-spacing:.01em}"
       ".v10 .lab{position:absolute;font-family:'Noto Serif Display','Noto Serif Armenian',serif;font-stretch:80%;font-size:19px;font-weight:500;letter-spacing:.16em;text-transform:uppercase}"
       ".v10 .btn{position:absolute;border:1.2px solid currentColor;text-align:center;padding:9px 0 11px;font-family:'Noto Sans Armenian',sans-serif;font-size:22px;font-weight:400;letter-spacing:.03em}"
       ".v10 .pill{position:absolute;border:1.2px solid currentColor;border-radius:999px;text-align:center;padding:10px 0 12px;font-family:'Noto Serif Display','Noto Serif Armenian',serif;font-stretch:80%;font-size:20px;letter-spacing:.18em;text-transform:uppercase}")
open(D + 'index.html', 'w').write('<!doctype html><html lang="hy"><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Imperial+Script&family=Noto+Sans+Armenian:wght@400;600;700&family=Noto+Serif+Display:wdth,wght@62.5..100,300..600&family=Noto+Serif+Armenian:wdth,wght@62.5..100,300..600&display=swap"><style>'
    + CSS + '</style><main>' + ''.join(POSTS) + "</main><script>document.fonts.ready.then(()=>{window.READY=true})</script></html>")
print('ok', len(POSTS))
