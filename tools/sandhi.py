"""台語變調（以北部通行腔為準）：名字裡除了最後一個字，其餘的字念變調。"""
def sandhi(s):
    base,t=s[:-1],int(s[-1])
    if t==1: return base+'7'
    if t==2: return base+'1'
    if t==3: return base+'2'
    if t==5: return base+'7'
    if t==7: return base+'3'
    if t==4: return (base[:-1]+'2') if base.endswith('h') else base+'8'
    if t==8: return (base[:-1]+'3') if base.endswith('h') else base+'4'
    return s
