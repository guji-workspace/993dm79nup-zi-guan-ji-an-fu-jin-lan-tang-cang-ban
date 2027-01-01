import sys,json; sys.path.insert(0,'.')
import run, grammar, evalpins as E
import numpy as np
from rowunits import row_units
from boldness import feat, two_means
pins=[json.loads(l) for l in open(E.PINS)]
orig=grammar.relabel_grammar
rows=[]
def hook(S,out,log,**k):
    import copy
    for col in out:
        for u in row_units(col):
            b=u['box']
            if b[3]-b[1]<45 or b[2]-b[0]<45 or u['kind']=='ring': continue
            rows.append((col['col'],u['kind'],b,feat(S,b)))
    return orig(S,out,log,**k)
run_rel=hook
import grammar as G; G.relabel_grammar=hook
import importlib
for p in [119,131]:
    rows.clear(); run.OCR=False
    d,out=run.run_page(p); print(p,[l for l in d['log'] if l[0]=='grammar'])
    F=[r[3] for r in rows]
    for r in pins:
        if r['anchor']['page']!=p: continue
        ci=r['anchor']['col']; exp=E.norm_exp(r['expected']['cells'])
        for c,k,b,f in rows:
            if c!=ci: continue
            y=(b[1],b[3]); t=[E.KM[e['kind']] for e in exp if E.ov_ok((e['y0'],e['y1']),y)]
            tag='H' if 'big' in t else 'N'
            print(p,ci,k,tag,round(f,1),b[2]-b[0],b[3]-b[1])
