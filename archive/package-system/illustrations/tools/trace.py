# Turn a generated sheet (N x N illustrations on one flat background) into clean two-layer SVGs.
# Layers: accent (flat colour shape) and ink (the line). No background, so each SVG sits on any colour,
# and both colours are CSS variables (--ink, --accent) so they can be changed without redrawing.
# usage: trace.py sheet.png outdir name1 name2 name3 name4   (row by row; grid size = sqrt of the count)
import sys, os, re, math, numpy as np, vtracer
from PIL import Image
from scipy import ndimage as ndi
src, out, names = sys.argv[1], sys.argv[2], sys.argv[3:]
n = int(round(math.sqrt(len(names)))); tmp = os.path.join(os.path.dirname(out.rstrip('/')), 'tmp'); os.makedirs(tmp, exist_ok=True); os.makedirs(out, exist_ok=True)
im = Image.open(src).convert('RGB'); W, H = im.size
def hexc(c): return '#%02X%02X%02X' % tuple(int(round(v)) for v in c)
def trace(mask, tag):
    p = os.path.join(tmp, tag + '.png'); s = os.path.join(tmp, tag + '.svg')
    Image.fromarray(np.where(mask, 0, 255).astype('uint8')).save(p)
    vtracer.convert_image_to_svg_py(p, s, colormode='binary', mode='spline', filter_speckle=12, corner_threshold=70, length_threshold=5.0, splice_threshold=45, path_precision=1)
    return re.findall(r'<path[^>]*?d="([^"]+)"[^>]*?transform="([^"]+)"', open(s).read())
for k, name in enumerate(names):
    r, c = divmod(k, n); cell = im.crop((c * W // n, r * H // n, (c + 1) * W // n, (r + 1) * H // n))
    cell = cell.resize((cell.width * 2, cell.height * 2), Image.LANCZOS); a = np.asarray(cell).astype(float)
    bg = np.median(np.concatenate([a[:40, :40].reshape(-1, 3), a[-40:, -40:].reshape(-1, 3), a[:40, -40:].reshape(-1, 3)]), axis=0)
    lum = a @ np.array([.299, .587, .114]); ink_c = np.median(a[lum < np.percentile(lum, 1.5)], axis=0)
    # distance from the bg–ink colour line: anti-aliased line edges lie on it, the accent colour does not
    d = ink_c - bg; t = np.clip(((a - bg) @ d) / (d @ d), 0, 1); off = np.linalg.norm(a - (bg + t[..., None] * d), axis=2)
    acc = ndi.binary_opening(off > 38, iterations=3); acc = ndi.binary_closing(acc, iterations=3)
    acc_c = np.median(a[ndi.binary_erosion(acc, iterations=4)], axis=0) if acc.any() else bg
    ink = (t > 0.5) & (off < 60); ink = ndi.binary_closing(ink, iterations=1)
    acc = ndi.binary_dilation(acc, iterations=3) & ~ink | (ndi.binary_dilation(acc, iterations=6) & ink & False)   # grow the accent under the line edge so no pale gap shows
    ys, xs = np.where(ink | acc); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); side = max(x1 - x0, y1 - y0) * 1.14
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; vb = f'{cx - side/2:.0f} {cy - side/2:.0f} {side:.0f} {side:.0f}'
    g = lambda paths: ''.join(f'<path d="{d_}" transform="{tr}"/>' for d_, tr in paths)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" style="--ink:{hexc(ink_c)};--accent:{hexc(acc_c)}">'
           f'<g fill="var(--accent)">{g(trace(acc, name + "-accent"))}</g><g fill="var(--ink)" fill-rule="evenodd">{g(trace(ink, name + "-ink"))}</g></svg>')
    open(os.path.join(out, name + '.svg'), 'w').write(svg); print(name, hexc(ink_c), hexc(acc_c), len(svg) // 1024, 'KB')
