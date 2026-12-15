import json, os, urllib.request
UA = {'User-Agent': 'PinganQifu/1.0 (https://github.com/quackchen-art/pingan-qifu-taigi)'}
os.makedirs('full', exist_ok=True)
for d in json.load(open('deity/fetch.json', encoding='utf-8')):
    for u in (d['url'], d['thumb']):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60) as r:
                open('full/%s.jpg' % d['key'], 'wb').write(r.read()); print('ok', d['key']); break
        except Exception as e: print('fail', d['key'], e)
