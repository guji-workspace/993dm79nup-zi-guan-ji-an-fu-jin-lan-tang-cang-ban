"""检字表无标注核对：切出的「X部」注按阅读顺序识别部首，和康熙字典检字的部首序列对齐。"""
import sys,json
sys.path.insert(0,'/home/user/zgseg')
import run
from ocr import read
from kxalign import kx_section, sw_align
import re
KXJ=kx_section('jianzi')
KM=re.findall(r'\(([^()]*?)部(?:首)?\)',KXJ)   # radicals in order ('' for 部首 marker)
KM=['首' if m=='' else m for m in KM]
run.OCR=False
tot=[0,0,0]
for p in map(int,sys.argv[1:]):
    d,out=run.run_page(p)
    marks=[]; nbig=0
    for col in out:
        cells=sorted(col['cells'],key=lambda c:c['box'][1]); i=0
        while i<len(cells):
            c=cells[i]
            if c['t'] in('a','b'):
                grp=[c]; j=i+1
                while j<len(cells) and cells[j]['t'] in('a','b') and cells[j]['box'][1]<c['box'][3]: grp.append(cells[j]); j+=1
                a=[g for g in grp if g['t']=='a']; b=[g for g in grp if g['t']=='b']
                marks.append((a[0]['box'] if a else None, b[0]['box'] if b else None)); i=j
            else: nbig+=1; i+=1
    ra=read(d['im'],[m[0] for m in marks if m[0]]); rb=read(d['im'],[m[1] for m in marks if m[1]])
    ia,ib=iter(ra),iter(rb); rad=[]; bu=0
    for A,B in marks:
        ta=next(ia)[0] if A else ''; tb=next(ib)[0] if B else ''
        bu+=('部' in tb)
        rad.append(ta[:1] if ta else '?')
    s=''.join(rad); pairs,sc=sw_align(s,''.join(KM),match=3,mis=-1,gap=-1)
    hit=sum(1 for i,j in pairs if s[i]==KM[j])
    span=(pairs[0][1],pairs[-1][1]) if pairs else (0,-1)
    nk=span[1]-span[0]+1
    tot[0]+=len(marks); tot[1]+=hit; tot[2]+=nk
    print(f'p{p} 大字{nbig} 部注{len(marks)}（左半读作「部」{bu}） 部首序列对上康熙 {hit}/{nk}  读出:{s}  康熙:{"".join(KM[span[0]:span[1]+1])}',flush=True)
print('合计 部注',tot[0],'对上',tot[1],'康熙对应段部注',tot[2])
