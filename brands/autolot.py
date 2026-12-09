# AutoLot.am (instagram.com/autolot.am): trial posts, ONE from each of the six packages, with the brand's own content (owner, 2026-12-05).
# Facts only from the public profile and captions as read on 2026-12-05: "Copart + IAAI = Autolot.am"; cars from US auctions on one site;
# the full cost of the car in Armenia: auction, shipping, customs clearance, "clear and transparent"; "calculate the price in Armenia";
# their own question post "Mercedes, Audi or BMW: which would you choose?". No prices, no phone number, no dates.
# No photos: the library has no car photos and the brand's own were not downloaded. Font stays the package's; only colours come from the brand:
# navy and orange are read from the profile's posts; soft, bright and pop are tints made here.
import os, re, sys, shutil, json
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path.insert(0, L + 'guide')
import apply_brand
OUT = L + 'brands/autolot/'
R = dict(dark='#011A43', light='#FFFFFF', soft='#DCE5F4', strong='#F8670E', bright='#FF8A3D', pop='#1E4FA8')
# package -> (template number, spec, name)
POSTS = {
 'pk-clean-line': (14, 'illustration-cars-from-usa', dict(pic=('hf-a', 'car-key'), t=[('ԱՌԱՔՈՒՄ', 'ԱՃՈՒՐԴ'), ('Ամբողջ', 'Մեքենաներ'), ('Հայաստանում', 'ԱՄՆ-ից'), ('Մարզեր՝ 2–3 օրում', 'Copart և IAAI՝ մեկ կայքում')])),
 'pk-premium-frames': (17, 'simple-full-cost', dict(t=[('Ամեն ինչ', 'Բոլոր ծախսերը'), ('մեկ տեղում', 'մեկ տեղում'), ('Մեր շաբաթը՝ երեք թվով', 'Մեքենայի ամբողջական արժեքը Հայաստանում'),
    ('Նոր ապրանք', 'Աճուրդ'), ('24', '01'), ('Նոր գույն', 'Բեռնափոխադրում'), ('+3', '02'), ('Առաքում', 'Մաքսազերծում'), ('2 օր', '03'), ('Օրինակ թվեր', 'autolot.am')],
    raw=[('top:210px;font-size:96px', 'top:222px;font-size:84px')])),
 'pk-playful': (17, 'simple-which-would-you-choose', dict(t=[('Այստեղ սուրճը', 'Մերսեդես,'), ('միշտ ժպիտով', 'Աուդի, թե ԲՄՎ՝'), ('է գալիս', 'ո՞րը կընտրեիր'), ('Մեր հյուրի խոսքը', 'Գրիր մեկնաբանություններում'), ('Օրինակ կարծիք', 'autolot.am')],
    raw=[('background:#0B9BDA;color:#FBE9D5', 'background:#027963;color:#FBE9D5')])),
 'pk-earthy': (18, 'simple-how-to-order', dict(t=[('ԻՆՉՊԵՍ ԳՐԱՆՑՎԵԼ', 'ԻՆՉՊԵՍ ՊԱՏՎԻՐԵԼ'), ('Գրիր մեզ', 'Ընտրիր մեքենան'), ('Instagram-ով կամ Telegram-ով', 'Copart և IAAI աճուրդներից'),
    ('Ընտրիր ժամը', 'Հաշվիր գինը'), ('Կառաջարկենք ազատ ժամերը', 'Ամբողջ արժեքը Հայաստանում'), ('Արի', 'Գրիր մեզ'), ('Սպասում ենք քեզ', 'Instagram-ով կամ autolot.am կայքում')],
    raw=[('color:#C54F3C', 'color:#9CAA80'), ('font-size:76px', 'font-size:64px')])),
 'pk-characters': (9, 'character-your-new-car', dict(t=[('Բաց ենք', 'Ձեր նոր'), ('ամեն օր', 'մեքենան'), ('9:00 – 21:00', 'ԱՄՆ աճուրդից'), ('Օրինակ բրենդ', 'autolot.am')])),
}
def new_svg(old_block, pack, name):   # clean line keeps the old tag's colour variables
    s = open(f'{L}illustrations/{pack}/svg/{name}.svg').read(); old_tag = re.match(r'<svg[^>]*>', old_block).group(0); new_tag = re.match(r'<svg[^>]*>', s).group(0)
    return re.sub(r'viewBox="[^"]*"', re.search(r'viewBox="[^"]*"', new_tag).group(0), old_tag) + s[len(new_tag):].strip()
