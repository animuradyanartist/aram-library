# Cut a package's two full-size sheets into single 1080x1350 posts and make previews. usage: export.py <package folder>
import sys, os
from PIL import Image
P = sys.argv[1]; os.makedirs(P + '/posts', exist_ok=True)
g = Image.open(P + '/grid/sheet/t_0.jpg'); c = Image.open(P + '/carousel/sheet/t_0.jpg'); sx, sy, cx = g.width / 3, g.height / 3, c.width / 5
for k in range(9):
    r, cc = divmod(k, 3); g.crop((int(cc * sx), int(r * sy), int((cc + 1) * sx), int((r + 1) * sy))).resize((1080, 1350), Image.LANCZOS).save(f'{P}/posts/grid-{k+1:02d}.jpg', quality=92)
for k in range(5): c.crop((int(k * cx), 0, int((k + 1) * cx), c.height)).resize((1080, 1350), Image.LANCZOS).save(f'{P}/posts/carousel-{k+1}.jpg', quality=92)
g.resize((1296, 1620), Image.LANCZOS).save(P + '/grid.jpg', quality=88); c.resize((1920, 480), Image.LANCZOS).save(P + '/carousel.jpg', quality=88)
