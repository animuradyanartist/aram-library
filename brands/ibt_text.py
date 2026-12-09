# IBT School (instagram.com/ibtschool_evn) with its own texts, in all five packages, in colours close to Fluentra's (owner's request, 2026-11-28).
# Facts only from the profile and its visible posts: English courses; TOEFL / IELTS / DET preparation (TOEFL iBT, "TOEFL skills B2-C1", "New TOEFL 2026");
# Medical English / OET; Business English; Legal English; Math, Photography, Excel; 105/1 Teryan street, Yerevan (Citadel Business Center).
# No prices, dates, discounts or phone numbers. Photos in Premium frames are the owner's library photos (her Photos folder), not the school's people.
import os, re, sys, shutil
from PIL import Image
L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path.insert(0, L + 'guide')
import apply_brand; from brand_colours import roles
SRC = L + 'brands/ibt-school/src/'; OUT = L + 'brands/ibt-school/'
LETTER = 'Ա'
T = {}
MED = 'Medical English և OET-ի պատրաստում։'; BUS = 'Business English՝ աշխատանքի և գործնական շփման համար։'; LEG = 'Legal English՝ իրավաբանների համար։'
BAND = 'left:72px;top:200px;width:936px;height:400px;object-position:50% 25%'
# ---- Clean line (Bebas has Latin letters but no "՞")
cl_cover = dict(t=[('Ինչպես', 'Երեք'), ('պատվիրել', 'քննություն՝'), ('3 քայլով', 'մեկ դպրոց')], pic=['write'])
T['pk-clean-line'] = dict(pack='hf-a', grid=[
 dict(t=[('ԱՌԱՔՈՒՄ', 'ԱՆԳԼԵՐԵՆ'), ('Առաքում', 'Անգլերենի'), ('նույն օրը', 'դասընթացներ'), ('Երևանում՝ ամեն օր', 'IBT School · Երևան')], pic=['book']),
 dict(t=[('Պատվիրիր', 'TOEFL'), ('մինչև 14:00,', 'IELTS · DET'), ('ստացիր', 'պատրաստվիր'), ('այսօր', 'մեզ հետ')], pic=['rocket']),
 cl_cover,
 dict(t=[('ԱՌԱՋԱՐԿ', 'ՄԱԿԱՐԴԱԿ'), ('−15%', '<span style="white-space:nowrap">B2–C1</span>'), ('առաջին', 'TOEFL skills'), ('պատվերին', 'դասընթաց'), ('Պատվիրել', 'Գրանցվել')], pic=['trophy']),
 dict(t=[('ՆՎԵՐ', 'ԲԺԻՇԿՆԵՐԻ ՀԱՄԱՐ'), ('Փաթեթավորում', 'Medical'), ('անվճար', 'English · OET'), ('Ասա՝ ում համար է, մնացածը մենք', 'Բժշկական անգլերեն')], pic=['heart']),
 dict(t=[('Շնորհակալ ենք', 'Business'), ('վստահության', 'English՝'), ('համար', 'աշխատանքի համար'), ('Օրինակ խանութ · առցանց', 'Գործնական անգլերեն')], pic=['handshake']),
 dict(t=[('Վճարիր', 'Legal'), ('քարտով', 'English՝'), ('կամ կանխիկ', 'իրավաբաններին'), ('Ինչպես քեզ հարմար է', 'Իրավաբանական անգլերեն')], pic=['key']),
 dict(t=[('Նոր ապրանք', 'Նոր TOEFL'), ('ամեն ուրբաթ', '2026'), ('Միացրու ծանուցումները', 'TOEFL iBT պատրաստում')], pic=['announce']),
 dict(t=[('ԱՌԱՔՈՒՄ', 'ՀԱՍՑԵ'), ('Ամբողջ', 'Տերյան'), ('Հայաստանում', '105/1'), ('Մարզեր՝ 2–3 օրում', 'Երևան')], pic=['location'])],
 carousel=[cl_cover,
 dict(t=[('Գրիր մեզ', 'TOEFL'), ('Instagram-ով կամ Telegram-ով։ Պատասխանում ենք արագ։', 'TOEFL iBT պատրաստում, նաև նոր TOEFL 2026։')], pic=['book']),
 dict(t=[('Ընտրիր օրը', 'IELTS'), ('Ասա՝ երբ ես տանը, և մենք կհարմարվենք։', 'Պատրաստում IELTS քննությանը։')], pic=['idea']),
 dict(t=[('Ստացիր', 'DET'), ('Վճարիր տեղում՝ քարտով կամ կանխիկ։', 'Duolingo English Test-ի պատրաստում։')], pic=['laptop']),
 dict(t=[('Սկսենք', 'Սկսենք')], pic=['ok'])])
