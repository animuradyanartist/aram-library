# Build every package in every colour group: groups/g<N>/<package>/<part>/index.html (parts: the 20-template set where a package has one, else grid + carousel).
import os, sys, shutil, json
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path.insert(0, A + 'guide')
import apply_brand
from colour_groups import GROUPS, group
# Only finished packages (a full 20-template set) get colour versions; add a package here when its set is done (owner, 2026-11-28).
PARTS = {'pk-premium-frames': ['set'], 'pk-playful': ['set'], 'pk-clean-line': ['set'], 'pk-earthy': ['set'], 'pk-characters': ['set']}
if __name__ == '__main__':
    pkonly = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None; args = [x for x in sys.argv[1:] if x.isdigit()]
    only = [int(x) for x in args] or range(1, len(GROUPS) + 1)
    for gi in only:
        R = group(gi - 1); G = f'{A}groups/g{gi}/'
        if not pkonly: shutil.rmtree(G, ignore_errors=True)
        os.makedirs(G, exist_ok=True)
        json.dump(dict(name=GROUPS[gi - 1][0], **R), open(G + 'group.json', 'w'), ensure_ascii=False, indent=1)
        for pk, parts in PARTS.items():
            if pkonly and pk != pkonly: continue
            for part in parts: apply_brand.apply(pk, part, R, f'{G}{pk}/{part}', zoom=1)
        print('g%d applied' % gi)
