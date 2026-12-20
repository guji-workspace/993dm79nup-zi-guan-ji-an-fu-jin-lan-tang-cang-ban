import json,glob,collections,sys
vol=sys.argv[1]
r1=json.load(open(f'/tmp/aipre/b1_{vol}.json'))
r2={}
for f in glob.glob(f'/tmp/aipre/b2_{vol}/s*.json'):
    m=json.load(open(f))
    for r in m['res']:
        if 1<=r['i']<=len(m['ids']): r2[m['ids'][r['i']-1]]=r
EXC=set('一二三己已巳日曰戍戌千干亍')
tot=collections.Counter(); agree=collections.Counter(); v=collections.Counter()
for cid,ch in r1.items():
    r=r2.get(cid)
    if not r: continue
    tot[ch]+=1; v[r['verdict']]+=1
    if r['verdict']=='char' and r['char']==ch: agree[ch]+=1
ok=[]; held=collections.Counter()
for cid,ch in r1.items():
    r=r2.get(cid)
    if not r or r['verdict']!='char' or r['char']!=ch: continue
    if ch in EXC or not ('\u4e00'<=ch<='\u9fff'): held[ch]+=1; continue
    if agree[ch]/tot[ch]<0.6: held[ch]+=1; continue
    ok.append([cid,ch])
n=sum(tot.values()); a=sum(agree.values())
print('r2 covered',n,'verdicts',dict(v),'agree',a,f'{a/max(n,1):.0%}','ingest',len(ok),'chars',len({c for _,c in ok}))
print('held',held.most_common(20))
json.dump({'book':vol,'ok':ok,'bad':[]},open(f'/tmp/aipre/{vol}_ai_b2.json','w'),ensure_ascii=False)
