import json
A=json.load(open('marks_A.json'));B=json.load(open('marks_B.json'))
C={};[C.update(json.load(open(f'marks_C{i}.json'))) for i in range(2)]
pl=json.load(open('pilot.json'))
def lines(m):
    out=[]
    for s in m['segments']:
        if s['type']=='jiazhu':
            out.append(('jz_a',s['a']['n'],s['a']['bounds']));out.append(('jz_b',s['b']['n'],s['b']['bounds']))
        else: out.append((s['type'],s['n'],s['bounds']))
    return out
def ok(m): return not m.get('unsure') and m['segments']
def cmp(la,lb,tol=TOL,gap=True):
    if [(t,n) for t,n,_ in la]!=[(t,n) for t,n,_ in lb]:
        return 'seg' if [t for t,_,_ in la]!=[t for t,_,_ in lb] else 'count'
    bad=0
    for (t,n,ba),(_,_,bb) in zip(la,lb):
        if n==0: continue
        p=((ba[-1]-ba[0])+(bb[-1]-bb[0]))/2/n
        for i,(x,y) in enumerate(zip(ba,bb)):
            if abs(x-y)/p<=tol: continue
            if gap:
                sp=[]
                for bs in (ba,bb):
                    if i>0: sp.append(bs[i]-bs[i-1])
                    if i<n: sp.append(bs[i+1]-bs[i])
                if max(sp)>1.5*p: continue
            bad+=1
    return 'agree' if bad==0 else f'cut{bad}'
def cons(la,lb):
    return [(t,n,[(x+y)/2 for x,y in zip(ba,bb)]) for (t,n,ba),(_,_,bb) in zip(la,lb)]
from collections import Counter
for gap in (False,True):
    ab={k:(cmp(lines(A[k]),lines(B[k]),gap=gap) if ok(A[k]) and ok(B[k]) else 'unsure') for k in A}
    print('gap-tolerant' if gap else 'strict', Counter(ab.values()))
    pinned=[k for k in pl['verify40'] if ab[k]=='agree']
    res={}
    for k in pinned:
        if not ok(C[k]): res[k]='C_unsure'; continue
        cs=cons(lines(A[k]),lines(B[k]))
        res[k]=cmp(cs,lines(C[k]),gap=gap)
    cnt=Counter(v if v in('agree','C_unsure','seg','count') else 'cut' for v in res.values())
    print('  verify40 pinned',len(pinned),cnt)
    for k,v in res.items():
        if v!='agree': print('   ',k,v)
    # count-only agreement C vs both
    cc=Counter()
    for k in pl['verify40']:
        if ab[k]=='unsure' or not ok(C[k]): continue
        same=[(t,n) for t,n,_ in lines(A[k])]==[(t,n) for t,n,_ in lines(B[k])]
        cc[(same, [(t,n) for t,n,_ in lines(C[k])]==[(t,n) for t,n,_ in lines(A[k])])]+=1
    print('  count: (A==B, C==A)',dict(cc))
    json.dump(ab,open(f'ab_{"gap" if gap else "strict"}.json','w'))