# ---- Premium frames (Noto)
fr_cover = dict(t=[('3 իր, որ պետք', 'Ո՞ր անգլերենն է'), ('են աշնանը', 'քեզ պետք')], img=['p15'])
T['pk-premium-frames'] = dict(pack=None, grid=[
 dict(t=[('⌂ Նոր սեզոն', 'Անգլերեն'), ('Քո ճանապարհը', 'Անգլերեն՝'), ('սկսվում է այստեղ', 'քո նպատակին')], img=['p16']),
 dict(t=[('Օրինակ · քաղաքային խանութ', 'IBT School · Երևան'), ('Քիչ իրեր,', 'TOEFL,'), ('շատ', 'IELTS,'), ('ճանապարհ', 'DET'), ('⌂ Մեր մոտեցումը', 'Քննությունների պատրաստում')]),
 dict(t=[('ՕՐԻՆԱԿ\\\\', 'IBT SCHOOL'), ('Ն &nbsp;', 'TOEFL &nbsp;'), ('Մ', 'IELTS'), ('&nbsp; Կ', '&nbsp; DET'), ('Ժամանակակից և հանգիստ,', 'Նոր TOEFL 2026՝'), ('ոճային ու պարզ', 'պատրաստվիր մեզ հետ'), ('Մոդել / Ա-15417', 'TOEFL iBT'), ('Աշուն · նոր հավաքածու', 'B2–C1 մակարդակ')], img=['p20']),
 dict(t=[('Օրինակ · աշխատանքային ժամեր', 'IBT School · հասցե'), ('Բաց ենք', 'Սպասում'), ('ամեն օր', 'ենք քեզ'), ('10:00 – 20:00', 'Տերյան 105/1'), ('Երևան · օրինակ հասցե 12', 'Երևան · Citadel բիզնես կենտրոն')]),
 dict(t=[('07', 'B'), ('Մարզիկ //', 'TOEFL //'), ('շարք', 'skills'), ('2026 // սեզոն 07', 'B2–C1'), ('ՄՐՑՄԱՆ', 'ԱՆԳԼԵՐԵՆԻ'), ('ՕՐ', 'ԴԱՍԸՆԹԱՑ'), ('⚡ Օրինակ բրենդ', 'IBT School')], img=['p18'], imgstyle='left:110px;top:840px;width:860px;height:430px;border-radius:30px;object-position:50% 30%'),
 dict(t=[('ՕՐԻՆԱԿ', 'IBT SCHOOL'), ('Միայն այս շաբաթ՝', 'Ոչ միայն անգլերեն՝'), ('բոլոր հեծանիվները', 'նաև'), ('−40%', '3'), ('Կհասցնե՞ս', 'դասընթաց'), ('Օրինակ առաջարկ։ Թվերը հորինված են ցուցադրության համար։', 'Մաթեմատիկա · Լուսանկարչություն · Excel')], img=['p10']),
 dict(t=[('Մեր արժեքները', 'Business English'), ('Օրինակ', 'IBT School'), ('Ինչն է', 'Անգլերեն՝'), ('մեզ համար', 'աշխատանքի'), ('կարևոր', 'համար'), ('Մեր արժեքներն ու տեսլականը։', 'Գործնական անգլերեն')], img=['p16'], imgstyle=BAND),
 dict(t=[('Մեր արժեքները', 'Medical English'), ('Հավատում ենք լավ պատրաստված իրերին, որոնք երկար են ծառայում։', 'Անգլերեն բժիշկների և բուժքույրերի համար։ Նաև OET-ի պատրաստում։'), ('Օրինակ բրենդ', 'IBT School')]),
 fr_cover],
 carousel=[fr_cover,
 dict(t=[('Տաք վերարկու', 'Medical English'), ('Մուգ գույնը սազում է ամեն ինչի հետ և չի հոգնեցնում։', 'Բժիշկների և բուժքույրերի համար։ Նաև OET։')], img=['p20']),
 dict(t=[('Հարմար կոշիկ', 'Business English'), ('Որ երկար քայլելուց հետո էլ ոտքը չհոգնի։', 'Աշխատանքի և գործնական շփման համար։')], img=['p16']),
 dict(t=[('Շարֆ և ակնոց', 'Legal English'), ('Երկու մանրուք, որ ամբողջ տեսքը հավաքում են։', 'Իրավաբանների համար։')], img=['p10']),
 dict(t=[('Պահիր այս', 'Գրիր մեզ՝'), ('փոստը', 'կընտրենք'), ('Եվ գրիր մեզ՝ կօգնենք ընտրել չափսը։', 'Կօգնենք ընտրել քեզ հարմար դասընթացը։')], img=['p15'])])
