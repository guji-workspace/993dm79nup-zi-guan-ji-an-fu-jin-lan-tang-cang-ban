import sys,json; sys.path.insert(0,'.')
import evalpins as E
pins=[json.loads(l) for l in open(E.PINS)]
ex=[]
for p in [119,128,131,132,135]:
    out=json.load(open(f'/home/user/zgwork/seg_{p}.json'))
    for r in pins:
        if r['anchor']['page']!=p: continue
        ci=r['anchor']['col']; exp=E.norm_exp(r['expected']['cells']); pred=E.norm_pred(out[ci-1]['cells']); w=out[ci-1]['x'][1]-out[ci-1]['x'][0]
        for c in pred:
            y=(c['box'][1],c['box'][3])
            if any(E.KM[e['kind']]==c['t'] and E.ov_ok((e['y0'],e['y1']),y) for e in exp): continue
            ex.append((p,ci,c['t'],c['box'][2]-c['box'][0],c['box'][3]-c['box'][1]))
import collections
print(len(ex)); print(collections.Counter((t, 'h<40' if h<40 else ('h<70' if h<70 else 'big')) for p,ci,t,w,h in ex))
print([e for e in ex if e[4]<40][:30])
