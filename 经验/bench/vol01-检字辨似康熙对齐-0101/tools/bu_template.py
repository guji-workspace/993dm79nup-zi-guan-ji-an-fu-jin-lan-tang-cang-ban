"""检字表：页内自取「部」字模板，找出没拆开的「X部」注并拆开。"""
import numpy as np, cv2
SZ=40
LAST_T=None
def norm(sub):
    ys,xs=np.where(sub>0)
    if len(ys)==0: return None
    c=sub[ys.min():ys.max()+1, xs.min():xs.max()+1].astype(np.float32)
    c=cv2.resize(c,(SZ,SZ),interpolation=cv2.INTER_AREA); c-=c.mean(); n=np.linalg.norm(c)
    return c/n if n>0 else None
def build(S, cells):
    """cells: list of 'b' boxes believed to be 部"""
    vs=[norm(S[b[1]:b[3],b[0]:b[2]]) for b in cells]; vs=[v for v in vs if v is not None]
    global LAST_T
    if len(vs)<3: return LAST_T
    T=np.mean(vs,0); LAST_T=T/np.linalg.norm(T); return LAST_T
def score(S, box, T):
    if T is None: return -1
    v=norm(S[box[1]:box[3],box[0]:box[2]]); return float((v*T).sum()) if v is not None else -1
def best_left_part(S, box, T, bw, bh):
    """scan left part of a short unit for a 部-sized window; return (score, box)"""
    x0,y0,x1,y1=box; best=(-1,None)
    if T is None: return best
    for w in (int(bw*0.85),bw,int(bw*1.15)):
        for xa in range(x0, max(x0+1, x0+int((x1-x0)*0.45)), 3):
            xb=min(x1,xa+w)
            sub=S[y0:y1,xa:xb]; v=norm(sub)
            if v is None: continue
            s=float((v*T).sum())
            if s>best[0]: best=(s,[xa,y0,xb,y1])
    return best
