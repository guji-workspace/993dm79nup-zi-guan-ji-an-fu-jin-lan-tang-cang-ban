# 第二轮：按第一轮读法（ok→首选字，other→AI 写的字）归组，每 40 格一图，盲读
import json,glob,collections,sys,os
from PIL import Image,ImageDraw,ImageFont
vol=sys.argv[1]; out=f'/tmp/aipre/b2_{vol}'; os.makedirs(out,exist_ok=True)
F=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',18)
P=f'/home/user/zg-sandbox/products/{vol}'
r1={}
for f in glob.glob(f'/tmp/aipre/r2_{vol}/g*.json'):
    m=json.load(open(f))
    for r in m['res']:
        if 1<=r['i']<=len(m['ids']):
            cid=m['ids'][r['i']-1]
            if r['verdict']=='ok': r1[cid]=m['pre']
            elif r['verdict']=='other' and r['char'] and len(r['char'])==1: r1[cid]=r['char']
json.dump(r1,open(f'/tmp/aipre/b1_{vol}.json','w'),ensure_ascii=False)
g=collections.defaultdict(list)
for cid,ch in r1.items(): g[ch].append(cid)
need=collections.defaultdict(list)
for ch,ids in g.items():
    for i in ids: need[int(i.split(':')[1])].append(i)
T=130; crops={}
for p in sorted(need):
    sh=list(json.load(open(f'{P}/cell_shrink/p{p:04d}.json')).values())[0]
    bx={c['id']:c['bbox_page'] for col in sh['columns'] for c in col['chars']}
    im=Image.open(f'/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full/{vol[3:]}/{p}.png').convert('RGB'); W=im.width
    for cid in need[p]:
        x0,y0,x1,y1=bx[cid]; X0,X1=W-1-x1,W-1-x0; m=8
        cr=im.crop((int(X0)-m,int(y0)-m,int(X1)+m,int(y1)+m)); cr.thumbnail((T-6,T-6)); crops[cid]=cr
# 不同字混排进同一张图（盲读，不让一张图全是同一个字形成暗示）：按字排序后交错切片
allids=[i for ch in sorted(g,key=lambda c:-len(g[c])) for i in sorted(g[ch])]
import random; random.seed(5); random.shuffle(allids)
man=[]
for s in range(0,len(allids),40):
    ids=allids[s:s+40]; sheet=Image.new('RGB',(8*T,((len(ids)+7)//8)*(T+22)),'white'); dr=ImageDraw.Draw(sheet)
    for k,cid in enumerate(ids):
        r,c=divmod(k,8); ox=c*T+3; oy=r*(T+22); sheet.paste(crops[cid],(ox,oy)); dr.text((ox,oy+T-2),str(k+1),fill=(200,0,0),font=F)
    fn=f'{out}/s{s//40:03d}.png'; sheet.save(fn); man.append({'sheet':fn,'ids':ids})
json.dump(man,open(f'{out}/manifest.json','w'),ensure_ascii=False)
print(len(r1),'cells',len(g),'chars',len(man),'sheets')