# ---- Playful (ArmBahamas: headlines avoid ք, ձ, և)
pl_cover = dict(t=[('բան, որ', 'անգլերեն՝'), ('չգիտեիր', 'մասնագետի'), ('սուրճի մասին', 'համար')], pic=['speech-bubble'])
T['pk-playful'] = dict(pack='hf-e', grid=[
 dict(t=[('ՆՈՐ ՀԱՄ', 'ԱՆԳԼԵՐԵՆ'), ('Դդմով լատեն', 'Անգլերենի'), ('արդեն այստեղ է', 'դասընթացներ'), ('Միայն այս աշնանը', 'IBT School · Երևան')], pic=['book-fly']),
 dict(t=[('Լավ օրը', 'TOEFL,'), ('սկսվում է', 'IELTS,'), ('լավ սուրճից', 'DET'), ('Բաց ենք ամեն օր 8:00-ից', 'Պատրաստում')], pic=['graduate']),
 pl_cover,
 dict(t=[('ԱՇԽԱՏԱՆՔԱՅԻՆ ԺԱՄԵՐ', 'ՄԱԿԱՐԴԱԿ'), ('Դռները', 'TOEFL'), ('բաց են', 'skills'), ('8:00–22:00', 'B2–C1'), ('Ամեն օր', 'Անգլերենի դասընթաց')], pic=['books-read']),
 dict(t=[('ԱՌԱՋԱՐԿ', 'ՆՈՐՈՒՅԹ'), ('−20%', '2026'), ('երկրորդ բաժակին,', 'նոր TOEFL՝'), ('մինչև կիրակի', 'պատրաստվիր'), ('Արի հյուր', 'Գրանցվել')], pic=['rocket']),
 dict(t=[('ՆՈՐՈՒՅԹ', 'ԲԺԻՇԿՆԵՐԻ ՀԱՄԱՐ'), ('Նոր թեյեր', 'Բժշկական'), ('ցուրտ օրերին', 'անգլերեն'), ('Չորս համ՝ դարչինից մինչև մասուր', 'Medical English · OET')], pic=['heart-pulse']),
 dict(t=[('Մի շտապիր,', 'Մաթեմատիկա,'), ('սուրճը', 'լուսանկար,'), ('սպասում է', 'Excel'), ('Տեղ կա և՛ կարդալու, և՛ լռելու համար', 'Դասընթացներ IBT School-ում')], pic=['camera']),
 dict(t=[('Բարի գալուստ', 'Տերյան'), ('ամեն առավոտ', '105/1'), ('Օրինակ սրճարան · Երևան', 'Երևան · IBT School')], pic=['location']),
 dict(t=[('ԱՂԱՆԴԵՐ', 'ԳՈՐԾԻ ՀԱՄԱՐ'), ('Պաղպաղակ՝', 'Անգլերեն՝'), ('ամբողջ տարին', 'գործի համար'), ('Տնական, երեք համով', 'Business English · Legal English')], pic=['handshake'])],
 carousel=[pl_cover,
 dict(t=[('Սուրճի հատիկը', 'Բժիշկների'), ('պտղի կորիզ է', 'համար'), ('Սուրճի ծառը տալիս է կարմիր պտուղ, իսկ հատիկը դրա կորիզն է։', MED)], pic=['pill']),
 dict(t=[('Սուրճը եկել է', 'Գործի'), ('Եթովպիայից', 'համար'), ('Արաբիկա տեսակի ծառը սկզբում աճել է հենց այնտեղ։', BUS)], pic=['laptop']),
 dict(t=[('Էսպրեսոն', 'Իրավաբանի'), ('եփելու եղանակ է', 'համար'), ('Դա հատիկի տեսակ չէ․ սուրճը եփվում է ճնշման տակ։', LEG)], pic=['checklist']),
 dict(t=[('Պահիր ու', 'Պահիր ու'), ('արի հյուր', 'գրիր մեզ')], pic=['high-five'])])
