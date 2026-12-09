# Cut a package's 20-template sheet (5 columns) into single posts. usage: export_set.py <package folder> <photo> <illustration> <simple>
import sys, os
from PIL import Image
P = sys.argv[1].rstrip('/') + '/'; counts = dict(zip(('photo', 'illustration', 'simple'), map(int, sys.argv[2:5]))); kinds = [k for k, n in counts.items() for _ in range(n)]
g = Image.open(P + 'set/sheet/t_0.jpg'); os.makedirs(P + 'templates', exist_ok=True); [os.remove(P + 'templates/' + f) for f in os.listdir(P + 'templates')]; n = dict.fromkeys(counts, 0)
for i, k in enumerate(kinds):
    r, c = divmod(i, 5); n[k] += 1; g.crop((c * 1080, r * 1350, (c + 1) * 1080, (r + 1) * 1350)).save(P + 'templates/%02d-%s-%d.jpg' % (i + 1, k, n[k]), quality=92)
g.resize((2700, 2700)).save(P + 'set.jpg', quality=86); Image.open(P + 'mix/sheet/t_0.jpg').resize((1296, 1620)).save(P + 'mix.jpg', quality=88)
