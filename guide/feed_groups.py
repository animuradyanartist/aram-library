# The Instagram-grid mockup of each finished package in each of the seven colour groups.
import os, sys
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path.insert(0, A + 'guide')
import feed_mockup as fm
from colour_groups import GROUPS
for gi in range(1, len(GROUPS) + 1):
    for pk, (user, name) in fm.PACKS.items():
        P = f'{A}groups/g{gi}/{pk}/'; clash, grid = fm.arrange(P + 'posts/'); os.makedirs(P + 'feed', exist_ok=True)
        tiles = ''.join('<img src="../posts/' + f + '">' for f in grid)
        html = ('<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wght@400;600;700&display=swap"><style>' + fm.CSS + '</style>'
                '<div class="ph"><div class="top"><span>10:53</span><span style="font-size:30px;letter-spacing:.2em">●●●</span></div><div class="bar">' + fm.BACK + '<b>' + user + '</b><span class="f">Հետևել</span></div>'
                '<div class="tabs"><div>' + fm.GRID + '</div><div>' + fm.REEL + '</div><div>' + fm.TAG + '</div></div><div class="g">' + tiles + '</div><div class="nav">' + fm.NAV + '</div><div class="home"></div></div>')
        open(P + 'feed/index.html', 'w').write(html); open(P + 'feed/order.txt', 'w').write('\n'.join(grid)); print(f'g{gi}', pk, 'colour clashes:', clash)
