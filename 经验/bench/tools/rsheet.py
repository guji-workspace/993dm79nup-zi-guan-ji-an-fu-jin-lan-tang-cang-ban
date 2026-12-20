import sys, json
from PIL import Image, ImageDraw, ImageFont
F=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',15)
pages=sys.argv[2:]; tiles=[]
for pg in pages:
    v,p=pg.split('_'); rs=json.load(open(f'/tmp/bench/pages/{pg}/rings.json'))
    im=Image.open(f'/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full/{v}/{int(p)}.png').convert('RGB')
    for r in rs:
        x0,y0,x1,y1=r['raw']; M=14
        c=im.crop((x0-M,y0-M,x1+M,y1+M)); d=ImageDraw.Draw(c); d.rectangle([M,M,M+x1-x0,M+y1-y0],outline=(0,0,255) if r['snapped'] else (255,0,255))
        t=Image.new('RGB',(max(c.width,90),c.height+18),'white'); t.paste(c,(0,18)); ImageDraw.Draw(t).text((1,0),f"{int(p)}.{r['id']}",fill=(200,0,0),font=F); tiles.append(t)
Wm=1900; rows=[];cur=[];w=0
for t in tiles:
    if cur and w+t.width>Wm: rows.append(cur);cur=[];w=0
    cur.append(t); w+=t.width+6
rows.append(cur); H=sum(max(t.height for t in r)+6 for r in rows); o=Image.new('RGB',(Wm,H),'white'); y=0
for r in rows:
    x=0
    for t in r: o.paste(t,(x,y)); x+=t.width+6
    y+=max(t.height for t in r)+6
o.save(sys.argv[1],quality=88); print(len(tiles),o.size)
