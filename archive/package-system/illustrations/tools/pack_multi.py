# Multi-colour version of pack.py: flat colour shapes (body, props) + one ink line layer.
# Each drawing becomes an SVG with layers --c1 (largest colour, the body), --c2, --c3… and --ink, no background.
# usage: pack_multi.py <pack folder>   (reads <pack>/sheets.txt like pack.py)
import sys, os, re, json, numpy as np, vtracer
from PIL import Image
from scipy import ndimage as ndi
from scipy.cluster.vq import kmeans2
P = sys.argv[1]; OUT = os.path.join(P, 'svg'); TMP = os.path.join(P, 'tmp'); os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
E = os.environ; BG = tuple(int(E.get('BGCOL', 'EFE9DA')[i:i+2], 16) for i in (0, 2, 4)); K = int(E.get('K', 6)); MERGE = float(E.get('MERGE', 48)); INKHEX = E.get('INK', '#1E2530'); SAT = float(E.get('SAT', 55))
def hexc(c): return '#%02X%02X%02X' % tuple(int(round(v)) for v in c)
def trace(mask, tag):
    p = os.path.join(TMP, tag + '.png'); s = os.path.join(TMP, tag + '.svg')
    Image.fromarray(np.where(mask, 0, 255).astype('uint8')).save(p)
    vtracer.convert_image_to_svg_py(p, s, colormode='binary', mode='spline', filter_speckle=12, corner_threshold=70, length_threshold=5.0, splice_threshold=45, path_precision=1)
    r = re.findall(r'<path[^>]*?d="([^"]+)"[^>]*?transform="([^"]+)"', open(s).read()); os.remove(p); os.remove(s); return r
