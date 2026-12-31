#!/usr/bin/env python3
"""批次產生台語音檔（藍鵲 BlueMagpie-TTS V2，Apache 2.0，可商用）。每一段都用同一個聲音（bm/voice.npy）。
在 BlueMagpie-TTS-v2 資料夾執行：python gen_bm.py <todo.json> <第幾份> <共幾份> <輸出資料夾> <bm 資料夾>"""
import json, subprocess, sys, time
from pathlib import Path
import numpy as np, soundfile as sf
sys.path.insert(0, 'renderer-v5'); sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import Engine
from bm_markup import markup

clips = json.load(open(sys.argv[1], encoding='utf-8'))
k, n, out, bm = int(sys.argv[2]), int(sys.argv[3]), Path(sys.argv[4]), Path(sys.argv[5])
cfg = json.load(open(bm / 'voice.json', encoding='utf-8')); voice = np.load(bm / 'voice.npy').astype(np.float32)
mine = [c for i, c in enumerate(clips) if i % n == k]
out.mkdir(parents=True, exist_ok=True)
t0 = time.time(); eng = Engine(device='cpu'); print('engine', round(time.time() - t0), 's', len(mine), 'clips', flush=True)
AF = 'silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse'
rows, failed = [], []
for j, c in enumerate(mine):
    text, _ = markup(c.get('han', ''), c['tl']); t = time.time(); y = None
    for attempt in range(2):
        try:
            y, _info = eng.synth(text, description=cfg['description'], seed=cfg['seed'] + attempt, rate=cfg['rate'], voice=voice)
            y = np.asarray(y, np.float32)
            if len(y) < 1600: raise RuntimeError('too short')
            break
        except Exception as e:
            print('RETRY' if attempt == 0 else 'FAILED', c['id'], repr(e)[:200], flush=True); y = None
    if y is None: failed.append(c['id']); continue
    wav = out / (c['file'] + '.wav'); wav.parent.mkdir(parents=True, exist_ok=True)
    sf.write(wav, y, 16000, subtype='PCM_16')
    ogg = out / (c['file'] + '.ogg')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(wav), '-af', AF, '-c:a', 'libopus', '-b:a', '28k', '-ac', '1', str(ogg)], check=True)
    wav.unlink()
    rows.append({'id': c['id'], 'file': c['file'], 'sec': round(len(y) / 16000, 2), 'cost': round(time.time() - t, 1)})
    print(f'{j + 1}/{len(mine)} {c["id"]} {len(y) / 16000:.1f}s in {time.time() - t:.0f}s (total {time.time() - t0:.0f}s)', flush=True)
(out / '_log').mkdir(exist_ok=True)
json.dump({'shard': k, 'done': rows, 'failed': failed}, open(out / '_log' / f'shard-{k}.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('done', len(rows), 'failed', len(failed), 'total', round(time.time() - t0), 's')