os.makedirs(OUT + 'posts', exist_ok=True); json.dump(R, open(OUT + 'group.json', 'w'))
for PK, (n, name, sp) in POSTS.items():
    SRC = OUT + 'src/'; d = SRC + PK + '/set'; shutil.rmtree(SRC + PK, ignore_errors=True); shutil.copytree(L + 'variants/' + PK + '/set', d, ignore=shutil.ignore_patterns('sheet', '*.jpg'))
    h = open(d + '/index.html').read(); a, b = h.index('<main>'), h.index('</main>'); head, *posts = re.split(r'(?=<div class="p v)', h[a:b]); post = posts[n - 1]
    svgs = []; post = re.sub(r'<svg class="il".*?</svg>', lambda m: (svgs.append(m.group(0)), f'§{len(svgs)-1}§')[1], post, flags=re.S)
    if 'pic' in sp: assert len(svgs) == 1; svgs[0] = new_svg(svgs[0], *sp['pic'])
    for old, new in sp.get('raw', []): assert old in post, (PK, old); post = post.replace(old, new)
    for old, new in sp['t']:
        post, k = re.subn(r'>(\s*)' + re.escape(old) + r'(\s*)<', lambda m: '>' + m.group(1) + new + m.group(2) + '<', post, count=1); assert k, (PK, old)
    for k, s in enumerate(svgs): post = post.replace(f'§{k}§', s)
    open(d + '/index.html', 'w').write(h[:a].replace('repeat(5,1080px)', 'repeat(1,1080px)') + head + post + h[b:])
    apply_brand.V = SRC; apply_brand.apply(PK, 'set', R, OUT + PK + '/x/set', zoom=1); json.dump(R, open(OUT + PK + '/group.json', 'w')); print('ok', PK, name)
# Editorial (package 6) is not in apply_brand: its three fields are replaced by hand (dark field -> navy, ivory -> white, script word -> orange).
PK = 'pk-editorial'; d = OUT + PK + '/x/set'; shutil.rmtree(d, ignore_errors=True); shutil.copytree(L + 'variants/' + PK + '/set', d, ignore=shutil.ignore_patterns('sheet', '*.jpg'))
h = open(d + '/index.html').read(); a, b = h.index('<main>'), h.index('</main>'); head, *posts = re.split(r'(?=<div class="p v)', h[a:b]); post = posts[13]
for old, new in [('#1C2A20', R['dark']), ('#E9E4C6', R['light']), ('top:560px;font-size:210px', 'top:560px;font-size:210px;color:' + R['strong'])]: assert old in post, old; post = post.replace(old, new)
for old, new in [('Օրինակ · ստուդիա', 'AutoLot.am'), ('Օրինակ', 'ԱՄՆ աճուրդ'), ('@ orinak.studio', '@ autolot.am'), ('առաջին այցից մինչև վերջինը', 'աճուրդից մինչև մաքսազերծում'), ('ԱՄԵՆ', 'ՄԵՔԵՆԱՅԻ'),
                 ('օրվա համար', 'ամբողջ գինը'), ('Օրինակ ստուդիա', 'Copart + IAAI'), ('Փոքր ուշադրություն,<br>որ մեծ տարբերություն է տալիս', 'Բոլոր ծախսերը՝ մեկ հարթակում,<br>հստակ ու թափանցիկ')]:
    post, k = re.subn(r'>(\s*)' + re.escape(old) + r'(\s*)<', lambda m: '>' + m.group(1) + new + m.group(2) + '<', post, count=1); assert k, old
open(d + '/index.html', 'w').write(h[:a].replace('repeat(5,1080px)', 'repeat(1,1080px)') + head + post + h[b:]); json.dump(R, open(OUT + PK + '/group.json', 'w')); print('ok', PK)
