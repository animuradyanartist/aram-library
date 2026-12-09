# Turn every generated sheet of a pack into clean two-layer SVGs (accent + ink, colours as CSS variables, no background).
# usage: pack.py <pack folder>   — reads <pack>/sheets.txt: one line per sheet, "sheet-02.png name1 name2 name3 name4" ("-" skips a drawing)
import sys, os, re, json, numpy as np, vtracer
from PIL import Image
from scipy import ndimage as ndi
P = sys.argv[1]; OUT = os.path.join(P, 'svg'); TMP = os.path.join(P, 'tmp'); os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
BG = np.array([248, 240, 232.])
def hexc(c): return '#%02X%02X%02X' % tuple(int(round(v)) for v in c)
def trace(mask, tag):
    p = os.path.join(TMP, tag + '.png'); s = os.path.join(TMP, tag + '.svg')
    Image.fromarray(np.where(mask, 0, 255).astype('uint8')).save(p)
    vtracer.convert_image_to_svg_py(p, s, colormode='binary', mode='spline', filter_speckle=12, corner_threshold=70, length_threshold=5.0, splice_threshold=45, path_precision=1)
    r = re.findall(r'<path[^>]*?d="([^"]+)"[^>]*?transform="([^"]+)"', open(s).read()); os.remove(p); os.remove(s); return r
items = []
for line in open(os.path.join(P, 'sheets.txt')):
    f, *names = line.split()
    im = Image.open(os.path.join(P, 'src', f)).convert('RGBA'); flat = Image.new('RGBA', im.size, tuple(int(v) for v in BG) + (255,)); flat.alpha_composite(im); im = flat.convert('RGB')
    a0 = np.asarray(im).astype(float); H, W = a0.shape[:2]
    bg = np.median(np.concatenate([a0[:30, :30].reshape(-1, 3), a0[-30:, -30:].reshape(-1, 3), a0[:30, -30:].reshape(-1, 3), a0[-30:, :30].reshape(-1, 3)]), axis=0)
    lab, nl = ndi.label(ndi.binary_dilation(np.linalg.norm(a0 - bg, axis=2) > 28, iterations=22))
    cm = ndi.center_of_mass(lab > 0, lab, range(1, nl + 1)); sizes = ndi.sum(lab > 0, lab, range(1, nl + 1))
    for k, name in enumerate(names):
        if name == '-': continue
        r, c = divmod(k, 2); mine = [i + 1 for i, (cy, cx) in enumerate(cm) if int(cy >= H / 2) == r and int(cx >= W / 2) == c and sizes[i] > 3000]
        m = np.isin(lab, mine); ys, xs = np.where(m); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        crop = a0[y0:y1, x0:x1].copy(); crop[~m[y0:y1, x0:x1]] = bg
        cell = Image.fromarray(crop.astype('uint8')); cell = cell.resize((cell.width * 2, cell.height * 2), Image.LANCZOS); a = np.asarray(cell).astype(float)
        lum = a @ np.array([.299, .587, .114]); ink_c = np.median(a[lum < np.percentile(lum, 1.5)], axis=0)
        d = ink_c - bg; t = np.clip(((a - bg) @ d) / (d @ d), 0, 1); off = np.linalg.norm(a - (bg + t[..., None] * d), axis=2)
        acc = ndi.binary_closing(ndi.binary_opening(off > 38, iterations=3), iterations=3)
        core = ndi.binary_erosion(acc, iterations=4); acc_c = np.median(a[core], axis=0) if core.any() else bg
        ink = ndi.binary_closing((t > 0.5) & (off < 60), iterations=1); acc = ndi.binary_dilation(acc, iterations=3) & ~ink
        thick = 2 * ink.sum() / max(1, (ink & ~ndi.binary_erosion(ink)).sum())
        ys, xs = np.where(ink | acc); bx = (xs.min(), xs.max(), ys.min(), ys.max())
        items.append(dict(name=name, sheet=f, ink=hexc(ink_c), accent=hexc(acc_c), thick=float(thick), box=[int(v) for v in bx], acc=trace(acc, name + '-a'), inkp=trace(ink, name + '-i')))
        print(name, f, hexc(acc_c), round(thick, 1))
# even line weight: every drawing is framed so the line is the same share of the frame (never tighter than 8% margin)
ratio = np.median([it['thick'] / (max(it['box'][1] - it['box'][0], it['box'][3] - it['box'][2]) * 1.16) for it in items])
INK = '#33235C'; g = lambda paths: ''.join(f'<path d="{d_}" transform="{tr}"/>' for d_, tr in paths); man = []
for it in items:
    x0, x1, y0, y1 = it['box']; side = max(max(x1 - x0, y1 - y0) * 1.16, it['thick'] / ratio); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{cx - side/2:.0f} {cy - side/2:.0f} {side:.0f} {side:.0f}" style="--ink:{INK};--accent:{it["accent"]}">'
           f'<g fill="var(--accent)">{g(it["acc"])}</g><g fill="var(--ink)" fill-rule="evenodd">{g(it["inkp"])}</g></svg>')
    open(os.path.join(OUT, it['name'] + '.svg'), 'w').write(svg); man.append(dict(name=it['name'], file=f'svg/{it["name"]}.svg', accent=it['accent'], ink=INK, line_share=round(it['thick'] / side, 4), kb=round(len(svg) / 1024, 1)))
json.dump(man, open(os.path.join(P, 'manifest.json'), 'w'), indent=1, ensure_ascii=False); print(len(man), 'drawings; line share', round(float(ratio), 4), 'min', min(m['line_share'] for m in man), 'max', max(m['line_share'] for m in man))
