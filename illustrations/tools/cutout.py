# Textured (raster) packs: cut every character of a 2x2 sheet out of its flat background into a transparent PNG.
# usage: cutout.py <pack folder>   (reads sheets.txt; writes png/<name>.png at native size and png/thumb/<name>.webp)
import sys, os, json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
P = sys.argv[1]; OUT = os.path.join(P, 'png'); TH = os.path.join(OUT, 'thumb'); os.makedirs(TH, exist_ok=True); man = []
for line in open(os.path.join(P, 'sheets.txt')):
    f, *names = line.split(); im = Image.open(os.path.join(P, 'src', f)).convert('RGBA'); a = np.asarray(im).astype(float); H, W = a.shape[:2]; rgb = a[..., :3]
    if (a[..., 3] < 20).mean() > 0.15: alpha = a[..., 3] / 255; mode = 'alpha'
    else:
        bg = np.median(np.concatenate([rgb[:30, :30].reshape(-1, 3), rgb[-30:, -30:].reshape(-1, 3), rgb[:30, -30:].reshape(-1, 3), rgb[-30:, :30].reshape(-1, 3)]), axis=0)
        d = np.linalg.norm(rgb - bg, axis=2); ds = ndi.gaussian_filter(d, 1.2)   # smoothed, so grain does not punch holes
        lab, n = ndi.label(ds < 15); edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])); outer = np.isin(lab, edge[edge > 0])
        # background trapped inside the figure (between an arm and the body): very close to the key colour and flat
        flat = ndi.uniform_filter(d, 9) < 7; l2, n2 = ndi.label(flat & ~outer); big = np.flatnonzero(ndi.sum(flat, l2, range(1, n2 + 1)) > 350) + 1
        hole = ndi.binary_dilation(np.isin(l2, big), iterations=5) & (ds < 15); outer = ndi.binary_closing(outer | hole, iterations=1); soft = np.clip((d - 9) / 16, 0, 1)
        alpha = np.where(outer, 0, np.where(ndi.binary_dilation(outer, iterations=3), soft, 1.0)); alpha = ndi.gaussian_filter(alpha, 0.6)
        af = np.clip(alpha, .08, 1)[..., None]; rgb = np.where((alpha > 0)[..., None] & (alpha < 1)[..., None], np.clip((rgb - (1 - af) * bg) / af, 0, 255), rgb); mode = 'key ' + '#%02X%02X%02X' % tuple(int(v) for v in bg)
    lab, nl = ndi.label(ndi.binary_dilation(alpha > 0.5, iterations=14)); cm = ndi.center_of_mass(lab > 0, lab, range(1, nl + 1)); sz = ndi.sum(alpha > 0.5, lab, range(1, nl + 1))
    for k, name in enumerate(names):
        r, c = divmod(k, 2); mine = [i + 1 for i, (cy, cx) in enumerate(cm) if int(cy >= H / 2) == r and int(cx >= W / 2) == c and sz[i] > 250]
        m = np.isin(lab, mine); ys, xs = np.where(m & (alpha > 0.5)); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        side = int(max(y1 - y0, x1 - x0) * 1.08); cy, cx = (y0 + y1) // 2, (x0 + x1) // 2; out = np.zeros((side, side, 4), 'uint8')
        sy0, sx0 = cy - side // 2, cx - side // 2; yy0, yy1, xx0, xx1 = max(sy0, 0), min(sy0 + side, H), max(sx0, 0), min(sx0 + side, W)
        al = np.where(m, alpha, 0)
        out[yy0 - sy0:yy1 - sy0, xx0 - sx0:xx1 - sx0, :3] = rgb[yy0:yy1, xx0:xx1].astype('uint8'); out[yy0 - sy0:yy1 - sy0, xx0 - sx0:xx1 - sx0, 3] = (al[yy0:yy1, xx0:xx1] * 255).astype('uint8')
        img = Image.fromarray(out); img.save(os.path.join(OUT, name + '.png'), optimize=True); img.resize((440, 440), Image.LANCZOS).save(os.path.join(TH, name + '.webp'), quality=82)
        man.append(dict(name=name, file=f'png/{name}.png', thumb=f'png/thumb/{name}.webp', px=side, sheet=f)); print(name, side, mode)
json.dump(man, open(os.path.join(P, 'manifest.json'), 'w'), indent=1); print(len(man), 'characters')
