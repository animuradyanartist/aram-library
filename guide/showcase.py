# The showcase the owner asked for (2026-11-29): each finished package as its 9 best templates in a 3x3 grid, in its own colours and in the
# seven colour groups, so the library page can switch colours on click. Zarg will show packages the same way; the library keeps every variant.
import os, sys, json
from PIL import Image
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path.insert(0, A + 'guide')
from colour_groups import GROUPS
# 9 template numbers per package, laid out so that forms (photo / illustration / simple) and field colours never touch
BEST = {
 'pk-premium-frames': ('Պրեմիում շրջանակներ', 'Noto Sans Armenian · լուսանկարներ և գունավոր կերպարներ', [1, 8, 14, 10, 19, 7, 17, 2, 11], ['#0F2E2A', '#B8F070', '#A9C7A0', '#F3EBDD']),
 'pk-playful':        ('Խաղային', 'ArmBahamas · մարդիկ և մեծ առարկաներ', [1, 8, 16, 12, 19, 3, 15, 7, 11], ['#027963', '#FE5417', '#FDAAB8', '#0B9BDA']),
 'pk-clean-line':     ('Մաքուր գիծ', 'Bebas Neue · ձեռքեր դեմքով', [1, 8, 19, 13, 20, 3, 15, 5, 14], ['#33235C', '#FF5A3C', '#A9DCD9', '#FFC86B']),
 'pk-earthy':         ('Հողագույն', 'Armenian Olive · մարդիկ բարակ գծով', [1, 13, 19, 8, 17, 3, 15, 4, 10], ['#6B4423', '#C54F3C', '#9CAA80', '#F6E9D8']),
 'pk-characters':     ('Կերպարներով', 'Artsakh · հատիկավոր կերպարներ', [1, 8, 19, 11, 16, 3, 15, 5, 14], ['#21343A', '#E9B03A', '#F08A6B', '#3F6FA8']),
 'pk-editorial':      ('Նուրբ', 'ձեռագիր + նեղ սերիֆ · մշակված լուսանկարներ', [1, 8, 14, 10, 16, 2, 17, 3, 13], ['#131C15', '#6C8C6C', '#E9E4C6', '#F6F3EC']),
}
if __name__ == '__main__':
    out = A + 'var/pick/'; os.makedirs(out, exist_ok=True); W, H, G = 360, 450, 6; meta = []
    for pk, (name, sub, nums, own) in BEST.items():
        opts = [dict(key='0', name='Փաթեթի գույները', sw=own)] + [dict(key=str(i + 1), name=g[0].split('·')[1].strip(), sw=[g[2][3], g[2][4], g[2][2], g[2][0]]) for i, g in enumerate(GROUPS)]
        for o in opts:
            folder = A + f'variants/{pk}/templates/' if o['key'] == '0' else A + f'groups/g{o["key"]}/{pk}/posts/'; files = sorted(os.listdir(folder)); im = Image.new('RGB', (3 * W + 2 * G, 3 * H + 2 * G), '#FFFFFF')
            for k, n in enumerate(nums):
                f = next(x for x in files if x.startswith('%02d-' % n)); im.paste(Image.open(folder + f).resize((W, H), Image.LANCZOS), ((k % 3) * (W + G), (k // 3) * (H + G)))
            im.save(out + f'{pk}-{o["key"]}.jpg', quality=86)
        meta.append(dict(id=pk, name=name, sub=sub, templates=nums, options=opts))
    json.dump(meta, open(A + 'guide/showcase.json', 'w'), ensure_ascii=False, indent=1); print('ok', len(os.listdir(out)), 'images')
