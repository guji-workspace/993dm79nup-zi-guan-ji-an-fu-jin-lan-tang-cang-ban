# 新标注（zg-lab）：A/B/C 载入，A=B 参照，C 校准，产物对 C 打分（按版式分层）
import json,glob,sys,os,collections,math
sys.path.insert(0,'/home/user/guji-agent/plugins/guji/templates/blind-cut')
T='/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/经验/bench/vol01-钉列C路验收-1223/tools'; sys.path.insert(0,T)
os.environ.setdefault('RS','/home/user/zg-lab/rs')
from norm import norm_segs
import cmp3
from cmp3 import canon,cmp
import geom
def load(route):
    M={}
    for f in sorted(glob.glob(f'/home/user/zg-lab/marks_{route}[0-9][0-9].json')): M.update(json.load(open(f)))
    for v in M.values(): v['segments']=norm_segs(v['segments'])
    return M
def layer(k):
    p=int(k.split(':')[0]); return '参阅31' if p==31 else ('检字总目' if p<=53 else '辨似抽5页')
def wilson(k,n,z=1.96):
    if n==0: return 0
    p=k/n; d=1+z*z/n; c=p+z*z/(2*n); r=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)); return round((c-r)/d,3)
def lab(M,k): return canon(M[k]['segments']) if k in M else None
def same_strict(x,y):
    if x==[] or y==[]: return x==y
    return cmp(x,y)[0]=='agree'
from lenient import same
_c={}
def prod(k,RS):
    p,c=map(int,k.split(':'))
    if (RS,p) not in _c: _c[(RS,p)]=geom.load('pack:'+RS,'01',p)
    g=_c[(RS,p)].get(c); return canon(g['segments']) if g else []
if __name__=='__main__':
    RS=sys.argv[1] if len(sys.argv)>1 else os.environ['RS']
    A,B,C=load('A'),load('B'),load('C')
    keys=sorted(A,key=lambda k:tuple(map(int,k.split(':'))))
    R=collections.defaultdict(lambda:collections.Counter()); out={}
    for k in keys:
        a,b,c=lab(A,k),lab(B,k),lab(C,k); P=prod(k,RS); L=layer(k)
        ab=same(a,b); cal=ab and same(a,c)
        blank=(c==[] and P==[])
        r=dict(ab=ab,c_vs_ab=(same(a,c) if ab else None),p_vs_c=same(c,P),p_vs_ab=(same(a,P) if ab else None),blank=blank)
        out[k]=r
        R[L]['n']+=1; R[L]['AB一致']+=ab; R[L]['C对AB']+= (r['c_vs_ab'] is True); R[L]['AB一致可校']+=ab
        if not blank:
            R[L]['判列']+=1; R[L]['产物对C']+=r['p_vs_c']
            if ab and not r['p_vs_ab']: R[L]['可钉(AB一致且产物错)']+=1
            if not r['p_vs_c'] and not ab: R[L]['产物错且AB不一致']+=1
    for L,v in R.items():
        print(L,dict(v),'产物对C LB',wilson(v['产物对C'],v['判列']),'C校准LB',wilson(v['C对AB'],v['AB一致可校']))
    json.dump(out,open('/home/user/zg-lab/acc_'+os.path.basename(RS.rstrip('/'))+'.json','w'),ensure_ascii=False,indent=0)
