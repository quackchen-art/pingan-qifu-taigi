#!/usr/bin/env python3
"""把 APP 會朗讀的經文與疏文片段，轉成台語台羅（文讀音），輸出 manifest.json 給 OmniVoice 批次產生音檔。
用法：python build_manifest.py data.json > manifest.json"""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from texts import tailo

D = {}
for ln in open(HERE / 'readings.txt', encoding='utf-8'):
    ln = ln.strip()
    if ln and not ln.startswith('#'):
        c, r = ln.split(); D[c] = r
W = {}
for ln in open(HERE / 'words.txt', encoding='utf-8'):
    ln = ln.strip()
    if ln and not ln.startswith('#'):
        w, *r = ln.split(); assert len(w) == len(r), ln; W[w] = r
HAN = re.compile(r'[㐀-鿿]')
PUNCT = {'，': ', ', '、': ', ', '；': ', ', '：': ', ', '。': '. ', '！': '. ', '？': '. ', '…': ', '}
missing = set()

def to_tl(text):
    out = []; i = 0
    while i < len(text):
        hit = None
        for L in range(6, 1, -1):
            if text[i:i + L] in W: hit = text[i:i + L]; break
        if hit:
            out += [tailo(x) for x in W[hit]]; i += len(hit); continue
        c = text[i]
        if HAN.match(c):
            if c in D: out.append(tailo(D[c]))
            else: missing.add(c)
        elif c in PUNCT:
            out.append(PUNCT[c].strip())
        i += 1
    s = ''
    for t in out:
        if t in (',', '.'): s = s.rstrip() + t + ' '
        else: s += t + ' '
    return s.strip()

data = json.load(open(sys.argv[1], encoding='utf-8'))
clips = []
def add(cid, text): clips.append({'id': cid, 'han': text, 'tl': to_tl(text)})

clean = lambda s: re.sub(r'[《》〈〉（）()]', ' ', s).replace('・', '，').strip()
for k, su in data['SU'].items():
    body = su.get('say') or su['t']
    if su.get('r'): body = body * su['r']
    add('su/' + k, clean(su['s']) + '。' + body)
for f, arr in data['OPEN'].items():
    for i, t in enumerate(arr): add(f'open/{f}-{i}', t)
for f, arr in data['CLOSE'].items():
    for i, t in enumerate(arr): add(f'close/{f}-{i}', t)
for c, arr in data['BODY'].items():
    for i, t in enumerate(arr): add(f'body/{c}-{i}', t)
F = data['FAITH']; deities = {'dao': set(), 'fo': set()}
for f in ('dao', 'fo'):
    for c, arr in data['DEITY'][f].items(): deities[f].update(arr)
for f in ('dao', 'fo'):
    for n in sorted(deities[f]): add(f'to/{f}-{n}', '謹具疏文，虔誠叩稟' + n + F[f]['honor'] + '。')
for n in ('上天', '天地神明', '皇天后土'): add(f'to/gen-{n}', '謹具此文，虔誠敬稟' + n + '。')
for f in ('dao', 'fo', 'gen'):
    add(f'w/jinyou-{f}', '今有' + F[f]['self']); add(f'w/sign-{f}', F[f]['self'])
for cid, t in [('w/chengxin', '誠心祈願。'), ('w/shuai', '謹率闔家眷屬，同心祈福。'), ('w/xietong', '偕同'), ('w/tongxin', '，同心祈福。'),
               ('w/wei', '為'), ('w/qiancheng', '虔誠祈福。'), ('w/jiansheng', '建生，'), ('w/zhu4', '四柱'), ('w/zhu3', '三柱'),
               ('w/weixiang', '時辰未詳，'), ('w/baibai', '百拜謹呈。'), ('w/jingcheng', '敬呈。'), ('w/jihejia', '暨闔家'), ('w/leap', '閏')]:
    add(cid, t)
for r in data['RELS']: add('rel/' + r, r)
GAN, ZHI = '甲乙丙丁戊己庚辛壬癸', '子丑寅卯辰巳午未申酉戌亥'
GZ = [GAN[i % 10] + ZHI[i % 12] for i in range(60)]
for g in GZ:
    add('bm/' + g, '本命' + g + '年'); add('ty/' + g, '天運' + g + '年'); add('gz/' + g, g + '、')
for m in data['LM']: add('mon/' + m, m)
DAYS = ['初' + c for c in '一二三四五六七八九十'] + ['十' + c for c in '一二三四五六七八九'] + ['二十'] + ['廿' + c for c in '一二三四五六七八九'] + ['三十']
for d in DAYS: add('day/' + d, d + '日')
for h in data['HOURS']: add('hour/' + h[0], h[0] + '時')
CN = '零一二三四五六七八九'
def num(n):
    if n < 10: return CN[n]
    if n < 20: return '十' + (CN[n % 10] if n % 10 else '')
    if n < 100: return CN[n // 10] + '十' + (CN[n % 10] if n % 10 else '')
    r = n % 100
    return CN[n // 100] + '百' + ('' if r == 0 else ('零' + CN[r] if r < 10 else ('一' if r < 20 else '') + num(r)))
for n in range(1, 121): add(f'age/{n}', '行庚' + num(n) + '歲。')
seq = {}
for c in clips:
    pre = c['id'].split('/')[0]; seq[pre] = seq.get(pre, 0) + 1; c['file'] = f'{pre}/{seq[pre]:04d}'
if missing: sys.stderr.write('缺讀音：' + ''.join(sorted(missing)) + '\n')
json.dump(clips, sys.stdout, ensure_ascii=False, indent=0)
