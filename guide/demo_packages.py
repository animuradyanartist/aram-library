import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand_colours import roles
from apply_brand import apply
OUT = '/Users/animuradyan/project/Zarg-video/aram-library/guide/demo/full/'
B = {'restohub': roles('#1E5BFF', '#0F1B33', '#FFD23F'), 'nur': roles('#8E1B2E', '#F2C6A0', '#2E5D4B')}
for b, R in B.items():
    for pk in ('pk-playful', 'pk-earthy', 'pk-characters'): apply(pk, 'grid', R, OUT + b + '/' + pk, zoom=.4)
print('ok')
