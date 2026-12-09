# Proof sheet: eight drawings of every pack, as drawn and in three brands.
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand_colours import roles
import recolour
from PIL import Image
L = '/Users/animuradyan/project/Zarg-video/aram-library/'; OUT = L + 'guide/demo/recolour/'
BR = [('ինչպես նկարված է', None), ('Նուռ', roles('#8E1B2E', '#F2C6A0', '#2E5D4B')), ('RestoHub', roles('#1E5BFF', '#0F1B33', '#FFD23F')), ('Սև սուրճ', roles('#2B2B2B', '#C9A36B', '#E8E1D5'))]
PICK = {'hf-a': ['coffee', 'gift', 'calendar', 'delivery', 'thumbs-up', 'bell', 'location', 'card'], 'hf-b': ['hello', 'shopping', 'love', 'coffee', 'gift', 'delivery', 'idea', 'checklist'],
        'hf-c': ['barista', 'florist', 'hairdresser', 'courier', 'payment', 'gift', 'support', 'doctor'], 'hf-e': ['coffee-hug', 'burger', 'cart', 'scooter', 'yoga', 'laptop', 'megaphone', 'balloons'],
        'hf-d': ['barista', 'florist', 'doctor', 'courier', 'hairdresser', 'waiter', 'teacher', 'customer']}
for pack, names in PICK.items():
    d = OUT + pack; os.makedirs(d, exist_ok=True); rows = ''
    for bi, (bname, R) in enumerate(BR):
        tile = '#F4F1EA' if R is None else R['light']; cells = ''
        for n in names:
            if pack == 'hf-d':
                im = Image.open(f'{L}illustrations/hf-d/png/{n}.png').resize((420, 420), Image.LANCZOS)
                if R: im = recolour.png(im, R)
                fn = f'{n}-{bi}.png'; im.save(d + '/' + fn); cells += f'<div style="background:{tile}"><img src="/@film/{fn}"></div>'
            else:
                s = open(f'{L}illustrations/{pack}/svg/{n}.svg').read()
                if R: s = recolour.svg(s, pack, R, accent='bright' if pack == 'hf-a' and names.index(n) % 2 else 'strong')
                cells += f'<div style="background:{tile}">{s}</div>'
        rows += f'<h2>{bname}</h2><section>{cells}</section>'
    open(d + '/index.html', 'w').write('<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wght@700&display=swap"><style>html,body{margin:0;background:#1b1b1b;font-family:"Noto Sans Armenian",system-ui}h2{margin:0;padding:10px 16px 6px;color:#eee;font-size:20px}section{display:grid;grid-template-columns:repeat(8,1fr)}section div{aspect-ratio:1}svg,img{width:100%;height:100%;display:block}</style>' + rows + '<script>window.DUR=1;window.render=()=>{};document.fonts.ready.then(()=>Promise.all([...document.images].map(i=>i.decode().catch(()=>{})))).then(()=>{window.READY=true})</script>')
print('ok')
