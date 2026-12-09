# RestoHub with its own texts, in all five packages. Facts only from what was visible on instagram.com/restohub.am:
# QR menu / order / payment, no app, 3 languages; whole restaurant in one system; POS / KDS kitchen screen; back office, stock and reports;
# first month free; free consultation; delivery and takeaway; Yandex Eats; table booking. No invented numbers.
# Works on the built package pages: swaps text nodes and pictures post by post, then applies the brand colours (guide/apply_brand.py).
import os, re, sys, shutil
from PIL import Image
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path.insert(0, L + 'guide')
import apply_brand; from brand_colours import roles
SRC = L + 'brands/restohub-text/src/'; OUT = L + 'brands/restohub-text/'
DR = '<span style="font-family:Noto Sans Armenian,sans-serif;font-weight:800;font-size:.8em">֏</span>'
M1 = 'QR մենյուն բացվում է 3 լեզվով, առանց հավելվածի։'; M2 = 'Հյուրը պատվիրում է հենց սեղանից։'; M3 = 'Վճարում է նույն հեռախոսով։'
LETTER = 'Ռ'
T = {}
# ---- Clean line (Bebas, pack A)
cl_cover = dict(t=[('Ինչպես', 'Հյուրի'), ('պատվիրել', 'ուղին՝ մեկ'), ('3 քայլով', 'հեռախոսում')], pic=['location'])
T['pk-clean-line'] = dict(pack='hf-a', grid=[
 dict(t=[('ԱՌԱՔՈՒՄ', 'QR ՊԱՏՎԵՐ'), ('Առաքում', 'QR պատվեր'), ('նույն օրը', 'և վճարում'), ('Երևանում՝ ամեն օր', 'Առանց հավելվածի · 3 լեզվով')], pic=['phone-chat']),
 dict(t=[('Պատվիրիր', 'Ամբողջ'), ('մինչև 14:00,', 'ռեստորանը՝'), ('ստացիր', 'մեկ'), ('այսօր', 'տեղում')], pic=['ok']),
 cl_cover,
 dict(t=[('−15%', '0 ' + DR), ('առաջին', 'Առաջին ամիսը'), ('պատվերին', 'անվճար'), ('Պատվիրել', 'Փորձել')], pic=['gift']),
 dict(t=[('ՆՎԵՐ', 'ԽՈՐՀՐԴԱՏՎՈՒԹՅՈՒՆ'), ('Փաթեթավորում', 'Անվճար'), ('անվճար', 'խորհրդատվություն'), ('Ասա՝ ում համար է, մնացածը մենք', 'Գրեք մեզ, կպատմենք ամեն ինչ')], pic=['hello']),
 dict(t=[('Շնորհակալ ենք', 'Առաքում և'), ('վստահության', 'takeaway՝'), ('համար', 'մեկ էկրանին'), ('Օրինակ խանութ · առցանց', 'RestoHub · ռեստորանների համար')], pic=['delivery']),
 dict(t=[('Վճարիր', 'Պատվերը՝'), ('քարտով', 'QR&#8209;ով,'), ('կամ կանխիկ', 'ուղիղ խոհանոց'), ('Ինչպես քեզ հարմար է', 'Երբ սրահը լիքն է')], pic=['bell']),
 dict(t=[('Նոր ապրանք', 'Yandex Eats-ն'), ('ամեն ուրբաթ', 'արդեն այստեղ է'), ('Միացրու ծանուցումները', 'Մենյուն ու գները՝ մեկ տեղից')], pic=['announce']),
 dict(t=[('ԱՌԱՔՈՒՄ', 'ԱՄՐԱԳՐՈՒՄ'), ('Ամբողջ', 'Սեղանի'), ('Հայաստանում', 'ամրագրում'), ('Մարզեր՝ 2–3 օրում', 'Առանց զանգի')], pic=['calendar'])],
 carousel=[cl_cover,
 dict(t=[('Գրիր մեզ', 'Մենյու'), ('Instagram-ով կամ Telegram-ով։ Պատասխանում ենք արագ։', M1)], pic=['phone-chat']),
 dict(t=[('Ընտրիր օրը', 'Պատվեր'), ('Ասա՝ երբ ես տանը, և մենք կհարմարվենք։', M2)], pic=['bell']),
 dict(t=[('Ստացիր', 'Վճարում'), ('Վճարիր տեղում՝ քարտով կամ կանխիկ։', M3)], pic=['card']),
 dict(t=[('Սկսենք', 'Սկսենք')], pic=['ok'])])