items = []; rng = np.random.default_rng(1)
for line in open(os.path.join(P, 'sheets.txt')):
    f, *names = line.split()
    im = Image.open(os.path.join(P, 'src', f)).convert('RGBA'); flat = Image.new('RGBA', im.size, BG + (255,)); flat.alpha_composite(im); a0 = np.asarray(flat.convert('RGB')).astype(float); H, W = a0.shape[:2]
    bg = np.median(np.concatenate([a0[:30, :30].reshape(-1, 3), a0[-30:, -30:].reshape(-1, 3), a0[:30, -30:].reshape(-1, 3), a0[-30:, :30].reshape(-1, 3)]), axis=0)
    DIL = int(E.get('DIL', 22)); lab, nl = ndi.label(ndi.binary_dilation(np.linalg.norm(a0 - bg, axis=2) > 28, iterations=DIL))
    cm = ndi.center_of_mass(lab > 0, lab, range(1, nl + 1)); sizes = ndi.sum(lab > 0, lab, range(1, nl + 1))
    for k, name in enumerate(names):
        if name == '-': continue
        r, c = divmod(k, 2); mine = [i + 1 for i, (cy, cx) in enumerate(cm) if int(cy >= H / 2) == r and int(cx >= W / 2) == c and sizes[i] > (3000 if DIL > 10 else 120)]
        m = np.isin(lab, mine); ys, xs = np.where(m); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        crop = a0[y0:y1, x0:x1].copy(); crop[~m[y0:y1, x0:x1]] = bg
        cell = Image.fromarray(crop.astype('uint8')); cell = cell.resize((cell.width * 2, cell.height * 2), Image.LANCZOS); a = np.asarray(cell).astype(float)
        lum = a @ np.array([.299, .587, .114]); ink_c = np.median(a[lum <= np.percentile(lum, 1.0)], axis=0)
        cand = (np.linalg.norm(a - bg, axis=2) > (45 if SAT > 0 else 22)) & (np.linalg.norm(a - ink_c, axis=2) > 70) & ((a.max(2) - a.min(2)) >= SAT)
        if cand.sum() < 500: print('SKIP', name, f, 'no colour found'); continue
        pts = a[cand]; sub = pts[rng.choice(len(pts), min(len(pts), 40000), replace=False)]
        cen, lb = kmeans2(sub, K, minit='++', seed=3); cnt = np.bincount(lb, minlength=K); cols = []
        for i in np.argsort(-cnt):
            if cnt[i] < 0.004 * len(sub): continue
            if all(np.linalg.norm(cen[i] - q) > MERGE for q in cols): cols.append(cen[i])
        if E.get('SMOOTH'):
            # thin-line packs: (1) colour clusters that are only line edges (they vanish when opened) are folded into the ink,
            # (2) every other pixel gets the colour most of its neighbours have, ignoring ink, so no speckle and no gap under lines
            pal = np.array([bg, ink_c] + cols); near = np.linalg.norm(a[:, :, None, :] - pal[None, None], axis=3).argmin(2); keep = []; inkish = near == 1
            for j_, col in enumerate(cols):
                raw = near == j_ + 2; frac = ndi.binary_opening(raw, iterations=4).sum() / max(1, raw.sum())
                if frac < 0.45 and (col @ np.array([.299, .587, .114])) < 150: inkish |= raw
                elif frac >= 0.2: keep.append(col)
            cols = keep; ink = ndi.binary_closing(inkish, iterations=1)
            pal = np.array([bg] + cols); near = np.linalg.norm(a[:, :, None, :] - pal[None, None], axis=3).argmin(2); w = (~ink).astype(float)
            def vote(sig):
                den = ndi.gaussian_filter(w, sig) + 1e-6
                return np.stack([ndi.gaussian_filter((near == q) * w, sig) / den for q in range(len(pal))], 2).argmax(2)
            cls = np.where(ink, vote(7.0), vote(2.2)); layers = []
            for j_, col in enumerate(cols):
                mk = ndi.binary_opening(cls == j_ + 1, iterations=1)
                if mk.sum() < 1200: continue
                er = ndi.binary_erosion(mk & ~ink, iterations=4); layers.append((int(mk.sum()), hexc(np.median(a[er], axis=0) if er.any() else col), mk))
        else:
            pal = np.array([bg, ink_c] + cols); dist = np.linalg.norm(a[:, :, None, :] - pal[None, None], axis=3); near = dist.argmin(2)
            ink = ndi.binary_closing(near == 1, iterations=1); layers = []
            for j, col in enumerate(cols):
                mk = ndi.binary_closing(ndi.binary_opening(near == j + 2, iterations=3), iterations=3)
                if mk.sum() < 1500: continue
                col = np.median(a[ndi.binary_erosion(mk, iterations=4)], axis=0) if ndi.binary_erosion(mk, iterations=4).any() else col
                mk = (ndi.binary_dilation(mk, iterations=2) & ~ink) | (ndi.binary_dilation(mk, iterations=10) & ink)   # run the colour under the line so no gap shows
                layers.append((int(mk.sum()), hexc(col), mk))
        layers.sort(key=lambda t: -t[0]); thick = 2 * ink.sum() / max(1, (ink & ~ndi.binary_erosion(ink)).sum())
        allm = ink.copy()
        for _, _, mk in layers: allm |= mk
        ys, xs = np.where(allm)
        items.append(dict(name=name, thick=float(thick), box=[int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())], cols=[h for _, h, _ in layers],
                          lay=[trace(mk, f'{name}-c{i}') for i, (_, _, mk) in enumerate(layers)], inkp=trace(ink, name + '-i'), ink=hexc(ink_c)))
        print(name, f, [h for _, h, _ in layers], round(thick, 1))
ratio = np.median([it['thick'] / (max(it['box'][1] - it['box'][0], it['box'][3] - it['box'][2]) * 1.14) for it in items])
INK = INKHEX; g = lambda paths: ''.join(f'<path d="{d_}" transform="{tr}"/>' for d_, tr in paths); man = []
for it in items:
    x0, x1, y0, y1 = it['box']; side = min(max(max(x1 - x0, y1 - y0) * 1.14, it['thick'] / ratio), max(x1 - x0, y1 - y0) * float(E.get('MAXPAD', 9))); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    var = ';'.join([f'--ink:{INK}'] + [f'--c{i+1}:{h}' for i, h in enumerate(it['cols'])])
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{cx - side/2:.0f} {cy - side/2:.0f} {side:.0f} {side:.0f}" style="{var}">'
           + ''.join(f'<g fill="var(--c{i+1})">{g(p)}</g>' for i, p in enumerate(it['lay'])) + f'<g fill="var(--ink)" fill-rule="evenodd">{g(it["inkp"])}</g></svg>')
    open(os.path.join(OUT, it['name'] + '.svg'), 'w').write(svg); man.append(dict(name=it['name'], file=f'svg/{it["name"]}.svg', colours=it['cols'], ink=INK, line_share=round(it['thick'] / side, 4), kb=round(len(svg) / 1024, 1)))
json.dump(man, open(os.path.join(P, 'manifest.json'), 'w'), indent=1, ensure_ascii=False); print(len(man), 'drawings; line share', round(float(ratio), 4), min(m['line_share'] for m in man), max(m['line_share'] for m in man))
