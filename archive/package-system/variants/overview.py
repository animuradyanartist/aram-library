# overview.jpg = the 9-post grid with the carousel strip under it. usage: overview.py <package folder>
import sys
from PIL import Image
P = sys.argv[1]; g = Image.open(P + '/grid.jpg'); c = Image.open(P + '/carousel.jpg'); W = 1296; c2 = c.resize((W, int(c.height * W / c.width)))
o = Image.new('RGB', (W, g.height + c2.height + 12), '#1b1b1b'); o.paste(g, (0, 0)); o.paste(c2, (0, g.height + 12)); o.save(P + '/overview.jpg', quality=86)
