import sys,json; sys.path.insert(0,'.')
import evalpins as E
from collections import Counter
pins=[json.loads(l) for l in open(E.PINS)]
C=Counter(); ex=[]
for p in [119,128,131,132,135]:
    out=json.load(open(f'/home/user/zgwork/seg_{p}.json'))
    for r in pins:
        if r['anchor']['page']!=p: continue
        ci=r['anchor']['col']; exp=E.norm_exp(r['expected']['cells']); pred=E.norm_pred(out[ci-1]['cells'])
        for c in pred:
            y=(c['box'][1],c['box'][3])
            same=[e for e in exp if E.KM[e['kind']]==c['t'] and E.ov_ok((e['y0'],e['y1']),y)]
            if same: continue
            other=[E.KM[e['kind']] for e in exp if E.ov_ok((e['y0'],e['y1']),y) or (min(e['y1'],y[1])-max(e['y0'],y[0]))>0.3*(y[1]-y[0])]
            k=(c['t'],'->'+'/'.join(sorted(set(other))) if other else 'none')
            C[k]+=1; ex.append((p,ci,k,y))
for k,v in C.most_common(): print(v,k)
json.dump(ex,open('/home/user/zgwork/fp.json','w'))
