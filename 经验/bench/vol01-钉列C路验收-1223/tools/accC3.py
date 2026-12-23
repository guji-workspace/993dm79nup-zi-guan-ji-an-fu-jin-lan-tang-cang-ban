# 出交 CV2 的样本表：钉前坏列（rs2 对 C）＋钉后仍坏列，带原因
import json,sys,os
sys.path.insert(0,'/home/user/zg-acc/tools')
from accC import LAYER,lab,C,A,B,ok,ref_ab,n_of
import cmp3
pins={json.loads(l)['id'].split(':',1)[1] for l in open('/home/user/zg-pins/pins.jsonl')}
def P(rs,k):
    os.environ['RS']=rs; cmp3.prod.__defaults__[0].clear(); return cmp3.prod(k)
NOTE={'9:5':'改判对：C 把「今」下敬空数成一字（标错），钉后产物与 A=B 同','31:3':'存疑仍算错：魯元／男廷璩節庵 上下错开，A=B 记单行小字，C 记夹注',
 '13:6':'印章列（无正文）切出 2 格；钉子不能钉空列','20:9':'版心切成一列；钉子不能钉空列','23:8':'界栏线／框线切出 1 格','23:9':'界栏线／框线切出 1 格',
 '31:5':'列框落在两列之间（A、B 取的列不同），钉列救不了','30:1':'A=B 字数同但一界偏 0.48 格距，未钉（待第三看）','30:4':'A 把旁注小「七」算 1 字、B 不算，未钉（待第三看）'}
rows=[]
for k,l in LAYER.items():
    c=lab(C,k); p0=P('/home/user/zg-acc/rs2',k); p1=P('/home/user/zg-pins/rs',k)
    if c==[] and p0==[] and p1==[]: continue
    b0=not ok(c,p0); b1=not ok(c,p1)
    if b0 or b1: rows.append([f'vol01:{k}',l,n_of(c),n_of(p0),n_of(p1),'钉了' if k in pins else '未钉','坏' if b1 else '对',NOTE.get(k,'')])
rows.sort(key=lambda r:tuple(map(int,r[0].split(':')[1:])))
with open('/home/user/zg-acc/样本-钉列验收-交CV2.tsv','w') as f:
    f.write('页列\t版式\tC字数\t钉前产物字数\t钉后产物字数\t钉否\t钉后对C\t说明\n')
    for r in rows: f.write('\t'.join(map(str,r))+'\n')
print(len(rows))
