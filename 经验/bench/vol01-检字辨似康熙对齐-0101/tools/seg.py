"""行文法切分原型：列 -> 区段(整行 FULL / 双行 SPLIT) -> 每行按字距 DP 切字。"""
import numpy as np, cv2
from scipy.ndimage import uniform_filter1d

def gaps(t, thr, minlen=2):
    """rows with ink<=thr -> list of (a,b) inclusive runs"""
    z=t<=thr; out=[]; i=0; n=len(t)
    while i<n:
        if z[i]:
            j=i
            while j+1<n and z[j+1]: j+=1
            if j-i+1>=minlen: out.append((i,j))
            i=j+1
        else: i+=1
    return out

def dp_split(t, y0, y1, L, thr, lo=0.45, hi=1.6, valley_pen=4.0, Ls=None):
    """t: row ink profile (full strip). segment rows [y0,y1) into units with pitch ~L.
    candidate cuts: centres of gap runs + ink valleys (penalised)."""
    seg=t[y0:y1]
    if seg.sum()==0: return []
    nz=np.where(seg>thr)[0]
    if len(nz)==0: return []
    a=nz[0]; b=nz[-1]+1
    cands=[(a,0.0)]
    for g0,g1 in gaps(seg[a:b],thr,2):
        cands.append((a+(g0+g1)//2, 0.0))
    # valleys (touching chars)
    sm=uniform_filter1d(seg.astype(float),5)
    for y in range(a+int(L*lo),b-int(L*lo)):
        if sm[y]<=sm[y-3:y+4].min() and sm[y]<np.percentile(sm[a:b],25):
            cands.append((y, valley_pen*sm[y]/max(1.0,sm[a:b].max())+0.6))
    cands.append((b,0.0)); cands=sorted(set(cands))
    # dedupe near positions keeping cheaper
    cc=[]
    for y,c in cands:
        if cc and y-cc[-1][0]<4:
            if c<cc[-1][1]: cc[-1]=(y,c)
        else: cc.append((y,c))
    ys=[c[0] for c in cc]; pen=[c[1] for c in cc]; m=len(ys)
    INF=1e18; best=[INF]*m; prv=[-1]*m; best[0]=0
    for j in range(1,m):
        for i in range(j-1,-1,-1):
            d=ys[j]-ys[i]
            if d>hi*L*1.5: break
            ink=seg[ys[i]:ys[j]]
            h=np.where(ink>thr)[0]
            if len(h)==0: c=0.05   # empty span: free-ish (merge gaps)
            else:
                ih=h[-1]-h[0]+1
                # pitch cost: use span d ; tolerate flat chars via ink height smaller
                c=1e9
                for LL in ([L] if Ls is None else [L,Ls]):
                    r=d/LL
                    cc_=(max(0,lo-r)*6)**2 + (max(0,r-1.0))**2*3 + (1-r)**2*0.5
                    if r>hi: cc_+=20*(r-hi)
                    if LL!=L: cc_+=0.15
                    c=min(c,cc_)
            v=best[i]+c+pen[j]
            if v<best[j]: best[j]=v; prv[j]=i
    # backtrack
    cuts=[]; j=m-1
    while j>0: cuts.append(j); j=prv[j]
    cuts=[0]+cuts[::-1]
    units=[]
    for k in range(len(cuts)-1):
        u0,u1=y0+ys[cuts[k]],y0+ys[cuts[k+1]]
        units.append((u0,u1))
    return units

def tight(S, y0, y1, x0, x1):
    sub=S[y0:y1,x0:x1]
    ys=np.where(sub.any(1))[0]; xs=np.where(sub.any(0))[0]
    if len(ys)==0: return None
    return (x0+xs[0], y0+ys[0], x0+xs[-1]+1, y0+ys[-1]+1)

def is_ring(S,box):
    x0,y0,x1,y1=box; sub=(S[y0:y1,x0:x1]>0).astype(np.uint8)
    w,h=x1-x0,y1-y0
    if not (0.6<w/max(h,1)<1.6): return False
    cnts,hier=cv2.findContours(sub,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
    if hier is None: return False
    holes=sum(1 for hh in hier[0] if hh[3]>=0)
    fill=sub.mean()
    return holes>=1 and fill<0.6

def zones(S, Lrow, center_frac=0.16):
    """per-row label: 1=split (centre band empty, ink at sides), 0=full, -1=blank"""
    h,w=S.shape
    colsum=(S>0).sum(0).astype(float)
    # column centre = ink-weighted centre of mass
    cx=int(np.average(np.arange(w),weights=colsum+1e-6))
    cb=int(w*center_frac/2)
    c=(S[:,cx-cb:cx+cb]>0).sum(1); l=(S[:,:cx-cb]>0).sum(1); r=(S[:,cx+cb:]>0).sum(1)
    t=c+l+r
    lab=np.full(h,-1)
    lab[t>2]=0
    lab[(t>2)&(c<=1)]=1
    # smooth: majority over window
    win=max(9,int(Lrow*0.35))
    sp=uniform_filter1d((lab==1).astype(float),win); fu=uniform_filter1d((lab==0).astype(float),win)
    z=np.where(t>2,np.where(sp>fu,1,0),-1)
    return z,cx,t

def zones2(S, Ls, lo=0.28, hi=0.72, minrun=6):
    """per-row: 1 split (white vertical channel in central band within a window of ~0.8 Ls rows), 0 full, -1 blank.
    also returns divider x per row."""
    h,w=S.shape
    ink=(S>0).astype(np.int32)
    t=ink.sum(1)
    cs=np.vstack([np.zeros((1,w),np.int32),np.cumsum(ink,0)])
    half=max(4,int(Ls*0.35))
    z=np.full(h,-1); div=np.full(h,w//2)
    a0,a1=int(w*lo),int(w*hi)
    for y in range(h):
        if t[max(0,y-2):y+3].sum()==0: continue
        y0,y1=max(0,y-half),min(h,y+half)
        xp=cs[y1]-cs[y0]
        c=xp[a0:a1]<=1
        # longest run
        best=0;bx=-1;run=0
        for i,v in enumerate(c):
            run=run+1 if v else 0
            if run>best: best=run;bx=a0+i-run//2
        z[y]=1 if best>=minrun else 0
        if best>=minrun: div[y]=bx
    return z,div,t
