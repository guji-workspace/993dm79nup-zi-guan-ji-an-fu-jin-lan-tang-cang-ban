"""字头加粗判别：字头刻得大而粗。用横向游程中位数（竖画粗）＋纵向游程 75 分位（横画粗）；每页自校阈值（二均值）。"""
LIGHTSPLIT=False
import numpy as np
from sw import runlen, vrunlen
from rowunits import row_units
def feat(S,b):
    sub=S[b[1]:b[3],b[0]:b[2]]; return runlen(sub,50)+vrunlen(sub,75)
def _tight(S,x0,y0,x1,y1):
    sub=S[y0:y1,x0:x1]>0; ys=np.where(sub.any(1))[0]; xs=np.where(sub.any(0))[0]
    if len(ys)==0: return None
    return [x0+int(xs[0]),y0+int(ys[0]),x0+int(xs[-1])+1,y0+int(ys[-1])+1]
def two_means(v):
    v=np.sort(np.array(v)); best=(1e18,None)
    for k in range(2,len(v)-1):
        a,b=v[:k],v[k:]; c=((a-a.mean())**2).sum()+((b-b.mean())**2).sum()
        if c<best[0]: best=(c,(a.mean()+b.mean())/2, a.mean(), b.mean(), k)
    return best
def relabel_page(S, out, log):
    allu=[]
    for col in out:
        for u in row_units(col):
            b=u['box']
            if b[3]-b[1]<45 or b[2]-b[0]<45: continue
            u['F']=feat(S,b); allu.append((col,u))
    F=[u['F'] for _,u in allu]
    _,thr,lo,hi,k=two_means(F)
    log.append(('bold_thr',round(thr,1),round(lo,1),round(hi,1),len(F)-k,len(F)))
    for col,u in allu:
        w=col['x'][1]-col['x'][0]
        if u['F']>=thr and u['kind'] in ('pair','a','b'):
            # heavy -> head char: merge
            if True:
                for c in u['cells']: c['t']='_drop'
                col['cells'].append(dict(t='big',box=u['box'],why='bold'))
        elif LIGHTSPLIT and u['F']<thr and u['kind']=='big' and (u['box'][2]-u['box'][0])>0.6*w:
            c=u['cells'][0]; x0,y0,x1,y1=c['box']
            xp=(S[y0:y1,x0:x1]>0).sum(0).astype(float)
            a_,b_=int(len(xp)*0.3),int(len(xp)*0.7)
            dx=x0+a_+int(np.argmin(np.convolve(xp,np.ones(5)/5,'same')[a_:b_]))
            ba=_tight(S,dx,y0,x1,y1); bb=_tight(S,x0,y0,dx,y1)
            if ba and bb:
                c['t']='_drop'
                col['cells'] += [dict(t='a',box=ba,why='light-wide'),dict(t='b',box=bb,why='light-wide')]
    for col in out:
        col['cells']=[c for c in col['cells'] if c['t']!='_drop']
        col['cells'].sort(key=lambda c:(c['box'][1],-c['box'][0]))
    return thr
