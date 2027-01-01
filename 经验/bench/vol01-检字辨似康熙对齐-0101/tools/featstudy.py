import sys,json; sys.path.insert(0,'.')
import run, grammar, evalpins as E
import numpy as np, cv2
from rowunits import row_units
from sw import runlen, vrunlen
pins=[json.loads(l) for l in open(E.PINS)]
grammar.SPLIT=False
def feats(S,b,colw):
    sub=(S[b[1]:b[3],b[0]:b[2]]>0).astype(np.uint8)
    h,w=sub.shape
    dt=cv2.distanceTransform(sub,cv2.DIST_L2,3)
    sk=dt[dt>0]
    from skimage.morphology import skeletonize
    skel=skeletonize(sub>0); sw_=dt[skel]*2
    xp=sub.sum(0).astype(float); c=xp[int(w*.3):int(w*.7)]
    chan=c.min()/max(1,xp.max())
    n,lab,st,_=cv2.connectedComponentsWithStats(sub)
    big=[s for s in st[1:] if s[4]>30]
    L=sub[:, :w//2]; R=sub[:, w//2:]
    def vext(q):
        ys=np.where(q.any(1))[0]; return (ys[-1]-ys[0]+1) if len(ys) else 0
    return dict(rl50=runlen(sub*255,50),rl75=runlen(sub*255,75),vrl75=vrunlen(sub*255,75),
        sw50=np.median(sw_) if len(sw_) else 0, sw90=np.percentile(sw_,90) if len(sw_) else 0,
        dtmax=dt.max(), dens=sub.mean(), w=w/colw, h=h/colw, chan=chan, ncc=len(big),
        vbal=abs(vext(L)-vext(R))/max(1,h), ink=sub.sum()/colw**2)
rows=[]
for p in [119,128,131,132,135]:
    run.OCR=False; d,out=run.run_page(p); S=d['clean']
    for r in pins:
        if r['anchor']['page']!=p: continue
        ci=r['anchor']['col']; exp=E.norm_exp(r['expected']['cells']); col=out[ci-1]; colw=col['x'][1]-col['x'][0]
        for u in row_units(col):
            b=u['box']
            if b[3]-b[1]<45 or b[2]-b[0]<45 or u['kind']=='ring': continue
            y=(b[1],b[3]); t=[E.KM[e['kind']] for e in exp if E.ov_ok((e['y0'],e['y1']),y)]
            if not t: continue
            f=feats(S,b,colw); f['H']=int('big' in t); f['kind']=u['kind']; f['p']=p; f['col']=ci; f['box']=b
            rows.append(f)
import pickle; pickle.dump(rows,open('/home/user/zgwork/feat_dev.pkl','wb'))
from sklearn.metrics import roc_auc_score
y=[r['H'] for r in rows]; print(len(rows),sum(y))
for k in ['rl50','rl75','vrl75','sw50','sw90','dtmax','dens','w','h','chan','ncc','vbal','ink']:
    v=[float(r[k]) for r in rows]; a=roc_auc_score(y,v); print(k, round(max(a,1-a),3), '+' if a>=0.5 else '-')
