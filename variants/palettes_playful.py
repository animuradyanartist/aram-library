# Colour combinations for the Playful package (owner, 2026-11-28: "7 combinations; show the colours first, build after").
# Every combination keeps the package's seven jobs: deep, hot, soft, warm, cream, cool, ink. Preview = four real posts of the set, recoloured.
import os, re, sys, json
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path.insert(0, A + 'guide'); from brand_colours import rgb, contrast
JOBS = ['deep', 'hot', 'soft', 'warm', 'cream', 'cool', 'ink']
ORIG = ['#027963', '#FE5417', '#FDAAB8', '#FEA665', '#FBE9D5', '#0B9BDA', '#111111']
PALETTES = [
 ('0 · Հիմա', ORIG),
 ('1 · Հատապտուղ և անանուխ', ['#5B2A86', '#FF4F79', '#C9F2D8', '#FFC857', '#FFF6EA', '#149C90', '#1A1423']),
 ('2 · Արևոտ ցիտրուս',       ['#1D3557', '#F77F00', '#FFE08A', '#F4A6A0', '#FFF8E7', '#2A9D8F', '#14213D']),
 ('3 · Կոնֆետ',              ['#3A0CA3', '#F72585', '#B8F2FF', '#FFD166', '#FFF7F0', '#2488D8', '#10002B']),
 ('4 · Այգի',                ['#2D6A4F', '#E76F51', '#D8F3DC', '#F4D35E', '#FAF3E3', '#6C9BD2', '#1B1B1B']),
 ('5 · Կակաո և դեղձ',        ['#6F1D1B', '#E4572E', '#FFD7BA', '#F2B880', '#FFF4E6', '#5B8E7D', '#2B1810']),
 ('6 · Օվկիանոս',            ['#05668D', '#FF6B35', '#BDE0FE', '#FFD23F', '#F7FFF7', '#00A896', '#0B132B']),
 ('7 · Յասաման և լայմ',      ['#2B2D42', '#EF476F', '#E0BBE4', '#D4F06B', '#FBF8F1', '#6A67CE', '#16161D']),
]
def nearest(c):
    r = rgb(c); return min(range(7), key=lambda i: sum((a - b) ** 2 for a, b in zip(rgb(ORIG[i]), r)))
def recolour(html, pal):
    return re.sub(r'#[0-9A-Fa-f]{6}', lambda m: pal[nearest(m.group(0))], html)
if __name__ == '__main__':
    P = A + 'variants/pk-playful/'; h = open(P + 'set/index.html').read(); a, b = h.index('<main>'), h.index('</main>'); posts = re.split(r'(?=<div class="p v)', h[a:b])[1:]
    style = re.search(r'<style>(.*?)</style>', h, re.S).group(1); style = re.sub(r'main\{[^}]*\}', '', style, 1); pick = [7, 8, 15, 0, 18]
    rows = ''
    for name, pal in PALETTES:
        sw = ''.join(f'<div style="background:{c};color:{pal[6] if contrast(pal[6], c) > contrast(pal[4], c) else pal[4]}"><b>{j}</b><span>{c}</span></div>' for j, c in zip(JOBS, pal))
        chk = min(contrast(pal[4], pal[0]), contrast(pal[4], pal[1]), contrast(pal[4], pal[5]), contrast(pal[6], pal[2]), contrast(pal[6], pal[3]), contrast(pal[6], pal[4]))
        rows += f'<section><h2>{name}<small>ամենացածր կոնտրաստը՝ {chk:.1f}</small></h2><div class="row"><div class="swp">{sw}</div><div class="posts">' + ''.join(f'<div class="cell">{recolour(posts[i], pal)}</div>' for i in pick) + '</div></div></section>'
    page = ('<!doctype html><html lang="hy"><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wght@400;600;700;800&display=swap"><style>' + style +
            'html,body{margin:0;background:#1b1b1b;color:#fff;font-family:"Noto Sans Armenian",sans-serif}section{padding:26px 30px 8px}h2{margin:0 0 14px;font-size:34px;font-weight:800}h2 small{font-size:18px;font-weight:600;opacity:.6;margin-left:18px}'
            '.row{display:flex;gap:22px;align-items:flex-start}.swp{flex:0 0 230px;border-radius:18px;overflow:hidden}.swp div{height:60.3px;display:flex;justify-content:space-between;align-items:center;padding:0 16px;font-size:17px}.swp span{font-family:monospace;font-size:15px}'
            '.posts{display:flex;gap:14px}.cell{width:337.5px;height:422px;overflow:hidden;border-radius:10px}.cell>.p{zoom:.3125}</style>' + rows + '</html>')
    os.makedirs(P + 'palettes', exist_ok=True); open(P + 'palettes/index.html', 'w').write(page); json.dump([dict(name=n, **dict(zip(JOBS, p))) for n, p in PALETTES], open(P + 'palettes/palettes.json', 'w'), ensure_ascii=False, indent=1); print('ok')
