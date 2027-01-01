"""辨似二维逐字切：不再整列共用一条行切线。
1) 列内连通块（轻膨胀连笔）；跨列中线两侧都有相当宽度的块＝字头核心；
2) 与字头核心上下大半重叠的块并进字头；字头块过高按大字高度再切；
3) 其余块按中心在中线右/左分 a、b 两道，每道各自按小字高度做一维切分（a、b 行不必对齐）；
4) 之后左右对是否其实是一个左右结构字头，交 pairhead（每页自校）判。"""
import numpy as np, cv2
from seg import dp_split, tight, is_ring
DX,DY=3,3
MERGE_FRAG=True
CROSS=0.12
def seg_col2d(S, w, pr):
    h=S.shape[0]; Lf=pr['Lfull']*pr['pitch']; Ls=pr['Lsmall']*pr['pitch']
    B=(S>0).astype(np.uint8)
    D=cv2.dilate(B,cv2.getStructuringElement(cv2.MORPH_RECT,(DX,DY)))
    n,lab,st,_=cv2.connectedComponentsWithStats(D,8)
    mid=w/2.0; comps=[]
    for i in range(1,n):
        x,y,ww,hh,a=st[i]
        if a<60: continue
        comps.append(dict(x0=x,y0=y,x1=x+ww,y1=y+hh,i=i))
    cells=[]
    # rings
    rest=[]
    for c in comps:
        bb=[c['x0'],c['y0'],c['x1'],c['y1']]
        if 25<(c['x1']-c['x0'])<0.5*Ls and 25<(c['y1']-c['y0'])<0.5*Ls and 0.75<(c['x1']-c['x0'])/(c['y1']-c['y0'])<1.33 and is_ring(S,bb): cells.append(dict(t='ring',box=bb)); continue
        rest.append(c)
    comps=rest
    def channel(c):
        sub=(lab[c['y0']:c['y1'],:]==c['i'])&(B[c['y0']:c['y1'],:]>0)
        cs=sub.sum(0); a_,b_=int(mid-0.2*w),int(mid+0.2*w)
        return bool((cs[max(a_,c['x0']+2):min(b_,c['x1']-2)]==0).any())
    cross=[c for c in comps if c['x0']<mid-CROSS*w and c['x1']>mid+CROSS*w and not channel(c)]
    # head y-intervals from crossing comps (merge overlapping)
    iv=sorted([[c['y0'],c['y1']] for c in cross])
    H=[]
    for a,b in iv:
        if H and a<=H[-1][1]+4: H[-1][1]=max(H[-1][1],b)
        else: H.append([a,b])
    # absorb comps mostly inside head intervals
    def inside(c,I):
        ov=min(c['y1'],I[1])-max(c['y0'],I[0]); return ov>0.6*(c['y1']-c['y0'])
    used=set(id(c) for c in cross)
    H0=[list(I) for I in H]
    for I,I0 in zip(H,H0):
        for c in comps:
            if id(c) not in used and inside(c,I0): used.add(id(c)); I[0]=min(I[0],c['y0']); I[1]=max(I[1],c['y1'])
    # head cells: split tall
    t=B.sum(1).astype(float)
    for y0,y1 in H:
        if (y1-y0)<0.35*Ls: continue
        segs=dp_split(t,y0,y1,Lf,1,Ls=Ls) if (y1-y0)>1.5*Lf else [(y0,y1)]
        for u0,u1 in segs:
            bb=tight(S,u0,u1,0,w)
            if bb: cells.append(dict(t='big',box=[int(v) for v in bb],why='2d-head'))
    # note tracks
    hm=np.zeros(h,bool)
    for y0,y1 in H: hm[y0:y1]=True
    for side,(xa,xb) in (('a',(int(mid),w)),('b',(0,int(mid)))):
        cs=[c for c in comps if id(c) not in used and ((c['x0']+c['x1'])/2>=mid)==(side=='a')]
        M=np.zeros_like(B)
        for c in cs: M[lab==c['i']]=1
        M=M*B
        tt=M[:,xa:xb].sum(1).astype(float) if True else None
        tt=M.sum(1).astype(float)
        ys=np.where(tt>0)[0]
        if len(ys)==0: continue
        # runs of ink separated by head intervals or long blanks
        y=ys[0]
        while y<h:
            if tt[y]==0: y+=1; continue
            j=y
            blank=0
            while j<h and blank<0.6*Ls:
                blank = blank+1 if tt[j]==0 else 0; j+=1
            y1=j-blank
            for u0,u1 in dp_split(tt,y,y1,Ls,0,Ls=None):
                sub=M[u0:u1]; yy=np.where(sub.any(1))[0]; xx=np.where(sub.any(0))[0]
                if len(yy)==0: continue
                bb=[int(xx[0]),u0+int(yy[0]),int(xx[-1])+1,u0+int(yy[-1])+1]
                if (bb[3]-bb[1])<10 and (bb[2]-bb[0])<10: continue
                cells.append(dict(t=side,box=bb,why='2d-note'))
            y=j
    # 小注道内碎块并入相邻字（合并后不超过 1.25 个小字高）
    if MERGE_FRAG:
        for side in ('a','b'):
            tr=sorted([c for c in cells if c['t']==side],key=lambda c:c['box'][1])
            changed=True
            while changed:
                changed=False
                for i,c in enumerate(tr):
                    hh=c['box'][3]-c['box'][1]
                    if hh>=0.45*Ls: continue
                    best=None
                    for j in (i-1,i+1):
                        if 0<=j<len(tr):
                            o=tr[j]; y0=min(o['box'][1],c['box'][1]); y1=max(o['box'][3],c['box'][3])
                            gap=max(o['box'][1],c['box'][1])-min(o['box'][3],c['box'][3])
                            if y1-y0<=1.25*Ls and gap<0.25*Ls and (best is None or gap<best[0]): best=(gap,j)
                    if best:
                        o=tr[best[1]]; o['box']=[min(o['box'][0],c['box'][0]),min(o['box'][1],c['box'][1]),max(o['box'][2],c['box'][2]),max(o['box'][3],c['box'][3])]
                        cells.remove(c); tr.pop(i); changed=True; break
    cells.sort(key=lambda c:(c['box'][1],-c['box'][0]))
    return cells
