import json,glob,sys,collections
def load(arm):
    out={}
    for f in sorted(glob.glob(f'/home/user/zg-g1/{arm}/vol01/char_decide/p0*.json')):
        x=json.load(open(f))['char_decide']
        for col in x['columns']:
            for c in col.get('chars') or []:
                out[c['id']]=c
    return out
A=load('a');B=load('b')
def sec(i):
    p=int(i.split(':')[1]); return '自序' if p<=13 else ('凡例' if p<=23 else '跋')
for n,D in (('a 钉g1',A),('b 现库',B)):
    c=collections.Counter((sec(i),v.get('admit'),v.get('channel')) for i,v in D.items())
    print(n,len(D)); [print('  ',k,v) for k,v in sorted(c.items(),key=str)]
diff=[i for i in A if i in B and (A[i].get('admit'),A[i].get('char'))!=(B[i].get('admit'),B[i].get('char'))]
print('差异格',len(diff))
cc=collections.Counter((sec(i),A[i].get('admit'),A[i].get('channel'),B[i].get('admit'),B[i].get('channel')) for i in diff)
[print('  ',k,v) for k,v in cc.most_common()]
json.dump({i:{'a':[A[i].get('admit'),A[i].get('channel'),A[i].get('char')],'b':[B[i].get('admit'),B[i].get('channel'),B[i].get('char')]} for i in diff},open('/home/user/zg-g1/diff.json','w'),ensure_ascii=False,indent=0)