# ---- Premium frames (Noto, photos: the four restaurant photos the owner added to photos/resto; nothing from RestoHub's page)
fr_cover = dict(t=[('3 իր, որ պետք', 'Հյուրի ուղին՝'), ('են աշնանը', 'մեկ հեռախոսում')], img=['r3'])
T['pk-premium-frames'] = dict(pack=None, grid=[
 dict(t=[('⌂ Նոր սեզոն', 'QR պատվեր'), ('Քո ճանապարհը', 'Պատվերը՝'), ('սկսվում է այստեղ', 'հենց սեղանից')], img=['r4']),
 dict(t=[('Օրինակ · քաղաքային խանութ', 'RestoHub · ռեստորանների համար'), ('Քիչ իրեր,', 'Ամբողջ'), ('շատ', 'ռեստորանը՝'), ('ճանապարհ', 'մեկ համակարգում'), ('⌂ Մեր մոտեցումը', 'POS · խոհանոց · պահեստ')]),
 dict(t=[('ՕՐԻՆԱԿ\\\\', 'RESTOHUB'), ('Ն &nbsp;', 'POS &nbsp;'), ('Մ', 'KDS'), ('&nbsp; Կ', '&nbsp; QR'), ('Ժամանակակից և հանգիստ,', 'Խոհանոցի էկրան՝'), ('ոճային ու պարզ', 'ամեն պատվեր երևում է'), ('Մոդել / Ա-15417', 'POS / KDS'), ('Աշուն · նոր հավաքածու', 'Պատվերը՝ ուղիղ խոհանոց')], img=['r1']),
 dict(t=[('Օրինակ · աշխատանքային ժամեր', 'RestoHub · առաջարկ'), ('Բաց ենք', 'Առաջին'), ('ամեն օր', 'ամիսը'), ('10:00 – 20:00', '0 ֏'), ('Երևան · օրինակ հասցե 12', 'Անվճար խորհրդատվություն՝ գրեք մեզ')]),
 dict(t=[('07', '3'), ('Մարզիկ //', 'QR //'), ('շարք', 'մենյու'), ('2026 // սեզոն 07', 'Առանց հավելվածի'), ('ՄՐՑՄԱՆ', 'ՄԵՆՅՈՒՆ՝'), ('ՕՐ', '3 ԼԵԶՎՈՎ'), ('⚡ Օրինակ բրենդ', 'RestoHub')], img=['r2'], imgstyle='left:110px;top:840px;width:860px;height:430px;border-radius:30px;object-position:50% 70%'),
 dict(t=[('ՕՐԻՆԱԿ', 'RESTOHUB'), ('Միայն այս շաբաթ՝', 'Առաքում և takeaway՝'), ('բոլոր հեծանիվները', 'բոլոր պատվերները'), ('−40%', '1'), ('Կհասցնե՞ս', 'էկրանին'), ('Օրինակ առաջարկ։ Թվերը հորինված են ցուցադրության համար։', 'Yandex Eats-ը նույնպես միացված է։')], img=['r3']),
 dict(t=[('Մեր արժեքները', 'Բեք-օֆիս'), ('Օրինակ', 'RestoHub'), ('Ինչն է', 'Հաշիվները՝'), ('մեզ համար', 'ամեն օր'), ('կարևոր', 'ձեռքի տակ'), ('Մեր արժեքներն ու տեսլականը։', 'Պահեստ և հաշվետվություններ')], img=['r4'], imgstyle='left:72px;top:200px;width:936px;height:400px;object-position:50% 30%'),
 dict(t=[('Մեր արժեքները', 'Ծանո՞թ է'), ('Հավատում ենք լավ պատրաստված իրերին, որոնք երկար են ծառայում։', 'Մատուցողները քի՞չ են։ Ընդունեք պատվերը QR&#8209;ով։'), ('Օրինակ բրենդ', 'RestoHub')]),
 fr_cover],
 carousel=[fr_cover,
 dict(t=[('Տաք վերարկու', 'Մենյու'), ('Մուգ գույնը սազում է ամեն ինչի հետ և չի հոգնեցնում։', M1)], img=['r1']),
 dict(t=[('Հարմար կոշիկ', 'Պատվեր'), ('Որ երկար քայլելուց հետո էլ ոտքը չհոգնի։', M2)], img=['r4']),
 dict(t=[('Շարֆ և ակնոց', 'Վճարում'), ('Երկու մանրուք, որ ամբողջ տեսքը հավաքում են։', M3)], img=['r2']),
 dict(t=[('Պահիր այս', 'Փորձե՞նք'), ('փոստը', 'միասին'), ('Եվ գրիր մեզ՝ կօգնենք ընտրել չափսը։', 'Անվճար խորհրդատվություն՝ գրեք մեզ։')], img=['r1'])])
