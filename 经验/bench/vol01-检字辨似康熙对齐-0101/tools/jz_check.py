import sys,json,re
sys.path.insert(0,'/home/user/zgseg')
import run
from ocr import read
from kxalign import kx_section, sw_align
KXJ=kx_section('jianzi')
# KX tokens: chars outside parens = big; "(X部)" -> marker tokens
def kx_tokens(t):
    toks=[]; i=0
    while i<len(t):
        if t[i]=='(':
            j=t.find(')',i); inner=t[i+1:j]
            toks.append(('M',inner)); i=j+1
        else: toks.append(('B',t[i])); i+=1
    return toks
KT=kx_tokens(KXJ)
KB=''.join(('部' if k=='M' else v) for k,v in KT)   # string for alignment: marker as 部
run.OCR=False
res={}
for p in map(int,sys.argv[1:]):
    d,out=run.run_page(p)
    seq=[]  # reading order: per column top->bottom, a/b pair -> marker
    for col in out:
        cells=sorted(col['cells'],key=lambda c:c['box'][1]); i=0
        while i<len(cells):
            c=cells[i]
            if c['t'] in('a','b'):
                grp=[c]; j=i+1
                while j<len(cells) and cells[j]['t'] in('a','b') and cells[j]['box'][1]<c['box'][3]: grp.append(cells[j]); j+=1
                seq.append(('M',grp)); i=j
            else: seq.append(('B',c)); i+=1
    boxes=[(c['box'] if k=='B' else None) for k,c in seq]
    rb=read(d['im'],[b for b in boxes if b])
    it=iter(rb); txt=[]
    for k,c in seq:
        if k=='B': t,s=next(it); txt.append(t[:1] if t else '?')
        else: txt.append('部')
    s=''.join(txt)
    pairs,score=sw_align(s,KB)
    nB=sum(1 for k,_ in seq if k=='B'); nM=len(seq)-nB
    matchB=sum(1 for i,j in pairs if seq[i][0]=='B' and s[i]==KB[j]); matchM=sum(1 for i,j in pairs if seq[i][0]=='M' and KB[j]=='部')
    span=(pairs[0][1],pairs[-1][1]) if pairs else (0,0)
    kxB=sum(1 for k,_ in KT[span[0]:span[1]+1] if k=='B'); kxM=sum(1 for k,_ in KT[span[0]:span[1]+1] if k=='M')
    res[p]=dict(cells_big=nB,markers=nM,ocr_match_big=matchB,marker_aligned=matchM,kx_span_big=kxB,kx_span_markers=kxM,ocr=s)
    print(p,'大字',nB,'部注',nM,'| 对上康熙大字',matchB,'部注',matchM,'| 康熙对应段 大字',kxB,'部注',kxM, flush=True)
json.dump(res,open('/home/user/zgwork/jz_check.json','w'),ensure_ascii=False,indent=1)
