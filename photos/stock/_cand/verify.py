from PIL import Image, ImageFile
import json, os, sys
bad=[]; tot=0
for n in ['education','restaurant','wedding','interior']:
    meta=json.load(open(f'{n}/credits.json')); ok=0; small=0; P=L=0
    for m in meta:
        p=f"{n}/{m['file']}"
        try:
            im=Image.open(p); im.load(); m['w'],m['h']=im.size; ok+=1
            if min(im.size)<1080: small+=1
            if im.height>im.width: P+=1
            else: L+=1
        except Exception as e: bad.append(p)
    json.dump(meta,open(f'{n}/credits.json','w'),ensure_ascii=False,indent=1)
    print(n,'ok',ok,'short side under 1080:',small,'portrait',P,'landscape',L)
print('bad',bad)
