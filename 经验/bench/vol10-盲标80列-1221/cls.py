# 自动粗分：对每个不一致列，逐行把 AI 字界与产物格对齐，统计 产物多出格(在 AI 字范围外/空白/标点)、并格(一个产物格盖住 ≥2 个 AI 字中心)、拆格(一个 AI 字被 ≥2 产物格分)
import json,sys
sys.path.insert(0,'/home/user/guji-agent/plugins/guji/templates/blind-cut'); import geom
R=sys.argv[1]; PR=sys.argv[2]
r=json.load(open(R))['rows']; m=json.load(open('marks.json'))
def rows_ai(segs):
    out=[]
    for s in segs:
        if s['type']=='jiazhu': out+= [('a',s['a']['bounds']),('b',s['b']['bounds'])]
        else: out.append(('c',s.get('bounds',[])))
    return out
tot={'merge':0,'split':0,'extra':0,'miss':0}
for x in r:
    k=x['key']
    if x['verdict'] in ('agree','skip','unsure'): continue
    pg,col=map(int,k.split(':'))
    d=json.load(open(f'{PR}/vol10/row_segment/p{pg:04d}.json'))['cells']['columns']
    cells=[c for cc in d if cc['col']==col for c in cc['cells']]
    # AI 字中心（不分行，按 x 无法对齐时只用 y：分 a/b/c 三组）
    ai={'a':[],'b':[],'c':[]}
    for t,b in rows_ai(m[k].get('segments',[])):
        for i in range(len(b)-1): ai[t].append(((b[i]+b[i+1])/2,b[i],b[i+1]))
    grp={'a':[],'b':[],'c':[]}
    for c in cells:
        t={'jiazhu_a':'a','jiazhu_b':'b'}.get(c['kind'],'c')
        ys=[p[1] for p in c['quad_page']]; grp[t].append((min(ys),max(ys)))
    st={'merge':0,'split':0,'extra':0,'miss':0}
    for t in 'abc':
        A=ai[t]; P=grp[t]
        for (y0,y1) in P:
            n=sum(1 for cy,_,_ in A if y0<=cy<=y1)
            if n>=2: st['merge']+=n-1
            if n==0: st['extra']+=1
        for cy,a0,a1 in A:
            n=sum(1 for y0,y1 in P if y0<=cy<=y1)
            if n==0: st['miss']+=1
            covering=[1 for y0,y1 in P if min(y1,a1)-max(y0,a0)>0.35*(a1-a0)]
            if len(covering)>=2: st['split']+=1
    for q in st: tot[q]+=st[q]
    print(k,x['verdict'],st)
print(tot)
