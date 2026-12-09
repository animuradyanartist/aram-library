# How a finished package looks as an Instagram profile grid (owner, 2026-11-28): 18 posts, 3 columns, and no two neighbours
# (left-right or up-down) of the same kind (photo / illustration / simple) and, where possible, of the same field colour.
import os, sys, random
from PIL import Image
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
PACKS = {'pk-playful': ('orinak.srcharan', 'Օրինակ սրճարան'), 'pk-premium-frames': ('orinak.khanut', 'Օրինակ խանութ'), 'pk-clean-line': ('orinak.online', 'Օրինակ առցանց խանութ'), 'pk-earthy': ('orinak.srah', 'Օրինակ սրահ'), 'pk-characters': ('orinak.tsaghik', 'Օրինակ ծաղկի խանութ')}
def colour(path):
    im = Image.open(path).convert('RGB').resize((54, 68)); px = [im.getpixel(p) for p in ((3, 3), (50, 3), (3, 64), (50, 64), (27, 4), (3, 34))]
    return max(set(px), key=px.count) if len(set(px)) < 6 else px[0]
def far(a, b): return sum((x - y) ** 2 for x, y in zip(a, b)) > 60 ** 2
def arrange(folder, seed=3):
    files = sorted(f for f in os.listdir(folder) if f.endswith('.jpg')); pool = {k: [f for f in files if '-' + k + '-' in f] for k in ('photo', 'illustration', 'simple')}; col = {f: colour(folder + f) for f in files}
    kinds = ['photo', 'illustration', 'simple']; best = None
    for t in range(400):                                       # kinds follow a shifted pattern (never adjacent); colours are picked greedily with retries
        rng = random.Random(seed + t); P = {k: rng.sample(v, len(v)) for k, v in pool.items()}; grid = []; clash = 0
        for i in range(18):
            r, c = divmod(i, 3); k = kinds[(c + r) % 3]; nb = ([grid[i - 1]] if c > 0 else []) + ([grid[i - 3]] if r > 0 else [])
            pick = next((f for f in P[k] if all(far(col[f], col[n]) for n in nb)), None)
            if pick is None: pick = P[k][0]; clash += 1
            P[k].remove(pick); grid.append(pick)
        if best is None or clash < best[0]: best = (clash, grid)
        if clash == 0: break
    return best
def icon(d): return '<svg viewBox="0 0 24 24" width="62" height="62" fill="none" stroke="#111" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' + d + '</svg>'
BACK = icon('<path d="M15 5l-7 7 7 7"/>'); GRID = icon('<rect x="3" y="3" width="18" height="18" rx="1"/><path d="M9 3v18M15 3v18M3 9h18M3 15h18"/>'); REEL = icon('<rect x="3" y="3" width="18" height="18" rx="5"/><path d="M10 9l5 3-5 3z"/>')
TAG = icon('<rect x="3" y="4" width="18" height="17" rx="3"/><circle cx="12" cy="11" r="3"/><path d="M7 20c1-3 9-3 10 0"/>')
NAV = ''.join(icon(d) for d in ('<path d="M4 11l8-7 8 7v9h-5v-6H9v6H4z"/>', '<circle cx="11" cy="11" r="7"/><path d="M16 16l5 5"/>', '<rect x="3" y="3" width="18" height="18" rx="5"/><path d="M12 8v8M8 12h8"/>', '<rect x="3" y="3" width="18" height="18" rx="5"/><path d="M10 9l5 3-5 3z"/>', '<circle cx="12" cy="12" r="9"/>'))
CSS = ('html,body{margin:0;background:#fff;font-family:"Noto Sans Armenian",-apple-system,Helvetica,Arial,sans-serif;color:#111}.ph{width:1170px}.top{display:flex;justify-content:space-between;align-items:center;padding:54px 70px 20px;font-size:44px;font-weight:700}'
       '.bar{display:flex;align-items:center;justify-content:space-between;padding:34px 40px 30px}.bar b{font-size:50px;font-weight:700}.bar .f{border:3px solid #111;border-radius:22px;padding:18px 44px;font-size:40px;font-weight:700}'
       '.tabs{display:flex;border-bottom:2px solid #e4e4e4}.tabs div{flex:1;display:grid;place-items:center;padding:26px 0 30px}.tabs div:first-child{border-bottom:5px solid #111;margin-bottom:-2px}.tabs div:not(:first-child) svg{opacity:.45}'
       '.g{display:grid;grid-template-columns:repeat(3,1fr);gap:4px}.g img{width:100%;aspect-ratio:4/5;object-fit:cover;display:block}.nav{display:flex;justify-content:space-around;padding:40px 0 30px}.home{width:420px;height:14px;border-radius:9px;background:#111;margin:26px auto 28px}')
if __name__ == '__main__':
    for pk, (user, name) in PACKS.items():
        T = A + 'variants/' + pk + '/templates/'; clash, grid = arrange(T); out = A + 'variants/' + pk + '/feed/'; os.makedirs(out, exist_ok=True)
        tiles = ''.join('<img src="../templates/' + f + '">' for f in grid)
        html = ('<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wght@400;600;700&display=swap"><style>' + CSS + '</style>'
                '<div class="ph"><div class="top"><span>10:53</span><span style="font-size:30px;letter-spacing:.2em">●●●</span></div><div class="bar">' + BACK + '<b>' + user + '</b><span class="f">Հետևել</span></div>'
                '<div class="tabs"><div>' + GRID + '</div><div>' + REEL + '</div><div>' + TAG + '</div></div><div class="g">' + tiles + '</div><div class="nav">' + NAV + '</div><div class="home"></div></div>')
        open(out + 'index.html', 'w').write(html); open(out + 'order.txt', 'w').write('\n'.join(grid)); print(pk, 'colour clashes:', clash, [x[:2] for x in grid])
