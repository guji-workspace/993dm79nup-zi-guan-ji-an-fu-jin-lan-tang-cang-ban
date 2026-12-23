# 拼图：每格原图（外扩 30px），下方标格号
import json,sys
from PIL import Image,ImageDraw,ImageFont
B='/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full/01/'
RS='/home/user/zg-pre/rs/row_segment/'
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
ids=sys.argv[1].split(','); out=sys.argv[2]; pad=int(sys.argv[3]) if len(sys.argv)>3 else 30
tiles=[]
for cid in ids:
    _,p,c,s=cid.split(':'); sub=None
    if s[-1] in 'ab': sub=s[-1]; s=s[:-1]
    p=int(p); c=int(c); s=int(s)
    im=Image.open(B+f'{p}.png').convert('RGB'); W=im.width
    rs=json.load(open(RS+f'p{p:04d}.json'))['cells']['columns']
    cell=[x for x in [cc for cc in rs if cc['col']==c][0]['cells'] if x['slot']==s and (x['sub'] or None)==sub][0]
    q=cell['quad_page']; xs=[W-1-v[0] for v in q]; ys=[v[1] for v in q]
    cr=im.crop((int(min(xs))-pad,int(min(ys))-pad,int(max(xs))+pad,int(max(ys))+pad)).resize((200,int(200*(max(ys)-min(ys)+2*pad)/(max(xs)-min(xs)+2*pad))))
    t=Image.new('RGB',(200,cr.height+30),'white'); t.paste(cr,(0,0)); ImageDraw.Draw(t).text((4,cr.height+2),f'{p}:{c}:{s}{sub or ""}',fill=(0,0,255),font=font)
    tiles.append(t)
n=min(6,len(tiles)); H=max(t.height for t in tiles)
rows=(len(tiles)+n-1)//n; M=Image.new('RGB',(n*205,rows*(H+5)),'white')
for i,t in enumerate(tiles): M.paste(t,((i%n)*205,(i//n)*(H+5)))
M.save(out); print(M.size)
