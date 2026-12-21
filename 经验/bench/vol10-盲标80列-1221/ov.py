# 叠线图：产物格框(红=a/char, 蓝=b, 绿=solo) 画在 1 倍原图列条上，左侧尺；拼成横向多段
import json,sys
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,'/home/user/guji-agent/plugins/guji/templates/blind-cut')
import geom
RAW='/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full/10'
idx=json.load(open('/tmp/blind10/img/index.json'))
def ov(key,out):
    pg,col=map(int,key.split(':'))
    img=Image.open(f'{RAW}/{pg}.png').convert('RGB'); W=img.width
    d=json.load(open(f'/tmp/blind10/prod2/vol10/row_segment/p{pg:04d}.json'))['cells']['columns']
    cells=[c for cc in d if cc['col']==col for c in cc['cells']]
    xs=[W-1-p[0] for c in cells for p in c['quad_page']]; ys=[p[1] for c in cells for p in c['quad_page']]
    xl=max(0,int(min(xs))-60); xr=min(W,int(max(xs))+60); y0=max(0,int(min(ys))-60); y1=min(img.height,int(max(ys))+60)
    dr=ImageDraw.Draw(img)
    for c in cells:
        q=[(W-1-p[0],p[1]) for p in c['quad_page']]
        col_={'jiazhu_a':(255,0,0),'jiazhu_b':(0,0,255),'jiazhu_solo':(0,160,0)}.get(c['kind'],(200,0,200))
        dr.polygon(q,outline=col_,width=2)
        dr.text((min(x for x,_ in q)+2,min(y for _,y in q)+1),f"{c.get('slot')}{c.get('sub') or ''}",fill=col_)
    strip=img.crop((xl,y0,xr,y1)); H=1000
    segs=[];y=0
    while y<strip.height: segs.append(strip.crop((0,y,strip.width,min(y+H,strip.height)))); y+=H
    wpan=strip.width+50; can=Image.new('RGB',(wpan*len(segs),H+20),'white'); dc=ImageDraw.Draw(can)
    for i,s in enumerate(segs):
        can.paste(s,(i*wpan+50,20))
        for yy in range(0,H,100):
            dc.text((i*wpan+2,20+yy),str(y0+i*H+yy),fill=(200,0,0)); dc.line((i*wpan+40,20+yy,i*wpan+50,20+yy),fill=(200,0,0))
    dc.text((2,2),key,fill=(0,0,0))
    can.save(out)
for k in sys.argv[1:]: ov(k,f'/tmp/blind10/ov/{k.replace(":","_")}.png'); print(k)
