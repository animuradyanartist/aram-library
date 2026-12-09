#!/usr/bin/env python3
# Downloads the open-licence (OFL) Google Fonts this library uses into this folder and writes fonts.css,
# so pages render without the network. Run again only to refresh: python3 fonts/google/fetch.py
import re, os, urllib.request
H = os.path.dirname(os.path.abspath(__file__)) + '/'
URL = ('https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wdth,wght@62.5..100,100..900'
       '&family=Noto+Serif+Armenian:wdth,wght@62.5..100,100..900&family=Noto+Serif+Display:wdth,wght@62.5..100,100..900'
       '&family=Train+One&family=Imperial+Script&family=Squada+One&display=swap')
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'
css = urllib.request.urlopen(urllib.request.Request(URL, headers={'User-Agent': UA})).read().decode()
out, n = '', 0
for subset, block in re.findall(r'/\* ([\w-]+) \*/\s*(@font-face \{.*?\})', css, re.S):
    fam = re.search(r"font-family: '([^']+)'", block).group(1); src = re.search(r'url\((https://[^)]+)\)', block).group(1)
    name = f"{fam.replace(' ', '')}-{subset}.woff2"
    if not os.path.exists(H + name): open(H + name, 'wb').write(urllib.request.urlopen(src).read())
    out += f'/* {subset} */\n' + block.replace(src, name) + '\n'; n += 1
open(H + 'fonts.css', 'w').write(out)
print(n, 'faces,', sum(os.path.getsize(H + f) for f in os.listdir(H) if f.endswith('.woff2')) // 1024, 'KB')
