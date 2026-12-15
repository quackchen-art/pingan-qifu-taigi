import json, os, urllib.parse, urllib.request, time, io
from PIL import Image, ImageDraw, ImageFont
UA = {'User-Agent': 'PinganQifu/1.0 (https://github.com/quackchen-art/pingan-qifu-taigi)'}
def get(url, binary=False):
    for _ in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                b = r.read(); return b if binary else json.loads(b)
        except Exception as e: err = e; time.sleep(2)
    print('fail', url[:120], err)
Q = json.load(open('deity/wellcome_q.json', encoding='utf-8'))
os.makedirs('wc', exist_ok=True)
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
allc = {}
for key, terms in Q.items():
    cands, seen = [], set()
    for t in terms:
        j = get('https://api.wellcomecollection.org/catalogue/v2/images?' + urllib.parse.urlencode({'query': t, 'pageSize': 20, 'include': 'source.contributors'}))
        for r in (j or {}).get('results', []):
            lic = ((r.get('locations') or [{}])[0].get('license') or {}).get('id', '')
            if lic not in ('pdm', 'cc-0', 'cc-by'): continue
            u = (r.get('locations') or [{}])[0].get('url', '')
            if not u or r['id'] in seen: continue
            seen.add(r['id'])
            cands.append({'id': r['id'], 'title': (r.get('source') or {}).get('title', ''), 'lic': lic, 'iiif': u, 'q': t})
    cands = cands[:24]; tiles = []
    for i, c in enumerate(cands):
        b = get(c['iiif'].replace('/info.json', '/full/!300,300/0/default.jpg'), binary=True)
        if not b: continue
        try: im = Image.open(io.BytesIO(b)).convert('RGB')
        except Exception: continue
        tile = Image.new('RGB', (300, 330), 'white'); tile.paste(im, ((300 - im.width) // 2, (300 - im.height) // 2))
        ImageDraw.Draw(tile).text((4, 306), '%d %s' % (i, c['lic']), fill='red', font=font); tiles.append(tile); c['n'] = i
    if tiles:
        cols = 6; rows = (len(tiles) + cols - 1) // cols
        s = Image.new('RGB', (cols * 300, rows * 330), (220, 220, 220))
        for k, t in enumerate(tiles): s.paste(t, ((k % cols) * 300, (k // cols) * 330))
        s.save('wc/%s.jpg' % key, quality=80)
    allc[key] = cands
    print(key, len(cands), len(tiles))
json.dump(allc, open('wc/cands.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
