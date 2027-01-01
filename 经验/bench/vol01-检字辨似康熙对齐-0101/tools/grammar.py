"""辨似版面文法：○ 后第一个单位必是字头；字头后必跟小注（双行）；小注后可接小注或字头。
按列序（右→左，上→下，跨列连续）做两状态 Viterbi，观测＝粗细特征 F（本页二均值两类的高斯）＋是否已拆成左右对。"""
import numpy as np
from rowunits import row_units
from boldness import feat, two_means, _tight
SPLIT=False
T={('H','H'):0.04,('H','N'):0.96,('N','N'):0.6,('N','H'):0.4}
def relabel_grammar(S,out,log,pair_h=0.35):
    seq=[]
    for col in out:
        for u in row_units(col):
            b=u['box']
            if u['kind']=='ring': seq.append((col,u,'R')); continue
            if b[3]-b[1]<45 or b[2]-b[0]<45: continue
            u['F']=feat(S,b); seq.append((col,u,'U'))
    F=np.array([u['F'] for _,u,k in seq if k=='U'])
    _,thr,lo,hi,k=two_means(F)
    sd=max(1.0,np.sqrt((((F[F<thr]-lo)**2).sum()+((F[F>=thr]-hi)**2).sum())/len(F)))
    def em(u,s):
        m=hi if s=='H' else lo; e=-0.5*((u['F']-m)/sd)**2
        ip=u['kind'] in ('pair','a','b')
        e+=np.log(pair_h if ip else 1-pair_h) if s=='H' else np.log(0.75 if ip else 0.25)
        return e
    S_=('H','N'); V={'H':0.0,'N':0.0}; back=[]; forceH=False; units=[]
    for col,u,kd in seq:
        if kd=='R': forceH=True; continue
        nv={}; bp={}
        for s in S_:
            best=max(S_,key=lambda q:V[q]+np.log(T[(q,s)]))
            sc=V[best]+np.log(T[(best,s)])
            if forceH and s=='N': sc-=50
            nv[s]=sc+em(u,s); bp[s]=best
        back.append(bp); V=nv; units.append((col,u)); forceH=False
    if not units: return
    s=max(S_,key=lambda q:V[q]); lab=[s]
    for bp in back[:0:-1]: s=bp[s]; lab.append(s)
    lab=lab[::-1]
    nm=ns=0
    for (col,u),s in zip(units,lab):
        w=col['x'][1]-col['x'][0]
        if s=='H' and u['kind'] in ('pair','a','b'):
            for c in u['cells']: c['t']='_drop'
            col['cells'].append(dict(t='big',box=u['box'],why='grammar-H')); nm+=1
        elif SPLIT and s=='N' and u['kind']=='big' and (u['box'][2]-u['box'][0])>0.55*w:
            c=u['cells'][0]; x0,y0,x1,y1=c['box']
            xp=(S[y0:y1,x0:x1]>0).sum(0).astype(float)
            a_,b_=int(len(xp)*0.3),int(len(xp)*0.7)
            dx=x0+a_+int(np.argmin(np.convolve(xp,np.ones(5)/5,'same')[a_:b_]))
            ba=_tight(S,dx,y0,x1,y1); bb=_tight(S,x0,y0,dx,y1)
            if ba and bb:
                c['t']='_drop'; col['cells']+=[dict(t='a',box=ba,why='grammar-N'),dict(t='b',box=bb,why='grammar-N')]; ns+=1
    for col in out:
        col['cells']=[c for c in col['cells'] if c['t']!='_drop']; col['cells'].sort(key=lambda c:(c['box'][1],-c['box'][0]))
    log.append(('grammar',round(thr,1),round(sd,1),'merge',nm,'split',ns,'H',lab.count('H'),'N',lab.count('N')))
