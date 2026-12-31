#!/usr/bin/env python3
"""藍鵲（BlueMagpie-TTS V2，Apache 2.0）候選聲音：男聲、宮廟司儀、莊重、鏗鏘有力。
在 BlueMagpie-TTS-v2 資料夾執行：python bm_voices.py <manifest.json> <輸出資料夾>
每個候選聲音念同樣幾段，並把聲音特徵存成 voice.npy，選定後量產每一段都用同一個。"""
import json, os, sys, time
from pathlib import Path
import numpy as np, soundfile as sf
sys.path.insert(0, 'renderer-v5'); sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import Engine
from bm_markup import markup

CANDS = [
    ('A', '中年男性，聲音低沉渾厚宏亮，咬字清楚有力；宮廟司儀恭讀祝禱文的語氣，莊重肅穆、鏗鏘有力，語速偏慢。'),
    ('B', '說話者聲音：音高偏低，音色渾厚宏亮，咬字清楚有力，語速偏慢。說話方式：廟會司儀恭讀疏文的語氣，一句一頓、鏗鏘有力。情緒：莊重虔誠。'),
    ('C', '年長男性，嗓音厚實有共鳴，中氣十足，像廟裡主持法會的司儀，莊嚴、字字清楚，語速緩慢。'),
]
SEEDS = [7, 21]
IDS = ['open/dao-0', 'body/health-0', 'su/f2', 'to/dao-三官大帝', 'kin/agong', 'kw/w5445827-0', 'sy/ai1', 'age/2']
RATE = 0.8

# 快速版：BM_ONLY=A7,B21 只做這幾個候選；BM_N=4 每個只念前幾段
only = [x for x in os.environ.get('BM_ONLY', '').split(',') if x]
if os.environ.get('BM_N'): IDS = IDS[:int(os.environ['BM_N'])]
clips = {c['id']: c for c in json.load(open(sys.argv[1], encoding='utf-8'))}
out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
t0 = time.time(); eng = Engine(device='cpu'); print('engine', round(time.time() - t0), 's', flush=True)
index = []
for name, desc in CANDS:
    for seed in SEEDS:
        tag = f'{name}{seed}'
        if only and tag not in only: continue
        d = out / tag; d.mkdir(exist_ok=True); voice = None; rows = []
        for i, cid in enumerate(IDS):
            c = clips[cid]; text, _ = markup(c.get('han', ''), c['tl'])
            kw = dict(description=desc, seed=seed, rate=RATE)
            if voice is not None: kw['voice'] = voice
            t = time.time()
            try:
                y, info = eng.synth(text, **kw)
            except Exception as e:
                print(tag, cid, 'FAILED', repr(e)[:200], flush=True); rows.append({'id': cid, 'error': repr(e)[:200]}); continue
            if voice is None and info.get('voice') is not None:
                voice = np.asarray(info['voice'], np.float32); np.save(d / 'voice.npy', voice)
            y = np.asarray(y, np.float32); sf.write(d / f'{i + 1}.wav', y, 16000, subtype='PCM_16')
            rows.append({'id': cid, 'han': c.get('han', ''), 'file': f'{tag}/{i + 1}.mp3', 'sec': round(len(y) / 16000, 2), 'cost': round(time.time() - t, 1)})
            print(tag, cid, rows[-1]['sec'], 's in', rows[-1]['cost'], 's', flush=True)
        index.append({'tag': tag, 'desc': desc, 'seed': seed, 'rate': RATE, 'clips': rows})
        json.dump(index, open(out / 'index.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(index, open(out / 'index.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('total', round(time.time() - t0), 's')
