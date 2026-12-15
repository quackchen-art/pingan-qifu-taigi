#!/usr/bin/env python3
"""批次產生台語音檔（台灣媠聲 OmniVoice）。在模型資料夾執行：
python gen_clips.py manifest.json <第幾份> <共幾份> <輸出資料夾>"""
import json, subprocess, sys, time
from pathlib import Path
import soundfile as sf
sys.path.insert(0, '.')
from taigi_tts import TaigiTTS

clips = json.load(open(sys.argv[1], encoding='utf-8'))
k, n, out = int(sys.argv[2]), int(sys.argv[3]), Path(sys.argv[4])
mine = [c for i, c in enumerate(clips) if i % n == k]
out.mkdir(parents=True, exist_ok=True)
tts = TaigiTTS('.', device='cpu')
t0 = time.time()
for j, c in enumerate(mine):
    t = time.time()
    audio, sr = tts.generate(c['tl'], speed=0.85)
    wav = out / (c['file'] + '.wav'); wav.parent.mkdir(parents=True, exist_ok=True)
    sf.write(wav, audio, sr, subtype='PCM_16')
    ogg = out / (c['file'] + '.ogg')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(wav), '-af', 'silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse',
                    '-c:a', 'libopus', '-b:a', '28k', '-ac', '1', str(ogg)], check=True)
    wav.unlink()
    print(f'{j + 1}/{len(mine)} {c["id"]} {len(audio) / sr:.1f}s in {time.time() - t:.0f}s (total {time.time() - t0:.0f}s)', flush=True)
