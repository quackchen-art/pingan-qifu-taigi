import json, os, urllib.parse, urllib.request, time, subprocess
UA = {'User-Agent': 'PinganQifu/1.0 (https://github.com/quackchen-art/pingan-qifu-taigi)'}
API = 'https://commons.wikimedia.org/w/api.php?'
def get(url, binary=False):
    for _ in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                b = r.read(); return b if binary else json.loads(b)
        except Exception as e: err = e; time.sleep(3)
    print('fail', url[:120], err)
books = json.load(open('deity/pdf_books.json', encoding='utf-8'))
want = json.load(open('deity/pdf_hi.json'))
os.makedirs('hi', exist_ok=True)
for key, pages in want.items():
    j = get(API + urllib.parse.urlencode({'action': 'query', 'format': 'json', 'titles': books[key], 'prop': 'imageinfo', 'iiprop': 'url'}))
    u = list(j['query']['pages'].values())[0]['imageinfo'][0]['url']
    open('/tmp/b.pdf', 'wb').write(get(u, binary=True))
    for p in pages:
        subprocess.run(['pdftoppm', '-gray', '-jpeg', '-jpegopt', 'quality=90', '-r', '600', '-f', str(p), '-l', str(p), '/tmp/b.pdf', 'hi/%s_%02d' % (key, p)])
subprocess.run('ls -la hi', shell=True)
