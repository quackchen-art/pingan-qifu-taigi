import json, os, urllib.parse, urllib.request, time, io
from PIL import Image, ImageDraw, ImageFont
UA = {'User-Agent': 'PinganQifu/1.0 (https://github.com/quackchen-art/pingan-qifu-taigi)'}
def get(url, binary=False):
    for _ in range(2):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                b = r.read(); return b if binary else json.loads(b)
        except Exception as e: err = e; time.sleep(2)
    print('fail', url[:120], err)
Q = json.load(open('deity/search2_q.json', encoding='utf-8'))
os.makedirs('s2', exist_ok=True)
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
allc = {}
def commons(t):
    j = get('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode({'action': 'query', 'format': 'json', 'generator': 'search', 'gsrsearch': t + ' filetype:bitmap', 'gsrnamespace': 6, 'gsrlimit': 25, 'prop': 'imageinfo', 'iiprop': 'url|extmetadata|size', 'iiurlwidth': 300}))
    for p in ((j or {}).get('query') or {}).get('pages', {}).values():
        ii = (p.get('imageinfo') or [{}])[0]; md = ii.get('extmetadata') or {}
        lic = (md.get('LicenseShortName') or {}).get('value', '')
        L = lic.lower()
        if not (any(k in L for k in ('public domain', 'cc0', 'pd')) or L in ('cc by 4.0', 'cc by 3.0', 'cc by 2.0', 'cc by 2.5')): continue
        yield {'src': 'commons', 'title': p['title'], 'lic': lic, 'thumb': ii.get('thumburl'), 'full': ii.get('url'), 'page': ii.get('descriptionurl'), 'size': [ii.get('width'), ii.get('height')],
               'artist': (md.get('Artist') or {}).get('value', '')[:120], 'date': (md.get('DateTimeOriginal') or {}).get('value', '')[:60]}
def smithsonian(t):
    j = get('https://api.si.edu/openaccess/api/v1.0/search?' + urllib.parse.urlencode({'q': t + ' AND online_media_type:"Images"', 'rows': 15, 'api_key': 'DEMO_KEY'}))
    for r in ((j or {}).get('response') or {}).get('rows', []):
        c = (r.get('content') or {}); dnr = c.get('descriptiveNonRepeating') or {}
        media = ((dnr.get('online_media') or {}).get('media') or [])
        if not media or (dnr.get('metadata_usage') or {}).get('access') != 'CC0': continue
        m = media[0]
        yield {'src': 'smithsonian', 'title': r.get('title'), 'lic': 'CC0', 'thumb': m.get('thumbnail'), 'full': m.get('content'), 'page': dnr.get('record_link') or dnr.get('guid'), 'size': None}
for key, terms in Q.items():
    cands, seen = [], set()
    for t in terms:
        for fn in (commons, smithsonian):
            try:
                for c in fn(t):
                    if not c['thumb'] or c['thumb'] in seen: continue
                    seen.add(c['thumb']); c['q'] = t; cands.append(c)
            except Exception as e: print('err', e)
    cands = cands[:36]; tiles = []
    for i, c in enumerate(cands):
        b = get(c['thumb'], binary=True)
        if not b: continue
        try: im = Image.open(io.BytesIO(b)).convert('RGB'); im.thumbnail((300, 300))
        except Exception: continue
        tile = Image.new('RGB', (300, 330), 'white'); tile.paste(im, ((300 - im.width) // 2, (300 - im.height) // 2))
        ImageDraw.Draw(tile).text((4, 306), '%d %s' % (i, c['lic'][:14]), fill='red', font=font); tiles.append(tile); c['n'] = i
    if tiles:
        cols = 6; rows = (len(tiles) + cols - 1) // cols
        s = Image.new('RGB', (cols * 300, rows * 330), (220, 220, 220))
        for k, tl in enumerate(tiles): s.paste(tl, ((k % cols) * 300, (k // cols) * 330))
        s.save('s2/%s.jpg' % key, quality=80)
    allc[key] = cands; print(key, len(cands), len(tiles), flush=True)
    json.dump(allc, open('s2/cands.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
