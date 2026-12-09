# Proof for the guide: (1) two packages re-coloured for three invented brands, (2) one layout shown in six different looks.
import os, re, shutil, json, runpy, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand_colours import roles, MAPS
L = '/Users/animuradyan/project/Zarg-video/aram-library/'; V = L + 'variants/'; OUT = L + 'guide/demo/'
BRANDS = {'nur': ('Նուռ', '#8E1B2E', '#F2C6A0', '#2E5D4B'), 'lazur': ('Լազուր', '#1F4E9E', '#FFD166', '#EF5B5B'), 'sev-surch': ('Սև սուրճ', '#2B2B2B', '#C9A36B', '#E8E1D5')}
report = {}
for bid, (bname, p, s, a) in BRANDS.items():
    R = roles(p, s, a); report[bid] = dict(name=bname, brand=[p, s, a], roles={k: v for k, v in R.items() if k != '_checks'}, contrast=R['_checks'])
    for pk in ('pk-clean-line', 'pk-premium-frames'):
        src = V + pk + '/grid'; dst = OUT + bid + '/' + pk; shutil.rmtree(dst, ignore_errors=True); shutil.copytree(src, dst, ignore=shutil.ignore_patterns('sheet'))
        h = open(dst + '/index.html').read()
        for old, role in MAPS[pk].items(): h = re.sub(re.escape(old), '§' + role + '§', h, flags=re.I)
        for role, col in R.items():
            if role != '_checks': h = h.replace('§' + role + '§', col)
        h = h.replace('zoom:1;', 'zoom:.4;'); open(dst + '/index.html', 'w').write(h)
json.dump(report, open(OUT + 'brands.json', 'w'), ensure_ascii=False, indent=1)
# ---- one layout, six looks (brand "Լազուր"): rotate the colourway, the illustration and the side it sits on ----
ns = runpy.run_path(V + 'build.py'); a, page, c2 = ns['a'], ns['page'], ns['c2']
R = roles(*BRANDS['lazur'][1:]); D, Li, So, St, Br = R['dark'], R['light'], R['soft'], R['strong'], R['bright']
ways = [(So, D, St, D), (St, Li, D, Li), (D, Li, Br, Li), (Li, D, St, D), (Br, D, Li, D), (So, D, Br, D)]   # field, text, accent blob, line colour
illos = ['delivery', 'gift', 'location', 'bell', 'card', 'calendar']; heads = ['Առաքում<br>նույն օրը', 'Փաթեթավորում<br>անվճար', 'Ամբողջ<br>Հայաստանում', 'Նոր ապրանք<br>ամեն ուրբաթ', 'Վճարիր<br>քարտով', 'Ընտրիր<br>քո օրը']
posts = []
for k, ((bg, fg, acc, ink), il, hd) in enumerate(zip(ways, illos, heads)):
    x = 250 if k % 2 == 0 else 420; top = 110 if k % 3 != 2 else 150
    posts.append(f'<div class="p v2" style="background:{bg};color:{fg}"><div class="tag">ՕՐԻՆԱԿ · ՏԵՍՔ {k+1}</div>{a(il, x, top, 580, ink=ink, acc=acc)}<h1 style="left:72px;bottom:150px;font-size:170px">{hd}</h1><div class="b" style="left:72px;bottom:72px">Նույն դասավորությունը, ուրիշ տեսք</div></div>')
os.makedirs(OUT + 'variety', exist_ok=True)
vid = '../guide/demo/variety'; page(vid, ['bebas'], c2, posts, dict(name='variety'), cols=3, zoom=.5)
print(json.dumps({k: v['contrast'] for k, v in report.items()}, ensure_ascii=False, indent=1))
