# 路 C 验收：载 A/B/C（20、21、23 页只用 *4x 新列框标注），C 在 A=B 列上校准，产物（RS）对 C 打分
import json,glob,sys,os,collections,math
sys.path.insert(0,'/home/user/zg-acc/tools'); sys.path.insert(0,'/home/user/guji-agent/plugins/guji/templates/blind-cut')
from cmp3 import prod,canon,cmp
from norm import norm_segs
GEO={20,21,23}
def load(route):
    M={}
    for f in sorted(glob.glob(f'/home/user/zg-acc/marks_{route}[0-9][0-9].json')):
        new=os.path.basename(f)[len('marks_')+len(route)]=='4'
        for k,v in json.load(open(f)).items():
            if (int(k.split(':')[0]) in GEO)!=new: continue
            M[k]=v
    for v in M.values(): v['segments']=norm_segs(v['segments'])
    return M
def n_of(c): return sum(s['n'] if s['type']!='jiazhu' else s['a']['n']+s['b']['n'] for s in c)
def counts(c): return [(s['type'],s['n']) if s['type']!='jiazhu' else ('j',s['a']['n'],s['b']['n']) for s in c]
def wilson(k,n,z=1.96):
    if n==0: return 0
    p=k/n; d=1+z*z/n; c=p+z*z/(2*n); r=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)); return round((c-r)/d,3)
plan=json.load(open('/home/user/zg-acc/planC.json'))
LAYER={k:l for k,l in plan['layer'].items() if int(k.split(':')[0]) not in GEO}
for p,n in ((20,9),(21,9),(23,9)):
    for c in range(1,n+1): LAYER[f'{p}:{c}']='凡例'
BLANK={f'21:{c}' for c in range(3,10)}|{'23:6','23:7'}   # 人看原图确认的空列（无标注）
A,B,C=load('A'),load('B'),load('C')
def lab(M,k):
    if k in M: return canon(M[k]['segments'])
    if k in BLANK: return []
    return None
def ref_ab(k):
    a,b=lab(A,k),lab(B,k)
    if a is None or b is None: return None
    if not a and not b: return []
    if a and b and cmp(a,b)[0]=='agree': return a
    return None
def ok(r,P):
    if r==[]: return P==[]
    return bool(P) and cmp(r,P)[0]=='agree'
if __name__=='__main__':
    # 校准：C 对 A=B
    cal=[0,0,0]; caldis=[]
    for k in LAYER:
        r=ref_ab(k); c=lab(C,k)
        if r is None or c is None or k in BLANK: continue
        cal[2]+=1; cal[0]+=counts(c)==counts(r); a=ok(r,c) if r else c==[]
        cal[1]+=a
        if not a: caldis.append(k)
    print('C 校准(对 A=B)：数一致',cal[0],'/',cal[2],'全一致',cal[1],'/',cal[2],'LB',wilson(cal[1],cal[2]),'不一致',caldis)
    out={}
    R=collections.defaultdict(lambda:[0,0]); bad=[]; abdiff=[]; cnone=[]; blank_ok=0
    for k,l in LAYER.items():
        P=prod(k); c=lab(C,k)
        if c is None: cnone.append(k); continue
        if c==[] and P==[]: blank_ok+=1; continue
        R[l][1]+=1; v=ok(c,P); R[l][0]+=v
        if not v: bad.append(k)
        if ref_ab(k) is None: abdiff.append(k)
    for l,(a,n) in R.items(): print(l,f'{a}/{n}','LB',wilson(a,n))
    a=sum(x[0] for x in R.values()); n=sum(x[1] for x in R.values()); print('合层',f'{a}/{n}','LB',wilson(a,n),'空列不计',blank_ok,'C 缺',cnone)
    print('坏列',len(bad)); print('A≠B 列',abdiff)
    json.dump({'bad':bad,'abdiff':abdiff},open('/home/user/zg-acc/accC_base.json','w'))