# ---- Earthy (Armenian Olive)
ea_cover = dict(t=[('Մազերի', 'Անգլերեն՝'), ('խնամքը', 'մասնագետի'), ('ձմռանը', 'համար'), ('3 պարզ խորհուրդ', '3 ուղղություն')], pic=['teacher'])
ea_c3 = dict(t=[('Խոնավացրու', 'Գործի համար'), ('Շաբաթը մեկ անգամ դիմակ՝ ծայրերից մինչև մեջտեղը։', BUS)], pic=['handshake'])
T['pk-earthy'] = dict(pack='hf-c', grid=[
 dict(t=[('ՆՈՐ ՍԵԶՈՆ', 'ԱՆԳԼԵՐԵՆ'), ('Նոր սեզոն,', 'Անգլերենի'), ('նոր կերպար', 'դասընթացներ'), ('Գրանցումը բաց է', 'IBT School · Երևան')], pic=['writing']),
 dict(t=[('Գեղեցկությունը', 'TOEFL'), ('սկսվում է', 'IELTS'), ('խնամքից', 'DET'), ('Օրինակ սրահ', 'Քննությունների պատրաստում · IBT School')]),
 ea_cover,
 dict(t=[('ՆՎԵՐ', 'ՆՈՐՈՒՅԹ'), ('Նվեր քարտ', 'Նոր TOEFL'), ('Նվեր, որ միշտ սազում է', 'TOEFL iBT պատրաստում · 2026'), ('Պատվիրել', 'Գրանցվել')], pic=['trophy']),
 dict(t=[('ԱԶԱՏ ԺԱՄԵՐ', 'ԴԱՍԸՆԹԱՑՆԵՐ'), ('Այս շաբաթ', 'Եվ ավելին'), ('Ուրբաթ · 15:00', 'Մաթեմատիկա'), ('Շաբաթ · 11:00', 'Լուսանկարչություն'), ('Կիրակի · 13:30', 'Excel'), ('Գրեք մեզ՝ կպահենք ձեր ժամը', 'Գրեք մեզ՝ կպատմենք ամեն ինչ')], pic=['laptop']),
 dict(t=[('ԿԱՐԾԻՔՆԵՐ', 'ԲԺԻՇԿՆԵՐԻ ՀԱՄԱՐ'), ('Ձեր կարծիքը', 'Բժշկական'), ('կարևոր է', 'անգլերեն'), ('Գրեք մեզ այցից հետո', 'Medical English · OET')], pic=['doctor']),
 dict(t=[('Քեզ համար', 'Սպասում'), ('ժամանակ', 'ենք'), ('գտիր', 'ձեզ'), ('Օրինակ սրահ', 'Տերյան 105/1 · Երևան')]),
 dict(t=[('ԲԱՐԻ ԳԱԼՈՒՍՏ', 'ԳՐԱՆՑՈՒՄ'), ('Սպասում ենք', 'Գրեք մեզ՝'), ('ձեզ', 'կընտրենք'), ('Երկուշաբթիից շաբաթ', 'Կօգնենք ընտրել ձեզ հարմար դասընթացը')], pic=['support']),
 ea_c3],
 carousel=[ea_cover,
 dict(t=[('Գոլ ջուր', 'Բժիշկներին'), ('Շատ տաք ջուրը չորացնում է մազը։ Լվա գոլ ջրով։', MED)], pic=['doctor']),
 ea_c3,
 dict(t=[('Կտրիր ծայրերը', 'Իրավաբանին'), ('Երկու ամիսը մեկ, որ մազը չճեղքվի։', LEG)], pic=['writing']),
 dict(t=[('Գրանցվիր խնամքի', 'Ընտրիր քոնը'), ('Կընտրենք քո մազին սազողը', 'Գրիր մեզ՝ կօգնենք ընտրել')], pic=['hello'])])
