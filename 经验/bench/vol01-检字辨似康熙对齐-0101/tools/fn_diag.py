import sys,json; sys.path.insert(0,'.')
import evalpins as E
from collections import Counter
pins=[json.loads(l) for l in open(E.PINS)]
C=Counter()
for p in [119,128,131,132,135]:
    out=json.load(open(f'/home/user/zgwork/seg_{p}.json'))
    for r in pins:
        if r['anchor']['page']!=p: continue
        ci=r['anchor']['col']; exp=E.norm_exp(r['expected']['cells']); pred=E.norm_pred(out[ci-1]['cells'])
        for e in exp:
            t=E.KM[e['kind']]; y=(e['y0'],e['y1'])
            if any(c['t']==t and E.ov_ok(y,(c['box'][1],c['box'][3])) for c in pred): continue
            ov=[c['t'] for c in pred if min(y[1],c['box'][3])-max(y[0],c['box'][1])>0.3*(y[1]-y[0])]
            C[(t,'/'.join(sorted(ov)) or 'none')]+=1
for k,v in C.most_common(14): print(v,k)
