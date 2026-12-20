# 第二轮：按第一轮 AI 读出的字归组（≥TH 格），每 40 格一张图
import json,collections,sys,os
from PIL import Image,ImageDraw,ImageFont
vol=sys.argv[1]; TH=int(sys.argv[2]); out=f'/tmp/aipre/r3_{vol}'; os.makedirs(out,exist_ok=True)
F=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',18)
P=f'/home/user/zg-sandbox/products/{vol}'
g={c:ids for c,ids in json.load(open(f'/tmp/aipre/r2_{vol}_other.json')).items() if len(ids)>=TH}
need=collections.defaultdict(list)
for c,ids in g.items():
    for i in ids: need[int(i.split(':')[1])].append(i)
T=130; crops={}
for p in sorted(need):
    sh=list(json.load(open(f'{P}/cell_shrink/p{p:04d}.json')).values())[0]
    bx={c['id']:c['bbox_page'] for col in sh['columns'] for c in col['chars']}
    im=Image.open(f'/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full/{vol[3:]}/{p}.png').convert('RGB'); W=im.width
    for cid in need[p]:
        x0,y0,x1,y1=bx[cid]; X0,X1=W-1-x1,W-1-x0; m=8
        cr=im.crop((int(X0)-m,int(y0)-m,int(X1)+m,int(y1)+m)); cr.thumbnail((T-6,T-6)); crops[cid]=cr
man=[]; gi=0
for ch in sorted(g,key=lambda c:-len(g[c])):
    allids=sorted(g[ch],key=lambda i:(int(i.split(':')[1]),i))
    for s in range(0,len(allids),40):
        ids=allids[s:s+40]; sheet=Image.new('RGB',(8*T,((len(ids)+7)//8)*(T+22)),'white'); dr=ImageDraw.Draw(sheet)
        for k,cid in enumerate(ids):
            r,c=divmod(k,8); ox=c*T+3; oy=r*(T+22); sheet.paste(crops[cid],(ox,oy)); dr.text((ox,oy+T-2),str(k+1),fill=(200,0,0),font=F)
        fn=f'{out}/g{gi:04d}.png'; sheet.save(fn); man.append({'sheet':fn,'pre':ch,'ids':ids,'n_group':len(allids)}); gi+=1
json.dump(man,open(f'{out}/manifest.json','w'),ensure_ascii=False)
print(vol,len(g),'chars',sum(len(m['ids']) for m in man),'cells',len(man),'sheets')
