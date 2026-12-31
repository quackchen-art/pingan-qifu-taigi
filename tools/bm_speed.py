#!/usr/bin/env python3
"""選定的聲音（bm/voice.npy）用不同速度念同樣幾段，給人挑速度。
在 BlueMagpie-TTS-v2 資料夾執行：python bm_speed.py <manifest.json> <輸出資料夾> <bm 資料夾> <速度>"""
import json, sys, time
from pathlib import Path
import numpy as np, soundfile as sf
sys.path.insert(0, 'renderer-v5'); sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import Engine
from bm_markup import markup
IDS = ['open/dao-0', 'body/health-0', 'su/f2', 'to/dao-三官大帝', 'kin/agong', 'age/2']
clips = {c['id']: c for c in json.load(open(sys.argv[1], encoding='utf-8'))}
out, bm, rate = Path(sys.argv[2]), Path(sys.argv[3]), float(sys.argv[4]); out.mkdir(parents=True, exist_ok=True)
cfg = json.load(open(bm / 'voice.json', encoding='utf-8')); voice = np.load(bm / 'voice.npy').astype(np.float32)
t0 = time.time(); eng = Engine(device='cpu'); print('engine', round(time.time() - t0), 's', flush=True)
rows = []
for i, cid in enumerate(IDS):
    c = clips[cid]; text, _ = markup(c.get('han', ''), c['tl']); t = time.time()
    y, _info = eng.synth(text, description=cfg['description'], seed=cfg['seed'], rate=rate, voice=voice)
    y = np.asarray(y, np.float32); sf.write(out / f'{i + 1}.wav', y, 16000, subtype='PCM_16')
    rows.append({'id': cid, 'han': c.get('han', ''), 'file': f'{i + 1}.mp3', 'sec': round(len(y) / 16000, 2), 'cost': round(time.time() - t, 1)})
    print(rate, cid, rows[-1]['sec'], 's in', rows[-1]['cost'], 's', flush=True)
json.dump({'rate': rate, 'clips': rows}, open(out / 'index.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
