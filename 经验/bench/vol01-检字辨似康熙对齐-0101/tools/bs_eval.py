"""辨似无标注一致性：把本页判成字头的格按阅读序识别，局部对齐康熙（文淵閣本）辨似字头串。
字头串里 Kanripo 丢掉的字头（行内「)(」）补占位〓，不计分。康熙只作参照，不改字。"""
import sys,re,json,numpy as np,cv2
sys.path.insert(0,'/home/user/zgseg')
from kxalign import sw_align
def kx_heads():
    L=open('/home/user/kx/corpus/kx_wyg_kanripo_v01.txt').read().split('\n')
    i=next(k for k,l in enumerate(L) if l.startswith('辨似(')); j=next(k for k in range(i+1,len(L)) if L[k].startswith('御定康熙字典'))
    H=[]
    for l in L[i+1:j]:
        l=l.strip('\u3000 ')
        if re.fullmatch('[二三四五]字相似',l): continue
        depth=0; prev=None; first=True
        for ch in l:
            if ch=='(':
                if depth==0 and prev==')' : H.append('〓')
                depth+=1
            elif ch==')': depth-=1
            elif depth==0 and not ch.isspace(): H.append(ch)
            if ch in '()': prev=ch
            elif depth==0: prev=ch
    return ''.join(H)
KH=kx_heads()
def evaluate(im,out,minh=40,reader=None):
    from ocr import read
    fb=[c for col in out for c in col['cells'] if c['t']=='big' and (c['box'][3]-c['box'][1])>minh]
    r=read(im,[c['box'] for c in fb]); s=''.join((t[:1] if t else '?') for t,_ in r)
    pr,_=sw_align(s,KH,match=5,mis=-0.3,gap=-0.2)
    if not pr: return dict(pred=len(s),match=0)
    i0,i1=pr[0][0],pr[-1][0]; j0,j1=pr[0][1],pr[-1][1]
    m=sum(1 for i,j in pr if s[i]==KH[j]); kspan=KH[j0:j1+1]; kn=len(kspan)-kspan.count('〓')
    return dict(pred=len(s),pred_span=i1-i0+1,kx_span=kn,match=m,P=round(m/max(1,i1-i0+1),3),R=round(m/max(1,kn),3),ocr=s)
if __name__=='__main__':
    print(len(KH),KH[:60])
