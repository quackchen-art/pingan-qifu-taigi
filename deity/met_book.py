import json, os, urllib.parse, urllib.request, time, io
from PIL import Image
UA = {'User-Agent': 'PinganQifu/1.0 (https://github.com/quackchen-art/pingan-qifu-taigi)'}
os.makedirs('mb', exist_ok=True)
def get(url, binary=False):
    for _ in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                b = r.read(); return b if binary else json.loads(b)
        except Exception as e: err = e; time.sleep(2)
    print('fail', url[:100], err)
ids = set()
for q in ['Butsuzo zui', 'Butsuzō zui', 'Compendium of Buddhist Images', 'Buddhist Images Butsuzo']:
    j = get('https://collectionapi.metmuseum.org/public/collection/v1/search?' + urllib.parse.urlencode({'q': q}))
    ids |= set((j or {}).get('objectIDs') or [])
print(len(ids))
idx = {}
for oid in sorted(ids):
    o = get('https://collectionapi.metmuseum.org/public/collection/v1/objects/%d' % oid)
    if not o or not o.get('isPublicDomain'): continue
    t = (o.get('title') or '') + ' ' + (o.get('objectName') or '')
    if 'utsuz' not in t and 'Buddhist Images' not in t: continue
    imgs = [o.get('primaryImage')] + (o.get('additionalImages') or [])
    print(oid, t, len(imgs))
    for k, u in enumerate(imgs):
        if not u: continue
        b = get(u, binary=True)
        if not b: continue
        fn = 'mb/%d_%03d.jpg' % (oid, k)
        im = Image.open(io.BytesIO(b)).convert('L'); im.thumbnail((2400, 2400)); im.save(fn, quality=85)
        idx[fn] = {'oid': oid, 'title': t, 'url': u, 'page': o.get('objectURL')}
json.dump(idx, open('mb/index.json', 'w'), indent=1)
