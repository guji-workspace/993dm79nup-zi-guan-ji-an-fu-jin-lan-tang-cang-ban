import json,collections,os
from PIL import Image,ImageDraw,ImageFont
import sys
items=[json.loads(l) for l in open(sys.argv[1])]; OUT=sys.argv[2]
F=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',40)
B='/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full'
P='/home/user/zg-sandbox/products'
bypage=collections.defaultdict(list)
for it in items:
    v,p,_,_=it['id'].split(':'); bypage[(v,int(p))].append(it)
strips={}
for (v,p),its in bypage.items():
    sh=list(json.load(open(f'{P}/{v}/cell_shrink/p{p:04d}.json')).values())[0]
    im=Image.open(f'{B}/{v[3:]}/{p}.png').convert('RGB'); W,H=im.size
    for it in its:
        col=next(c for c in sh['columns'] if any(x['id']==it['id'] for x in c['chars']))
        chars=col['chars']; k=next(i for i,x in enumerate(chars) if x['id']==it['id'])
        nb=chars[max(0,k-4):k+5]
        xs=[x['bbox_page'] for x in nb]; tx=chars[k]['bbox_page']
        x0=min(b[0] for b in xs)-15; x1=max(b[2] for b in xs)+15; y0=min(b[1] for b in xs)-15; y1=max(b[3] for b in xs)+15
        X0,X1=W-1-x1,W-1-x0
        cr=im.crop((int(X0),int(max(0,y0)),int(X1),int(min(H,y1)))).copy(); d=ImageDraw.Draw(cr)
        bx0,bx1=W-1-tx[2]-X0,W-1-tx[0]-X0; by0,by1=tx[1]-max(0,y0),tx[3]-max(0,y0)
        d.rectangle((bx0-5,by0-5,bx1+5,by1+5),outline=(230,0,0),width=4)
        strips[it['id']]=cr
man=[]; os.makedirs(OUT,exist_ok=True)
ids=[it['id'] for it in items]
for s in range(0,len(ids),6):
    grp=ids[s:s+6]; ims=[strips[i] for i in grp]
    h=max(x.height for x in ims)+60; w=sum(x.width+30 for x in ims)
    sh=Image.new('RGB',(w,h),'white'); d=ImageDraw.Draw(sh); ox=0
    for n,x in enumerate(ims):
        d.text((ox+5,5),str(n+1),fill=(0,0,200),font=F); sh.paste(x,(ox,55)); ox+=x.width+30
    fn=f'{OUT}/s{s//6:03d}.png'; sh.save(fn); man.append({'sheet':fn,'ids':grp})
json.dump(man,open(OUT+'/manifest.json','w'))
print(len(man))
