# 坏列成因粗分：以 A（与 B 一致时）为参照，看产物首末格是否越出字区（框线/天头垃圾格）、格数差
import json,sys,statistics
sys.path.insert(0,'/home/user/zg-acc/tools'); sys.path.insert(0,'/home/user/guji-agent/plugins/guji/templates/blind-cut')
from cmp3 import prod,canon,pitch
from norm import load
A=load('A'); B=load('B'); R=json.load(open('/home/user/zg-acc/cmp3.json'))
def flat(segs):
    b=[]
    for s in segs:
        if s['type']=='jiazhu':
            b.append((min(s['a']['bounds'][0],s['b']['bounds'][0]),max(s['a']['bounds'][-1],s['b']['bounds'][-1]),s['a']['n']+s['b']['n']))
        else: b.append((s['bounds'][0],s['bounds'][-1],s['n']))
    return b
def cause(k):
    r=R[k]; P=canon(prod(k)) if False else prod(k)
    if r['cls']=='blank_col': return ['空白/印章/界栏上出列']
    ref=A.get(k) or B.get(k); a=canon(ref['segments'])
    if not a or not P: return ['?']
    fa,fp=flat(a),flat(P); top_a,bot_a=fa[0][0],fa[-1][1]; top_p,bot_p=fp[0][0],fp[-1][1]
    pt=statistics.median([pitch(s) for s in a if s['type']=='line'] or [100])
    c=[]
    if top_p<top_a-0.5*pt: c.append('顶端多格(框线/天头)')
    if bot_p>bot_a+0.5*pt: c.append('底端多格(框线)')
    na=sum(x[2] for x in fa); np_=sum(x[2] for x in fp)
    if r['A'] and r['A'][0]=='seg_diff': c.append('夹注/单行判型不同')
    extra=len([1 for t in c if '多格' in t])
    d=np_-extra-na
    if d<0: c.append(f'并格{-d}')
    elif d>0: c.append(f'拆格/多格{d}')
    elif not c: c.append('切点偏')
    elif r['A'] and r['A'][0]=='cut_diff' and extra: c.append('并格(与多格相抵)')
    return c
if __name__=='__main__':
    import collections
    bad=json.load(open('/home/user/zg-acc/bad.json'))
    out={}; C=collections.defaultdict(collections.Counter)
    for lay,keys in bad.items():
        for k in keys:
            c=cause(k); out[k]=c
            for t in c: C[lay][t.rstrip('0123456789')]+=1
    json.dump(out,open('/home/user/zg-acc/cause.json','w'),ensure_ascii=False,indent=0)
    for l,v in C.items(): print(l,dict(v))
