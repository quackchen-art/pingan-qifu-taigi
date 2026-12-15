"""到開放授權的博物館搜尋神明畫像，每位神明產生一張候選總覽圖。
只收 CC0／公有領域的作品。"""
import json, os, io, urllib.parse, urllib.request, time
from PIL import Image, ImageDraw, ImageFont

import sys
Q = json.load(open('deity/queries.json', encoding='utf-8'))
SH, NSH = int(sys.argv[1]), int(sys.argv[2])
Q = [d for i, d in enumerate(Q) if i % NSH == SH]
UA = {'User-Agent': 'PinganQifu/1.0 (https://github.com/quackchen-art/pingan-qifu-taigi)'}
os.makedirs('out', exist_ok=True)


def get(url, binary=False, tries=2):
    err = None
    for _ in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=15) as r:
                b = r.read()
                return b if binary else json.loads(b)
        except Exception as e:
            err = e
            time.sleep(2)
    print('  fail', url[:120], err)
    return None


def cleveland(q):
    j = get('https://openaccess-api.clevelandart.org/api/artworks/?' + urllib.parse.urlencode({'q': q, 'has_image': 1, 'cc0': 1, 'limit': 10}))
    for a in (j or {}).get('data', []):
        ims = a.get('images') or {}
        im = ims.get('web') or {}
        if im.get('url'):
            yield {'src': 'Cleveland Museum of Art (CC0)', 'title': a.get('title'), 'date': a.get('creation_date'),
                   'culture': ', '.join(a.get('culture') or []), 'thumb': im['url'],
                   'full': (ims.get('print') or im).get('url'), 'page': a.get('url')}


def met(q):
    j = get('https://collectionapi.metmuseum.org/public/collection/v1/search?' + urllib.parse.urlencode({'q': q, 'hasImages': 'true'}))
    for oid in ((j or {}).get('objectIDs') or [])[:8]:
        o = get('https://collectionapi.metmuseum.org/public/collection/v1/objects/%d' % oid)
        if o and o.get('isPublicDomain') and o.get('primaryImageSmall'):
            yield {'src': 'The Metropolitan Museum of Art (CC0)', 'title': o.get('title'), 'date': o.get('objectDate'),
                   'culture': o.get('culture'), 'thumb': o['primaryImageSmall'], 'full': o.get('primaryImage'),
                   'page': o.get('objectURL')}


def aic(q):
    j = get('https://api.artic.edu/api/v1/artworks/search?' + urllib.parse.urlencode({
        'q': q, 'query[term][is_public_domain]': 'true', 'fields': 'id,title,image_id,date_display,place_of_origin', 'limit': 10}))
    for a in (j or {}).get('data', []):
        if a.get('image_id'):
            yield {'src': 'Art Institute of Chicago (CC0)', 'title': a.get('title'), 'date': a.get('date_display'),
                   'culture': a.get('place_of_origin'),
                   'thumb': 'https://www.artic.edu/iiif/2/%s/full/400,/0/default.jpg' % a['image_id'],
                   'full': 'https://www.artic.edu/iiif/2/%s/full/1686,/0/default.jpg' % a['image_id'],
                   'page': 'https://www.artic.edu/artworks/%d' % a['id']}


def commons(q):
    j = get('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode({
        'action': 'query', 'format': 'json', 'generator': 'search', 'gsrsearch': q + ' filetype:bitmap', 'gsrnamespace': 6,
        'gsrlimit': 12, 'prop': 'imageinfo', 'iiprop': 'url|extmetadata', 'iiurlwidth': 400}))
    for p in ((j or {}).get('query') or {}).get('pages', {}).values():
        ii = (p.get('imageinfo') or [{}])[0]
        md = ii.get('extmetadata') or {}
        lic = (md.get('LicenseShortName') or {}).get('value', '')
        if not any(k in lic.lower() for k in ('public domain', 'cc0', 'pd')):
            continue
        yield {'src': 'Wikimedia Commons (' + lic + ')', 'title': p.get('title'),
               'date': (md.get('DateTimeOriginal') or {}).get('value', '')[:40], 'culture': '',
               'thumb': ii.get('thumburl'), 'full': ii.get('url'), 'page': ii.get('descriptionurl')}


try:
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
except Exception:
    font = ImageFont.load_default()

summary = {}
for d in Q:
    key, terms = d['key'], d['q']
    print(key, terms, flush=True)
    cands, seen = [], set()
    for t in terms:
        for fn in (cleveland, met, aic, commons):
            try:
                for c in fn(t):
                    if not c.get('thumb') or c['thumb'] in seen:
                        continue
                    seen.add(c['thumb'])
                    c['q'] = t
                    cands.append(c)
            except Exception as e:
                print('  err', fn.__name__, e)
    cands = cands[:30]
    tiles = []
    for i, c in enumerate(cands):
        b = get(c['thumb'], binary=True)
        if not b:
            continue
        try:
            im = Image.open(io.BytesIO(b)).convert('RGB')
            im.thumbnail((300, 300))
        except Exception:
            continue
        tile = Image.new('RGB', (300, 330), 'white')
        tile.paste(im, ((300 - im.width) // 2, (300 - im.height) // 2))
        ImageDraw.Draw(tile).text((6, 302), str(i), fill='red', font=font)
        tiles.append(tile)
        c['n'] = i
    if tiles:
        cols = 6
        rows = (len(tiles) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * 300, rows * 330), (230, 230, 230))
        for k, t in enumerate(tiles):
            sheet.paste(t, ((k % cols) * 300, (k // cols) * 330))
        sheet.save('out/%s.jpg' % key, quality=80)
    summary[key] = cands
    json.dump(summary, open('out/candidates-%d.json' % SH, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
