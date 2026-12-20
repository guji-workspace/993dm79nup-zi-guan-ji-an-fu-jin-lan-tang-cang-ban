import sys, json
from PIL import Image, ImageDraw, ImageFont
F=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',14)
v,p=sys.argv[1].split(':'); p=int(p); ids=[int(x) for x in sys.argv[2].split(',')]
rs=json.load(open(f'/tmp/bench/pages/{v}_{p:03d}/rings.json'))
im=Image.open(f'/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full/{v}/{p}.png').convert('RGB')
cs=[]
for r in rs:
    if r['id'] not in ids: continue
    x0,y0,x1,y1=r['raw']; M=50; X0,Y0=(x0-M)//10*10,(y0-M)//10*10
    c=im.crop((X0,Y0,x1+M,y1+M)); d=ImageDraw.Draw(c); d.rectangle([x0-X0,y0-Y0,x1-X0,y1-Y0],outline=(0,0,255))
    for y in range(0,c.height,10):
        Y=Y0+y; L=5 if Y%50 else (12 if Y%100 else 20); d.line([(0,y),(L,y)],fill=(255,0,0))
        if Y%100==0: d.text((20,y-7),str(Y),fill=(255,0,0),font=F)
    for x in range(0,c.width,10):
        X=X0+x; L=5 if X%50 else (12 if X%100 else 20); d.line([(x,c.height-1),(x,c.height-1-L)],fill=(0,0,255))
        if X%100==0: d.text((x-12,c.height-36),str(X),fill=(0,0,255),font=F)
    cc=Image.new('RGB',(c.width,c.height+16),'white'); cc.paste(c,(0,16)); ImageDraw.Draw(cc).text((2,0),str(r['id']),fill=(0,0,0),font=F); cs.append(cc)
W=sum(c.width+8 for c in cs); H=max(c.height for c in cs); o=Image.new('RGB',(W,H),'white'); x=0
for c in cs: o.paste(c,(x,0)); x+=c.width+8
o.save('/tmp/bench/rrul.png')
