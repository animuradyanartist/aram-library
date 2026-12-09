# Ket Yoga Studio, week of 7-13 Dec 2026: the plan's three posts (tab "Ket Yoga Studio" of the collected artifact), version 1.
#   1 Wed 9 Dec picture  «Շաբաթ օրը՝ յոգա-սթրեչինգ Գայանեի հետ» + 12:00
#   2 Fri 11 Dec carousel «Առաջին անգա՞մ ես յոգայի» (cover + 2 slides)
#   3 Sun 13 Dec picture  «Յուրաքանչյուր ուսուցիչ ունի իր պատմությունը»
# Look: the studio's own photos lead (photos/ket/own, see index.txt); text slides are a flat ivory field with ONE shape, a dot ("Կէտ" = a point).
# Colours are read from the photos (ivory wall, brick-red bolster, navy mat), NOT from a brand book: none was given. No logo file either: the name is set in type.
#   python ket_week1.py     then, from ~/lemo-opuscar:   node <this folder>/ket_week1_shot.mjs [folder]
import os, shutil
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; OUT = L + 'brands/ket/week-2026-12-07/'; os.makedirs(OUT, exist_ok=True)
for n in ('k03', 'k04', 'k05', 'k06', 'k08', 'k09'): shutil.copy(L + f'photos/ket/own/{n}.jpg', OUT + n + '.jpg')
IV, INK, BRICK, SAND = '#F3EDE2', '#1F1B18', '#A4432F', '#E4D8C4'
CSS = ("html,body{margin:0;background:#1b1b1b}main{display:grid;grid-template-columns:repeat(5,1080px);gap:0}"
 ".p{width:1080px;height:1350px;position:relative;overflow:hidden;box-sizing:border-box;font-family:'Noto Sans Armenian',sans-serif}.p *{box-sizing:border-box;margin:0}"
 ".a,.t{position:absolute}.t{white-space:nowrap}.p img{position:absolute;object-fit:cover;display:block}"
 ".h{font-family:'Noto Serif Armenian',serif;font-stretch:87%;font-weight:500;line-height:1.1;letter-spacing:-.008em}"
 ".lab{font-size:22px;font-weight:600;letter-spacing:.16em;text-transform:uppercase}")
def photo(src, v, pos='50% 50%'): return f'<img src="{src}.jpg" style="left:0;top:0;width:1080px;height:1350px;object-position:{pos}"><div class="a" style="left:0;top:0;width:1080px;height:1350px;background:rgba(20,16,13,{v})"></div>'
def ln(x, y, w, c, h=1.6): return f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{c}"></div>'
def dot(x, y, d, c): return f'<div class="a" style="left:{x}px;top:{y}px;width:{d}px;height:{d}px;border-radius:50%;background:{c}"></div>'
def top(c, right=''): return (f'<div class="t lab" style="left:72px;top:68px;color:{c}">Ket Yoga Studio</div>' + (f'<div class="t lab" style="right:72px;top:68px;color:{c}">{right}</div>' if right else ''))
def foot(c): return ln(72, 1238, 936, c) + f'<div class="t" style="left:72px;top:1262px;font-size:24px;font-weight:500;color:{c}">Ծարավ Աղբյուր 55/5</div><div class="t" style="right:72px;top:1262px;font-size:24px;font-weight:500;color:{c}">+374 93 228732</div>'
W = '#FFFFFF'; WL = 'rgba(255,255,255,.6)'
# 1 · Wednesday: the stretching invitation, whole photo
P1 = (f'<div class="p" style="color:{W}">' + photo('k05', .36, '50% 100%') + top(W) +
 f'<div class="t" style="left:72px;top:186px;font-size:38px;font-weight:600;letter-spacing:.12em">ՇԱԲԱԹ ՕՐԸ</div>' + dot(376, 202, 16, BRICK) +
 f'<div class="t" style="left:416px;top:186px;font-size:38px;font-weight:600;letter-spacing:.12em">12:00</div>'
 f'<div class="t h" style="left:72px;top:262px;font-size:104px">Յոգա-սթրեչինգ<br>Գայանեի հետ</div>' + foot(W) + '</div>')
# 2 · Friday: carousel cover
C1 = (f'<div class="p" style="color:{W}">' + photo('k09', .34, '50% 60%') + top(W, '1 / 3') +
 f'<div class="t h" style="left:72px;top:190px;font-size:112px">Առաջին<br>անգա՞մ ես<br>յոգայի</div>'
 + ln(72, 1238, 936, WL) + f'<div class="t" style="left:72px;top:1262px;font-size:24px;font-weight:500">Երկու բան, որ լավ է իմանալ</div><div class="t" style="right:72px;top:1258px;font-size:28px;font-weight:500">Թերթիր →</div></div>')
def slide(n, page, head, body, img, pos):
    return (f'<div class="p" style="background:{IV};color:{INK}">' + top(INK, page) +
     f'<div class="a" style="left:470px;top:150px;width:760px;height:760px;border-radius:50%;overflow:hidden"><img src="{img}.jpg" style="left:0;top:0;width:760px;height:760px;object-position:{pos}"></div>'
     + dot(388, 668, 164, BRICK) + f'<div class="t" style="left:388px;top:668px;width:164px;text-align:center;line-height:160px;font-family:\'Noto Serif Armenian\',serif;font-size:68px;font-weight:500;color:{IV}">{n}</div>'
     f'<div class="t h" style="left:72px;top:900px;font-size:76px">{head}</div>'
     f'<div class="t" style="left:72px;top:1104px;width:800px;white-space:normal;font-size:32px;font-weight:400;line-height:1.38">{body}</div>'
     + foot(INK) + '</div>')
C2 = slide('1', '2 / 3', 'Այստեղ չկա «կատարյալ»<br>մարմնի չափանիշ', 'Ուսուցիչը պրակտիկան հարմարեցնում է<br>քո ռիթմին։', 'k03', '78% 62%')
C3 = slide('2', '3 / 3', 'Ընտրիր<br>քո ձևաչափը', 'Խմբային, անհատական կամ առցանց դասեր։<br>Գրիր մեզ WhatsApp-ով։', 'k08', '72% 45%')
# 3 · Sunday: the teachers' story, ivory field above, photo below
# version b (8 Dec 2026, owner: "this variant is very weak" about the blurred k06 circle): whole black-and-white photo k04, same family as post 1 and the cover. Rendered to posts-b; posts/ keeps version a.
P3 = (f'<div class="p" style="color:{W}"><img src="k04.jpg" style="left:0;top:0;width:1080px;height:1350px;transform:scale(1.2);transform-origin:0% 28%"><div class="a" style="left:0;top:0;width:1080px;height:1350px;background:rgba(20,16,13,.40)"></div>' + top(W, 'Մեր ուսուցիչները') +
 dot(72, 808, 18, BRICK) +
 f'<div class="t h" style="left:72px;top:848px;font-size:76px;line-height:1.12">Յուրաքանչյուր<br>ուսուցիչ ունի<br>իր պատմությունը</div><div class="t" style="left:72px;top:1140px;font-size:27px;font-weight:400">Մեզ միավորում է յոգան բաց սրտով դասավանդելը</div>' + foot(W) + '</div>')
open(OUT + 'index.html', 'w').write('<!doctype html><html lang="hy"><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wdth,wght@62.5..100,100..900&family=Noto+Serif+Armenian:wdth,wght@62.5..100,300..700&display=swap"><style>' + CSS + '</style><main>' + P1 + C1 + C2 + C3 + P3 + '</main><script>document.fonts.ready.then(()=>{window.READY=true})</script></html>')
print('ok', OUT)
