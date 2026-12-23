# 给一份产物（RS=伪 row_segment 根）对盲标打分：参照＝A（A、B 都有且一致时用 A；只一路有就用那一路；A、B 不一致的列跳过）
# 用法：RS=/path/rs python3 tools/score.py [页,页…]   输出各层 对/判 与 改前坏→改后对 的列
import json,sys,os,collections
sys.path.insert(0,'/home/user/zg-acc/tools'); sys.path.insert(0,'/home/user/guji-agent/plugins/guji/templates/blind-cut')
from cmp3 import prod,canon,cmp
from norm import load
A=load('A'); B=load('B'); S=json.load(open('/home/user/zg-acc/sample.json'))['layers']; base=json.load(open('/home/user/zg-acc/cmp3.json'))
bad0=set(sum(json.load(open('/home/user/zg-acc/bad.json')).values(),[]))
pages=set(int(x) for x in sys.argv[1].split(',')) if len(sys.argv)>1 else None
def ref(k):
    a,b=A.get(k),B.get(k)
    if a and b:
        ca,cb=canon(a['segments']),canon(b['segments'])
        if not ca and not cb: return []
        if ca and cb and cmp(ca,cb)[0]=='agree': return ca
        return None
    m=a or b
    return canon(m['segments']) if m else None
def ok(k):
    r=ref(k); P=prod(k)
    if r is None: return None
    if r==[]: return P==[]
    return bool(P) and cmp(r,P)[0]=='agree'
C=collections.defaultdict(lambda:[0,0]); flips=[]
for lay,ks in S.items():
    for k in ks:
        if pages and int(k.split(':')[0]) not in pages: continue
        v=ok(k)
        if v is None: continue
        C[lay][1]+=1; C[lay][0]+=v
        was=(k not in bad0) and base[k]['cls'] in('ok_both','ok_A_only','一路同产物')
        if v!=was: flips.append((k,'坏→对' if v else '对→坏'))
for l,(a,n) in C.items(): print(f'{l}\t{a}/{n}')
print('变化',len(flips),flips)