# ---- Playful (ArmBahamas: headlines avoid ք, ձ, և and Latin letters; pack E)
pl_cover = dict(t=[('բան, որ', 'փուլ'), ('չգիտեիր', 'մեկ'), ('սուրճի մասին', 'հեռախոսում')], pic=['checklist'])
T['pk-playful'] = dict(pack='hf-e', grid=[
 dict(t=[('ՆՈՐ ՀԱՄ', 'ՄԵՆՅՈՒ'), ('Դդմով լատեն', 'Մենյուն՝'), ('արդեն այստեղ է', 'հեռախոսում'), ('Միայն այս աշնանը', 'QR մենյու · առանց հավելվածի · 3 լեզվով')], pic=['smartphone']),
 dict(t=[('Լավ օրը', 'Ամբողջ'), ('սկսվում է', 'ռեստորանը՝'), ('լավ սուրճից', 'մեկ տեղում'), ('Բաց ենք ամեն օր 8:00-ից', 'POS, խոհանոց, պահեստ')], pic=['chef']),
 pl_cover,
 dict(t=[('ԱՇԽԱՏԱՆՔԱՅԻՆ ԺԱՄԵՐ', 'ԱՌԱՔՈՒՄ'), ('Դռները', 'Բոլոր'), ('բաց են', 'պատվերները'), ('8:00–22:00', '1 ԷԿՐԱՆԻՆ'), ('Ամեն օր', 'Առաքում և takeaway')], pic=['scooter']),
 dict(t=[('−20%', '0 ' + DR), ('երկրորդ բաժակին,', 'առաջին ամիսը՝'), ('մինչև կիրակի', 'անվճար'), ('Արի հյուր', 'Փորձել')], pic=['gift-jump']),
 dict(t=[('Նոր թեյեր', 'Մենյուն ու գները՝'), ('ցուրտ օրերին', 'մեկ տեղից'), ('Չորս համ՝ դարչինից մինչև մասուր', 'Yandex Eats-ն արդեն միացված է')], pic=['megaphone']),
 dict(t=[('Մի շտապիր,', 'Շատ հյուր,'), ('սուրճը', 'արագ'), ('սպասում է', 'պատվեր'), ('Տեղ կա և՛ կարդալու, և՛ լռելու համար', 'Ընդունեք պատվերը QR-ով')], pic=['bell']),
 dict(t=[('Բարի գալուստ', 'Սեղանը՝'), ('ամեն առավոտ', 'առանց զանգի'), ('Օրինակ սրճարան · Երևան', 'Սեղանի ամրագրում · RestoHub')], pic=['calendar']),
 dict(t=[('ԱՂԱՆԴԵՐ', 'ԲԵՔ-ՕՖԻՍ'), ('Պաղպաղակ՝', 'Հաշիվները՝'), ('ամբողջ տարին', 'ամեն օր'), ('Տնական, երեք համով', 'Պահեստ և հաշվետվություններ')], pic=['chart'])],
 carousel=[pl_cover,
 dict(t=[('Սուրճի հատիկը', 'Հյուրը բացում է'), ('պտղի կորիզ է', 'մենյուն'), ('Սուրճի ծառը տալիս է կարմիր պտուղ, իսկ հատիկը դրա կորիզն է։', M1)], pic=['smartphone']),
 dict(t=[('Սուրճը եկել է', 'Պատվիրում է'), ('Եթովպիայից', 'հենց սեղանից'), ('Արաբիկա տեսակի ծառը սկզբում աճել է հենց այնտեղ։', 'Պատվերը գնում է ուղիղ խոհանոցի էկրանին։')], pic=['bell']),
 dict(t=[('Էսպրեսոն', 'Վճարում է'), ('եփելու եղանակ է', 'նույն տեղում'), ('Դա հատիկի տեսակ չէ․ սուրճը եփվում է ճնշման տակ։', 'Նույն հեռախոսով՝ QR-ով։')], pic=['bank-card']),
 dict(t=[('Պահիր ու', 'Պահիր ու'), ('արի հյուր', 'գրիր մեզ')], pic=['high-five'])])
