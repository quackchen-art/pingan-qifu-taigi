"""國家文化記憶庫（民俗與宗教類）：找可商用授權的神像圖片。"""
import json, os, urllib.request, time, io, re
from PIL import Image, ImageDraw, ImageFont
UA = {'User-Agent': 'PinganQifu/1.0 (https://github.com/quackchen-art/pingan-qifu-taigi)'}
def get(url, binary=False):
    for _ in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
                b = r.read(); return b if binary else json.loads(b)
        except Exception as e: err = e; time.sleep(3)
    print('fail', url[:120], err)
os.makedirs('tc', exist_ok=True)
doc = get('https://tcmbdata.culture.tw/v3/api-docs') or {}
pp = {}
for path, ops in (doc.get('paths') or {}).items():
    if 'culture' in path.lower():
        for m, op in ops.items():
            print('API', path, m, [(p.get('name'), p.get('in')) for p in op.get('parameters', [])])
            pp[path] = [p.get('name') for p in op.get('parameters', [])]
names = pp.get('/opendata/dataSet/culture', [])
print('params', names)
import urllib.parse
rows = []
pk = next((n for n in names if n.lower() in ('page', 'pageno', 'pagenum', 'offset', 'start')), 'page')
sk = next((n for n in names if n.lower() in ('size', 'limit', 'pagesize', 'rows', 'perpage')), 'size')
for pg in range(0, 400):
    d = get('https://tcmbdata.culture.tw/opendata/dataSet/culture?' + urllib.parse.urlencode({'subject': 'CULTURE_AND_RELIGION', pk: pg if pk != 'offset' else pg * 500, sk: 500}))
    r = (d or {}).get('rows') or []
    if pg == 0: print('total', (d or {}).get('total'), 'first page rows', len(r))
    if not r: break
    if rows and r[0].get('id') == rows[0].get('id'): print('paging not working'); break
    rows += r
    if len(rows) >= ((d or {}).get('total') or 0): break
print('collected', len(rows))
data = {'rows': rows}
print(type(data), (list(data.keys())[:20] if isinstance(data, dict) else len(data or [])))
print(json.dumps(data, ensure_ascii=False)[:2000])
def find_list(d):
    if isinstance(d, list): return d
    if isinstance(d, dict):
        for v in d.values():
            r = find_list(v)
            if r: return r
    return []
items = find_list(data)
print('items', len(items))
if items: print(json.dumps(items[0], ensure_ascii=False)[:1500])
lic_ok = lambda s: (s or '').strip() in ('CC BY', 'CC BY-SA', 'PDM', 'CC0', 'OGDL') or any(k in (s or '') for k in ('公眾領域', 'PDM', 'CC0', 'CC BY 4', 'CC BY-SA', '政府資料開放', 'OGDL', 'CC BY 3', '姓名標示 4', '姓名標示-相同方式分享'))
lic_bad = lambda s: any(k in (s or '') for k in ('NC', '非商業', 'ND', '禁止改作', '僅限'))
Q = {'yuelao2': ['月老', '月下老', '姻緣'], 'zhuyi2': ['朱衣', '魁星', '文昌'], 'chenghuang2': ['城隍爺', '城隍神像', '城隍尊神', '城隍'], 'baosheng2': ['保生大帝神像', '保生大帝像', '大道公神像'], 'zhusheng2': ['註生娘娘', '註生'], 'tudi2': ['福德正神像', '土地公像', '土地公神像', '福德正神'], 'tudi': ['土地公', '福德正神', '土地'], 'chenghuang': ['城隍'], 'yuelao': ['月老', '月下老人'], 'zhusheng': ['註生娘娘', '註生'],
     'zhuyi': ['朱衣'], 'baosheng': ['保生大帝', '大道公', '吳真人'], 'confucius': ['孔子', '至聖先師'], 'linshui': ['臨水夫人', '陳靖姑', '順天聖母'],
     'fulushou': ['福祿壽', '三星'], 'mazu': ['媽祖', '天上聖母']}
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
lics = {}
for it in items: lics[str(it.get('imageLicense'))] = lics.get(str(it.get('imageLicense')), 0) + 1
print(lics)
out = {}
for key, words in Q.items():
    hits = []
    for it in items:
        t = (it.get('title') or '') + ' ' + ' '.join(it.get('keywords') or [] if isinstance(it.get('keywords'), list) else [str(it.get('keywords') or '')])
        if not any(w in t for w in words): continue
        lic = str(it.get('imageLicense') or '')
        if not lic_ok(lic) or lic_bad(lic): continue
        imgs = it.get('images') or []
        if isinstance(imgs, str): imgs = [imgs]
        imgs = [i.get('url') if isinstance(i, dict) else i for i in imgs]
        imgs = [i for i in imgs if i]
        if imgs: hits.append({'title': it.get('title'), 'lic': lic, 'img': imgs[0], 'url': it.get('tcmbUrl') or it.get('originalUrl'), 'dept': it.get('createDept')})
    hits = [h for h in hits if any(x in (h['title'] or '') for x in ('像', '神', '尊'))][:36]; tiles = []
    for i, h in enumerate(hits):
        b = get(urllib.parse.quote(h['img'], safe=':/'), binary=True)
        if not b: continue
        try: im = Image.open(io.BytesIO(b)).convert('RGB'); h['size'] = im.size; im.thumbnail((300, 300))
        except Exception: continue
        tile = Image.new('RGB', (300, 330), 'white'); tile.paste(im, ((300 - im.width) // 2, (300 - im.height) // 2))
        ImageDraw.Draw(tile).text((4, 308), str(i), fill='red', font=font); tiles.append(tile); h['n'] = i
    if tiles:
        cols = 6; rows = (len(tiles) + cols - 1) // cols
        s = Image.new('RGB', (cols * 300, rows * 330), (220, 220, 220))
        for k, tl in enumerate(tiles): s.paste(tl, ((k % cols) * 300, (k // cols) * 330))
        s.save('tc/%s.jpg' % key, quality=80)
    out[key] = hits; print(key, len(hits), len(tiles), flush=True)
json.dump(out, open('tc/hits.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
