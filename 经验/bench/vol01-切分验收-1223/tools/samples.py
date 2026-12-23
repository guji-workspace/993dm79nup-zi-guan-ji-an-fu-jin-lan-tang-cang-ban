# 生成交 CV2 的样本表：逐格指出 多格(框线/空白)、并格、拆格；参照＝A 盲标（A、B 一致的列）
import json,sys,statistics
sys.path.insert(0,'/home/user/zg-acc/tools'); sys.path.insert(0,'/home/user/guji-agent/plugins/guji/templates/blind-cut')
from norm import load
from cmp3 import canon
A=load('A'); B=load('B'); R=json.load(open('/home/user/zg-acc/cmp3.json')); bad=json.load(open('/home/user/zg-acc/bad.json'))
cause=json.load(open('/home/user/zg-acc/cause.json'))
def refcells(k):
    m=A.get(k) or B.get(k); out=[]
    for s in canon(m['segments']):
        rows=[s['a'],s['b']] if s['type']=='jiazhu' else [s]
        for r in rows:
            b=r['bounds']; out+= [(b[i],b[i+1]) for i in range(len(b)-1)]
    return out
rows=[]
for lay,ks in bad.items():
    for k in ks:
        p,c=map(int,k.split(':'))
        cells=[x for x in json.load(open(f'/home/user/zg-acc/rs/row_segment/p{p:04d}.json'))['cells']['columns'] if x['col']==c][0]['cells']
        if R[k]['cls']=='blank_col':
            rows.append((lay,f'01:{p}:{c}:*','整列多出',f'{len(cells)} 格','原图此处是空白/印章/界栏，应无列')); continue
        ref=refcells(k)
        if not ref: continue
        def cov(y0,y1,a,b): return max(0,min(y1,b)-max(y0,a))/max(1,b-a)
        best=[0]*len(ref)
        for i,x in enumerate(cells,1):
            y0=min(v[1] for v in x['quad_page']); y1=max(v[1] for v in x['quad_page'])
            cv=[cov(y0,y1,a,b) for a,b in ref]
            for j,v in enumerate(cv): best[j]=max(best[j],v)
            full=[j for j,v in enumerate(cv) if v>=0.75]; part=[j for j,v in enumerate(cv) if 0.25<v<0.75]
            if not full and not part:
                where='顶端' if y1<ref[0][1] else ('底端' if y0>ref[-1][0] else '中间')
                rows.append((lay,f'01:{p}:{c}:{i}',f'多格({where})',f'y{int(y0)}-{int(y1)}','应无字（框线/空白）'))
            elif len(full)>=2:
                rows.append((lay,f'01:{p}:{c}:{i}','并格',f'y{int(y0)}-{int(y1)}',f'内含 {len(full)} 字，应切开'))
            elif part and not full:
                rows.append((lay,f'01:{p}:{c}:{i}','切穿字',f'y{int(y0)}-{int(y1)}','格界从字中间过，字被切成两半'))
        for j,(a,b) in enumerate(ref):
            if best[j]<0.25: rows.append((lay,f'01:{p}:{c}:-','漏字',f'y{int(a)}-{int(b)}','此处有字，产物无格'))
with open('/home/user/zg-acc/样本-交CV2.tsv','w') as f:
    f.write('版式\t册:页:列:格\t错类\t产物格位置(原图像素)\t说明\n')
    for r in rows: f.write('\t'.join(r)+'\n')
import collections
C=collections.Counter((r[0],r[2]) for r in rows); print(len(rows)); 
for k,v in sorted(C.items()): print(k,v)
