"""把片段清單的 漢字＋台羅 變成藍鵲（BlueMagpie-TTS V2）的寫法：[漢字]{台:台-羅-讀-音}，一個逗點一段。"""
import re
ZP = '，。；、：！？,.;:!? '
def _split(s, puncts):
    out, cur = [], ''
    for ch in s:
        if ch in puncts:
            if cur.strip(): out.append([cur.strip(), ''])
            if out: out[-1][1] += ch
            cur = ''
        else: cur += ch
    if cur.strip(): out.append([cur.strip(), ''])
    return out
def markup(han, tl):
    """回傳 (藍鵲文字, 字數和音節數對不上的段數)"""
    T = _split(tl, ',.;:!?')
    H = _split(han, '，。；、：！？,.;:!? ') if han else []
    bad = 0
    if han and len(H) == len(T):
        parts = []
        for (h, hp), (t, tp) in zip(H, T):
            syl = [x for x in re.split(r'[\s\-]+', t) if x]
            if len(syl) != len(h): bad += 1
            parts.append('[%s]{台:%s}%s' % (h, '-'.join(syl), (hp.strip() or '，')))
        text = ''.join(parts)
    else:
        # 漢字和台羅的斷句對不上（或沒有漢字）：照台羅的斷句走，漢字依音節數一段一段分過去
        hc = [ch for ch in han if re.match(r'[\u3400-\u9fff]', ch)]
        tot = sum(len([x for x in re.split(r'[\s\-]+', t) if x]) for t, _ in T)
        if han and tot != len(hc): bad += 1
        parts, i = [], 0
        for t, tp in T:
            syl = [x for x in re.split(r'[\s\-]+', t) if x]
            h = ''.join(hc[i:i + len(syl)]) if len(hc) >= i + len(syl) else '字' * len(syl); i += len(syl)
            parts.append('[%s]{台:%s}%s' % (h, '-'.join(syl), {',': '，', '.': '。', ';': '；', ':': '：', '!': '！', '?': '？'}.get((tp.strip() or ',')[0], '，')))
        text = ''.join(parts)
    if text[-1] in '，；、：': text = text[:-1] + '。'
    return '[台語]' + text, bad
if __name__ == '__main__':
    import json, sys
    m = json.load(open(sys.argv[1], encoding='utf-8')); n = 0
    for c in m:
        t, b = markup(c.get('han', ''), c['tl']); n += b
        if b or c['id'] in ('open/dao-0', 'sy/ai1', 'kin/agong', 'su/f2', 'kw/w5445827-0'): print(c['id'], b, t[:150])
    print('片段', len(m), '對不上的段', n)
