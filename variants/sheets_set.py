# Views of a package's 20-template set: numbered sheet, per-kind sheets for the library page, optional strip of chosen posts.
# usage: sheets_set.py <package folder> <page prefix> <photo> <illustration> <simple> [numbers of changed posts...]
import sys, os
from PIL import Image, ImageDraw, ImageFont
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; P = sys.argv[1].rstrip('/') + '/'; pre = sys.argv[2]; n = list(map(int, sys.argv[3:6])); pick = list(map(int, sys.argv[6:]))
g = Image.open(P + 'set/sheet/t_0.jpg'); cell = lambda i, w=540, h=675: g.crop(((i % 5) * 1080, (i // 5) * 1350, (i % 5 + 1) * 1080, (i // 5 + 1) * 1350)).resize((w, h), Image.LANCZOS)
font = ImageFont.truetype(A + 'fonts/bebas.ttf', 64); w, h, gap, top = 540, 675, 16, 84; o = Image.new('RGB', (5 * w + 6 * gap, 4 * (h + top) + gap), '#1b1b1b'); d = ImageDraw.Draw(o)
for i in range(20):
    r, c = divmod(i, 5); x = gap + c * (w + gap); y = r * (h + top) + top; o.paste(cell(i), (x, y)); d.text((x + 4, y - 72), str(i + 1), font=font, fill='#FFFFFF')
o.save(P + 'set-numbered.jpg', quality=88); s = 0
for name, k in zip(('photo', 'illustration', 'simple'), n):
    cols = 4 if k > 6 else 3; t = [cell(i) for i in range(s, s + k)]; s += k; rows = -(-k // cols); o = Image.new('RGB', (540 * cols, 675 * rows), '#1b1b1b'); [o.paste(x, (540 * (j % cols), 675 * (j // cols))) for j, x in enumerate(t)]; o.save(A + 'var/' + pre + '-' + name + '.jpg', quality=86)
Image.open(P + 'mix.jpg').save(A + 'var/' + pre + '-mix.jpg', quality=86)
if pick:
    o = Image.new('RGB', (540 * len(pick), 675)); [o.paste(cell(i - 1), (540 * j, 0)) for j, i in enumerate(pick)]; o.save(P + 'changed.jpg', quality=90)
