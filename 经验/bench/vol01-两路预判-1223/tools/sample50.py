# 凡例、跋两路一致格随机抽 50 格给用户核（规则见 README）
import json,random
from PIL import Image,ImageDraw,ImageFont
SEED=20261223; N={'F':28,'B':22}   # 按两版式格数 1137:925 比例分 50 格
B='/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full/01/'
RS='/home/user/zg-pre/rs/row_segment/'
fz=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',40)
fl=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',20)
rows=[]
for tag,name in (('F','凡例'),('B','跋')):
    d=json.load(open(f'{tag}_two.json'))
    ag=sorted([k for k in d['order'] if d['O'][k]==d['S'][k]])
    pick=random.Random(SEED).sample(ag,N[tag])
    pick.sort(key=d['order'].index)
    for k in pick: rows.append((name,k,d['O'][k]))
tiles=[]
for i,(name,cid,ch) in enumerate(rows,1):
    _,p,c,s=cid.split(':'); sub=None
    if s[-1] in 'ab': sub=s[-1]; s=s[:-1]
    p,c,s=int(p),int(c),int(s)
    im=Image.open(B+f'{p}.png').convert('RGB'); W=im.width
    cell=[x for x in [cc for cc in json.load(open(RS+f'p{p:04d}.json'))['cells']['columns'] if cc['col']==c][0]['cells'] if x['slot']==s and (x['sub'] or None)==sub][0]
    q=cell['quad_page']; xs=[W-1-v[0] for v in q]; ys=[v[1] for v in q]
    x0,y0,x1,y1=int(min(xs)),int(min(ys)),int(max(xs)),int(max(ys))
    pad=int(max(x1-x0,y1-y0)*0.6)
    cr=im.crop((x0-pad,y0-pad,x1+pad,y1+pad)); dr=ImageDraw.Draw(cr)
    dr.rectangle((pad,pad,pad+x1-x0,pad+y1-y0),outline=(255,0,0),width=3)
    cr.thumbnail((220,260))
    t=Image.new('RGB',(230,330),'white'); t.paste(cr,(5,5)); d=ImageDraw.Draw(t)
    d.text((8,268),f'{i:02d} {name} {p}:{c}:{s}{sub or ""}',fill=(0,0,200),font=fl)
    d.text((150,282),ch or '空',fill=(0,0,0),font=fz)
    tiles.append(t)
for part in range(2):
    ts=tiles[part*25:(part+1)*25]
    M=Image.new('RGB',(5*235,5*335),'white')
    for j,t in enumerate(ts): M.paste(t,((j%5)*235,(j//5)*335))
    M.save(f'/home/user/zg-pre/抽样50-{part+1}.png')
with open('/home/user/zg-pre/抽样50.tsv','w') as f:
    f.write('序\t版式\t格号\tAI字（两路一致）\t用户判（对/错/改作）\n')
    for i,(n,k,ch) in enumerate(rows,1): f.write(f'{i:02d}\t{n}\t{k}\t{ch}\t\n')
print(len(rows))
