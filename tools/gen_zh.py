"""國語稱呼音檔（BreezyVoice，聯發科，Apache-2.0；聲音用該專案附的示範錄音）。在 BreezyVoice 資料夾執行：
python gen_zh.py zhwords.json <第幾份> <共幾份> <輸出資料夾>。每個詞做四種念法，再用 Whisper 聽寫，結果寫進 json。"""
import json,sys,os,random,subprocess,time
sys.path.insert(0,'.')
import faulthandler,types;faulthandler.enable()
g2=types.ModuleType('g2pw');g2.G2PWConverter=object;sys.modules['g2pw']=g2   # 注音自己給，不需要 g2pw（在 CI 會當掉）
import torch,torchaudio,numpy as np
from single_inference import CustomCosyVoice
import soundfile as sf
torch.set_num_threads(os.cpu_count())   # single_inference 會設成 1，這裡改回來
L=json.load(open(sys.argv[1],encoding='utf-8'));k,n,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];os.makedirs(out,exist_ok=True)
v=CustomCosyVoice('MediaTek-Research/BreezyVoice');print('模型載好',flush=True)
P='加密是將明文資訊改變為難以讀取的密文內容。'   # 示範錄音 2.55～6.95 秒這一句；短一點快三倍
_w,_r=sf.read('data/example.wav',dtype='float32');_w=_w.mean(1) if _w.ndim>1 else _w;_w=_w[int(2.55*_r):int(6.95*_r)]   # torchaudio 的 sox 在 CI 會當掉
pw=torchaudio.functional.resample(torch.from_numpy(_w)[None],_r,16000);pt=P
TN={'ˊ':'2','ˇ':'3','ˋ':'4','˙':'5'}
def ann(w,z):return ''.join(c+'[:'+(y[:-1]+TN[y[-1]] if y[-1] in TN else y+'1')+']' for c,y in zip(w,z.split()))
RT='retake' in sys.argv[1]
def FORMS(w,c):
    a=ann(w,c['zy'])
    return [a+'，'+a+'。',w+'！'+w+'！','他是我的，'+a+'。','大家好，'+w+'。',w+'、'+w+'、'+w+'。',a+'。'+a+'。'] if RT else [w+'。',w+'，'+w+'。','我要叫他，'+w+'。']
R=[];t0=time.time()
for j,c in enumerate(L[k::n]):
    w=c['w']
    for q,s in enumerate(FORMS(w,c)):
        try:
            random.seed(q);torch.manual_seed((700 if RT else 100)+q);np.random.seed(q)
            a=v.inference_zero_shot_no_normalize(s,pt,pw)['tts_speech']
            f=f'{out}/{c["id"]}-{q}';sf.write(f+'.wav',a[0].numpy(),22050)
            R.append({'id':c['id'],'w':w,'q':q,'dur':a.shape[1]/22050})
        except Exception as e:print('ERR',w,q,repr(e)[:200],flush=True)
    print(j,w,'%.0fs'%(time.time()-t0),flush=True)
del v
from faster_whisper import WhisperModel
p=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8')
for r in R:
    f=f'{out}/{r["id"]}-{r["q"]}'
    b=subprocess.run(['ffmpeg','-loglevel','error','-i',f+'.wav','-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout
    x=np.concatenate([np.zeros(8000,np.float32),np.frombuffer(b,np.float32),np.zeros(8000,np.float32)])
    try:r['asr']=''.join(z.text for z in p.transcribe(x,language='zh',beam_size=3)[0])
    except Exception as e:r['asr']='ERR '+str(e)[:100]
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f+'.wav','-c:a','libopus','-b:a','40k',f+'.ogg']);os.remove(f+'.wav');print(r,flush=True)
json.dump(R,open(f'{out}/r{k}.json','w',encoding='utf-8'),ensure_ascii=False)
