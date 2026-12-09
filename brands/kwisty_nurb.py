# Kwisty Fashion School (instagram.com/kwisty_school, kwisty.am) in package 6 "Editorial" (Նուրբ), in the brand's own colours (owner, 2026-11-29).
# Nine of the package's 20 templates (TPL), texts changed; type, sizes and photo grade v2 are the package's. Only colours come from the brand:
#   dark #1C1916 and cream #FAF8F6 and burgundy #771021 are read from kwisty.am (computed styles); the pale tint is burgundy mixed into the cream.
#   Colour-only extra: on cream fields the script word is burgundy (as the site sets its accent word).
# Facts only from the public profile and site: Kwisty Fashion School, since 2012; modeling, photomodeling, design, stylistics; ages 3-26;
# "Be iconic"; "Where Style Meets Excellence"; M. Heratsi 16, Yerevan. No prices, dates, phone numbers.
# Photos and the round KW mark are from the brand's own site kwisty.am (owner, 2026-11-29: "օգտագործի իրանց կայքի նկարները"), saved in photos/kwisty/src.
# Several are small (the site serves them at 400-900 px), so they are enlarged; the mark is only 80 px. Nothing was taken from Instagram.
# The version with the owner's library photos is kept as kwisty_nurb-before-site-photos.py / brands/kwisty/nurb-library-photos. ArmCoronet licence is still unknown.
import os, sys, shutil, math, colorsys
from PIL import Image, ImageOps, ImageEnhance, ImageStat
import numpy as np
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; PH = L + 'photos/kwisty/src/'
DEEP, GREEN, IVORY, PALE, INK, CAST, DEEP2, BLACK, ACC = '#1C1916', '#771021', '#FAF8F6', '#EBD9D2', '#1C1916', '#3A1A1C', '#2A211E', '#0c0707', '#771021'
OUT = L + 'brands/kwisty/nurb/'; D = OUT + 'x/set/'
TPL = [1, 16, 13, 8, 2, 15, 14, 10, 3]
NAMES = ['photo-fashion-school', 'simple-be-iconic', 'inset-modeling', 'inset-photomodeling', 'photo-style-starts', 'simple-four-directions', 'simple-since-2012', 'inset-design', 'photo-stylistics']
if 'export' in sys.argv:
    shutil.rmtree(OUT + 'posts', ignore_errors=True); os.makedirs(OUT + 'posts'); s = Image.open(D + 'sheet/t_0.jpg')
    for i, n in enumerate(NAMES): s.crop(((i % 3) * 1080, (i // 3) * 1350, (i % 3 + 1) * 1080, (i // 3 + 1) * 1350)).save(f'{OUT}posts/{i+1:02d}-{n}.jpg', quality=93)
    s.resize((1620, 2025), Image.LANCZOS).save(OUT + 'kwisty-9.jpg', quality=90); sys.exit()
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
FULL = ['image1', 'Rectangle_1', 'image3']; INS = ['lookb1', 'about1', 'atelier2']
for n in FULL: grade(PH + n + '.png', D + n + '.jpg', .27)
for n in INS: grade(PH + n + '.png', D + n + '-i.jpg', .31)
from PIL import ImageChops; _w = Image.open(D + 'image3.jpg'); ImageChops.multiply(_w, Image.new('RGB', _w.size, (150, 122, 124))).save(D + 'image3.jpg', quality=92)   # a studio photo on white: the white is dimmed to a dusty tone so the corner labels and the type stay readable
Image.open(PH + 'image_2_1.png').convert('RGBA').resize((240, 240), Image.LANCZOS).save(D + 'mark.png')
SHADE = '<i class="t" style="background:linear-gradient(180deg,rgba(6,10,8,.42),rgba(6,10,8,0) 22%,rgba(6,10,8,0) 52%,rgba(6,10,8,.62))"></i>'
def frame(c, left='Fashion · School'):
    return (f'<div class="lab" style="left:60px;top:54px;color:{c}">{left}</div><div class="lab" style="right:60px;top:54px;color:{c}">Kwisty</div>'
            f'<div class="lab" style="left:0;width:1080px;text-align:center;bottom:50px;color:{c}">@ kwisty_school</div>')
def photo(img, pos, body): return f'<div class="p v10" style="background:{DEEP};color:{IVORY}"><img class="bg" src="{img}.jpg" style="object-position:{pos}">' + SHADE + frame(IVORY) + body + '</div>'
def field(bg, fg, body, left='Fashion · School'): return f'<div class="p v10{" iv" if bg == IVORY else ""}" style="background:{bg};color:{fg}">' + frame(fg, left) + body + '</div>'
def sc(t, st): return f'<div class="sc" style="{st}">{t}</div>'
def se(t, st): return f'<div class="se" style="{st}">{t}</div>'
def sm(t, st): return f'<div class="sm" style="{st}">{t}</div>'
def btn(t, st): return f'<div class="btn" style="{st}">{t}</div>'
def inset(img, pos, st): return f'<div class="a" style="{st};overflow:hidden"><img class="bg" src="{img}-i.jpg" style="object-position:{pos}"></div>'
C = 'left:0;width:1080px;text-align:center;'; U = ';text-decoration:underline;text-underline-offset:7px;text-decoration-thickness:1px'
ROW = lambda n, t, y: (f'<div class="sm" style="left:120px;top:{y}px;font-size:27px;opacity:.75">{n}</div><div class="sm" style="left:200px;top:{y - 12}px;font-size:46px">{t}</div>'
                       f'<div class="a" style="left:120px;top:{y + 66}px;width:840px;height:1px;background:currentColor;opacity:.35"></div>')
def line(st): return f'<div class="a" style="{st};height:1px;background:currentColor"></div>'
POSTS = [
 # 1 · template 1 (photo)
 photo('image1', '50% 10%', se('ՆՈՐԱՁԵՎՈՒԹՅԱՆ', 'left:84px;top:830px;font-size:104px') + sc('դպրոց', 'left:470px;top:870px;font-size:220px') + sm('Kwisty Fashion School<br>2012 թվականից', 'left:90px;top:1110px;font-size:27px')),
 # 2 · template 16 (simple, cream)
 field(IVORY, INK, se('BE ICONIC', C + 'top:420px;font-size:170px;letter-spacing:.01em') + sc('քո ոճով', C + 'top:580px;font-size:210px')
       + sm('Kwisty Fashion School', C + 'top:850px;font-size:25px;letter-spacing:.2em;text-transform:uppercase') + '<img src="mark.png" style="position:absolute;left:492px;top:940px;width:96px;height:96px">'),
 # 3 · template 13 (inset, dark)
 field(DEEP, IVORY, se('ՄՈԴԵԼԻՆԳԻ', 'left:120px;top:400px;font-size:150px') + sc('դասեր', 'left:330px;top:500px;font-size:230px') + sm('3–26 ՏԱՐԵԿԱՆՆԵՐԻ ՀԱՄԱՐ', 'left:126px;top:760px;font-size:22px;letter-spacing:.2em')
       + inset('lookb1', '50% 30%', 'left:600px;top:850px;width:360px;height:330px')),
 # 4 · template 8 (inset, cream)
 field(IVORY, INK, se('ՖՈՏՈՄՈԴԵԼԻՆԳ', 'left:140px;top:220px;font-size:86px') + inset('about1', '50% 30%', 'left:140px;top:360px;width:540px;height:430px')
       + sc('կադրում', 'left:400px;top:720px;font-size:200px') + sm('Սովորիր լինել վստահ<br>տեսախցիկի առաջ', 'left:140px;top:950px;font-size:27px') + btn('Գրել մեզ', 'left:140px;top:1070px;width:190px')),
 # 5 · template 2 (photo)
 photo('Rectangle_1', '75% 50%', se('ՈՃԻ', 'left:90px;top:290px;font-size:150px') + sc('սկիզբը', 'left:230px;top:380px;font-size:210px') + sm('այստեղ է', 'left:610px;top:610px;font-size:27px' + U)),
 # 6 · template 15 (simple, colour field)
 field(GREEN, IVORY, sm('Չորս ուղղություն՝<br>մեկ դպրոցում', 'left:120px;top:190px;font-size:27px') + ROW('01', 'Մոդելինգ', 400) + ROW('02', 'Ֆոտոմոդելինգ', 520) + ROW('03', 'Դիզայն', 640) + ROW('04', 'Ոճաբանություն', 760)
       + se('ՄԵԿ ԴՊՐՈՑ', 'left:64px;top:990px;font-size:180px;letter-spacing:-.01em'), '01 — 04'),
 # 7 · template 14 (simple, dark)
 field(DEEP2, PALE, sm('where style meets excellence', C + 'top:330px;font-size:23px;letter-spacing:.28em;text-transform:uppercase') + se('2012', C + 'top:430px;font-size:170px')
       + sc('թվականից', C + 'top:560px;font-size:210px') + '<div class="pill" style="left:330px;top:850px;width:420px">Kwisty Fashion School</div>'
       + sm('Մ. Հերացի 16 · Երևան', C + 'top:1040px;font-size:27px')),
 # 8 · template 10 (inset, colour field)
 field(GREEN, IVORY, sm('Սովորիր', 'left:420px;top:300px;font-size:60px') + sc('դիզայն', 'left:120px;top:370px;font-size:230px') + inset('atelier2', '50% 50%', 'left:120px;top:640px;width:840px;height:330px')
       + sm('Գաղափարից մինչև պատրաստի կերպար։<br>Գրիր մեզ, և կպատմենք', 'right:120px;top:1010px;font-size:27px;text-align:right' + U)),
 # 9 · template 3 (photo)
 photo('image3', '50% 0%', sc('կերպար', C + 'top:790px;font-size:220px') + se('ՈՃԱԲԱՆՈՒԹՅՈՒՆ', C + 'top:1016px;font-size:76px;letter-spacing:.04em') + sm('Kwisty Fashion School · Երևան', C + 'top:1112px;font-size:27px')
       + btn('Գրել մեզ', 'left:445px;top:1182px;width:190px')),
]
assert len(POSTS) == 9
CSS = ("@font-face{font-family:'coronet';src:url('coronet.ttf');unicode-range:U+0530-058F,U+FB13-FB17}html,body{margin:0;background:#1b1b1b}main{zoom:1;display:grid;grid-template-columns:repeat(3,1080px);gap:0}"
       ".p{width:1080px;height:1350px;position:relative;overflow:hidden;box-sizing:border-box}.p *{box-sizing:border-box;margin:0}.a{position:absolute}"
       ".v10 img.bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}.v10 i.t{position:absolute;inset:0;display:block}"
       ".v10 .sc{position:absolute;font-family:'coronet','Imperial Script',cursive;line-height:1;white-space:nowrap;font-weight:400;word-spacing:.28em;letter-spacing:-.012em}"
       ".v10 .se{position:absolute;font-family:'Noto Serif Display','Noto Serif Armenian',serif;font-stretch:62.5%;font-weight:500;line-height:.94;letter-spacing:-.005em;white-space:nowrap}"
       ".v10 .sm{position:absolute;font-family:'Noto Serif Armenian','Noto Serif Display',serif;font-stretch:75%;font-weight:400;line-height:1.28;letter-spacing:.01em}"
       ".iv .sc{color:" + ACC + "}"
       ".v10 .lab{position:absolute;font-family:'Noto Serif Display','Noto Serif Armenian',serif;font-stretch:80%;font-size:19px;font-weight:500;letter-spacing:.16em;text-transform:uppercase}"
       ".v10 .btn{position:absolute;border:1.2px solid currentColor;text-align:center;padding:9px 0 11px;font-family:'Noto Sans Armenian',sans-serif;font-size:22px;font-weight:400;letter-spacing:.03em}"
       ".v10 .pill{position:absolute;border:1.2px solid currentColor;border-radius:999px;text-align:center;padding:10px 0 12px;font-family:'Noto Serif Display','Noto Serif Armenian',serif;font-stretch:80%;font-size:20px;letter-spacing:.18em;text-transform:uppercase}")
open(D + 'index.html', 'w').write('<!doctype html><html lang="hy"><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Imperial+Script&family=Noto+Sans+Armenian:wght@400;600;700&family=Noto+Serif+Display:wdth,wght@62.5..100,300..600&family=Noto+Serif+Armenian:wdth,wght@62.5..100,300..600&display=swap"><style>'
    + CSS + '</style><main>' + ''.join(POSTS) + "</main><script>document.fonts.ready.then(()=>{window.READY=true})</script></html>")
print('ok', len(POSTS))
