# 凡例、跋加抽 140 格（与已备 50 格合计 190 格；0 错时 Wilson 下界 0.980）
# 只从「两路一致、两路都不存疑」的格里抽，排除已抽的 50 格；种子 20261224
import json,random,csv
from PIL import Image,ImageDraw,ImageFont
SEED=20261224; N={'F':77,'B':63}   # 按 1096:894 分 190 格（105:85）减去已抽 28:22
BK='/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/'
B=BK+'data_full/01/'; RS='/home/user/zg-pre/rs/row_segment/'
TSV={'F':BK+'经验/bench/vol01-两路预判-1223/凡例-两路全格.tsv','B':BK+'经验/bench/vol01-两路预判-1223/跋-两路全格.tsv'}
done={r['格号'] for r in csv.DictReader(open('抽样50.tsv'),delimiter='\t')}
fz=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',40)
fl=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',20)
rows=[]
for tag,name in (('F','凡例'),('B','跋')):
    d=json.load(open(f'{tag}_two.json'))
    fl_={r['格号']:(r['Opus存疑']=='True' or r['Sonnet存疑']=='True') for r in csv.DictReader(open(TSV[tag]),delimiter='\t')}
    pool=sorted([k for k in d['order'] if d['O'][k]==d['S'][k] and not fl_[k] and k not in done])
    pick=random.Random(SEED).sample(pool,N[tag]); pick.sort(key=d['order'].index)
    print(name,'池',len(pool))
    for k in pick: rows.append((name,k,d['O'][k]))
tiles=[]
for i,(name,cid,ch) in enumerate(rows,51):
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
    d.text((8,268),f'{i:03d} {name} {p}:{c}:{s}{sub or ""}',fill=(0,0,200),font=fl)
    d.text((150,282),ch or '空',fill=(0,0,0),font=fz)
    tiles.append(t)
for part in range(0,len(tiles),25):
    ts=tiles[part:part+25]; rws=(len(ts)+4)//5
    M=Image.new('RGB',(5*235,rws*335),'white')
    for j,t in enumerate(ts): M.paste(t,((j%5)*235,(j//5)*335))
    M.save(f'/home/user/zg-pre/加抽140-{part//25+1}.png')
with open('/home/user/zg-pre/加抽140.tsv','w') as f:
    f.write('序\t版式\t格号\tAI字（两路一致）\t用户判（对/错/改作）\n')
    for i,(n,k,ch) in enumerate(rows,51): f.write(f'{i:03d}\t{n}\t{k}\t{ch}\t\n')
print(len(rows))
