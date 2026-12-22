import json,sys
A=json.load(open(sys.argv[1]));B=json.load(open(sys.argv[2]));tol=float(sys.argv[3]) if len(sys.argv)>3 else 0.3
def lines(m):
    out=[]
    for s in m['segments']:
        if s['type']=='jiazhu':
            out.append(('jz_a',s['a']['n'],s['a']['bounds']));out.append(('jz_b',s['b']['n'],s['b']['bounds']))
        else: out.append((s['type'],s['n'],s['bounds']))
    return out
res={}
for k in A:
    a,b=A[k],B[k]
    if a.get('unsure') or b.get('unsure') or not a['segments'] or not b['segments']:
        res[k]='unsure';continue
    la,lb=lines(a),lines(b)
    if [(t,n) for t,n,_ in la]!=[(t,n) for t,n,_ in lb]:
        if [t for t,_,_ in la]!=[t for t,_,_ in lb]: res[k]='seg_diff'
        else: res[k]='count_diff'
        continue
    worst=0
    for (t,n,ba),(_,_,bb) in zip(la,lb):
        if n==0: continue
        pitch=((ba[-1]-ba[0])+(bb[-1]-bb[0]))/2/n
        for x,y in zip(ba,bb): worst=max(worst,abs(x-y)/pitch)
    res[k]='agree' if worst<=tol else f'cut_diff'
    res[k+'#w']=worst
from collections import Counter
c=Counter(v for k,v in res.items() if not k.endswith('#w'))
print(c)
json.dump(res,open('ab_res.json','w'),indent=0)
for k in A:
    if res[k]!='agree': print(k,res[k],round(res.get(k+'#w',0),2))
