import json,sys,statistics,collections
sys.path.insert(0,'/home/user/guji-agent/plugins/guji/templates/blind-cut'); sys.path.insert(0,'/home/user/zg-acc/tools')
import geom
from norm import load
TOL=0.4
def single(s):  # 单行段（大字/单行小注）统一
    return {'type':'line','n':s['n'],'bounds':list(s['bounds'])}
def canon(segs):
    out=[]
    for s in segs:
        if s['type']=='jiazhu':
            a,b=s['a'],s['b']
            if a['n']==0 and b['n']==0: continue
            if b['n']==0: s={'type':'solo','n':a['n'],'bounds':a['bounds']}
            elif a['n']==0: s={'type':'solo','n':b['n'],'bounds':b['bounds']}
            else: out.append({'type':'jiazhu','a':{'n':a['n'],'bounds':list(a['bounds'])},'b':{'n':b['n'],'bounds':list(b['bounds'])}}); continue
        if s['n']==0: continue
        s=single(s)
        if out and out[-1]['type']=='line':
            p=out[-1]; mid=(p['bounds'][-1]+s['bounds'][0])/2
            p['bounds']=p['bounds'][:-1]+[mid]+s['bounds'][1:]; p['n']+=s['n']
        else: out.append(s)
    return out
def pitch(r):
    b=r['bounds']; return statistics.median([y-x for x,y in zip(b,b[1:])]) if len(b)>1 else 1
def rowcmp(x,y):
    if x['n']!=y['n']: return 'count_diff',None
    if x['n']==0: return 'agree',0
    p=pitch(y) or 1; inner=[abs(u-v)/p for u,v in zip(x['bounds'][1:-1],y['bounds'][1:-1])]
    m=max(inner) if inner else 0
    return ('agree' if m<=TOL else 'cut_diff'),round(m,2)
def cmp(sa,sr):
    if [s['type'] for s in sa]!=[s['type'] for s in sr]: return 'seg_diff',[s['type'] for s in sa],[s['type'] for s in sr]
    worst='agree'; od={'agree':0,'cut_diff':1,'count_diff':2}; det=[]
    for i,(x,y) in enumerate(zip(sa,sr)):
        rows=[(x['a'],y['a']),(x['b'],y['b'])] if x['type']=='jiazhu' else [(x,y)]
        for u,v in rows:
            r,m=rowcmp(u,v)
            if r!='agree': det.append((i,r,u['n'],v['n'],m))
            if od[r]>od[worst]: worst=r
    return worst,det,None
def prod(key,cache={}):
    p,c=map(int,key.split(':'))
    if p not in cache: cache[p]=geom.load('pack:'+__import__('os').environ.get('RS','/home/user/zg-acc/rs'),'01',p)
    g=cache[p].get(c); return canon(g['segments']) if g else []
if __name__=='__main__':
    A=load('A'); B=load('B'); S=json.load(open('/home/user/zg-acc/sample.json'))['layers']
    res={}
    for lay in ['自序','凡例','参阅','跋','检字总目凡例','辨似']:
        for k in S[lay]:
            P=prod(k); r={'layer':lay}
            for nm,M in [('A',A),('B',B)]:
                if k not in M: r[nm]=None; continue
                m=M[k]; r[nm+'_unsure']=m['unsure']; r[nm+'_note']=m.get('note','')
                ca=canon(m['segments']); r[nm+'_n']=sum(s['n'] if s['type']!='jiazhu' else s['a']['n']+s['b']['n'] for s in ca)
                r[nm]=('empty',) if (m['unsure'] and not ca) else cmp(ca,P)
            if A.get(k) and B.get(k):
                ca,cb=canon(A[k]['segments']),canon(B[k]['segments'])
                r['AB']=cmp(ca,cb) if ca and cb else (('both_empty',) if not ca and not cb else ('one_empty',))
            r['P_n']=sum(s['n'] if s['type']!='jiazhu' else s['a']['n']+s['b']['n'] for s in P)
            res[k]=r
    json.dump(res,open('/home/user/zg-acc/cmp3.json','w'),ensure_ascii=False,indent=0)
    C=collections.defaultdict(collections.Counter)
    for k,r in res.items():
        a=r['A'][0] if r['A'] else '-'; b=r['B'][0] if r['B'] else '-'; ab=r.get('AB',('-',))[0]
        if a=='agree' and b=='agree': cls='ok_both'
        elif r['B'] is None and a=='agree': cls='ok_A_only'
        elif a=='empty' and b in('empty','-'): cls='blank_col'
        elif a!='agree' and b!='agree' and ab=='agree': cls='AB一致_产物不同'
        elif (a=='agree')!=(b=='agree'): cls='一路同产物'
        else: cls='三方都不同'
        r['cls']=cls; C[r['layer']][cls]+=1
    json.dump(res,open('/home/user/zg-acc/cmp3.json','w'),ensure_ascii=False,indent=0)
    for l,v in C.items(): print(l,dict(v))