# ---- Earthy (headlines without digits or Latin letters; pack C)
ea_cover = dict(t=[('Մազերի', 'Հյուրի'), ('խնամքը', 'ուղին՝'), ('ձմռանը', 'հեռախոսում'), ('3 պարզ խորհուրդ', '3 քայլ')], pic=['hello'])
ea_c3 = dict(t=[('Խոնավացրու', 'Պատվեր'), ('Շաբաթը մեկ անգամ դիմակ՝ ծայրերից մինչև մեջտեղը։', M2)], pic=['pizza'])
T['pk-earthy'] = dict(pack='hf-c', grid=[
 dict(t=[('ՆՈՐ ՍԵԶՈՆ', 'ՄԵՆՅՈՒ'), ('Նոր սեզոն,', 'Մենյուն՝'), ('նոր կերպար', 'հեռախոսում'), ('Գրանցումը բաց է', 'QR մենյու · 3 լեզվով')], pic=['phone']),
 dict(t=[('Գեղեցկությունը', 'Ամբողջ'), ('սկսվում է', 'ռեստորանը՝'), ('խնամքից', 'մեկ տեղում'), ('Օրինակ սրահ', 'RestoHub')]),
 ea_cover,
 dict(t=[('ՆՎԵՐ', 'ԱՌԱՋԱՐԿ'), ('Նվեր քարտ', 'Առաջին ամիսը'), ('Նվեր, որ միշտ սազում է', 'Անվճար է՝ փորձեք ամբողջ համակարգը'), ('Պատվիրել', 'Փորձել')], pic=['gift']),
 dict(t=[('ԱԶԱՏ ԺԱՄԵՐ', 'ԻՆՉ ԿԱ ՆԵՐՍՈՒՄ'), ('Այս շաբաթ', 'Մեկ տեղում'), ('Ուրբաթ · 15:00', 'QR մենյու և վճարում'), ('Շաբաթ · 11:00', 'POS և խոհանոցի էկրան'), ('Կիրակի · 13:30', 'Պահեստ, հաշվետվություններ'), ('Գրեք մեզ՝ կպահենք ձեր ժամը', 'Գրեք մեզ՝ կպատմենք ամեն ինչ')], pic=['laptop']),
 dict(t=[('ԿԱՐԾԻՔՆԵՐ', 'ԱՌԱՔՈՒՄ'), ('Ձեր կարծիքը', 'Բոլոր'), ('կարևոր է', 'պատվերները'), ('Գրեք մեզ այցից հետո', 'Առաքում և takeaway՝ մեկ էկրանին')], pic=['courier']),
 dict(t=[('Քեզ համար', 'Սեղանը՝'), ('ժամանակ', 'առանց'), ('գտիր', 'զանգի'), ('Օրինակ սրահ', 'Սեղանի ամրագրում · RestoHub')]),
 dict(t=[('ԲԱՐԻ ԳԱԼՈՒՍՏ', 'ԽՈՐՀՐԴԱՏՎՈՒԹՅՈՒՆ'), ('Սպասում ենք', 'Խորհուրդը՝'), ('ձեզ', 'անվճար'), ('Երկուշաբթիից շաբաթ', 'Գրեք մեզ, կպատմենք ամեն ինչ')], pic=['support']),
 ea_c3],
 carousel=[ea_cover,
 dict(t=[('Գոլ ջուր', 'Մենյու'), ('Շատ տաք ջուրը չորացնում է մազը։ Լվա գոլ ջրով։', M1)], pic=['phone']),
 ea_c3,
 dict(t=[('Կտրիր ծայրերը', 'Վճարում'), ('Երկու ամիսը մեկ, որ մազը չճեղքվի։', M3)], pic=['payment']),
 dict(t=[('Գրանցվիր խնամքի', 'Փորձեք անվճար'), ('Կընտրենք քո մազին սազողը', 'Առաջին ամիսը անվճար է')], pic=['handshake'])])
