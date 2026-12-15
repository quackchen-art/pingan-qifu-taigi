"""維基共享資源：找古籍木刻神像（公有領域），產生候選總覽圖。"""
import json, os, io, urllib.parse, urllib.request, time, sys
from PIL import Image, ImageDraw, ImageFont
UA = {'User-Agent': 'PinganQifu/1.0 (https://github.com/quackchen-art/pingan-qifu-taigi)'}
os.makedirs('out', exist_ok=True)
def get(url, binary=False):
    for _ in range(2):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
                b = r.read(); return b if binary else json.loads(b)
        except Exception as e: err = e; time.sleep(1)
    print('fail', url[:100], err); return None
Q = json.load(open('deity/queries_cn.json', encoding='utf-8'))
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
allc = {}
for key, terms in Q.items():
    cands, seen = [], set()
    for t in terms:
        j = get('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode({'action': 'query', 'format': 'json', 'generator': 'search',
            'gsrsearch': t, 'gsrnamespace': 6, 'gsrlimit': 20, 'prop': 'imageinfo', 'iiprop': 'url|extmetadata|size', 'iiurlwidth': 400}))
        for p in ((j or {}).get('query') or {}).get('pages', {}).values():
            ii = (p.get('imageinfo') or [{}])[0]; md = ii.get('extmetadata') or {}
            lic = (md.get('LicenseShortName') or {}).get('value', '')
            if not any(k in lic.lower() for k in ('public domain', 'cc0', 'pd')) or not ii.get('thumburl') or ii['thumburl'] in seen: continue
            seen.add(ii['thumburl'])
            cands.append({'title': p['title'], 'lic': lic, 'thumb': ii['thumburl'], 'full': ii.get('url'), 'page': ii.get('descriptionurl'),
                          'size': [ii.get('width'), ii.get('height')], 'date': (md.get('DateTimeOriginal') or {}).get('value', '')[:60], 'q': t})
    cands = cands[:36]; tiles = []
    for i, c in enumerate(cands):
        b = get(c['thumb'], binary=True)
        if not b: continue
        try: im = Image.open(io.BytesIO(b)).convert('RGB'); im.thumbnail((300, 300))
        except Exception: continue
        tile = Image.new('RGB', (300, 330), 'white'); tile.paste(im, ((300 - im.width) // 2, (300 - im.height) // 2))
        ImageDraw.Draw(tile).text((6, 302), str(i), fill='red', font=font); tiles.append(tile); c['n'] = i
    if tiles:
        cols = 6; rows = (len(tiles) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * 300, rows * 330), (230, 230, 230))
        for k, t in enumerate(tiles): sheet.paste(t, ((k % cols) * 300, (k // cols) * 330))
        sheet.save('out/cn_%s.jpg' % key, quality=80)
    allc[key] = cands
    json.dump(allc, open('out/cn.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
