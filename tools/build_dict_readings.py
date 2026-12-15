"""從教育部臺灣閩南語常用詞辭典（經 ChhoeTaigi 整理）與台華線頂對照典取單字讀音，優先選文讀。
只取讀音做參考，產出我們自己的單字讀音表 dict_readings.txt。"""
import csv,re,collections,sys
src=sys.argv[1]
P={'文':4,'':2,'白':1,'替':0,'俗':1,'又':1}
cand=collections.defaultdict(dict)
def add(c,raw,base=0):
    for x in raw.split('/'):
        m=re.fullmatch(r'\s*([a-z]+[1-9]?)\s*(?:\((.)\))?\s*',x)
        if not m: continue
        k,tag=m.group(1),m.group(2) or ''
        if not k[-1].isdigit(): k+='4' if k[-1] in 'ptkh' else '1'
        sc=P.get(tag,1)*10+base-(3 if 'nn' in k else 0)-(3 if k[-2]=='h' else 0)
        cand[c][k]=max(cand[c].get(k,-99),sc)
for r in csv.DictReader(open(src+'/ChhoeTaigi_KauiokpooTaigiSutian.csv',encoding='utf-8-sig')):
    h=r['HanLoTaibunKip'].strip()
    if len(h)==1: add(h,r['KipInput'],1); add(h,r['KipInputOthers'])
for r in csv.DictReader(open(src+'/ChhoeTaigi_TaihoaSoanntengTuichiautian.csv',encoding='utf-8-sig')):
    h=r['HanLoTaibunKip'].strip()
    if len(h)==1: add(h,r['KipInput'],-5)
with open('dict_readings.txt','w',encoding='utf-8') as f:
    f.write('# 由辭典單字讀音自動選出（優先文讀），手寫表優先於此表\n')
    for c in sorted(cand):
        if '一'<=c<='鿿':
            f.write(c+' '+max(cand[c].items(),key=lambda kv:kv[1])[0]+'\n')