# ---- Characters (Artsakh headlines without Latin letters or %; pack D)
ch_cover = dict(t=[('Ինչպես ընտրել', 'Հյուրի ուղին՝'), ('ծաղկեփունջ', 'մեկ հեռախոսում'), ('3 պարզ խորհուրդ', '3 քայլ')], img=['customer'])
ch_c2 = dict(t=[('Սկսիր գույնից', 'Մենյու'), ('Ընտրիր մեկ գլխավոր գույն և երկու հանգիստ երանգ։', M1)], img=['barista'])
T['pk-characters'] = dict(pack='hf-d', grid=[
 dict(t=[('ՄԵՐ ԹԻՄԸ', 'ՄԵՆՅՈՒ'), ('Նա գիտի ձեր', 'Մենյուն՝'), ('սիրած սուրճը', 'հյուրի ձեռքում'), ('Ծանոթացեք մեր բարիստայի հետ', 'QR պատվեր և վճարում · առանց հավելվածի')], img=['waiter']),
 dict(t=[('Բաց ենք', 'Ամբողջ'), ('ամեն օր', 'ռեստորանը'), ('9:00 – 21:00', 'մեկ տեղում'), ('Օրինակ բրենդ', 'RestoHub')], img=['bartender']),
 ch_cover,
 dict(t=[('Առաքում', 'Բոլոր'), ('նույն օրը', 'պատվերները'), ('Երևանում՝ մինչև 20:00', 'Առաքում և takeaway՝ մեկ էկրանին')], img=['courier']),
 dict(t=[('Մենք այստեղ', 'Սրահ, խոհանոց,'), ('ենք ձեզ համար', 'առաքում'), ('Գրեք մեզ ցանկացած ժամի', 'Բոլորը՝ մեկ համակարգում')], img=['waiter', 'chef', 'courier']),
 dict(t=[('−10%', '0 ֏'), ('առաջին այցին', 'առաջին ամիսը'), ('Գրանցվել', 'Փորձել')], img=['celebrate']),
 dict(t=[('Շնորհակալ', 'Հաշիվները՝'), ('ենք', 'ձեռքի տակ'), ('Ամեն պատվեր մեզ համար կարևոր է', 'Պահեստ և հաշվետվություններ՝ ամեն օր')], img=['accountant']),
 dict(t=[('ՄԵՐ ԹԻՄԸ', 'ԽՈՀԱՆՈՑ'), ('Նոր վարպետ', 'Պատվերը՝'), ('մեր թիմում', 'ուղիղ խոհանոց'), ('Ծանոթացեք այս շաբաթ', 'Խոհանոցի էկրան · POS / KDS')], img=['chef']),
 ch_c2],
 carousel=[ch_cover, ch_c2,
 dict(t=[('Ընտրիր չափը', 'Պատվեր'), ('Փոքր փունջը հարմար է սեղանին, մեծը՝ տոնին։', M2)], img=['waiter']),
 dict(t=[('Պատվիրիր շուտ', 'Վճարում'), ('Մեկ օր առաջ, որ ծաղիկները թարմ լինեն։', M3)], img=['reception']),
 dict(t=[('Պատվիրիր այսօր', 'Փորձեք անվճար')], img=['celebrate'])])

