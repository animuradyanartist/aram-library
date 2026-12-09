# Package 6 "Editorial" (Նուրբ): 20 templates in one style, built as a SYSTEM (owner, 2026-11-29).
#   forms   7 photo (whole photo) + 6 inset (small photo on a field) + 7 simple (type only on a field)
#   type    one short script word (Armenian = ArmCoronet, English = Imperial Script) over condensed display-serif capitals
#           (Armenian = Noto Serif Armenian 62.5 %, English = Noto Serif Display 62.5 %); small lines 27 px; micro labels in the corners
#   grade   every photo goes through grade(): fixed target brightness -> -20 % colour, +8 % contrast -> 28 % towards the dark colour -> 30 % multiply
#   fields  deep / forest (near-black greens), one olive, ivory; no pastel
#   script  ONE word, lowercase, 0.5-0.8 of the post width, rotated -5 deg, overlapping the capitals or the photo edge
#   caps    weight 700-800, line-height .87, at most two lines; two font families only (script + serif)
# Sample copy is invented ("Օրինակ ստուդիա"), photos are the owner's library photos (p-numbers; none with children or brand names).
# ArmCoronet comes from fonter.am with an UNKNOWN licence: fine for samples, must be cleared before production.
import os, sys, shutil, math
from PIL import Image, ImageOps, ImageEnhance, ImageStat, ImageChops, ImageDraw, ImageFont
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
OUT = L + 'variants/pk-editorial/'; D = OUT + 'set/'; PH = L + 'photos/jpg/'
DEEP, FOREST, OLIVE, IVORY, PALE, INK, CAST = '#0F1813', '#1F2E24', '#46553C', '#F5F2EC', '#E9E4C6', '#1F2E24', '#1F3A28'
KINDS = ['photo'] * 7 + ['inset'] * 6 + ['simple'] * 7
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def grade(src, dst, target, cast=CAST, deep='#07100a'):
    # The automatic photo grade (version 2, 2026-11-29: the first one made photos flat and murky).
    # 1) gamma brings the average brightness to the target but keeps the whites white  2) a gentle S-curve deepens the blacks
    # 3) 14 % less colour  4) shadows and mid-tones take the brand's dark colour, highlights keep most of their own light
    im = Image.open(src).convert('RGB'); r = min(1, 1600 / max(im.size)); im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
    mean = ImageStat.Stat(im.convert('L')).mean[0] / 255; g = max(.75, min(2.4, math.log(target) / math.log(max(.02, min(.98, mean)))))
    im = im.point(lambda v: int(255 * (v / 255) ** g + .5))
    im = im.point(lambda v: int(255 * (.5 - .5 * math.cos(math.pi * (v / 255))) * .55 + v * .45 + .5))
    import numpy as np                                                                   # 3b) only the cold colours (blue, violet) are muted: a blue sky must not fight the brand; skin, wood and whites stay warm
    hsv = np.asarray(im.convert('HSV')).astype(float); h = hsv[..., 0]                    # PIL hue 0..255: blue-violet is about 135..215
    cold = np.clip(np.minimum(h - 120, 230 - h) / 18, 0, 1); hsv[..., 1] *= 1 - .62 * cold
    im = Image.fromarray(hsv.astype('uint8'), mode='HSV').convert('RGB')
    im = ImageEnhance.Color(im).enhance(.86); Lm = im.convert('L'); c = rgb(cast); mid = '#%02x%02x%02x' % tuple(min(255, int(v * 2.0)) for v in c)
    toned = ImageOps.colorize(Lm, deep, '#f1f0e4', mid=mid); mask = Lm.point(lambda v: int(255 * min(1, .30 + (1 - v / 255) ** 1.1 * .50)))
    Image.composite(toned, im, mask).save(dst, quality=92)
