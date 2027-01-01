import sys,json,pickle,numpy as np; sys.path.insert(0,'.')
import run, evalpins as E
from rowunits import row_units
from boldness import feat
from sklearn.metrics import roc_auc_score
pins=[json.loads(l) for l in open(E.PINS)]
run.GRAMMAR=False; run.BOLD=False; run.OCR=False; run.MODE2D=True
rows=[]
for p in [119,128,131,132,135]:
    d,out=run.run_page(p); S=d['clean']
    for r in pins:
        if r['anchor']['page']!=p: continue
        ci=r['anchor']['col']; exp=E.norm_exp(r['expected']['cells']); col=out[ci-1]; w=col['x'][1]-col['x'][0]
        for u in row_units(col):
            if u['kind']!='pair': continue
            a,b=u['cells']; A,B=a['box'],b['box']; y=(u['box'][1],u['box'][3])
            t=[E.KM[e['kind']] for e in exp if E.ov_ok((e['y0'],e['y1']),y)]
            if not t: continue
            ha,hb=A[3]-A[1],B[3]-B[1]; H=u['box'][3]-u['box'][1]
            rows.append(dict(p=p,H=int('big' in t),gap=(max(A[0],B[0])-min(A[2],B[2]))/w,mis=(abs(A[1]-B[1])+abs(A[3]-B[3]))/H,
               hr=min(ha,hb)/max(ha,hb),wr=min(A[2]-A[0],B[2]-B[0])/max(A[2]-A[0],B[2]-B[0]),W=(u['box'][2]-u['box'][0])/w,Hh=H/w,
               F=feat(S,u['box']),Fa=feat(S,A),Fb=feat(S,B),asp=(u['box'][2]-u['box'][0])/H))
pickle.dump(rows,open('/home/user/zgwork/pair_dev2d.pkl','wb'))
y=[r['H'] for r in rows]; print(len(rows),sum(y))
for k in ['gap','mis','hr','wr','W','Hh','F','asp']:
    v=[r[k] for r in rows]; a=roc_auc_score(y,v); print(k,round(max(a,1-a),3),'+' if a>=.5 else '-', 'H med',round(np.median([r[k] for r in rows if r['H']]),3),'N med',round(np.median([r[k] for r in rows if not r['H']]),3))