def new_svg(old_block, pack, name):
    s = open(f'{L}illustrations/{pack}/svg/{name}.svg').read(); old_tag = re.match(r'<svg[^>]*>', old_block).group(0); new_tag = re.match(r'<svg[^>]*>', s).group(0)
    ost = re.search(r'style="([^"]*)"', old_tag).group(1); nst = re.search(r'style="([^"]*)"', new_tag).group(1)
    pos = ';'.join(x for x in ost.split(';') if x and not x.startswith('--')); var = ';'.join(x for x in (ost if pack == 'hf-a' else nst).split(';') if x.startswith('--'))
    tag = re.sub(r'viewBox="[^"]*"', re.search(r'viewBox="[^"]*"', new_tag).group(0), old_tag); tag = re.sub(r'style="[^"]*"', f'style="{pos};{var}"', tag)
    return tag + s[len(new_tag):].strip()
def photo(d, name):
    for src in (f'{L}photos/resto/{name}.jpg', f'{L}photos/jpg/{name}.jpg'):
        if os.path.exists(src):
            im = Image.open(src).convert('RGB'); r = min(1, 1500 / max(im.size)); im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS).save(f'{d}/{name}.jpg', quality=90); return name + '.jpg'
    Image.open(f'{L}illustrations/hf-d/png/{name}.png').resize((900, 900), Image.LANCZOS).save(f'{d}/{name}.png'); return name + '.png'
for pk, spec in T.items():
    for part in ('grid', 'carousel'):
        d = SRC + pk + '/' + part; shutil.rmtree(d, ignore_errors=True); shutil.copytree(L + 'variants/' + pk + '/' + part, d, ignore=shutil.ignore_patterns('sheet'))
        h = open(d + '/index.html').read(); a, b = h.index('<main>'), h.index('</main>'); head, *posts = re.split(r'(?=<div class="p v)', h[a:b]); assert len(posts) == len(spec[part]), (pk, part, len(posts))
        for i, (post, sp) in enumerate(zip(posts, spec[part])):
            svgs = []; post = re.sub(r'<svg class="il".*?</svg>', lambda m: (svgs.append(m.group(0)), f'§{len(svgs)-1}§')[1], post, flags=re.S)
            for k, name in enumerate(sp.get('pic', [])): svgs[k] = new_svg(svgs[k], spec['pack'], name)
            assert len(sp.get('pic', [])) in (0, len(svgs)), (pk, part, i, len(svgs))
            imgs = re.findall(r'<img src="([^"]+)"', post); assert len(sp.get('img', [])) in (0, len(imgs)), (pk, part, i, imgs)
            for old, name in zip(imgs, sp.get('img', [])): post = post.replace('<img src="' + old, '<img src="' + photo(d, name), 1)
            if 'imgstyle' in sp: post = re.sub(r'(<img src="[^"]*" style=")[^"]*', lambda m: m.group(1) + sp['imgstyle'], post, count=1)
            for old, new in sp['t']:
                post, n = re.subn(r'>(\s*)' + re.escape(old) + r'(\s*)<', lambda m: '>' + m.group(1) + new + m.group(2) + '<', post, count=1); assert n, (pk, part, i + 1, old)
            for k, s in enumerate(svgs): post = post.replace(f'§{k}§', s)
            posts[i] = post
        posts = [re.sub(r'(<div class="pat"[^>]*>)[^<]*', lambda m: m.group(1) + LETTER, p) for p in posts]   # the faint background letter = the brand's initial
        open(d + '/index.html', 'w').write(h[:a] + head + ''.join(posts) + h[b:])
apply_brand.V = SRC; R = roles('#1E5BFF', '#0F1B33', '#FFD23F')
for pk in T:
    for part in ('grid', 'carousel'): apply_brand.apply(pk, part, R, OUT + pk + '/' + part, zoom=1)
print('ok')
