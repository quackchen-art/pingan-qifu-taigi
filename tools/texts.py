"""試聽用的經文與疏文：每個字的台語文讀音（台羅、聲調數字），人名另列國語／台語兩種念法。"""
import re, unicodedata

NAMES = {'王大明': 'ong5 tai7 bing5', '陳阿好': 'tan5 a1 ho2'}

RAW = [
 ('01-心經', '觀自在菩薩，行深般若波羅蜜多時，照見五蘊皆空，度一切苦厄。',
  'kuan1 tsu7 tsai7 phoo5 sat4 hing5 tshim1 pua1 jia2 pho1 lo5 bit8 to1 si5 tsiau3 kian3 ngoo2 un3 kai1 khong1 too7 it4 tshe3 khoo2 ik4'),
 ('02-太上感應篇', '禍福無門，惟人自召；善惡之報，如影隨形。', 'ho7 hok4 bu5 bun5 ui5 jin5 tsu7 tiau7 sian7 ok4 tsi1 po3 ju5 ing2 sui5 hing5'),
 ('03-清靜經', '人能常清靜，天地悉皆歸。', 'jin5 ling5 siong5 tshing1 tsing7 thian1 te7 sik4 kai1 kui1'),
 ('04-藥師佛聖號', '南無消災延壽藥師佛。南無消災延壽藥師佛。南無消災延壽藥師佛。', ' '.join(['lam5 boo5 siau1 tsai1 ian5 siu7 iok8 su1 hut8'] * 3)),
 ('05-疏文-為母親祈福',
  '伏以天道無私，至誠可格；神恩廣大，有感斯通。今有弟子{王大明}，本命戊戌年正月十九日建生。偕同母親{陳阿好}，同心祈福。'
  '謹具疏文，虔誠叩稟觀音佛祖座前。祈求家宅安寧，上下和順，出入平安。伏願天恩浩蕩，聖澤汪洋，垂憐下情，成全所願。謹疏。'
  '天運丙午年冬月初七日。弟子{王大明}百拜謹呈。',
  'hok8 i2 thian1 to7 bu5 su1 tsi3 sing5 kho2 kik4 sin5 un1 kong2 tai7 iu2 kam2 su1 thong1 '
  'kim1 iu2 te7 tsu2 pun2 bing7 boo7 sut4 lian5 tsing1 guat8 sip8 kiu2 jit8 kian3 sing1 kai1 tong5 bio2 tshin1 tong5 sim1 ki5 hok4 '
  'kin2 ku7 soo3 bun5 khian5 sing5 khio3 pin2 kuan1 im1 hut8 tsoo2 tso7 tsian5 ki5 kiu5 ka1 tik8 an1 ling5 siong7 ha7 ho5 sun7 tshut4 jip8 ping5 an1 '
  'hok8 guan7 thian1 un1 ho7 tong7 sing3 tik8 ong1 iong5 sui5 lian5 ha7 tsing5 sing5 tsuan5 soo2 guan7 kin2 soo3 '
  'thian1 un7 ping2 ngoo2 lian5 tong1 guat8 tshoo1 tshit4 jit8 te7 tsu2 pik4 pai3 kin2 thing5'),
]
HAN = re.compile(r'[㐀-鿿]')

def tokens(text, readings):
    """→ [('han', 漢字片語, [音節…]), ('name', 名字), ('punct', 標點)]，片語以標點與名字為界。"""
    syl = readings.split(); k = 0; out = []; i = 0
    while i < len(text):
        c = text[i]
        if c == '{':
            j = text.index('}', i); out.append(('name', text[i + 1:j])); i = j + 1; continue
        if HAN.match(c):
            if out and out[-1][0] == 'han':
                out[-1] = ('han', out[-1][1] + c, out[-1][2] + [syl[k]])
            else:
                out.append(('han', c, [syl[k]]))
            k += 1
        else:
            out.append(('punct', c))
        i += 1
    assert k == len(syl), (text, k, len(syl))
    return out

def items():
    return [(n, tokens(t, r)) for n, t, r in RAW]

# ---- 聲調數字 → 調號 ----
MARK = {'2': '́', '3': '̀', '5': '̂', '7': '̄', '8': '̍', '9': '̆'}

def _place(body):
    """台羅/白話字共用的標調位置：a > oo/o > e > (iu→u, ui→i 取後者) > 其他母音 > m/ng 的 m/n。"""
    low = body.lower()
    for v in ('a', 'oo', 'o', 'e'):
        p = low.find(v)
        if p >= 0:
            return p
    if 'iu' in low: return low.find('iu') + 1
    if 'ui' in low: return low.find('ui') + 1
    for v in ('i', 'u'):
        p = low.find(v)
        if p >= 0: return p
    p = low.find('m')
    if p >= 0: return p
    return low.find('n')

def mark(s):
    body, tone = (s[:-1], s[-1]) if s[-1].isdigit() else (s, '1')
    if tone in ('1', '4'):
        return body
    p = _place(body)
    return unicodedata.normalize('NFC', body[:p + 1] + MARK[tone] + body[p + 1:])

def tailo(s):
    return mark(s)

def poj(s):
    """台羅 → 白話字（教會羅馬字），供只吃白話字的模型使用。"""
    body, tone = (s[:-1], s[-1]) if s[-1].isdigit() else (s, '1')
    b = body
    b = re.sub(r'^tsh', 'chh', b); b = re.sub(r'^ts', 'ch', b)
    b = b.replace('ua', 'oa').replace('ue', 'oe')
    b = re.sub(r'ing$', 'eng', b); b = re.sub(r'ik$', 'ek', b)
    nasal = b.endswith('nn')
    if nasal: b = b[:-2]
    oo = 'oo' in b
    if oo: b = b.replace('oo', 'o')
    m = unicodedata.normalize('NFD', mark(b + tone))
    if oo:
        i = m.lower().find('o')
        j = i + 1
        while j < len(m) and unicodedata.combining(m[j]): j += 1
        m = m[:j] + '͘' + m[j:]
    if nasal: m += 'ⁿ'
    return unicodedata.normalize('NFC', m)

if __name__ == '__main__':
    for n, t in items():
        print(n, ' '.join(' '.join(tailo(x) for x in tok[2]) if tok[0] == 'han' else tok[1] for tok in t)[:160])
        print('   POJ', ' '.join(' '.join(poj(x) for x in tok[2]) if tok[0] == 'han' else tok[1] for tok in t)[:120])
