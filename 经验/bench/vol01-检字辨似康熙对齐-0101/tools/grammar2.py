"""辨似版面文法 v2：单位＝行单位（大字格／左右对，松配对）；观测＝每页自拟合 GMM（横游程中位、75 分位、笔宽 90 分位）＋识别字数（合框读出 ≥2 字多半是双行小注）；
文法：○ 后必字头，字头后必小注，小注后可小注可字头。按阅读序 Viterbi。无标注训练，概率取粗整数。"""
import numpy as np, cv2
from sklearn.mixture import GaussianMixture
from skimage.morphology import skeletonize
from rowunits import row_units
from sw import runlen
from boldness import _tight
SPLIT=False
T={('H','H'):0.04,('H','N'):0.96,('N','N'):0.6,('N','H'):0.4}
PN={0:(0.9,0.1),1:(0.75,0.25),2:(0.08,0.92)}   # P(识别字数|H), P(|N)
def fv(S,b):
    sub=(S[b[1]:b[3],b[0]:b[2]]>0).astype(np.uint8)
    dt=cv2.distanceTransform(sub,cv2.DIST_L2,3); sk=skeletonize(sub>0); sw=dt[sk]*2
    return [runlen(sub*255,50),runlen(sub*255,75),np.percentile(sw,90) if len(sw) else 0]
def loose_units(col):
    us=row_units(col); lone=[u for u in us if u['kind'] in ('a','b')]; used=set(); extra=[]
    for i,u in enumerate(lone):
        for v in lone[i+1:]:
            if id(u) in used or id(v) in used or u['kind']==v['kind']: continue
            ov=min(u['box'][3],v['box'][3])-max(u['box'][1],v['box'][1])
            if ov>0.3*min(u['box'][3]-u['box'][1],v['box'][3]-v['box'][1]):
                used|={id(u),id(v)}; c=u['cells']+v['cells']; bx=[x['box'] for x in c]
                extra.append(dict(kind='pair',cells=c,box=[min(b[0] for b in bx),min(b[1] for b in bx),max(b[2] for b in bx),max(b[3] for b in bx)]))
    us=[u for u in us if id(u) not in used]+extra; us.sort(key=lambda u:u['box'][1]); return us
def relabel(im,S,out,log,use_ocr=True):
    seq=[]
    for col in out:
        for u in loose_units(col):
            b=u['box']
            if u['kind']=='ring': seq.append((col,u,'R')); continue
            if b[3]-b[1]<45 or b[2]-b[0]<45: continue
            seq.append((col,u,'U'))
    U=[u for _,u,k in seq if k=='U']
    if len(U)<6: return
    X=np.array([fv(S,u['box']) for u in U]); Z=(X-X.mean(0))/(X.std(0)+1e-6)
    g=GaussianMixture(2,covariance_type='full',random_state=0,n_init=5).fit(Z)
    hi=int(np.argmax(g.means_[:,0])); lp=g.predict_proba(Z).clip(1e-4,1)
    if use_ocr:
        from ocr import read
        rr=read(im,[u['box'] for u in U])
    for i,u in enumerate(U):
        eH=np.log(lp[i,hi]); eN=np.log(lp[i,1-hi])
        if use_ocr:
            n=min(2,len((rr[i][0] or '').strip())); u['ocr']=rr[i][0]
            eH+=np.log(PN[n][0]); eN+=np.log(PN[n][1])
        u['e']={'H':eH,'N':eN}
    S_=('H','N'); V={'H':0.0,'N':0.0}; back=[]; forceH=False; units=[]
    for col,u,kd in seq:
        if kd=='R': forceH=True; continue
        nv={}; bp={}
        for s in S_:
            best=max(S_,key=lambda q:V[q]+np.log(T[(q,s)])); sc=V[best]+np.log(T[(best,s)])
            if forceH and s=='N': sc-=50
            nv[s]=sc+u['e'][s]; bp[s]=best
        back.append(bp); V=nv; units.append((col,u)); forceH=False
    s=max(S_,key=lambda q:V[q]); lab=[s]
    for bp in back[:0:-1]: s=bp[s]; lab.append(s)
    lab=lab[::-1]; nm=ns=0
    for (col,u),s in zip(units,lab):
        u['lab']=s; w=col['x'][1]-col['x'][0]
        if s=='H' and u['kind'] in ('pair','a','b'):
            for c in u['cells']: c['t']='_drop'
            col['cells'].append(dict(t='big',box=u['box'],why='grammar-H')); nm+=1
        elif SPLIT and s=='N' and u['kind']=='big' and (u['box'][2]-u['box'][0])>0.55*w:
            c=u['cells'][0]; x0,y0,x1,y1=c['box']; xp=(S[y0:y1,x0:x1]>0).sum(0).astype(float)
            a_,b_=int(len(xp)*0.3),int(len(xp)*0.7); dx=x0+a_+int(np.argmin(np.convolve(xp,np.ones(5)/5,'same')[a_:b_]))
            ba=_tight(S,dx,y0,x1,y1); bb=_tight(S,x0,y0,dx,y1)
            if ba and bb: c['t']='_drop'; col['cells']+=[dict(t='a',box=ba,why='grammar-N'),dict(t='b',box=bb,why='grammar-N')]; ns+=1
        elif s=='N' and u['kind']=='big': u['cells'][0]['why']='grammar-N-keep'
    for col in out:
        col['cells']=[c for c in col['cells'] if c['t']!='_drop']; col['cells'].sort(key=lambda c:(c['box'][1],-c['box'][0]))
    log.append(('grammar2','merge',nm,'split',ns,'H',lab.count('H'),'N',lab.count('N')))
    return units,lab
