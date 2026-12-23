import json,sys,os
sys.path.insert(0,'/home/user/zg-acc/tools')
import accC
from accC import LAYER,lab,C,ok,ref_ab,wilson,canon
import cmp3
pins={json.loads(l)['id'].split(':',1)[1] for l in open('/home/user/zg-pins/pins.jsonl')}
def P(rs,k):
    os.environ['RS']=rs; cmp3.prod.__defaults__[0].clear(); return cmp3.prod(k)
k_all=list(LAYER)
old={k:P('/home/user/zg-acc/rs2',k) for k in k_all}; new={k:P('/home/user/zg-pins/rs',k) for k in k_all}
pin_ok=[0,0]; flips=[]; bad=[]
for k in k_all:
    c=lab(C,k)
    if c==[] and new[k]==[]: continue
    v1=ok(c,new[k]); v0=ok(c,old[k]) if not (c==[] and old[k]==[]) else True
    if k in pins: pin_ok[1]+=1; pin_ok[0]+=v1
    elif v1!=v0 or old[k]!=new[k]: flips.append((k,v0,v1,old[k]==new[k]))
    if not v1: bad.append((k,LAYER[k],'钉过' if k in pins else '未钉', '产物空' if not new[k] else '', 'A=B' if ref_ab(k) is not None else 'A≠B'))
print('钉过的列对 C：',pin_ok,'LB',wilson(*pin_ok)); print('未钉列变化：',flips)
for b in bad: print(b)
