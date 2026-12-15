import json, os, urllib.parse, urllib.request, time
UA = {'User-Agent': 'PinganQifu/1.0 (https://github.com/quackchen-art/pingan-qifu-taigi)'}
os.makedirs('ss', exist_ok=True)
def get(url, binary=False):
    for _ in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                b = r.read(); return b if binary else json.loads(b)
        except Exception as e: err = e; time.sleep(2)
    print('fail', url[:100], err)
items = {}
for q in ['intitle:三教源流搜神大全', 'intitle:搜神大全', 'intitle:列仙全傳', 'intitle:列仙酒牌', 'intitle:有象列仙全傳']:
    cont = {}
    while True:
        p = {'action': 'query', 'format': 'json', 'generator': 'search', 'gsrsearch': q, 'gsrnamespace': 6, 'gsrlimit': 50,
             'prop': 'imageinfo', 'iiprop': 'url|extmetadata|size'}
        p.update(cont)
        j = get('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(p))
        if not j: break
        for pg in (j.get('query') or {}).get('pages', {}).values():
            ii = (pg.get('imageinfo') or [{}])[0]; md = ii.get('extmetadata') or {}
            items[pg['title']] = {'url': ii.get('url'), 'lic': (md.get('LicenseShortName') or {}).get('value', ''), 'size': [ii.get('width'), ii.get('height')], 'page': ii.get('descriptionurl')}
        if 'continue' in j and len(items) < 600: cont = {'gsroffset': j['continue']['gsroffset'], 'continue': j['continue']['continue']}
        else: break
print(len(items))
for i, (t, v) in enumerate(sorted(items.items())):
    if not v['url'] or not v['url'].lower().endswith(('.jpg', '.jpeg', '.png', '.tif', '.tiff')) or (v['size'][0] or 0) * (v['size'][1] or 0) > 40e6: continue
    b = get(v['url'], binary=True)
    if b:
        fn = 'ss/%03d%s' % (i, os.path.splitext(v['url'])[1].lower()); open(fn, 'wb').write(b); v['file'] = fn
json.dump(items, open('ss/index.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