# ---- Characters (Artsakh; English words come from its partner Squada One; still no "և")
ch_cover = dict(t=[('Ինչպես ընտրել', 'Անգլերեն՝'), ('ծաղկեփունջ', 'մասնագետին'), ('3 պարզ խորհուրդ', '3 ուղղություն')], img=['teacher'])
ch_c2 = dict(t=[('Սկսիր գույնից', 'Բժիշկներին'), ('Ընտրիր մեկ գլխավոր գույն և երկու հանգիստ երանգ։', MED)], img=['doctor'])
T['pk-characters'] = dict(pack='hf-d', grid=[
 dict(t=[('ՄԵՐ ԹԻՄԸ', 'ԱՆԳԼԵՐԵՆ'), ('Նա գիտի ձեր', 'Անգլերենի'), ('սիրած սուրճը', 'դասընթացներ'), ('Ծանոթացեք մեր բարիստայի հետ', 'IBT School · Երևան')], img=['tutor']),
 dict(t=[('Բաց ենք', 'TOEFL'), ('ամեն օր', 'IELTS'), ('9:00 – 21:00', 'DET'), ('Օրինակ բրենդ', 'IBT School')], img=['student']),
 ch_cover,
 dict(t=[('ԱՌԱՔՈՒՄ', 'ՀԱՍՑԵ'), ('Առաքում', 'Սպասում'), ('նույն օրը', 'ենք քեզ'), ('Երևանում՝ մինչև 20:00', 'Տերյան 105/1 · Երևան')], img=['guide']),
 dict(t=[('Մենք այստեղ', 'Ոչ միայն'), ('ենք ձեզ համար', 'անգլերեն'), ('Գրեք մեզ ցանկացած ժամի', 'Մաթեմատիկա · Լուսանկարչություն · Excel')], img=['teacher', 'photographer', 'accountant']),
 dict(t=[('ԱՌԱՋԱՐԿ', 'ՆՈՐՈՒՅԹ'), ('−10%', '2026'), ('առաջին այցին', 'Նոր TOEFL'), ('Գրանցվել', 'Գրանցվել')], img=['celebrate']),
 dict(t=[('Շնորհակալ', 'Business'), ('ենք', 'English'), ('Ամեն պատվեր մեզ համար կարևոր է', 'Անգլերեն՝ աշխատանքի համար')], img=['office']),
 dict(t=[('ՄԵՐ ԹԻՄԸ', 'ԻՐԱՎԱԲԱՆՆԵՐԻՆ'), ('Նոր վարպետ', 'Legal'), ('մեր թիմում', 'English'), ('Ծանոթացեք այս շաբաթ', 'Իրավաբանական անգլերեն')], img=['lawyer']),
 ch_c2],
 carousel=[ch_cover, ch_c2,
 dict(t=[('Ընտրիր չափը', 'Գործի համար'), ('Փոքր փունջը հարմար է սեղանին, մեծը՝ տոնին։', BUS)], img=['office']),
 dict(t=[('Պատվիրիր շուտ', 'Իրավաբաններին'), ('Մեկ օր առաջ, որ ծաղիկները թարմ լինեն։', LEG)], img=['lawyer']),
 dict(t=[('Պատվիրիր այսօր', 'Գրիր մեզ')], img=['celebrate'])])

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
apply_brand.V = SRC; R = roles('#4E7CFF', '#FF7A5C', '#101828')   # Fluentra's three colours
for pk in T:
    for part in ('grid', 'carousel'): apply_brand.apply(pk, part, R, OUT + pk + '/' + part, zoom=1)
print('ok')
