# "Editorial" look as a SYSTEM, not a lucky set of photos (owner, 2026-11-29: "հույսդ մի դիր նկարների վրա, պետք ա սիստեմ կառուցենք";
# "իմ տված օրինակներում մենակ նկարներ չեն, simple վերսիաներ էլ կա"). Tried on RS Wedding Design.
# Three forms, as in every package: photo (4 of 9), simple = type on a colour field, no picture (3 of 9), inset = small photo on ivory (2 of 9).
# The system rules:
#   TYPE   script word (always English, Imperial Script) over condensed display-serif capitals (Noto Serif Display / Noto Serif Armenian at 62.5 %),
#          small lines really small (27 px on 1080), micro labels in the corners. One script word per post.
#   GRADE  every photo goes through the same automatic steps, so ANY photo ends up in the family:
#          1) measure its average brightness and bring it to a fixed target (dark for full photos, lighter for insets)
#          2) take 20 % of its colour away, add a little contrast  3) pull its colours 28 % towards the brand's dark colour  4) multiply 30 % of that colour over it.
#   FIELDS simple posts use only the palette: deep, field (olive), ivory; text is ivory or pale on dark, ink on ivory.
# SET=good uses dark editorial stock, SET=plain uses ordinary bright stock: the same templates must hold with both.
# Photos are free Unsplash stock, NOT the brand's work. Facts as in brands/rs_wedding.py.
import os, sys
from PIL import Image, ImageOps, ImageEnhance, ImageStat, ImageChops
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
SET = os.environ.get('SET', 'good'); PH = L + 'photos/rs-wedding/'; HY = os.environ.get('LANGV') == 'hy'; OUT = L + 'brands/rs-wedding/system-' + ('hy-' if HY else '') + SET + '/'; D = OUT + 'x/set/'
DEEP, FIELD, IVORY, PALE, INK, CAST = '#101712', '#555E47', '#F5F2EA', '#E9E4C6', '#22342A', '#1F3A28'
FULL, INSET = dict(good=(['m5', 'm4', 'm2', 'm6'], ['w4', 'm7']), plain=(['w6', 'w2', 'w3', 'w5'], ['w4', 'w8']))[SET]
NAMES = ['photo-wedding-design', 'simple-celebration', 'photo-every-detail', 'inset-tea-coffee', 'photo-furshet', 'simple-services', 'photo-decor', 'simple-your-day', 'inset-follow']
if 'export' in sys.argv:
    os.makedirs(OUT + 'posts', exist_ok=True); s = Image.open(D + 'sheet/t_0.jpg')
    for i, n in enumerate(NAMES): s.crop(((i % 3) * 1080, (i // 3) * 1350, (i % 3 + 1) * 1080, (i // 3 + 1) * 1350)).save(f'{OUT}posts/{i+1:02d}-{n}.jpg', quality=93)
    s.resize((1620, 2025), Image.LANCZOS).save(OUT + 'rs-wedding-9.jpg', quality=90); sys.exit()
os.makedirs(D + 'sheet', exist_ok=True); import shutil; shutil.copy(L + 'fonts/coronet.ttf', D)
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def grade(name, target):
    im = Image.open(f'{PH}{name}.jpg').convert('RGB'); r = min(1, 1600 / max(im.size)); im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
    mean = ImageStat.Stat(im.convert('L')).mean[0] / 255; im = ImageEnhance.Brightness(im).enhance(max(.4, min(1.15, target / mean)))            # 1
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(.8)).enhance(1.08)                                                                 # 2
    im = Image.blend(im, ImageOps.colorize(im.convert('L'), '#060a07', '#e9efe6', mid=CAST.replace('1F3A28', '3d6348')), .28)                     # 3
    im = Image.blend(im, ImageChops.multiply(im, Image.new('RGB', im.size, rgb(CAST)).point(lambda v: min(255, v * 2.6))), .30)                  # 4
    im.save(f'{D}{name}.jpg', quality=92); return mean
for n in FULL: print(n, 'brightness before', round(grade(n, .24), 2))
for n in INSET: grade(n, .34)
src = Image.open(PH + 'logo-source.png').convert('L'); box = src.point(lambda v: 255 if v < 200 else 0).getbbox(); src = src.crop((box[0] - 6, box[1] - 6, box[2] + 6, box[3] + 6)); src = src.resize((src.width * 2, src.height * 2), Image.LANCZOS)
im = Image.new('RGBA', src.size, rgb(INK) + (0,)); im.putalpha(src.point(lambda v: 255 - v)); im.save(D + 'logo-dark.png')
SHADE = '<i class="t" style="background:linear-gradient(180deg,rgba(6,10,8,.42),rgba(6,10,8,0) 22%,rgba(6,10,8,0) 52%,rgba(6,10,8,.62))"></i>'
def frame(c, left='Wedding · Events'):
    return (f'<div class="lab" style="left:60px;top:54px;color:{c}">{left}</div><div class="lab" style="right:60px;top:54px;color:{c}">RS Wedding</div>'
            f'<div class="lab" style="left:0;width:1080px;text-align:center;bottom:50px;color:{c}">@ rs_wedding_design</div>')
def photo(img, pos, body): return f'<div class="p v9" style="background:{DEEP};color:{IVORY}"><img class="bg" src="{img}.jpg" style="object-position:{pos}">' + SHADE + frame(IVORY) + body + '</div>'
def field(bg, fg, body, left='Wedding · Events'): return f'<div class="p v9" style="background:{bg};color:{fg}">' + frame(fg, left) + body + '</div>'
def sc(t, st): return f'<div class="sc" style="{st}">{t}</div>'
def se(t, st): return f'<div class="se" style="{st}">{t}</div>'
def sm(t, st): return f'<div class="sm" style="{st}">{t}</div>'
def btn(t, st): return f'<div class="btn" style="{st}">{t}</div>'
def inset(img, pos, st): return f'<div class="a" style="{st};overflow:hidden"><img class="bg" src="{img}.jpg" style="object-position:{pos}"></div>'
C = 'left:0;width:1080px;text-align:center;'
ROW = lambda n, t, y: (f'<div class="sm" style="left:120px;top:{y}px;font-size:27px;opacity:.75">{n}</div><div class="sm" style="left:200px;top:{y - 12}px;font-size:46px">{t}</div>'
                       f'<div class="a" style="left:120px;top:{y + 66}px;width:840px;height:1px;background:currentColor;opacity:.35"></div>')
POSTS = [
 photo(FULL[0], '50% 40%', se('WEDDING', 'left:84px;top:830px;font-size:150px') + sc('design', 'left:330px;top:880px;font-size:230px')
       + sm('Հարսանեկան դեկոր<br>և ձևավորում', 'left:90px;top:1110px;font-size:27px')),
 field(DEEP.replace('101712', '1C2A20'), PALE, sm('from weddings to birthdays', C + 'top:330px;font-size:24px;letter-spacing:.3em;text-transform:uppercase')
       + se('EVERY', C + 'top:430px;font-size:170px') + sc('celebration', C + 'top:520px;font-size:230px')
       + '<div class="pill" style="left:330px;top:820px;width:420px">and everything in between</div>'
       + sm('Հարսանիքից մինչև ծննդյան օր<br>և այն ամենը, ինչ դրանց միջև է', C + 'top:1040px;font-size:27px')),
 photo(FULL[1], '50% 50%', se('EVERY', 'left:90px;top:300px;font-size:150px') + sc('detail', 'left:250px;top:350px;font-size:240px')
       + sm('Ամեն մանրուք՝<br>ձեր տոնի համար', 'left:96px;top:590px;font-size:27px;text-decoration:underline;text-underline-offset:7px;text-decoration-thickness:1px')),
 field(IVORY, INK, se('NEW SERVICE', 'left:140px;top:210px;font-size:104px') + inset(INSET[0], '50% 45%', 'left:140px;top:360px;width:540px;height:430px')
       + sc('tea &amp; coffee', 'left:360px;top:700px;font-size:180px') + sm('Թեյ և սուրճ՝<br>ձեր միջոցառմանը', 'left:140px;top:930px;font-size:27px') + btn('Գրել մեզ', 'left:140px;top:1050px;width:190px')),
 photo(FULL[2], '50% 55%', sc('Furshet', C + 'top:770px;font-size:250px') + se('ՁԵՐ ՀՅՈՒՐԵՐԻՆ', C + 'top:1010px;font-size:72px;letter-spacing:.04em')
       + sm('ցանկացած միջոցառման համար', C + 'top:1104px;font-size:27px') + btn('Գրել մեզ', 'left:445px;top:1176px;width:190px')),
 field(FIELD, IVORY, sm('Երեք ծառայություն՝<br>մեկ տեղում', 'left:120px;top:190px;font-size:27px') + ROW('01', 'Դեկորներ', 400) + ROW('02', 'Ֆուրշետներ', 520) + ROW('03', 'Հարսանեկան պարագաներ', 640)
       + se('SERVICES', 'left:60px;top:960px;font-size:252px;letter-spacing:-.012em'), '01 — 03'),
 photo(FULL[3], '50% 50%', sc('Decor', 'left:70px;top:150px;font-size:330px') + sm('ծաղիկներ · ֆոտոզոնա<br>հարսի սենյակ · պրեզիդիում', 'left:560px;top:470px;font-size:27px')),
 field(IVORY, INK, se('ՁԵՐ ՕՐԸ', C + 'top:400px;font-size:170px;letter-spacing:.01em') + sc('our design', C + 'top:540px;font-size:210px')
       + sm('մեր ձևավորմամբ', C + 'top:800px;font-size:27px;letter-spacing:.2em;text-transform:uppercase')
       + '<img src="logo-dark.png" style="position:absolute;object-fit:contain;left:420px;top:960px;width:240px;height:116px">'),
 field(IVORY, INK, se('FOLLOW', 'left:140px;top:230px;font-size:104px') + inset(INSET[1], '50% 60%', 'left:400px;top:400px;width:540px;height:420px;border-radius:22px')
       + sc('our page', 'left:120px;top:760px;font-size:200px') + sm('Գաղափարներ<br>և աշխատանքի ընթացքը', 'left:560px;top:990px;font-size:27px') + btn('Հետևել', 'left:560px;top:1110px;width:190px')),
]
if HY:   # LANGV=hy: the Armenian version. Script = ArmCoronet (owner chose it 2026-11-29; licence unknown), only for SHORT words and a little smaller than the English script.
    LEFT = 'Հարսանիք · Տոն'
    POSTS = [
     photo(FULL[0], '50% 40%', se('ՀԱՐՍԱՆԵԿԱՆ', 'left:84px;top:800px;font-size:128px') + sc('դեկոր', 'left:470px;top:860px;font-size:220px')
           + sm('Ձևավորում՝<br>ձեր տոնի համար', 'left:90px;top:1100px;font-size:27px')).replace('Wedding · Events', LEFT),
     field('#1C2A20', PALE, sm('հարսանիքից մինչև ծննդյան օր', C + 'top:330px;font-size:23px;letter-spacing:.28em;text-transform:uppercase')
           + se('ԱՄԵՆ', C + 'top:430px;font-size:170px') + sc('տոնի համար', C + 'top:560px;font-size:210px')
           + '<div class="pill" style="left:300px;top:850px;width:480px">և այն ամենը, ինչ դրանց միջև է</div>'
           + sm('From weddings to birthdays<br>and everything in between', C + 'top:1040px;font-size:27px'), LEFT),
     photo(FULL[1], '50% 50%', se('ԱՄԵՆ', 'left:90px;top:300px;font-size:150px') + sc('մանրուք', 'left:230px;top:390px;font-size:210px')
           + sm('ձեր տոնի համար', 'left:96px;top:650px;font-size:27px;text-decoration:underline;text-underline-offset:7px;text-decoration-thickness:1px')).replace('Wedding · Events', LEFT),
     field(IVORY, INK, se('ՆՈՐ ԾԱՌԱՅՈՒԹՅՈՒՆ', 'left:140px;top:220px;font-size:86px') + inset(INSET[0], '50% 45%', 'left:140px;top:360px;width:540px;height:430px')
           + sc('թեյ և սուրճ', 'left:330px;top:720px;font-size:180px') + sm('Ձեր միջոցառմանը։<br>Նաև սուրճ ավազի վրա։', 'left:140px;top:950px;font-size:27px') + btn('Գրել մեզ', 'left:140px;top:1070px;width:190px'), LEFT),
     photo(FULL[2], '50% 55%', sc('ֆուրշետ', C + 'top:790px;font-size:230px') + se('ՁԵՐ ՀՅՈՒՐԵՐԻՆ', C + 'top:1020px;font-size:72px;letter-spacing:.04em')
           + sm('ցանկացած միջոցառման համար', C + 'top:1112px;font-size:27px') + btn('Գրել մեզ', 'left:445px;top:1182px;width:190px')).replace('Wedding · Events', LEFT),
     field(FIELD, IVORY, sm('Երեք ծառայություն՝<br>մեկ տեղում', 'left:120px;top:190px;font-size:27px') + ROW('01', 'Դեկորներ', 400) + ROW('02', 'Ֆուրշետներ', 520) + ROW('03', 'Հարսանեկան պարագաներ', 640)
           + se('ՄԵԿ ՏԵՂՈՒՄ', 'left:64px;top:990px;font-size:180px;letter-spacing:-.01em'), '01 — 03'),
     photo(FULL[3], '50% 50%', sc('Դեկոր', 'left:80px;top:170px;font-size:290px') + sm('ծաղիկներ · ֆոտոզոնա<br>հարսի սենյակ · պրեզիդիում', 'left:560px;top:480px;font-size:27px')).replace('Wedding · Events', LEFT),
     field(IVORY, INK, se('ՁԵՐ ՕՐԸ', C + 'top:400px;font-size:170px;letter-spacing:.01em') + sc('մեր ձեռքով', C + 'top:560px;font-size:210px')
           + sm('մեր ձևավորմամբ', C + 'top:820px;font-size:25px;letter-spacing:.2em;text-transform:uppercase')
           + '<img src="logo-dark.png" style="position:absolute;object-fit:contain;left:420px;top:960px;width:240px;height:116px">', LEFT),
     field(IVORY, INK, se('ՄԻԱՑԵՔ', 'left:140px;top:230px;font-size:104px') + inset(INSET[1], '50% 60%', 'left:400px;top:400px;width:540px;height:420px;border-radius:22px')
           + sc('մեր էջին', 'left:130px;top:770px;font-size:200px') + sm('Գաղափարներ<br>և աշխատանքի ընթացքը', 'left:560px;top:1000px;font-size:27px') + btn('Հետևել', 'left:560px;top:1120px;width:190px'), LEFT),
    ]
CSS = ("@font-face{font-family:'coronet';src:url('coronet.ttf');unicode-range:U+0530-058F,U+FB13-FB17}html,body{margin:0;background:#1b1b1b}main{zoom:1;display:grid;grid-template-columns:repeat(3,1080px);gap:0}"
       ".p{width:1080px;height:1350px;position:relative;overflow:hidden;box-sizing:border-box}.p *{box-sizing:border-box;margin:0}.a{position:absolute}"
       ".v9 img.bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}.v9 i.t{position:absolute;inset:0;display:block}"
       ".v9 .sc{position:absolute;font-family:'coronet','Imperial Script',cursive;line-height:1;white-space:nowrap;font-weight:400" + (';word-spacing:.28em;letter-spacing:-.012em' if HY else '') + "}"
       ".v9 .se{position:absolute;font-family:'Noto Serif Display','Noto Serif Armenian',serif;font-stretch:62.5%;font-weight:500;line-height:.94;letter-spacing:-.005em;white-space:nowrap}"
       ".v9 .sm{position:absolute;font-family:'Noto Serif Armenian','Noto Serif Display',serif;font-stretch:75%;font-weight:400;line-height:1.28;letter-spacing:.01em}"
       ".v9 .lab{position:absolute;font-family:'Noto Serif Display','Noto Serif Armenian',serif;font-stretch:80%;font-size:19px;font-weight:500;letter-spacing:.16em;text-transform:uppercase}"
       ".v9 .btn{position:absolute;border:1.2px solid currentColor;text-align:center;padding:9px 0 11px;font-family:'Noto Sans Armenian',sans-serif;font-size:22px;font-weight:400;letter-spacing:.03em}"
       ".v9 .pill{position:absolute;border:1.2px solid currentColor;border-radius:999px;text-align:center;padding:10px 0 12px;font-family:'Noto Serif Display','Noto Serif Armenian',serif;font-stretch:80%;font-size:20px;letter-spacing:.18em;text-transform:uppercase}")
open(D + 'index.html', 'w').write('<!doctype html><html lang="hy"><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Imperial+Script&family=Noto+Sans+Armenian:wght@400;600&family=Noto+Serif+Display:wdth,wght@62.5..100,300..600&family=Noto+Serif+Armenian:wdth,wght@62.5..100,300..600&display=swap"><style>'
    + CSS + '</style><main>' + ''.join(POSTS) + "</main><script>document.fonts.ready.then(()=>{window.READY=true})</script></html>")
print('ok', len(POSTS), SET)
