import sys, json
from PIL import Image, ImageDraw, ImageFont
F=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',14)
pg=sys.argv[1]; ids=[int(x) for x in sys.argv[2].split(',')]
b=json.load(open(f'/tmp/bench/pages/{pg}/boxes.json')); m=b['meta']
im=Image.open(f"/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full/{m['vol']}/{m['page']}.png").convert('RGB')
cs=[]
for it in b['items']:
    if it['id'] not in ids: continue
    x0,y0,x1,y1=it['raw_tl']; M=60
    X0,Y0=(x0-M)//10*10,(y0-M)//10*10
    c=im.crop((X0,Y0,x1+M,y1+M)); d=ImageDraw.Draw(c)
    for y in range(0,c.height,10):
        Y=Y0+y; L=6 if Y%50 else (14 if Y%100 else 22); d.line([(0,y),(L,y)],fill=(255,0,0),width=1)
        if Y%100==0: d.text((24,y-7),str(Y),fill=(255,0,0),font=F)
    for x in range(0,c.width,10):
        X=X0+x; L=6 if X%50 else (14 if X%100 else 22); d.line([(x,c.height-1),(x,c.height-1-L)],fill=(0,0,255),width=1)
        if X%100==0: d.text((x-12,c.height-40),str(X),fill=(0,0,255),font=F)
    cc=Image.new('RGB',(c.width,c.height+18),'white'); cc.paste(c,(0,18)); ImageDraw.Draw(cc).text((2,0),str(it['id']),fill=(0,0,0),font=F)
    cs.append(cc)
W=sum(c.width for c in cs)+10*len(cs); H=max(c.height for c in cs); o=Image.new('RGB',(W,H),'white'); x=0
for c in cs: o.paste(c,(x,0)); x+=c.width+10
o.save('/tmp/bench/rul.png')
