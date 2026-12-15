"""從維基共享資源的分類抓《佛像圖彙》整本掃描頁。"""
import json, os, urllib.parse, urllib.request, time, io
from PIL import Image
UA = {'User-Agent': 'PinganQifu/1.0 (https://github.com/quackchen-art/pingan-qifu-taigi)'}
os.makedirs('mb', exist_ok=True)
API = 'https://commons.wikimedia.org/w/api.php?'
def get(url, binary=False):
    for _ in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                b = r.read(); return b if binary else json.loads(b)
        except Exception as e: err = e; time.sleep(2)
    print('fail', url[:120], err)
cats = set()
for f in ['File:MET JIB168 023 crd.jpg', 'File:MET JIB169 b 003 crd.jpg', 'File:Juntei Kannon Butsuzo Zui.jpg', 'File:月天（仏像図彙）.png', 'File:妙見菩薩（『仏像図彙』より）- Myōken Bosatsu (from the Butsuzōzui).jpg']:
    j = get(API + urllib.parse.urlencode({'action': 'query', 'format': 'json', 'titles': f, 'prop': 'categories', 'cllimit': 50}))
    for p in ((j or {}).get('query') or {}).get('pages', {}).values():
        for c in p.get('categories', []): cats.add(c['title'])
cats = {c for c in cats if 'utsuz' in c or '仏像図彙' in c or '佛像圖彙' in c or 'JIB' in c or 'Butsu' in c}
print(cats)
files = {}
todo = list(cats); seen = set()
while todo:
    c = todo.pop(); seen.add(c)
    cont = {}
    while True:
        p = {'action': 'query', 'format': 'json', 'list': 'categorymembers', 'cmtitle': c, 'cmlimit': 500}; p.update(cont)
        j = get(API + urllib.parse.urlencode(p))
        if not j: break
        for m in j['query']['categorymembers']:
            if m['ns'] == 14 and m['title'] not in seen and len(seen) < 30: todo.append(m['title'])
            if m['ns'] == 6: files[m['title']] = c
        if 'continue' in j: cont = dict(j['continue'])
        else: break
print(len(files))
idx = {}
names = sorted(files)
for i in range(0, len(names), 40):
    j = get(API + urllib.parse.urlencode({'action': 'query', 'format': 'json', 'titles': '|'.join(names[i:i+40]), 'prop': 'imageinfo', 'iiprop': 'url|size|extmetadata', 'iiurlwidth': 2000}))
    for p in ((j or {}).get('query') or {}).get('pages', {}).values():
        ii = (p.get('imageinfo') or [{}])[0]; md = ii.get('extmetadata') or {}
        u = ii.get('thumburl') or ii.get('url')
        if not u or u.split('?')[0].lower().endswith(('.pdf', '.djvu', '.tif', '.tiff')) and not ii.get('thumburl'): continue
        b = get(u, binary=True); time.sleep(0.2)
        if not b: continue
        try:
            im = Image.open(io.BytesIO(b)).convert('L'); im.thumbnail((2000, 2000)); fn = 'mb/%04d.jpg' % len(idx); im.save(fn, quality=85)
            idx[fn] = {'title': p['title'], 'cat': files.get(p['title']), 'lic': (md.get('LicenseShortName') or {}).get('value', ''), 'page': ii.get('descriptionurl')}
        except Exception as e: print('bad', p['title'], e)
json.dump(idx, open('mb/index.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('saved', len(idx))