if 'export' in sys.argv:
    T = OUT + 'templates/'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T); s = Image.open(D + 'sheet/t_0.jpg'); n = {}
    for i, k in enumerate(KINDS):
        n[k] = n.get(k, 0) + 1; s.crop(((i % 5) * 1080, (i // 5) * 1350, (i % 5 + 1) * 1080, (i // 5 + 1) * 1350)).save(f'{T}{i+1:02d}-{k}-{n[k]}.jpg', quality=92)
    small = s.resize((2700, 2700), Image.LANCZOS); small.save(OUT + 'set.jpg', quality=88)
    num = Image.new('RGB', (2700 + 60, 2700 + 4 * 70 + 20), '#1b1b1b'); d = ImageDraw.Draw(num); f = ImageFont.truetype(L + 'fonts/bebas.ttf', 54)
    for i in range(20):
        x, y = 12 + (i % 5) * 548, 70 + (i // 5) * 745; num.paste(small.crop(((i % 5) * 540, (i // 5) * 675, (i % 5 + 1) * 540, (i // 5 + 1) * 675)), (x, y)); d.text((x + 6, y - 60), str(i + 1), font=f, fill='white')
    num.save(OUT + 'set-numbered.jpg', quality=88); sys.exit()
os.makedirs(D + 'sheet', exist_ok=True); shutil.copy(L + 'fonts/coronet.ttf', D)
FULL = ['p11', 'p09', 'p18', 'p13', 'p10', 'p21', 'p24']; INS = ['p12', 'p19', 'p22', 'p18', 'p23']
for n in FULL: grade(PH + n + '.jpg', D + n + '.jpg', .27)
for n in INS: grade(PH + n + '.jpg', D + n + '-i.jpg', .31)
SHADE = '<i class="t" style="background:linear-gradient(180deg,rgba(6,10,8,.42),rgba(6,10,8,0) 22%,rgba(6,10,8,0) 52%,rgba(6,10,8,.62))"></i>'
def frame(c, left='Օրինակ · ստուդիա'):
    return (f'<div class="lab" style="left:60px;top:54px;color:{c}">{left}</div><div class="lab" style="right:60px;top:54px;color:{c}">Օրինակ</div>'
            f'<div class="lab" style="left:0;width:1080px;text-align:center;bottom:50px;color:{c}">@ orinak.studio</div>')
def photo(img, pos, body, left='Օրինակ · ստուդիա'): return f'<div class="p v10" style="background:{DEEP};color:{IVORY}"><img class="bg" src="{img}.jpg" style="object-position:{pos}">' + SHADE + frame(IVORY, left) + body + '</div>'
def field(bg, fg, body, left='Օրինակ · ստուդիա'): return f'<div class="p v10" style="background:{bg};color:{fg}">' + frame(fg, left) + body + '</div>'
def sc(t, st): return f'<div class="sc" style="{st}">{t}</div>'
def se(t, st): return f'<div class="se" style="{st}">{t}</div>'
def sm(t, st): return f'<div class="sm" style="{st}">{t}</div>'
def bd(t, st): return f'<div class="bd" style="{st}">{t}</div>'
def btn(t, st): return f'<div class="btn" style="{st}">{t}</div>'
def line(st): return f'<div class="a" style="{st};height:1px;background:currentColor"></div>'
def inset(img, pos, st): return f'<div class="a" style="{st};overflow:hidden"><img class="bg" src="{img}-i.jpg" style="object-position:{pos}"></div>'
C = 'left:0;width:1080px;text-align:center;'; U = ';text-decoration:underline;text-underline-offset:7px;text-decoration-thickness:1px'
ROW = lambda n, t, y: (f'<div class="sm" style="left:120px;top:{y}px;font-size:27px;opacity:.75">{n}</div><div class="sm" style="left:200px;top:{y - 12}px;font-size:46px">{t}</div>'
                       f'<div class="a" style="left:120px;top:{y + 66}px;width:840px;height:1px;background:currentColor;opacity:.35"></div>')
POSTS = [
 # ---- photo
 photo('p11', '50% 40%', se('ՆՈՐ<br>ՍԵԶՈՆ', 'left:80px;top:650px;font-size:176px') + sc('արդեն', 'left:340px;top:780px;font-size:370px') + sm('Նոր հավաքածուն<br>արդեն այստեղ է', 'left:86px;top:1140px;font-size:27px')),
 photo('p09', '50% 50%', se('ԱՄԵՆ', 'left:80px;top:210px;font-size:230px') + sc('մանրուք', 'left:140px;top:290px;font-size:360px') + sm('կարևոր է մեզ համար', 'left:88px;top:700px;font-size:27px')),
 photo('p18', '50% 50%', sc('հանգիստ', C + 'top:610px;font-size:380px') + se('ՔԵԶ ՀԱՄԱՐ', C + 'top:940px;font-size:116px;letter-spacing:.01em') + sm('մեկ ժամ միայն քոնը', C + 'top:1076px;font-size:27px')
       + btn('Գրել մեզ', 'left:448px;top:1150px')),
 photo('p13', '50% 50%', sc('միասին', C + 'top:400px;font-size:390px') + se('ԱՄԵՆ ՔԱՅԼԻՆ', C + 'top:800px;font-size:92px;letter-spacing:.02em') + sm('ձեր կողքին ենք', C + 'top:910px;font-size:27px')),
 photo('p10', '50% 50%', se('ՔՈ ՕՐԸ<br>ՔՈ ՌԻԹՄՈՎ', C + 'top:360px;font-size:160px') + sc('այսպես', C + 'top:560px;font-size:370px') + sm('Օրինակ ստուդիա · Երևան', C + 'top:960px;font-size:27px')),
 photo('p21', '50% 50%', '<i class="t" style="background:linear-gradient(180deg,rgba(6,10,8,0) 40%,rgba(6,10,8,.72) 100%)"></i>' + se('ԵՐԵԿՈ<br>ՄԵԶ ՄՈՏ', 'left:80px;top:720px;font-size:176px')
       + sc('սեղան', 'left:330px;top:880px;font-size:340px') + sm('Պահիր քո սեղանը այսօր', 'left:86px;top:1160px;font-size:27px')),
 photo('p24', '50% 30%', se('3 ԽՈՐՀՈՒՐԴ', C + 'top:800px;font-size:170px') + sc('թերթիր', C + 'top:830px;font-size:340px')
       + sm('քեզ համար &nbsp;→', C + 'top:1232px;font-size:24px;letter-spacing:.2em;text-transform:uppercase'), 'Կարուսել · 1 / 5'),
 # ---- inset
 field(IVORY, INK, se('ՆՈՐ ԾԱՌԱՅՈՒԹՅՈՒՆ', 'left:80px;top:190px;font-size:104px') + inset('p12', '50% 55%', 'left:80px;top:330px;width:660px;height:520px')
       + sc('այսօր', 'left:420px;top:700px;font-size:360px') + sm('Հիմա նաև՝<br>ձեր միջոցառմանը', 'left:80px;top:1040px;font-size:27px') + btn('Գրել մեզ', 'left:80px;top:1140px')),
 field(IVORY, INK, se('ՄԻԱՑԻՐ', 'left:80px;top:160px;font-size:210px') + inset('p19', '50% 50%', 'left:360px;top:400px;width:640px;height:480px')
       + sc('էջին', 'left:70px;top:680px;font-size:430px') + sm('Նորություններ<br>և աշխատանքի ընթացքը', 'left:560px;top:1040px;font-size:27px') + btn('Հետևել', 'left:560px;top:1140px')),
 field(OLIVE, IVORY, sm('Ուզում ես', 'left:470px;top:250px;font-size:64px') + inset('p22', '50% 60%', 'left:80px;top:570px;width:920px;height:400px') + sc('նորը', 'left:70px;top:170px;font-size:520px')
       + sm('Գրիր մեզ, և կպատմենք՝<br>ինչից սկսել', 'right:80px;top:1030px;font-size:27px;text-align:right')),
 field(IVORY, INK, se('ՓՈՔՐ ՄԱՆՐՈՒՔՆԵՐԸ', C + 'top:190px;font-size:92px;letter-spacing:.01em') + inset('p18', '50% 55%', 'left:240px;top:340px;width:600px;height:560px')
       + sc('կարևոր', C + 'top:720px;font-size:400px') + btn('Կարդալ ավելին', 'left:448px;top:1180px')),
 field(IVORY, INK, sc('կանգ', 'left:100px;top:70px;font-size:380px') + se('ԱՌ ՄԻ ՊԱՀ', 'left:80px;top:410px;font-size:186px') + inset('p23', '40% 50%', 'left:80px;top:610px;width:680px;height:420px')
       + se('ԵՎ ՎԱՅԵԼԻՐ ՀԱՆԳԻՍՏԸ', 'left:80px;top:1070px;font-size:62px;letter-spacing:.02em') + sm('→', 'left:800px;top:960px;font-size:44px')),
 field(FOREST, IVORY, se('ՊԵՏՔ ՉԷ', 'left:80px;top:210px;font-size:230px') + inset('p12', '50% 60%', 'left:80px;top:700px;width:560px;height:470px') + sc('շտապել', 'left:260px;top:390px;font-size:350px')
       + sm('ԼԱՎ ԲԱՆԵՐԸ<br>ԺԱՄԱՆԱԿ<br>ԵՆ ՈՒԶՈՒՄ', 'left:690px;top:1060px;font-size:22px;letter-spacing:.2em;line-height:1.5')),
 # ---- simple
 field(FOREST, PALE, sm('առաջին այցից մինչև վերջինը', C + 'top:300px;font-size:21px;letter-spacing:.28em;text-transform:uppercase') + se('ԱՄԵՆ ՕՐՎԱ', C + 'top:400px;font-size:176px')
       + sc('համար', C + 'top:470px;font-size:420px') + sm('Փոքր ուշադրություն,<br>որ մեծ տարբերություն է տալիս', C + 'top:1000px;font-size:27px')),
 field(OLIVE, IVORY, sm('Երեք ծառայություն՝<br>մեկ տեղում', 'left:80px;top:230px;font-size:27px') + ROW('01', 'Խորհրդատվություն', 400) + ROW('02', 'Ձևավորում', 520) + ROW('03', 'Ուղեկցում մինչև վերջ', 640)
       + se('ՄԵԿ ՏԵՂՈՒՄ', 'left:78px;top:830px;font-size:160px;font-weight:800') + line('left:80px;top:1040px;width:920px;opacity:.35') + sm('Օրինակ ստուդիա · Երևան', 'left:80px;top:1070px;font-size:27px'), '01 — 03'),
 field(IVORY, INK, se('ՁԵՐ<br>ՕՐԸ', 'left:80px;top:260px;font-size:320px;font-weight:800;line-height:.84') + sc('սիրով', 'left:330px;top:660px;font-size:390px')
       + sm('Օրինակ ստուդիա', 'left:86px;top:1110px;font-size:23px;letter-spacing:.2em;text-transform:uppercase')),
 field(IVORY, INK, se('ԱՄԵՆ ՕՐ<br>ՄԻ ՔԻՉ', 'left:80px;top:270px;font-size:220px;font-weight:800') + sc('ավելին', 'left:290px;top:600px;font-size:350px')
       + sm('Լավ սովորությունը չի աղմկում։<br>Այն պարզապես կրկնվում է ամեն օր։', 'left:86px;top:1030px;font-size:30px')),
 field(IVORY, INK, sm('ԽՈՐՀՈՒՐԴ', C + 'top:280px;font-size:22px;letter-spacing:.3em') + sc('պարզ', C + 'top:260px;font-size:560px') + se('ՈՐ ՏԱԼԻՍ Է<br>ԻՍԿԱԿԱՆ ԱՐԴՅՈՒՆՔ', 'left:400px;top:770px;font-size:62px;line-height:1.0;letter-spacing:.01em')
       + sm('Սկսիր մեկ փոքր քայլից և կրկնիր այն ամեն օր։<br>Մնացածը կգա ժամանակի հետ։', C + 'top:1040px;font-size:27px')),
 field(OLIVE, IVORY, sc('շնորհակալ', 'left:70px;top:200px;font-size:300px') + sm('Ամեն ինչ եղավ ճիշտ այնպես,<br>ինչպես պատկերացնում էի։<br>Հանգիստ, գեղեցիկ և ժամանակին։', 'left:86px;top:560px;font-size:46px;line-height:1.32')
       + line('left:86px;top:860px;width:120px') + sm('ՕՐԻՆԱԿ ԿԱՐԾԻՔ', 'left:86px;top:890px;font-size:21px;letter-spacing:.22em'), 'Կարծիք'),
 field(DEEP, PALE, sm('ԲԱՑ ԵՆՔ', C + 'top:330px;font-size:22px;letter-spacing:.3em') + se('10:00 — 20:00', C + 'top:430px;font-size:150px') + sc('սպասում', C + 'top:500px;font-size:330px')
       + sm('ենք ձեզ ամեն օր<br>Օրինակ հասցե 12 · Երևան', C + 'top:900px;font-size:27px'), 'Աշխատանքային ժամեր'),
]
assert len(POSTS) == 20
CSS = ("@font-face{font-family:'coronet';src:url('coronet.ttf');unicode-range:U+0530-058F,U+FB13-FB17}html,body{margin:0;background:#1b1b1b}main{zoom:1;display:grid;grid-template-columns:repeat(5,1080px);gap:0}"
       ".p{width:1080px;height:1350px;position:relative;overflow:hidden;box-sizing:border-box}.p *{box-sizing:border-box;margin:0}.a{position:absolute}"
       ".v10 img.bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}.v10 i.t{position:absolute;inset:0;display:block}"
       ".v10 .sc{position:absolute;font-family:'coronet','Imperial Script',cursive;line-height:1;white-space:nowrap;font-weight:400;letter-spacing:-.012em;transform:rotate(-5deg)}"
       ".v10 .se{position:absolute;font-family:'Noto Serif Display','Noto Serif Armenian',serif;font-stretch:62.5%;font-weight:700;line-height:.87;letter-spacing:-.012em;white-space:nowrap}"
       ".v10 .sm{position:absolute;font-family:'Noto Serif Armenian','Noto Serif Display',serif;font-stretch:75%;font-weight:400;line-height:1.28;letter-spacing:.01em}"
       ".v10 .bd{position:absolute;font-family:'Noto Sans Armenian',sans-serif;font-weight:700;line-height:1;letter-spacing:-.01em;white-space:nowrap}"
       ".v10 .lab{position:absolute;font-family:'Noto Serif Display','Noto Serif Armenian',serif;font-stretch:80%;font-size:16px;font-weight:500;letter-spacing:.15em;text-transform:uppercase}"
       ".v10 .btn{position:absolute;width:184px;box-shadow:inset 0 0 0 1px currentColor;text-align:center;padding:7px 0 9px;font-family:'Noto Serif Armenian','Noto Serif Display',serif;font-stretch:80%;font-size:19px;font-weight:400;letter-spacing:.04em;opacity:.9}"
       ".v10 .pill{position:absolute;border:1.2px solid currentColor;border-radius:999px;text-align:center;padding:10px 0 12px;font-family:'Noto Serif Display','Noto Serif Armenian',serif;font-stretch:80%;font-size:20px;letter-spacing:.18em;text-transform:uppercase}")
open(D + 'index.html', 'w').write('<!doctype html><html lang="hy"><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Imperial+Script&family=Noto+Sans+Armenian:wght@400;600;700&family=Noto+Serif+Display:wdth,wght@62.5..100,300..800&family=Noto+Serif+Armenian:wdth,wght@62.5..100,300..800&display=swap"><style>'
    + CSS + '</style><main>' + ''.join(POSTS) + "</main><script>document.fonts.ready.then(()=>{window.READY=true})</script></html>")
print('ok', len(POSTS))
