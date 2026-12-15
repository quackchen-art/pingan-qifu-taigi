import json, os, urllib.parse, urllib.request, time, subprocess, glob
from PIL import Image, ImageDraw, ImageFont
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
os.makedirs('pp', exist_ok=True)
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
for key, title in books.items():
    j = get(API + urllib.parse.urlencode({'action': 'query', 'format': 'json', 'titles': title, 'prop': 'imageinfo', 'iiprop': 'url'}))
    u = list(j['query']['pages'].values())[0]['imageinfo'][0]['url']
    b = get(u, binary=True)
    if not b: continue
    open('/tmp/%s.pdf' % key, 'wb').write(b)
    os.makedirs('pp/' + key, exist_ok=True)
    subprocess.run(['pdftoppm', '-gray', '-jpeg', '-jpegopt', 'quality=82', '-scale-to', '1800', '/tmp/%s.pdf' % key, 'pp/%s/p' % key], check=False)
    pages = sorted(glob.glob('pp/%s/p*.jpg' % key))
    print(key, len(pages))
    for s in range(0, len(pages), 24):
        sheet = Image.new('L', (6 * 300, 4 * 330), 200)
        for k, f in enumerate(pages[s:s + 24]):
            im = Image.open(f); im.thumbnail((300, 300)); t = Image.new('L', (300, 330), 255); t.paste(im, ((300 - im.width) // 2, 0))
            ImageDraw.Draw(t).text((5, 305), os.path.basename(f), fill=0, font=font); sheet.paste(t, ((k % 6) * 300, (k // 6) * 330))
        sheet.save('pp/sheet_%s_%02d.jpg' % (key, s // 24), quality=75)
